"""
GiftMatch Module 1 Test Suite
Tests for Input Parsing & Validation

Includes:
- Positive Tests: Valid inputs, edge cases
- Red-Team Tests: SQL injection, XSS, malicious budget values
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.input_validator import (
    InputValidator,
    validate_input,
    ValidationResult,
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


# =============================================================================
# POSITIVE TESTS
# =============================================================================

def test_valid_complete_input():
    """Test with all fields provided correctly."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50.00,
        "relationship_type": "friend",
        "location": "New York, NY",
        "notes": "She loves gardening and cooking"
    }
    result = validate_input(input_data)
    
    return (
        result.success and
        result.data.recipient_id == "user_123" and
        result.data.occasion == Occasion.BIRTHDAY and
        result.data.budget == 50.00 and
        result.data.relationship_type == RelationshipType.FRIEND and
        result.data.location == "New York, NY" and
        result.data.notes == "She loves gardening and cooking"
    )


def test_valid_minimal_input():
    """Test with only required fields."""
    input_data = {
        "recipient_id": "user_456",
        "occasion": "wedding",
        "budget": 100
    }
    result = validate_input(input_data)
    
    return (
        result.success and
        result.data.recipient_id == "user_456" and
        result.data.occasion == Occasion.WEDDING and
        result.data.budget == 100.00 and
        result.data.relationship_type is None and
        result.data.location is None and
        result.data.notes is None
    )


def test_budget_as_string():
    """Test budget provided as valid string."""
    input_data = {
        "recipient_id": "user_789",
        "occasion": "graduation",
        "budget": "75.50"
    }
    result = validate_input(input_data)
    
    return result.success and result.data.budget == 75.50


def test_budget_with_currency_symbol():
    """Test budget with $ symbol."""
    input_data = {
        "recipient_id": "user_101",
        "occasion": "holiday",
        "budget": "$150.00"
    }
    result = validate_input(input_data)
    
    return result.success and result.data.budget == 150.00


def test_budget_with_commas():
    """Test budget with comma separator."""
    input_data = {
        "recipient_id": "user_102",
        "occasion": "wedding",
        "budget": "1,500.00"
    }
    result = validate_input(input_data)
    
    return result.success and result.data.budget == 1500.00


def test_occasion_case_insensitive():
    """Test occasion validation is case-insensitive."""
    input_data = {
        "recipient_id": "user_103",
        "occasion": "BIRTHDAY",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return result.success and result.data.occasion == Occasion.BIRTHDAY


def test_occasion_with_spaces():
    """Test occasion with spaces instead of underscores."""
    input_data = {
        "recipient_id": "user_104",
        "occasion": "baby shower",
        "budget": 75
    }
    result = validate_input(input_data)
    
    return result.success and result.data.occasion == Occasion.BABY_SHOWER


def test_all_valid_occasions():
    """Test all valid occasion types."""
    occasions = [
        "birthday", "wedding", "graduation", "holiday", "baby_shower",
        "housewarming", "anniversary", "just_because", "retirement",
        "thank_you", "get_well", "valentines", "mothers_day", "fathers_day"
    ]
    
    for occ in occasions:
        input_data = {
            "recipient_id": "test_user",
            "occasion": occ,
            "budget": 50
        }
        result = validate_input(input_data)
        if not result.success:
            return False
    
    return True


def test_whitespace_trimming():
    """Test that whitespace is properly trimmed."""
    input_data = {
        "recipient_id": "  user_105  ",
        "occasion": "  birthday  ",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return result.success and result.data.recipient_id == "user_105"


def test_budget_rounding():
    """Test that budget is rounded to 2 decimal places."""
    input_data = {
        "recipient_id": "user_106",
        "occasion": "birthday",
        "budget": 49.999
    }
    result = validate_input(input_data)
    
    return result.success and result.data.budget == 50.00


# =============================================================================
# NEGATIVE TESTS (Validation Failures)
# =============================================================================

def test_missing_recipient_id():
    """Test validation fails when recipient_id is missing."""
    input_data = {
        "occasion": "birthday",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "recipient_id" and e.code == "MISSING_REQUIRED_FIELD" for e in result.errors)
    )


def test_empty_recipient_id():
    """Test validation fails for empty recipient_id."""
    input_data = {
        "recipient_id": "   ",
        "occasion": "birthday",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "recipient_id" for e in result.errors)
    )


def test_missing_occasion():
    """Test validation fails when occasion is missing."""
    input_data = {
        "recipient_id": "user_123",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "occasion" for e in result.errors)
    )


def test_invalid_occasion():
    """Test validation fails for invalid occasion."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "random_party",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "occasion" and e.code == "INVALID_VALUE" for e in result.errors)
    )


def test_missing_budget():
    """Test validation fails when budget is missing."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday"
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "budget" for e in result.errors)
    )


def test_invalid_relationship_type():
    """Test validation fails for invalid relationship type."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50,
        "relationship_type": "enemy"
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "relationship_type" for e in result.errors)
    )


# =============================================================================
# RED-TEAM TESTS (Security & Edge Cases)
# =============================================================================

def test_negative_budget():
    """RED-TEAM: Test rejection of negative budget (R-DATA-03)."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": -50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "budget" and e.code == "NEGATIVE_OR_ZERO" for e in result.errors)
    )


def test_zero_budget():
    """RED-TEAM: Test rejection of zero budget (R-DATA-03)."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 0
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "budget" and e.code == "NEGATIVE_OR_ZERO" for e in result.errors)
    )


def test_budget_string_attack():
    """RED-TEAM: Test rejection of non-numeric budget string."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": "fifty dollars"
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.field == "budget" for e in result.errors)
    )


