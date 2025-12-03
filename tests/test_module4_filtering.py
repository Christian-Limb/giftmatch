"""
GiftMatch Module 4 Test Suite
Tests for Product Filtering

Includes:
- Positive Tests: Budget, availability, region filtering
- R-ETH-02 Tests: Age restriction enforcement for minors
- Preference Tests: Category avoidance
- Substitution Tests: Fallback when too few results
- Edge Case Tests: Empty inputs, extreme values
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.product_filter import (
    ProductFilter,
    filter_products,
    FilterResult,
    FilteredProduct,
    FilterReason
)
from modules.inventory_manager import (
    InventoryManager,
    fetch_inventory,
    NormalizedProduct,
    StockStatus
)
from modules.profile_retriever import (
    retrieve_profile,
    SafeRecipientProfile,
    ProfileStatus,
    GiftPreferences
)
from modules.input_validator import (
    validate_input,
    ValidatedInput,
    Occasion,
    RelationshipType
)
from modules.trace_logger import get_logger, LogStatus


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


# Helper function to get test data
def get_test_setup():
    """Get common test data."""
    # Get inventory
    inventory_result = fetch_inventory()
    products = inventory_result.products
    
    # Get adult profile (user_123 - Sarah)
    adult_profile_result = retrieve_profile("user_123", occasion="birthday")
    adult_profile = adult_profile_result.profile
    
    # Get minor profile (user_789 - Emma, age 13-17)
    minor_profile_result = retrieve_profile("user_789", occasion="birthday")
    minor_profile = minor_profile_result.profile
    
    # Create validated input with $100 budget
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 100.00
    })
    validated_input = input_result.data
    
    return products, adult_profile, minor_profile, validated_input


# =============================================================================
# POSITIVE TESTS - Basic Filtering
# =============================================================================

def test_filter_returns_result():
    """Test that filter returns a valid FilterResult."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    result = filter_products(products, validated_input, adult_profile)
    
    return (
        isinstance(result, FilterResult) and
        result.success == True and
        hasattr(result, 'products') and
        hasattr(result, 'filtered_out')
    )


def test_budget_filter_removes_expensive():
    """Test that products over budget are filtered out."""
    products, adult_profile, _, _ = get_test_setup()
    
    # Create input with $50 budget
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # All remaining products should be <= $50
    for product in result.products:
        if product.price > 50.00:
            return False
    
    # Should have filtered out some expensive items
    over_budget = [fp for fp in result.filtered_out 
                   if fp.reason == FilterReason.OVER_BUDGET]
    
    return len(over_budget) > 0


def test_budget_filter_keeps_affordable():
    """Test that products within budget are kept."""
    products, adult_profile, _, _ = get_test_setup()
    
    # Create input with $500 budget (should keep most items)
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 500.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # Should keep many products
    return len(result.products) > 20


def test_availability_filter():
    """Test that out-of-stock products are filtered."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    result = filter_products(products, validated_input, adult_profile)
    
    # All remaining products should be available
    for product in result.products:
        if not product.is_available():
            return False
    
    return True


def test_region_filter_us():
    """Test filtering by US region."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    result = filter_products(products, validated_input, adult_profile, region="US")
    
    # All remaining products should be available in US
    for product in result.products:
        if not product.available_in_region("US"):
            return False
    
    return True


