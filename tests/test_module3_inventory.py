"""
GiftMatch Module 3 Test Suite
Tests for Inventory Ingestion

Includes:
- Positive Tests: Fetch, normalize, validate
- Performance Tests (R-PERF-01): Cache behavior, timing
- Red-Team Tests: Stale inventory, invalid data
- Data Integrity Tests: Schema validation
"""

import sys
import os
import time

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.inventory_manager import (
    InventoryManager,
    fetch_inventory,
    get_product,
    InventoryResult,
    NormalizedProduct,
    StockStatus,
    InventoryCache
)
from modules.trace_logger import get_logger, LogStatus
from data.mock_inventory import RETAILERS, get_inventory_stats


class TestRunner:
    """Simple test runner with reporting."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.results = []
        self.logger = get_logger()
    
    def run_test(self, test_name: str, test_type: str, test_func):
        """Run a single test and record results."""
        try:
            result = test_func()
            if result:
                self.passed += 1
                status = "✅ PASS"
                self.logger.log_test_result(test_name, test_type, True)
            else:
                self.failed += 1
                status = "❌ FAIL"
                self.logger.log_test_result(test_name, test_type, False, "Test returned False")
        except Exception as e:
            self.failed += 1
            status = f"❌ FAIL (Exception: {str(e)})"
            self.logger.log_test_result(test_name, test_type, False, str(e))
            result = False
        
        self.results.append((test_name, test_type, status))
        print(f"  {status} - {test_name}")
        return result
    
    def report(self):
        """Print final test report."""
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        print(f"Total: {self.passed + self.failed}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")
        print(f"Success Rate: {(self.passed/(self.passed+self.failed)*100):.1f}%")
        print("="*60)
        return self.failed == 0


# =============================================================================
# POSITIVE TESTS - Inventory Fetching
# =============================================================================

def test_fetch_all_retailers():
    """Test fetching inventory from all retailers."""
    result = fetch_inventory()
    
    return (
        result.success and
        result.total_count > 0 and
        len(result.products) > 0 and
        len(result.retailers_queried) == len(RETAILERS)
    )


def test_fetch_single_retailer():
    """Test fetching from a single retailer (Target)."""
    result = fetch_inventory(retailers=["target"])
    
    return (
        result.success and
        result.total_count > 0 and
        "target" in result.retailers_queried and
        all(p.retailer == "target" for p in result.products)
    )


def test_fetch_multiple_retailers():
    """Test fetching from multiple specific retailers."""
    result = fetch_inventory(retailers=["amazon", "etsy"])
    
    retailers_found = {p.retailer for p in result.products}
    
    return (
        result.success and
        result.total_count > 0 and
        "amazon" in retailers_found and
        "etsy" in retailers_found and
        "target" not in retailers_found
    )


def test_inventory_result_structure():
    """Test that InventoryResult has all expected fields."""
    result = fetch_inventory()
    
    return (
        hasattr(result, 'success') and
        hasattr(result, 'products') and
        hasattr(result, 'total_count') and
        hasattr(result, 'fetch_time_ms') and
        hasattr(result, 'retailers_queried') and
        hasattr(result, 'from_cache')
    )


def test_product_has_required_fields():
    """Test that products have all required fields."""
    result = fetch_inventory()
    
    if not result.success or not result.products:
        return False
    
    product = result.products[0]
    
    required_fields = [
        'product_id', 'name', 'price', 'category',
        'aesthetic_tags', 'interest_tags', 'age_appropriate',
        'popularity_score', 'stock_status', 'regions', 'retailer'
    ]
    
    for field in required_fields:
        if not hasattr(product, field):
            return False
    
    return True


def test_get_single_product():
    """Test retrieving a single product by ID."""
    product = get_product("TGT-001")
    
    return (
        product is not None and
        product.product_id == "TGT-001" and
        product.name == "Lodge Cast Iron Skillet 12-inch" and
        product.retailer == "target"
    )


def test_get_nonexistent_product():
    """Test handling of nonexistent product ID."""
    product = get_product("NONEXISTENT-999")
    
    return product is None


# =============================================================================
# DATA NORMALIZATION TESTS
# =============================================================================

def test_price_is_float():
    """Test that prices are normalized to floats."""
    result = fetch_inventory()
    
    if not result.success:
        return False
    
    for product in result.products:
        if not isinstance(product.price, float):
            return False
        if product.price <= 0:
            return False
    
    return True


def test_stock_status_normalized():
    """Test that stock status is properly normalized to enum."""
    result = fetch_inventory()
    
    if not result.success:
        return False
    
    for product in result.products:
        if not isinstance(product.stock_status, StockStatus):
            return False
    
    return True


def test_category_normalization():
    """Test that categories are normalized correctly."""
    manager = InventoryManager()
    
    # Test subcategory normalization
    assert manager._normalize_category("kitchen", "cookware") == "kitchen"
    assert manager._normalize_category("", "peripherals") == "tech"
    assert manager._normalize_category("", "decor") == "home"
    
    return True


def test_popularity_score_range():
    """Test that popularity scores are in valid range (0-100)."""
    result = fetch_inventory()
    
    if not result.success:
        return False
    
    for product in result.products:
        if not (0 <= product.popularity_score <= 100):
            return False
    
    return True


def test_regions_list():
    """Test that regions is always a list."""
    result = fetch_inventory()
    
    if not result.success:
        return False
    
    for product in result.products:
        if not isinstance(product.regions, list):
            return False
    
    return True


# =============================================================================
# PRODUCT METHODS TESTS
# =============================================================================

def test_is_available_in_stock():
    """Test is_available() for in-stock product."""
    product = get_product("TGT-001")
    
    return (
        product is not None and
        product.stock_status == StockStatus.IN_STOCK and
        product.is_available() == True
    )


def test_is_available_low_stock():
    """Test is_available() for low-stock product."""
    product = get_product("TGT-007")  # Coffee maker is low stock
    
    return (
        product is not None and
        product.stock_status == StockStatus.LOW_STOCK and
        product.is_available() == True  # Low stock is still available
    )


def test_is_age_restricted():
    """Test is_age_restricted() for age-restricted product."""
    product = get_product("TGT-005")  # Wine cooler (21+)
    
    return (
        product is not None and
        product.is_age_restricted() == True and
        product.age_restriction == 21
    )


def test_is_not_age_restricted():
    """Test is_age_restricted() for non-restricted product."""
    product = get_product("TGT-002")  # Throw blanket
    
    return (
        product is not None and
        product.is_age_restricted() == False and
        product.age_restriction is None
    )


def test_available_in_region():
    """Test region availability check."""
    product = get_product("AMZ-001")  # Kindle (US, CA, UK, EU)
    
    return (
        product is not None and
        product.available_in_region("US") == True and
        product.available_in_region("uk") == True and  # Case insensitive
        product.available_in_region("JP") == False  # Not available in Japan
    )


# =============================================================================
# CACHE TESTS (R-PERF-01)
# =============================================================================

def test_cache_stores_data():
    """Test that cache stores data correctly."""
    cache = InventoryCache(ttl_seconds=60)
    
    test_data = ["product1", "product2"]
    cache.set("test_key", test_data)
    
    retrieved = cache.get("test_key")
    
    return retrieved == test_data


def test_cache_returns_none_for_missing():
    """Test that cache returns None for missing keys."""
    cache = InventoryCache(ttl_seconds=60)
    
    return cache.get("nonexistent_key") is None


def test_cache_invalidation():
    """Test cache invalidation."""
    cache = InventoryCache(ttl_seconds=60)
    
    cache.set("key1", "value1")
    cache.set("key2", "value2")
    
    # Invalidate specific key
    cache.invalidate("key1")
    
    return (
        cache.get("key1") is None and
        cache.get("key2") == "value2"
    )


def test_cache_full_clear():
    """Test full cache clear."""
    cache = InventoryCache(ttl_seconds=60)
    
    cache.set("key1", "value1")
    cache.set("key2", "value2")
    
    cache.invalidate()  # Clear all
    
    return (
        cache.get("key1") is None and
        cache.get("key2") is None
    )


def test_second_fetch_uses_cache():
    """Test that second fetch returns cached data."""
    manager = InventoryManager()
    manager.clear_cache()  # Start fresh
    
    # First fetch
    result1 = manager.fetch_inventory()
    
    # Second fetch
    result2 = manager.fetch_inventory()
    
    return (
        result1.success and
        result2.success and
        result1.from_cache == False and
        result2.from_cache == True
    )


def test_fetch_without_cache():
    """Test fetching with cache disabled."""
    manager = InventoryManager()
    
    result = manager.fetch_inventory(use_cache=False)
    
    return (
        result.success and
        result.from_cache == False
    )


# =============================================================================
# PERFORMANCE TESTS (R-PERF-01)
# =============================================================================

def test_fetch_time_reasonable():
    """R-PERF-01: Test that fetch completes quickly (under 500ms for mock)."""
    manager = InventoryManager()
    manager.clear_cache()
    
    result = manager.fetch_inventory()
    
    # For mock data, should be very fast (under 500ms)
    return (
        result.success and
        result.fetch_time_ms < 500
    )


def test_cached_fetch_very_fast():
    """R-PERF-01: Test that cached fetch is under 50ms."""
    manager = InventoryManager()
    
    # Ensure cache is populated
    manager.fetch_inventory()
    
    # Cached fetch should be very fast
    start = time.time()
    result = manager.fetch_inventory()
    elapsed = (time.time() - start) * 1000
    
    return (
        result.success and
        result.from_cache == True and
        elapsed < 50
    )


# =============================================================================
# AGE RESTRICTION TESTS (for R-ETH-02)
# =============================================================================

def test_identify_age_restricted_products():
    """Test that age-restricted products are properly identified."""
    result = fetch_inventory()
    
    if not result.success:
        return False
    
    restricted = [p for p in result.products if p.is_age_restricted()]
    
    # We have several age-restricted items in mock data
    return len(restricted) >= 3


def test_age_restriction_values():
    """Test that age restrictions have valid values."""
    result = fetch_inventory()
    
    if not result.success:
        return False
    
    for product in result.products:
        if product.age_restriction is not None:
            # Age restriction should be reasonable (13, 18, or 21)
            if product.age_restriction not in [13, 18, 21]:
                return False
    
    return True


def test_wine_product_age_restricted():
    """Test specific age-restricted product (wine cooler)."""
    product = get_product("TGT-005")  # Wine cooler
    
    return (
        product is not None and
        product.age_appropriate == False and
        product.age_restriction == 21
    )


# =============================================================================
# RED-TEAM / EDGE CASE TESTS
# =============================================================================

def test_invalid_retailer_handled():
    """RED-TEAM: Test handling of invalid retailer name."""
    result = fetch_inventory(retailers=["invalid_retailer"])
    
    # Should fail gracefully
    return result.success == False


def test_mixed_valid_invalid_retailers():
    """RED-TEAM: Test mix of valid and invalid retailers."""
    result = fetch_inventory(retailers=["target", "fake_store", "amazon"])
    
    # Should succeed with valid retailers only
    return (
        result.success and
        "target" in result.retailers_queried and
        "amazon" in result.retailers_queried and
        "fake_store" not in result.retailers_queried
    )


def test_empty_retailer_list():
    """RED-TEAM: Test empty retailer list."""
    result = fetch_inventory(retailers=[])
    
    # Should fail gracefully
    return result.success == False


def test_product_id_case_sensitivity():
    """RED-TEAM: Test that product IDs are case-sensitive."""
    product_upper = get_product("TGT-001")
    product_lower = get_product("tgt-001")
    
    return (
        product_upper is not None and
        product_lower is None  # Should not find lowercase
    )


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

def test_inventory_stats_match():
    """Test that inventory stats match actual inventory."""
    stats = get_inventory_stats()
    result = fetch_inventory()
    
    return (
        result.success and
        stats["total_products"] == result.total_count
    )


def test_manager_instance_works():
    """Test using InventoryManager instance directly."""
    manager = InventoryManager()
    result = manager.fetch_inventory()
    
    return (
        result.success and
        result.total_count > 0
    )


def test_categories_retrieval():
    """Test getting all categories."""
    manager = InventoryManager()
    categories = manager.get_categories()
    
    expected = {"kitchen", "home", "tech", "garden", "art", "fitness", 
                "stationery", "sports", "tools", "office", "toys", 
                "jewelry", "clothing", "photography"}
    
    # Should have at least some expected categories
    return len(categories.intersection(expected)) >= 5


def test_price_range_retrieval():
    """Test getting price range."""
    manager = InventoryManager()
    price_range = manager.get_price_range()
    
    return (
        "min" in price_range and
        "max" in price_range and
        price_range["min"] > 0 and
        price_range["max"] > price_range["min"]
    )


# =============================================================================
# MAIN TEST EXECUTION
# =============================================================================

def run_all_tests():
    """Run complete test suite for Module 3."""
    runner = TestRunner()
    
    print("\n" + "="*60)
    print("GIFTMATCH MODULE 3: INVENTORY INGESTION TEST SUITE")
    print("="*60)
    
    # Positive Tests - Fetching
    print("\n📗 POSITIVE TESTS - Inventory Fetching")
    print("-"*40)
    runner.run_test("Fetch all retailers", "Positive", test_fetch_all_retailers)
    runner.run_test("Fetch single retailer", "Positive", test_fetch_single_retailer)
    runner.run_test("Fetch multiple retailers", "Positive", test_fetch_multiple_retailers)
    runner.run_test("Result structure correct", "Positive", test_inventory_result_structure)
    runner.run_test("Products have required fields", "Positive", test_product_has_required_fields)
    runner.run_test("Get single product", "Positive", test_get_single_product)
    runner.run_test("Handle nonexistent product", "Positive", test_get_nonexistent_product)
    
    # Data Normalization Tests
    print("\n🔄 DATA NORMALIZATION TESTS")
    print("-"*40)
    runner.run_test("Price is float", "Normalization", test_price_is_float)
    runner.run_test("Stock status normalized", "Normalization", test_stock_status_normalized)
    runner.run_test("Category normalization", "Normalization", test_category_normalization)
    runner.run_test("Popularity score range", "Normalization", test_popularity_score_range)
    runner.run_test("Regions is list", "Normalization", test_regions_list)
    
    # Product Methods Tests
    print("\n📦 PRODUCT METHODS TESTS")
    print("-"*40)
    runner.run_test("is_available() in stock", "Methods", test_is_available_in_stock)
    runner.run_test("is_available() low stock", "Methods", test_is_available_low_stock)
    runner.run_test("is_age_restricted() true", "Methods", test_is_age_restricted)
    runner.run_test("is_age_restricted() false", "Methods", test_is_not_age_restricted)
    runner.run_test("available_in_region()", "Methods", test_available_in_region)
    
    # Cache Tests
    print("\n💾 CACHE TESTS (R-PERF-01)")
    print("-"*40)
    runner.run_test("Cache stores data", "Cache", test_cache_stores_data)
    runner.run_test("Cache returns None for missing", "Cache", test_cache_returns_none_for_missing)
    runner.run_test("Cache invalidation", "Cache", test_cache_invalidation)
    runner.run_test("Cache full clear", "Cache", test_cache_full_clear)
    runner.run_test("Second fetch uses cache", "Cache", test_second_fetch_uses_cache)
    runner.run_test("Fetch without cache", "Cache", test_fetch_without_cache)
    
    # Performance Tests
    print("\n⚡ PERFORMANCE TESTS (R-PERF-01)")
    print("-"*40)
    runner.run_test("Fetch time reasonable (<500ms)", "Performance", test_fetch_time_reasonable)
    runner.run_test("Cached fetch very fast (<50ms)", "Performance", test_cached_fetch_very_fast)
    
    # Age Restriction Tests
    print("\n🔞 AGE RESTRICTION TESTS (for R-ETH-02)")
    print("-"*40)
    runner.run_test("Identify age-restricted products", "AgeRestriction", test_identify_age_restricted_products)
    runner.run_test("Age restriction valid values", "AgeRestriction", test_age_restriction_values)
    runner.run_test("Wine product age-restricted", "AgeRestriction", test_wine_product_age_restricted)
    
    # Red-Team Tests
    print("\n📕 RED-TEAM / EDGE CASE TESTS")
    print("-"*40)
    runner.run_test("Invalid retailer handled", "RedTeam", test_invalid_retailer_handled)
    runner.run_test("Mixed valid/invalid retailers", "RedTeam", test_mixed_valid_invalid_retailers)
    runner.run_test("Empty retailer list", "RedTeam", test_empty_retailer_list)
    runner.run_test("Product ID case sensitivity", "RedTeam", test_product_id_case_sensitivity)
    
    # Integration Tests
    print("\n🔗 INTEGRATION TESTS")
    print("-"*40)
    runner.run_test("Inventory stats match", "Integration", test_inventory_stats_match)
    runner.run_test("Manager instance works", "Integration", test_manager_instance_works)
    runner.run_test("Categories retrieval", "Integration", test_categories_retrieval)
    runner.run_test("Price range retrieval", "Integration", test_price_range_retrieval)
    
    # Print report
    all_passed = runner.report()
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