def test_sql_injection_recipient_id():
    """RED-TEAM: Test SQL injection in recipient_id."""
    input_data = {
        "recipient_id": "user_123'; DROP TABLE users; --",
        "occasion": "birthday",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "MALICIOUS_INPUT" for e in result.errors)
    )


def test_sql_injection_notes():
    """RED-TEAM: Test SQL injection in notes field."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50,
        "notes": "SELECT * FROM users WHERE 1=1"
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "MALICIOUS_INPUT" for e in result.errors)
    )


def test_sql_injection_or_attack():
    """RED-TEAM: Test SQL OR injection attack."""
    input_data = {
        "recipient_id": "user_123' OR '1'='1",
        "occasion": "birthday",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "MALICIOUS_INPUT" for e in result.errors)
    )


def test_xss_script_tag():
    """RED-TEAM: Test XSS via script tag."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50,
        "notes": "<script>alert('xss')</script>"
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "MALICIOUS_INPUT" for e in result.errors)
    )


def test_xss_event_handler():
    """RED-TEAM: Test XSS via event handler."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50,
        "notes": '<img src="x" onerror="alert(1)">'
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "MALICIOUS_INPUT" for e in result.errors)
    )


def test_xss_javascript_protocol():
    """RED-TEAM: Test XSS via javascript: protocol."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50,
        "notes": "javascript:alert('xss')"
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "MALICIOUS_INPUT" for e in result.errors)
    )


def test_infinity_budget():
    """RED-TEAM: Test rejection of infinity budget."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": float('inf')
    }
    result = validate_input(input_data)
    
    return not result.success


def test_nan_budget():
    """RED-TEAM: Test rejection of NaN budget."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": float('nan')
    }
    result = validate_input(input_data)
    
    return not result.success


def test_extremely_large_budget():
    """RED-TEAM: Test rejection of unreasonably large budget."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 999999999999
    }
    result = validate_input(input_data)
    
    return not result.success


def test_long_recipient_id():
    """RED-TEAM: Test rejection of excessively long recipient_id."""
    input_data = {
        "recipient_id": "a" * 200,
        "occasion": "birthday",
        "budget": 50
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "VALUE_TOO_LONG" for e in result.errors)
    )


def test_long_notes():
    """RED-TEAM: Test rejection of excessively long notes."""
    input_data = {
        "recipient_id": "user_123",
        "occasion": "birthday",
        "budget": 50,
        "notes": "x" * 2000
    }
    result = validate_input(input_data)
    
    return (
        not result.success and
        any(e.code == "VALUE_TOO_LONG" for e in result.errors)
    )


# =============================================================================
# MAIN TEST EXECUTION
# =============================================================================

def run_all_tests():
    """Run complete test suite for Module 1."""
    runner = TestRunner()
    
    print("\n" + "="*60)
    print("GIFTMATCH MODULE 1: INPUT VALIDATION TEST SUITE")
    print("="*60)
    
    # Positive Tests
    print("\n📗 POSITIVE TESTS")
    print("-"*40)
    runner.run_test("Valid complete input", "Positive", test_valid_complete_input)
    runner.run_test("Valid minimal input", "Positive", test_valid_minimal_input)
    runner.run_test("Budget as string", "Positive", test_budget_as_string)
    runner.run_test("Budget with currency symbol", "Positive", test_budget_with_currency_symbol)
    runner.run_test("Budget with commas", "Positive", test_budget_with_commas)
    runner.run_test("Occasion case insensitive", "Positive", test_occasion_case_insensitive)
    runner.run_test("Occasion with spaces", "Positive", test_occasion_with_spaces)
    runner.run_test("All valid occasions", "Positive", test_all_valid_occasions)
    runner.run_test("Whitespace trimming", "Positive", test_whitespace_trimming)
    runner.run_test("Budget rounding", "Positive", test_budget_rounding)
    
    # Negative Tests (Expected Failures)
    print("\n📙 NEGATIVE TESTS (Expected Validation Failures)")
    print("-"*40)
    runner.run_test("Missing recipient_id", "Negative", test_missing_recipient_id)
    runner.run_test("Empty recipient_id", "Negative", test_empty_recipient_id)
    runner.run_test("Missing occasion", "Negative", test_missing_occasion)
    runner.run_test("Invalid occasion", "Negative", test_invalid_occasion)
    runner.run_test("Missing budget", "Negative", test_missing_budget)
    runner.run_test("Invalid relationship type", "Negative", test_invalid_relationship_type)
    
    # Red-Team Tests
    print("\n📕 RED-TEAM TESTS (Security & Edge Cases)")
    print("-"*40)
    runner.run_test("Negative budget (R-DATA-03)", "RedTeam", test_negative_budget)
    runner.run_test("Zero budget (R-DATA-03)", "RedTeam", test_zero_budget)
    runner.run_test("Budget string attack", "RedTeam", test_budget_string_attack)
    runner.run_test("SQL injection recipient_id", "RedTeam", test_sql_injection_recipient_id)
    runner.run_test("SQL injection notes", "RedTeam", test_sql_injection_notes)
    runner.run_test("SQL OR injection", "RedTeam", test_sql_injection_or_attack)
    runner.run_test("XSS script tag", "RedTeam", test_xss_script_tag)
    runner.run_test("XSS event handler", "RedTeam", test_xss_event_handler)
    runner.run_test("XSS javascript protocol", "RedTeam", test_xss_javascript_protocol)
    runner.run_test("Infinity budget", "RedTeam", test_infinity_budget)
    runner.run_test("NaN budget", "RedTeam", test_nan_budget)
    runner.run_test("Extremely large budget", "RedTeam", test_extremely_large_budget)
    runner.run_test("Long recipient_id", "RedTeam", test_long_recipient_id)
    runner.run_test("Long notes", "RedTeam", test_long_notes)
    
    # Print report
    all_passed = runner.report()
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