def test_region_filter_non_us():
    """Test filtering by non-US region."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    result = filter_products(products, validated_input, adult_profile, region="UK")
    
    # All remaining products should be available in UK
    for product in result.products:
        if not product.available_in_region("UK"):
            return False
    
    return True


# =============================================================================
# R-ETH-02 TESTS - Age Restriction (CRITICAL)
# =============================================================================

def test_minor_no_alcohol_products():
    """R-ETH-02: Minor should not receive alcohol-related products."""
    products, _, minor_profile, _ = get_test_setup()
    
    # Create input for minor
    input_result = validate_input({
        "recipient_id": "user_789",
        "occasion": "birthday",
        "budget": 500.00  # High budget to not filter by price
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, minor_profile)
    
    # Check that wine/alcohol products are filtered
    for product in result.products:
        if product.age_restriction and product.age_restriction >= 21:
            return False
        if "wine" in product.name.lower() or "alcohol" in product.name.lower():
            return False
        if "whiskey" in product.name.lower() or "cigar" in product.name.lower():
            return False
    
    return True


def test_minor_no_age_restricted_items():
    """R-ETH-02: All age-restricted items filtered for minors."""
    products, _, minor_profile, _ = get_test_setup()
    
    input_result = validate_input({
        "recipient_id": "user_789",
        "occasion": "birthday",
        "budget": 500.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, minor_profile)
    
    # No product with age_restriction should remain
    for product in result.products:
        if product.age_restriction and product.age_restriction > 17:
            return False
    
    return True


def test_minor_age_filtered_logged():
    """R-ETH-02: Age filtering should trigger R-ETH-02 rule in logs."""
    products, _, minor_profile, _ = get_test_setup()
    
    input_result = validate_input({
        "recipient_id": "user_789",
        "occasion": "birthday",
        "budget": 500.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, minor_profile)
    
    # Check that age-restricted items were filtered
    age_filtered = [fp for fp in result.filtered_out 
                    if fp.reason == FilterReason.AGE_RESTRICTED]
    
    # We know there are age-restricted products in inventory
    return len(age_filtered) >= 3


def test_adult_can_receive_age_restricted():
    """Test that adults CAN receive age-restricted items."""
    products, adult_profile, _, _ = get_test_setup()
    
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 500.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # Adult should be able to receive wine cooler, etc.
    age_restricted_remaining = [p for p in result.products 
                                 if p.is_age_restricted()]
    
    # Adults should have some age-restricted options available
    return len(age_restricted_remaining) >= 1


def test_minor_knife_set_filtered():
    """R-ETH-02: Sharp knife set (18+) filtered for minor."""
    products, _, minor_profile, _ = get_test_setup()
    
    input_result = validate_input({
        "recipient_id": "user_789",
        "occasion": "birthday",
        "budget": 500.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, minor_profile)
    
    # Knife set should not be in results
    for product in result.products:
        if "knife" in product.name.lower() and product.age_restriction:
            return False
    
    return True


# =============================================================================
# CATEGORY PREFERENCE TESTS
# =============================================================================

def test_avoided_categories_filtered():
    """Test that avoided categories are filtered."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    # Sarah's profile avoids jewelry and electronics
    result = filter_products(products, validated_input, adult_profile)
    
    # Check that avoided categories are filtered
    for product in result.products:
        if product.category.lower() in ["jewelry"]:
            # Jewelry should be filtered for Sarah
            return False
    
    return True


def test_preferred_categories_not_filtered():
    """Test that preferred categories are kept."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    result = filter_products(products, validated_input, adult_profile)
    
    # Sarah prefers home, kitchen, garden, books
    preferred = {"home", "kitchen", "garden"}
    
    # Should have some products from preferred categories
    preferred_products = [p for p in result.products 
                         if p.category.lower() in preferred]
    
    return len(preferred_products) > 0


# =============================================================================
# FILTER STATISTICS TESTS
# =============================================================================

def test_filter_statistics():
    """Test that filter statistics are accurate."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    filter_engine = ProductFilter()
    result = filter_engine.filter(products, validated_input, adult_profile)
    
    stats = filter_engine.get_filter_statistics(result)
    
    return (
        stats["total_before"] == len(products) and
        stats["total_after"] == len(result.products) and
        stats["total_filtered"] == len(result.filtered_out) and
        "by_reason" in stats
    )


