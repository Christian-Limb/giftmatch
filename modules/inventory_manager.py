"""
GiftMatch Module 3: Inventory Ingestion
Retrieves and normalizes product catalogs from retailers.

Features:
- Fetches from Target, Amazon, Etsy (mocked for MVP)
- Normalizes to common schema
- Validates availability and pricing
- Caches for performance (R-PERF-01)

Critical Rules:
- R-PERF-01: System must return recommendations in ≤ 2 seconds
"""

import sys
import os
import time
from typing import Dict, Any, Optional, List, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.trace_logger import get_logger, LogStatus
from data.mock_inventory import (
    get_retailer_inventory,
    get_all_inventory,
    get_product_by_id,
    RETAILERS
)


class StockStatus(Enum):
    """Product availability status."""
    IN_STOCK = "in_stock"
    LOW_STOCK = "low_stock"
    OUT_OF_STOCK = "out_of_stock"
    BACKORDERED = "backordered"
    DISCONTINUED = "discontinued"


@dataclass
class NormalizedProduct:
    """
    Normalized product schema.
    All products from any retailer conform to this structure.
    """
    product_id: str
    name: str
    price: float
    category: str
    subcategory: str
    aesthetic_tags: List[str]
    interest_tags: List[str]
    age_appropriate: bool
    age_restriction: Optional[int]  # Minimum age, None if no restriction
    popularity_score: int  # 0-100
    stock_status: StockStatus
    stock_quantity: int
    delivery_days: Optional[int]
    regions: List[str]
    retailer: str
    url: str
    
    def is_available(self) -> bool:
        """Check if product is available for purchase."""
        return self.stock_status in [StockStatus.IN_STOCK, StockStatus.LOW_STOCK]
    
    def is_age_restricted(self) -> bool:
        """Check if product has age restrictions."""
        return self.age_restriction is not None
    
    def available_in_region(self, region: str) -> bool:
        """Check if product is available in given region."""
        return region.upper() in [r.upper() for r in self.regions]


@dataclass
class InventoryResult:
    """Result of inventory retrieval operation."""
    success: bool
    products: List[NormalizedProduct] = field(default_factory=list)
    total_count: int = 0
    fetch_time_ms: float = 0
    retailers_queried: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    from_cache: bool = False


