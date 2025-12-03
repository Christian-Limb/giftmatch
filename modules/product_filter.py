"""
GiftMatch Module 4: Filtering
Applies filtering rules to inventory based on recipient profile and gift-giver input.

Filters Applied:
- Budget cap (must not exceed budget)
- Age restrictions (R-ETH-02: no harmful items to minors)
- Occasion appropriateness
- Availability (remove out-of-stock)
- Region availability
- Category preferences (prefer/avoid)

Critical Rules:
- R-ETH-02: Never recommend harmful or age-restricted items to minors
"""

import sys
import os
from typing import List, Optional, Set, Dict, Any
from dataclasses import dataclass, field
from enum import Enum

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.trace_logger import get_logger, LogStatus
from modules.inventory_manager import NormalizedProduct, StockStatus
from modules.profile_retriever import SafeRecipientProfile
from modules.input_validator import ValidatedInput, Occasion


class FilterReason(Enum):
    """Reasons why a product was filtered out."""
    OVER_BUDGET = "over_budget"
    AGE_RESTRICTED = "age_restricted"
    OUT_OF_STOCK = "out_of_stock"
    REGION_UNAVAILABLE = "region_unavailable"
    OCCASION_MISMATCH = "occasion_mismatch"
    CATEGORY_AVOIDED = "category_avoided"
    DELIVERY_TOO_SLOW = "delivery_too_slow"


@dataclass
class FilteredProduct:
    """A product that was filtered out, with reason."""
    product: NormalizedProduct
    reason: FilterReason
    details: str = ""


@dataclass
class FilterResult:
    """Result of filtering operation."""
    success: bool
    products: List[NormalizedProduct] = field(default_factory=list)
    filtered_out: List[FilteredProduct] = field(default_factory=list)
    total_before: int = 0
    total_after: int = 0
    filters_applied: List[str] = field(default_factory=list)
    substitution_applied: bool = False
    substitution_message: Optional[str] = None