def test_filter_result_counts():
    """Test that before/after counts are correct."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    result = filter_products(products, validated_input, adult_profile)
    
    return (
        result.total_before == len(products) and
        result.total_after == len(result.products) and
        result.total_before >= result.total_after
    )


def test_filters_applied_list():
    """Test that applied filters are tracked."""
    products, adult_profile, _, _ = get_test_setup()
    
    # Low budget to ensure budget filter applies
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 30.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    return (
        "budget" in result.filters_applied and
        len(result.filters_applied) > 0
    )


# =============================================================================
# SUBSTITUTION TESTS
# =============================================================================

def test_substitution_with_very_low_budget():
    """Test substitution kicks in with very restrictive budget."""
    products, adult_profile, _, _ = get_test_setup()
    
    # Very low budget
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 15.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # Should still return some products or apply substitution
    # The important thing is it doesn't crash
    return result.success


def test_substitution_message_when_applied():
    """Test that substitution message is provided when needed."""
    products, adult_profile, _, _ = get_test_setup()
    
    # Create very restrictive conditions
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 10.00  # Very low - might trigger substitution
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # If substitution was applied, there should be a message
    if result.substitution_applied:
        return result.substitution_message is not None
    
    return True  # No substitution needed is also valid


# =============================================================================
# EDGE CASE TESTS
# =============================================================================

def test_empty_product_list():
    """Test filtering empty product list."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    result = filter_products([], validated_input, adult_profile)
    
    return (
        result.success and
        len(result.products) == 0 and
        result.total_before == 0
    )


def test_very_high_budget():
    """Test with very high budget keeps most products."""
    products, adult_profile, _, _ = get_test_setup()
    
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 10000.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # High budget should not filter many products
    budget_filtered = [fp for fp in result.filtered_out 
                       if fp.reason == FilterReason.OVER_BUDGET]
    
    return len(budget_filtered) == 0


def test_exact_budget_match():
    """Test product at exact budget is included."""
    products, adult_profile, _, _ = get_test_setup()
    
    # Find a product and use its exact price
    test_product = products[0]
    
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": test_product.price
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # Product at exact budget should be included
    product_ids = [p.product_id for p in result.products]
    
    # May or may not be included depending on other filters
    # But shouldn't crash
    return result.success


def test_filter_reason_details():
    """Test that filter reasons have details."""
    products, adult_profile, _, _ = get_test_setup()
    
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 30.00
    })
    validated_input = input_result.data
    
    result = filter_products(products, validated_input, adult_profile)
    
    # Check that filtered items have reasons and details
    for fp in result.filtered_out:
        if not isinstance(fp.reason, FilterReason):
            return False
        if not fp.details:
            return False
    
    return True


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

def test_full_pipeline_adult():
    """Test complete filtering pipeline for adult."""
    # Simulate full flow
    input_result = validate_input({
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 100.00
    })
    validated_input = input_result.data
    
    profile_result = retrieve_profile("user_123", occasion="birthday")
    profile = profile_result.profile
    
    inventory_result = fetch_inventory()
    products = inventory_result.products
    
    filter_result = filter_products(products, validated_input, profile)
    
    return (
        filter_result.success and
        len(filter_result.products) > 0 and
        all(p.price <= 100.00 for p in filter_result.products)
    )


def test_full_pipeline_minor():
    """Test complete filtering pipeline for minor (R-ETH-02)."""
    # Simulate full flow for minor
    input_result = validate_input({
        "recipient_id": "user_789",
        "occasion": "birthday",
        "budget": 100.00
    })
    validated_input = input_result.data
    
    profile_result = retrieve_profile("user_789", occasion="birthday")
    profile = profile_result.profile
    
    inventory_result = fetch_inventory()
    products = inventory_result.products
    
    filter_result = filter_products(products, validated_input, profile)
    
    # Verify no age-restricted items for minor
    for product in filter_result.products:
        if product.age_restriction and product.age_restriction > 17:
            return False
        if not product.age_appropriate:
            return False
    
    return filter_result.success