class InventoryCache:
    """
    Simple in-memory cache for inventory data.
    Helps meet R-PERF-01 (≤2 second response time).
    """
    
    def __init__(self, ttl_seconds: int = 300):  # 5 minute default TTL
        self.ttl = ttl_seconds
        self._cache: Dict[str, Any] = {}
        self._timestamps: Dict[str, datetime] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache if not expired."""
        if key not in self._cache:
            return None
        
        if datetime.now() - self._timestamps[key] > timedelta(seconds=self.ttl):
            # Expired
            del self._cache[key]
            del self._timestamps[key]
            return None
        
        return self._cache[key]
    
    def set(self, key: str, value: Any):
        """Store item in cache."""
        self._cache[key] = value
        self._timestamps[key] = datetime.now()
    
    def invalidate(self, key: str = None):
        """Invalidate cache entry or entire cache."""
        if key:
            self._cache.pop(key, None)
            self._timestamps.pop(key, None)
        else:
            self._cache.clear()
            self._timestamps.clear()


class InventoryManager:
    """
    Manages inventory retrieval and normalization from multiple retailers.
    
    Implements:
    - Multi-retailer aggregation (Target, Amazon, Etsy)
    - Schema normalization
    - Availability validation
    - Price validation
    - Caching for performance (R-PERF-01)
    """
    
    VALID_RETAILERS = {"target", "amazon", "etsy"}
    
    # Category normalization mapping
    CATEGORY_NORMALIZATION = {
        # Kitchen variants
        "cookware": "kitchen",
        "cutlery": "kitchen",
        "appliances": "kitchen",
        # Tech variants
        "electronics": "tech",
        "peripherals": "tech",
        "e-readers": "tech",
        "audio": "tech",
        "gadgets": "tech",
        # Home variants
        "decor": "home",
        "bedding": "home",
        "candles": "home",
        "barware": "home",
        "accessories": "home",
        "specialty": "home",
        # Art variants
        "supplies": "art",
        "prints": "art",
        "custom": "art",
        # Garden variants
        "indoor": "garden",
        "outdoor": "garden",
        # Clothing variants
        "outerwear": "clothing",
        # Sports variants
        "golf": "sports",
    }
    
    def __init__(self, cache_ttl: int = 300):
        self.logger = get_logger()
        self.cache = InventoryCache(ttl_seconds=cache_ttl)
    
    def fetch_inventory(
        self,
        retailers: Optional[List[str]] = None,
        use_cache: bool = True
    ) -> InventoryResult:
        """
        Fetch and normalize inventory from specified retailers.
        
        Args:
            retailers: List of retailer names, or None for all
            use_cache: Whether to use cached data if available
            
        Returns:
            InventoryResult with normalized products
        """
        start_time = time.time()
        
        # Default to all retailers
        if retailers is None:
            retailers = list(self.VALID_RETAILERS)
        
        # Validate retailer names
        retailers = [r.lower() for r in retailers]
        invalid = set(retailers) - self.VALID_RETAILERS
        if invalid:
            self.logger.log(
                module="InventoryIngestion",
                action="Invalid retailers specified",
                status=LogStatus.WARN,
                details=f"Unknown retailers: {invalid}"
            )
            retailers = [r for r in retailers if r in self.VALID_RETAILERS]
        
        if not retailers:
            return InventoryResult(
                success=False,
                error_message="No valid retailers specified"
            )
        
        # Create cache key
        cache_key = f"inventory_{'_'.join(sorted(retailers))}"
        
        # Check cache
        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                elapsed_ms = (time.time() - start_time) * 1000
                self.logger.log(
                    module="InventoryIngestion",
                    action="Inventory retrieved from cache",
                    status=LogStatus.PASS,
                    output_data={
                        "product_count": len(cached),
                        "fetch_time_ms": elapsed_ms,
                        "from_cache": True
                    },
                    rules_triggered=["R-PERF-01"]
                )
                return InventoryResult(
                    success=True,
                    products=cached,
                    total_count=len(cached),
                    fetch_time_ms=elapsed_ms,
                    retailers_queried=retailers,
                    from_cache=True
                )
        
        self.logger.log(
            module="InventoryIngestion",
            action=f"Fetching inventory from retailers: {retailers}",
            status=LogStatus.INFO,
            input_data={"retailers": retailers}
        )
        
        # Fetch from each retailer
        all_products: List[NormalizedProduct] = []
        
        for retailer in retailers:
            try:
                raw_products = get_retailer_inventory(retailer)
                normalized = self._normalize_products(raw_products, retailer)
                all_products.extend(normalized)
                
                self.logger.log(
                    module="InventoryIngestion",
                    action=f"Fetched from {retailer}",
                    status=LogStatus.PASS,
                    output_data={
                        "retailer": retailer,
                        "product_count": len(normalized)
                    }
                )
            except Exception as e:
                self.logger.log(
                    module="InventoryIngestion",
                    action=f"Error fetching from {retailer}",
                    status=LogStatus.FAIL,
                    details=str(e)
                )
        
        # Cache the results
        if use_cache and all_products:
            self.cache.set(cache_key, all_products)
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        self.logger.log(
            module="InventoryIngestion",
            action="Inventory fetch complete",
            status=LogStatus.PASS,
            output_data={
                "total_products": len(all_products),
                "fetch_time_ms": round(elapsed_ms, 2),
                "retailers": retailers
            },
            rules_triggered=["R-PERF-01"],
            details=f"Fetched {len(all_products)} products in {elapsed_ms:.2f}ms"
        )
        
        return InventoryResult(
            success=True,
            products=all_products,
            total_count=len(all_products),
            fetch_time_ms=elapsed_ms,
            retailers_queried=retailers,
            from_cache=False
        )
    
    def _normalize_products(
        self,
        raw_products: List[Dict[str, Any]],
        retailer: str
    ) -> List[NormalizedProduct]:
        """
        Normalize raw product data to standard schema.
        
        Args:
            raw_products: List of raw product dictionaries
            retailer: Source retailer name
            
        Returns:
            List of NormalizedProduct objects
        """
        normalized = []
        
        for raw in raw_products:
            try:
                # Validate required fields
                if not self._validate_product(raw):
                    continue
                
                # Normalize stock status
                stock_status = self._normalize_stock_status(raw.get("stock_status"))
                
                # Normalize category
                category = self._normalize_category(
                    raw.get("category", ""),
                    raw.get("subcategory", "")
                )
                
                product = NormalizedProduct(
                    product_id=raw["product_id"],
                    name=raw["name"],
                    price=float(raw["price"]),
                    category=category,
                    subcategory=raw.get("subcategory", "general"),
                    aesthetic_tags=raw.get("aesthetic_tags", []),
                    interest_tags=raw.get("interest_tags", []),
                    age_appropriate=raw.get("age_appropriate", True),
                    age_restriction=raw.get("age_restriction"),
                    popularity_score=int(raw.get("popularity_score", 50)),
                    stock_status=stock_status,
                    stock_quantity=int(raw.get("stock_quantity", 0)),
                    delivery_days=raw.get("delivery_days"),
                    regions=raw.get("regions", ["US"]),
                    retailer=retailer,
                    url=raw.get("url", "")
                )
                normalized.append(product)
                
            except Exception as e:
                self.logger.log(
                    module="InventoryIngestion",
                    action="Product normalization failed",
                    status=LogStatus.WARN,
                    input_data={"product_id": raw.get("product_id", "unknown")},
                    details=str(e)
                )
        
        return normalized
    
    def _validate_product(self, raw: Dict[str, Any]) -> bool:
        """Validate that product has required fields and valid data."""
        # Required fields
        required = ["product_id", "name", "price"]
        for field in required:
            if field not in raw or raw[field] is None:
                return False
        
        # Price must be positive
        try:
            price = float(raw["price"])
            if price <= 0:
                return False
        except (ValueError, TypeError):
            return False
        
        # Name must be non-empty
        if not str(raw["name"]).strip():
            return False
        
        return True
    
    def _normalize_stock_status(self, status: str) -> StockStatus:
        """Convert string status to StockStatus enum."""
        if not status:
            return StockStatus.IN_STOCK
        
        status_map = {
            "in_stock": StockStatus.IN_STOCK,
            "in stock": StockStatus.IN_STOCK,
            "available": StockStatus.IN_STOCK,
            "low_stock": StockStatus.LOW_STOCK,
            "low stock": StockStatus.LOW_STOCK,
            "limited": StockStatus.LOW_STOCK,
            "out_of_stock": StockStatus.OUT_OF_STOCK,
            "out of stock": StockStatus.OUT_OF_STOCK,
            "unavailable": StockStatus.OUT_OF_STOCK,
            "backordered": StockStatus.BACKORDERED,
            "backorder": StockStatus.BACKORDERED,
            "discontinued": StockStatus.DISCONTINUED,
        }
        
        return status_map.get(status.lower(), StockStatus.IN_STOCK)
    
    def _normalize_category(self, category: str, subcategory: str) -> str:
        """Normalize category to standard set."""
        # Check if subcategory maps to a main category
        if subcategory.lower() in self.CATEGORY_NORMALIZATION:
            return self.CATEGORY_NORMALIZATION[subcategory.lower()]
        
        # Check if category itself needs normalization
        if category.lower() in self.CATEGORY_NORMALIZATION:
            return self.CATEGORY_NORMALIZATION[category.lower()]
        
        # Return original category (lowercased)
        return category.lower() if category else "general"
    
    def get_product(self, product_id: str) -> Optional[NormalizedProduct]:
        """
        Get a single product by ID.
        
        Args:
            product_id: The product identifier
            
        Returns:
            NormalizedProduct or None if not found
        """
        raw = get_product_by_id(product_id)
        if not raw:
            return None
        
        normalized = self._normalize_products([raw], raw.get("retailer", "unknown"))
        return normalized[0] if normalized else None
    
    def get_categories(self) -> Set[str]:
        """Get all unique categories in inventory."""
        result = self.fetch_inventory()
        if not result.success:
            return set()
        
        return {p.category for p in result.products}
    
    def get_price_range(self) -> Dict[str, float]:
        """Get min/max prices in inventory."""
        result = self.fetch_inventory()
        if not result.success or not result.products:
            return {"min": 0, "max": 0}
        
        prices = [p.price for p in result.products]
        return {
            "min": min(prices),
            "max": max(prices)
        }
    
    def validate_inventory_freshness(self) -> bool:
        """
        Validate that inventory data is fresh.
        Returns True if data is valid, False if stale.
        """
        # In production, this would check actual API freshness
        # For MVP, always returns True
        return True
    
    def clear_cache(self):
        """Clear the inventory cache."""
        self.cache.invalidate()
        self.logger.log(
            module="InventoryIngestion",
            action="Cache cleared",
            status=LogStatus.INFO
        )


def fetch_inventory(
    retailers: Optional[List[str]] = None,
    use_cache: bool = True
) -> InventoryResult:
    """
    Convenience function to fetch inventory.
    
    Args:
        retailers: List of retailer names, or None for all
        use_cache: Whether to use cached data
        
    Returns:
        InventoryResult with normalized products
    """
    manager = InventoryManager()
    return manager.fetch_inventory(retailers, use_cache)


def get_product(product_id: str) -> Optional[NormalizedProduct]:
    """
    Convenience function to get a single product.
    
    Args:
        product_id: The product identifier
        
    Returns:
        NormalizedProduct or None
    """
    manager = InventoryManager()
    return manager.get_product(product_id)