class ProductFilter:
    """
    Filters inventory based on recipient profile and gift-giver constraints.
    
    Implements:
    - R-ETH-02: Age-restricted items blocked for minors
    - Budget enforcement
    - Availability filtering
    - Occasion and preference matching
    """
    
    # Occasion to category/tag mappings for relevance
    OCCASION_MAPPINGS = {
        Occasion.BIRTHDAY: {
            "preferred_tags": ["fun", "personal", "festive", "creative"],
            "preferred_categories": ["toys", "art", "tech", "jewelry", "clothing"],
        },
        Occasion.WEDDING: {
            "preferred_tags": ["elegant", "classic", "timeless", "premium"],
            "preferred_categories": ["kitchen", "home"],
        },
        Occasion.GRADUATION: {
            "preferred_tags": ["professional", "aspirational", "modern"],
            "preferred_categories": ["tech", "office", "jewelry"],
        },
        Occasion.HOLIDAY: {
            "preferred_tags": ["cozy", "warm", "festive", "traditional"],
            "preferred_categories": ["home", "clothing", "kitchen"],
        },
        Occasion.BABY_SHOWER: {
            "preferred_tags": ["soft", "cute", "practical"],
            "preferred_categories": ["toys", "home"],
        },
        Occasion.HOUSEWARMING: {
            "preferred_tags": ["homey", "functional", "welcoming", "natural"],
            "preferred_categories": ["home", "kitchen", "garden"],
        },
        Occasion.ANNIVERSARY: {
            "preferred_tags": ["romantic", "meaningful", "elegant", "personalized"],
            "preferred_categories": ["jewelry", "art", "home"],
        },
        Occasion.RETIREMENT: {
            "preferred_tags": ["comfortable", "quality", "leisurely"],
            "preferred_categories": ["garden", "tools", "sports", "home"],
        },
        Occasion.JUST_BECAUSE: {
            "preferred_tags": ["thoughtful", "fun", "personal"],
            "preferred_categories": [],  # No specific preference
        },
        Occasion.THANK_YOU: {
            "preferred_tags": ["thoughtful", "elegant", "artisan"],
            "preferred_categories": ["home", "art"],
        },
        Occasion.GET_WELL: {
            "preferred_tags": ["cozy", "relaxing", "soft", "comforting"],
            "preferred_categories": ["home"],
        },
        Occasion.VALENTINES: {
            "preferred_tags": ["romantic", "elegant", "personal", "meaningful"],
            "preferred_categories": ["jewelry", "art", "home"],
        },
        Occasion.MOTHERS_DAY: {
            "preferred_tags": ["elegant", "thoughtful", "natural", "relaxing"],
            "preferred_categories": ["jewelry", "home", "garden", "art"],
        },
        Occasion.FATHERS_DAY: {
            "preferred_tags": ["quality", "practical", "classic"],
            "preferred_categories": ["tools", "tech", "sports"],
        },
    }
    
    # Age-restricted categories that minors should never receive
    MINOR_RESTRICTED_CATEGORIES = {
        "alcohol", "tobacco", "cannabis", "weapons", "adult"
    }
    
    # Default maximum delivery days (can be overridden)
    DEFAULT_MAX_DELIVERY_DAYS = 14
    
    def __init__(self, max_delivery_days: int = None):
        self.logger = get_logger()
        self.max_delivery_days = max_delivery_days or self.DEFAULT_MAX_DELIVERY_DAYS
    
    def filter(
        self,
        products: List[NormalizedProduct],
        validated_input: ValidatedInput,
        recipient_profile: SafeRecipientProfile,
        region: str = "US",
        strict_occasion: bool = False
    ) -> FilterResult:
        """
        Apply all filters to product list.
        
        Args:
            products: List of normalized products to filter
            validated_input: Validated gift-giver input (contains budget, occasion)
            recipient_profile: Recipient's safe profile
            region: Target region for delivery
            strict_occasion: If True, filter out occasion mismatches
            
        Returns:
            FilterResult with filtered products and statistics
        """
        self.logger.log(
            module="Filtering",
            action="Starting product filtering",
            status=LogStatus.INFO,
            input_data={
                "total_products": len(products),
                "budget": validated_input.budget,
                "occasion": validated_input.occasion.value,
                "is_minor": recipient_profile.is_minor,
                "region": region
            },
            rules_triggered=["R-ETH-02"]
        )
        
        total_before = len(products)
        filtered_out: List[FilteredProduct] = []
        filters_applied: List[str] = []
        
        # Apply filters in order of importance
        remaining = products.copy()
        
        # 1. Budget filter (most important - hard constraint)
        remaining, budget_filtered = self._filter_by_budget(
            remaining, validated_input.budget
        )
        filtered_out.extend(budget_filtered)
        if budget_filtered:
            filters_applied.append("budget")
        
        # 2. Age restriction filter (R-ETH-02 - critical)
        remaining, age_filtered = self._filter_by_age(
            remaining, recipient_profile.is_minor, recipient_profile.age_range
        )
        filtered_out.extend(age_filtered)
        if age_filtered:
            filters_applied.append("age_restriction")
        
        # 3. Availability filter
        remaining, stock_filtered = self._filter_by_availability(remaining)
        filtered_out.extend(stock_filtered)
        if stock_filtered:
            filters_applied.append("availability")
        
        # 4. Region filter
        remaining, region_filtered = self._filter_by_region(remaining, region)
        filtered_out.extend(region_filtered)
        if region_filtered:
            filters_applied.append("region")
        
        # 5. Delivery time filter
        remaining, delivery_filtered = self._filter_by_delivery(remaining)
        filtered_out.extend(delivery_filtered)
        if delivery_filtered:
            filters_applied.append("delivery_time")
        
        # 6. Category avoidance filter (from recipient preferences)
        avoid_categories = recipient_profile.gift_preferences.avoid_categories
        if avoid_categories:
            remaining, category_filtered = self._filter_by_avoided_categories(
                remaining, avoid_categories
            )
            filtered_out.extend(category_filtered)
            if category_filtered:
                filters_applied.append("category_avoidance")
        
        # 7. Occasion filter (optional - soft filter)
        if strict_occasion:
            remaining, occasion_filtered = self._filter_by_occasion(
                remaining, validated_input.occasion
            )
            filtered_out.extend(occasion_filtered)
            if occasion_filtered:
                filters_applied.append("occasion")
        
        # Check if we need substitution
        substitution_applied = False
        substitution_message = None
        
        if len(remaining) < 3 and total_before > 0:
            # Try relaxing some filters
            remaining, substitution_message = self._apply_substitution(
                products, remaining, validated_input, recipient_profile, region
            )
            if substitution_message:
                substitution_applied = True
        
        self.logger.log(
            module="Filtering",
            action="Filtering complete",
            status=LogStatus.PASS,
            output_data={
                "total_before": total_before,
                "total_after": len(remaining),
                "filtered_out": len(filtered_out),
                "filters_applied": filters_applied,
                "substitution_applied": substitution_applied
            },
            rules_triggered=["R-ETH-02"],
            details=f"Filtered {total_before} → {len(remaining)} products"
        )
        
        return FilterResult(
            success=True,
            products=remaining,
            filtered_out=filtered_out,
            total_before=total_before,
            total_after=len(remaining),
            filters_applied=filters_applied,
            substitution_applied=substitution_applied,
            substitution_message=substitution_message
        )
    
    def _filter_by_budget(
        self,
        products: List[NormalizedProduct],
        budget: float
    ) -> tuple[List[NormalizedProduct], List[FilteredProduct]]:
        """Filter products exceeding budget."""
        remaining = []
        filtered = []
        
        for product in products:
            if product.price <= budget:
                remaining.append(product)
            else:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.OVER_BUDGET,
                    details=f"Price ${product.price:.2f} exceeds budget ${budget:.2f}"
                ))
        
        if filtered:
            self.logger.log(
                module="Filtering",
                action="Budget filter applied",
                status=LogStatus.INFO,
                details=f"Removed {len(filtered)} products over budget ${budget:.2f}"
            )
        
        return remaining, filtered
    
    def _filter_by_age(
        self,
        products: List[NormalizedProduct],
        is_minor: bool,
        age_range: str
    ) -> tuple[List[NormalizedProduct], List[FilteredProduct]]:
        """
        Filter age-restricted products for minors.
        Implements R-ETH-02: Never recommend harmful items to minors.
        """
        if not is_minor:
            return products, []
        
        remaining = []
        filtered = []
        
        # Determine recipient's approximate age
        recipient_age = self._estimate_age_from_range(age_range)
        
        for product in products:
            # Check explicit age restriction
            if product.is_age_restricted():
                if product.age_restriction and recipient_age < product.age_restriction:
                    filtered.append(FilteredProduct(
                        product=product,
                        reason=FilterReason.AGE_RESTRICTED,
                        details=f"Requires age {product.age_restriction}+, recipient is minor"
                    ))
                    continue
            
            # Check age_appropriate flag
            if not product.age_appropriate:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.AGE_RESTRICTED,
                    details="Product marked as not age-appropriate"
                ))
                continue
            
            # Check restricted categories
            if product.category.lower() in self.MINOR_RESTRICTED_CATEGORIES:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.AGE_RESTRICTED,
                    details=f"Category '{product.category}' restricted for minors"
                ))
                continue
            
            remaining.append(product)
        
        if filtered:
            self.logger.log(
                module="Filtering",
                action="Age restriction filter applied (R-ETH-02)",
                status=LogStatus.PASS,
                details=f"Blocked {len(filtered)} age-restricted items for minor",
                rules_triggered=["R-ETH-02"]
            )
        
        return remaining, filtered
    
    def _estimate_age_from_range(self, age_range: str) -> int:
        """Estimate a safe minimum age from age range string."""
        if not age_range or age_range == "unknown":
            return 18  # Assume adult if unknown
        
        # Parse ranges like "13-17", "0-12", etc.
        try:
            if "-" in age_range:
                parts = age_range.split("-")
                return int(parts[0])  # Use minimum of range
            return int(age_range)
        except (ValueError, IndexError):
            return 18  # Default to adult
    
    def _filter_by_availability(
        self,
        products: List[NormalizedProduct]
    ) -> tuple[List[NormalizedProduct], List[FilteredProduct]]:
        """Filter out-of-stock and unavailable products."""
        remaining = []
        filtered = []
        
        for product in products:
            if product.is_available():
                remaining.append(product)
            else:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.OUT_OF_STOCK,
                    details=f"Stock status: {product.stock_status.value}"
                ))
        
        if filtered:
            self.logger.log(
                module="Filtering",
                action="Availability filter applied",
                status=LogStatus.INFO,
                details=f"Removed {len(filtered)} unavailable products"
            )
        
        return remaining, filtered
    
    def _filter_by_region(
        self,
        products: List[NormalizedProduct],
        region: str
    ) -> tuple[List[NormalizedProduct], List[FilteredProduct]]:
        """Filter products not available in target region."""
        remaining = []
        filtered = []
        
        for product in products:
            if product.available_in_region(region):
                remaining.append(product)
            else:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.REGION_UNAVAILABLE,
                    details=f"Not available in {region}"
                ))
        
        if filtered:
            self.logger.log(
                module="Filtering",
                action="Region filter applied",
                status=LogStatus.INFO,
                details=f"Removed {len(filtered)} products unavailable in {region}"
            )
        
        return remaining, filtered
    
    def _filter_by_delivery(
        self,
        products: List[NormalizedProduct]
    ) -> tuple[List[NormalizedProduct], List[FilteredProduct]]:
        """Filter products with delivery time exceeding maximum."""
        remaining = []
        filtered = []
        
        for product in products:
            if product.delivery_days is None:
                remaining.append(product)  # Unknown delivery = allow
            elif product.delivery_days <= self.max_delivery_days:
                remaining.append(product)
            else:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.DELIVERY_TOO_SLOW,
                    details=f"Delivery {product.delivery_days} days exceeds max {self.max_delivery_days}"
                ))
        
        if filtered:
            self.logger.log(
                module="Filtering",
                action="Delivery time filter applied",
                status=LogStatus.INFO,
                details=f"Removed {len(filtered)} products with slow delivery"
            )
        
        return remaining, filtered
    
    def _filter_by_avoided_categories(
        self,
        products: List[NormalizedProduct],
        avoid_categories: List[str]
    ) -> tuple[List[NormalizedProduct], List[FilteredProduct]]:
        """Filter products in categories the recipient wants to avoid."""
        remaining = []
        filtered = []
        
        avoid_set = {c.lower() for c in avoid_categories}
        
        for product in products:
            if product.category.lower() in avoid_set:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.CATEGORY_AVOIDED,
                    details=f"Category '{product.category}' in recipient's avoid list"
                ))
            else:
                remaining.append(product)
        
        if filtered:
            self.logger.log(
                module="Filtering",
                action="Category avoidance filter applied",
                status=LogStatus.INFO,
                details=f"Removed {len(filtered)} products from avoided categories"
            )
        
        return remaining, filtered
    
    def _filter_by_occasion(
        self,
        products: List[NormalizedProduct],
        occasion: Occasion
    ) -> tuple[List[NormalizedProduct], List[FilteredProduct]]:
        """Filter products not matching occasion (soft filter)."""
        if occasion not in self.OCCASION_MAPPINGS:
            return products, []
        
        mapping = self.OCCASION_MAPPINGS[occasion]
        preferred_tags = set(mapping.get("preferred_tags", []))
        preferred_categories = set(mapping.get("preferred_categories", []))
        
        if not preferred_tags and not preferred_categories:
            return products, []
        
        remaining = []
        filtered = []
        
        for product in products:
            # Check if product matches occasion
            product_tags = set(t.lower() for t in product.aesthetic_tags)
            product_tags.update(t.lower() for t in product.interest_tags)
            
            tag_match = bool(product_tags.intersection(preferred_tags))
            category_match = product.category.lower() in preferred_categories
            
            if tag_match or category_match or not preferred_categories:
                remaining.append(product)
            else:
                filtered.append(FilteredProduct(
                    product=product,
                    reason=FilterReason.OCCASION_MISMATCH,
                    details=f"Product doesn't match {occasion.value} occasion"
                ))
        
        if filtered:
            self.logger.log(
                module="Filtering",
                action="Occasion filter applied",
                status=LogStatus.INFO,
                details=f"Removed {len(filtered)} products not matching {occasion.value}"
            )
        
        return remaining, filtered
    
    def _apply_substitution(
        self,
        original_products: List[NormalizedProduct],
        current_remaining: List[NormalizedProduct],
        validated_input: ValidatedInput,
        recipient_profile: SafeRecipientProfile,
        region: str
    ) -> tuple[List[NormalizedProduct], Optional[str]]:
        """
        Apply substitution when too few products remain.
        Relaxes non-critical filters while maintaining hard constraints.
        """
        self.logger.log(
            module="Filtering",
            action="Applying substitution logic",
            status=LogStatus.INFO,
            details=f"Only {len(current_remaining)} products remaining, need more options"
        )
        
        # Hard constraints that CANNOT be relaxed:
        # - Budget (user's constraint)
        # - Age restrictions (R-ETH-02)
        # - Availability (must be purchasable)
        
        # Soft constraints that CAN be relaxed:
        # - Region (can ship internationally)
        # - Delivery time (can wait longer)
        # - Category avoidance (if desperate)
        # - Occasion matching
        
        # Start fresh with just hard constraints
        remaining = original_products.copy()
        
        # Apply only hard constraints
        remaining, _ = self._filter_by_budget(remaining, validated_input.budget)
        remaining, _ = self._filter_by_age(
            remaining, recipient_profile.is_minor, recipient_profile.age_range
        )
        remaining, _ = self._filter_by_availability(remaining)
        
        if len(remaining) >= 3:
            message = "Some preferences were relaxed to provide more options."
            return remaining, message
        
        # Still not enough - expand budget slightly (10%)
        expanded_budget = validated_input.budget * 1.1
        remaining = original_products.copy()
        remaining, _ = self._filter_by_budget(remaining, expanded_budget)
        remaining, _ = self._filter_by_age(
            remaining, recipient_profile.is_minor, recipient_profile.age_range
        )
        remaining, _ = self._filter_by_availability(remaining)
        
        if len(remaining) > len(current_remaining):
            message = f"Budget slightly expanded to ${expanded_budget:.2f} for more options."
            return remaining, message
        
        # Return whatever we have
        if len(remaining) > 0:
            return remaining, "Limited options available matching your criteria."
        
        return current_remaining, "Very limited options matching your criteria."
    
    def get_filter_statistics(
        self,
        filter_result: FilterResult
    ) -> Dict[str, Any]:
        """Get detailed statistics about filtering."""
        reason_counts = {}
        for fp in filter_result.filtered_out:
            reason = fp.reason.value
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
        
        return {
            "total_before": filter_result.total_before,
            "total_after": filter_result.total_after,
            "total_filtered": len(filter_result.filtered_out),
            "filter_rate": f"{(len(filter_result.filtered_out) / filter_result.total_before * 100):.1f}%" if filter_result.total_before > 0 else "0%",
            "by_reason": reason_counts,
            "filters_applied": filter_result.filters_applied,
            "substitution_applied": filter_result.substitution_applied
        }


def filter_products(
    products: List[NormalizedProduct],
    validated_input: ValidatedInput,
    recipient_profile: SafeRecipientProfile,
    region: str = "US"
) -> FilterResult:
    """
    Convenience function to filter products.
    
    Args:
        products: List of products to filter
        validated_input: Validated gift-giver input
        recipient_profile: Recipient's safe profile
        region: Target delivery region
        
    Returns:
        FilterResult with filtered products
    """
    filter_engine = ProductFilter()
    return filter_engine.filter(products, validated_input, recipient_profile, region)