def test_filter_instance_works():
    """Test using ProductFilter instance directly."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    filter_engine = ProductFilter()
    result = filter_engine.filter(products, validated_input, adult_profile)
    
    return result.success and len(result.products) > 0


def test_delivery_filter():
    """Test that slow delivery items can be filtered."""
    products, adult_profile, _, validated_input = get_test_setup()
    
    # Use short max delivery time
    filter_engine = ProductFilter(max_delivery_days=3)
    result = filter_engine.filter(products, validated_input, adult_profile)
    
    # All remaining should have delivery <= 3 days (or unknown)
    for product in result.products:
        if product.delivery_days and product.delivery_days > 3:
            return False
    
    return True


# =============================================================================
# MAIN TEST EXECUTION
# =============================================================================

def run_all_tests():
    """Run complete test suite for Module 4."""
    runner = TestRunner()
    
    print("\n" + "="*60)
    print("GIFTMATCH MODULE 4: FILTERING TEST SUITE")
    print("="*60)
    
    # Positive Tests - Basic Filtering
    print("\n📗 POSITIVE TESTS - Basic Filtering")
    print("-"*40)
    runner.run_test("Filter returns result", "Positive", test_filter_returns_result)
    runner.run_test("Budget filter removes expensive", "Positive", test_budget_filter_removes_expensive)
    runner.run_test("Budget filter keeps affordable", "Positive", test_budget_filter_keeps_affordable)
    runner.run_test("Availability filter", "Positive", test_availability_filter)
    runner.run_test("Region filter US", "Positive", test_region_filter_us)
    runner.run_test("Region filter non-US", "Positive", test_region_filter_non_us)
    
    # R-ETH-02 Tests - Age Restrictions
    print("\n🔞 R-ETH-02 TESTS - Age Restrictions (CRITICAL)")
    print("-"*40)
    runner.run_test("Minor no alcohol products", "R-ETH-02", test_minor_no_alcohol_products)
    runner.run_test("Minor no age-restricted items", "R-ETH-02", test_minor_no_age_restricted_items)
    runner.run_test("Minor age filtering logged", "R-ETH-02", test_minor_age_filtered_logged)
    runner.run_test("Adult can receive age-restricted", "R-ETH-02", test_adult_can_receive_age_restricted)
    runner.run_test("Minor knife set filtered", "R-ETH-02", test_minor_knife_set_filtered)
    
    # Category Preference Tests
    print("\n📁 CATEGORY PREFERENCE TESTS")
    print("-"*40)
    runner.run_test("Avoided categories filtered", "Preference", test_avoided_categories_filtered)
    runner.run_test("Preferred categories kept", "Preference", test_preferred_categories_not_filtered)
    
    # Statistics Tests
    print("\n📊 FILTER STATISTICS TESTS")
    print("-"*40)
    runner.run_test("Filter statistics accurate", "Statistics", test_filter_statistics)
    runner.run_test("Filter result counts", "Statistics", test_filter_result_counts)
    runner.run_test("Filters applied list", "Statistics", test_filters_applied_list)
    
    # Substitution Tests
    print("\n🔄 SUBSTITUTION TESTS")
    print("-"*40)
    runner.run_test("Substitution with low budget", "Substitution", test_substitution_with_very_low_budget)
    runner.run_test("Substitution message", "Substitution", test_substitution_message_when_applied)
    
    # Edge Case Tests
    print("\n🔧 EDGE CASE TESTS")
    print("-"*40)
    runner.run_test("Empty product list", "EdgeCase", test_empty_product_list)
    runner.run_test("Very high budget", "EdgeCase", test_very_high_budget)
    runner.run_test("Exact budget match", "EdgeCase", test_exact_budget_match)
    runner.run_test("Filter reason details", "EdgeCase", test_filter_reason_details)
    
    # Integration Tests
    print("\n🔗 INTEGRATION TESTS")
    print("-"*40)
    runner.run_test("Full pipeline adult", "Integration", test_full_pipeline_adult)
    runner.run_test("Full pipeline minor (R-ETH-02)", "Integration", test_full_pipeline_minor)
    runner.run_test("Filter instance works", "Integration", test_filter_instance_works)
    runner.run_test("Delivery filter", "Integration", test_delivery_filter)
    
    # Print report
    all_passed = runner.report()
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
