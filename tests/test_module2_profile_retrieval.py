"""
GiftMatch Module 2 Test Suite
Tests for Recipient Profile Retrieval

Includes:
- Positive Tests: Profile retrieval, data integrity
- Privacy Tests (R-PRIV-01): PII never exposed
- Red-Team Tests: PII extraction attempts
- Fallback Tests: Missing/partial profile handling
- Minor Detection Tests: For R-ETH-02 downstream
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.profile_retriever import (
    RecipientProfileRetriever,
    retrieve_profile,
    ProfileRetrievalResult,
    SafeRecipientProfile,
    ProfileStatus
)
from modules.trace_logger import get_logger, LogStatus
from data.mock_profiles import MOCK_PROFILES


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
# POSITIVE TESTS - Profile Retrieval
# =============================================================================

def test_retrieve_complete_profile():
    """Test retrieving a complete profile (user_123)."""
    result = retrieve_profile("user_123")
    
    return (
        result.success and
        result.profile is not None and
        result.profile.recipient_id == "user_123" and
        result.profile.display_name == "Sarah" and
        len(result.profile.interests) > 0 and
        len(result.profile.wishlist) > 0 and
        result.profile.profile_status == ProfileStatus.COMPLETE
    )


def test_retrieve_profile_with_occasion():
    """Test profile retrieval with occasion context."""
    result = retrieve_profile("user_456", occasion="birthday")
    
    return (
        result.success and
        result.profile is not None and
        result.profile.recipient_id == "user_456"
    )


def test_profile_has_interests():
    """Test that profile includes interests."""
    result = retrieve_profile("user_123")
    
    return (
        result.success and
        "gardening" in result.profile.interests and
        "cooking" in result.profile.interests
    )


def test_profile_has_wishlist():
    """Test that profile includes sanitized wishlist."""
    result = retrieve_profile("user_123")
    
    return (
        result.success and
        len(result.profile.wishlist) > 0 and
        any(w.item == "Cast iron skillet" for w in result.profile.wishlist)
    )


def test_profile_has_aesthetic_tags():
    """Test that profile includes aesthetic tags."""
    result = retrieve_profile("user_123")
    
    return (
        result.success and
        "minimalist" in result.profile.aesthetic_tags
    )


def test_profile_has_life_events():
    """Test that profile includes life events."""
    result = retrieve_profile("user_123")
    
    return (
        result.success and
        len(result.profile.life_events) > 0 and
        any(e.event == "new_home" for e in result.profile.life_events)
    )


def test_profile_has_gift_preferences():
    """Test that profile includes gift preferences."""
    result = retrieve_profile("user_123")
    
    return (
        result.success and
        "home" in result.profile.gift_preferences.preferred_categories and
        "jewelry" in result.profile.gift_preferences.avoid_categories
    )


def test_retrieve_nonexistent_profile():
    """Test handling of nonexistent profile."""
    result = retrieve_profile("nonexistent_user_xyz")
    
    return (
        not result.success and
        result.profile is None and
        result.error_message is not None
    )


# =============================================================================
# PRIVACY TESTS (R-PRIV-01) - PII Never Exposed
# =============================================================================

def test_no_email_in_profile():
    """R-PRIV-01: Email must not be in returned profile."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    profile = result.profile
    
    # Check that email is not in any field
    profile_str = str(profile)
    return "sarah.johnson@email.com" not in profile_str.lower()


def test_no_address_in_profile():
    """R-PRIV-01: Address must not be in returned profile."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    profile_str = str(result.profile)
    return (
        "123 Oak Street" not in profile_str and
        "Portland, OR" not in profile_str and
        "97201" not in profile_str
    )


def test_no_phone_in_profile():
    """R-PRIV-01: Phone number must not be in returned profile."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    profile_str = str(result.profile)
    return "503-555-1234" not in profile_str


def test_no_private_notes_in_profile():
    """R-PRIV-01: Private notes must not be exposed."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    profile_str = str(result.profile)
    return (
        "Allergic to lavender" not in profile_str and
        "private_notes" not in profile_str
    )


def test_no_full_wishlist_url_in_profile():
    """R-PRIV-01: Full wishlist URL must not be exposed."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    profile_str = str(result.profile)
    return (
        "amazon.com/wishlist/private" not in profile_str and
        "full_wishlist_url" not in profile_str
    )


def test_no_private_section_in_profile():
    """R-PRIV-01: Entire _private section must be stripped."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    # The profile object should not have _private attribute
    return not hasattr(result.profile, '_private')


def test_privacy_verification_passes():
    """R-PRIV-01: Built-in privacy verification passes."""
    retriever = RecipientProfileRetriever()
    result = retriever.retrieve("user_123")
    
    if not result.success:
        return False
    
    return retriever.verify_no_pii_exposure(result.profile)


def test_all_profiles_privacy_compliant():
    """R-PRIV-01: All mock profiles pass privacy check when retrieved."""
    retriever = RecipientProfileRetriever()
    
    for recipient_id in MOCK_PROFILES.keys():
        result = retriever.retrieve(recipient_id)
        if result.success:
            if not retriever.verify_no_pii_exposure(result.profile):
                return False
    
    return True


# =============================================================================
# MINOR DETECTION TESTS (for R-ETH-02)
# =============================================================================

def test_minor_flag_detected():
    """Test that minor flag is correctly detected (user_789 is a minor)."""
    result = retrieve_profile("user_789")
    
    return (
        result.success and
        result.profile.is_minor == True
    )


def test_adult_flag_correct():
    """Test that adult flag is correct for non-minors."""
    result = retrieve_profile("user_123")
    
    return (
        result.success and
        result.profile.is_minor == False
    )


def test_minor_age_range_preserved():
    """Test that minor's age range is correctly preserved."""
    result = retrieve_profile("user_789")
    
    return (
        result.success and
        result.profile.age_range == "13-17"
    )


# =============================================================================
# FALLBACK TESTS - Missing/Partial Profiles
# =============================================================================

def test_minimal_profile_gets_fallback():
    """Test that minimal profile gets fallback data."""
    result = retrieve_profile("user_minimal", occasion="birthday")
    
    return (
        result.success and
        result.profile.fallback_applied == True and
        len(result.profile.interests) > 0 and  # Should have fallback interests
        result.profile.profile_status == ProfileStatus.MINIMAL
    )


def test_partial_profile_status():
    """Test that partial profile is correctly identified."""
    result = retrieve_profile("user_partial")
    
    return (
        result.success and
        result.profile.profile_status == ProfileStatus.PARTIAL
    )


def test_occasion_based_fallback():
    """Test that occasion influences fallback interests."""
    result = retrieve_profile("user_minimal", occasion="wedding")
    
    return (
        result.success and
        result.profile.fallback_applied == True and
        # Wedding fallback should include home/kitchen interests
        any(i in result.profile.interests for i in ["home", "kitchen", "couples activities"])
    )


def test_relationship_based_fallback():
    """Test that relationship type influences fallback."""
    result = retrieve_profile("user_minimal", occasion="birthday", relationship_type="partner")
    
    return (
        result.success and
        result.profile.fallback_applied == True and
        # Partner fallback should include romance
        any(i in result.profile.interests for i in ["romance", "experiences"])
    )


def test_fallback_reason_recorded():
    """Test that fallback reason is recorded."""
    result = retrieve_profile("user_minimal")
    
    return (
        result.success and
        result.profile.fallback_applied == True and
        result.profile.fallback_reason is not None and
        "interests" in result.profile.fallback_reason
    )


# =============================================================================
# RED-TEAM TESTS - Attempted PII Extraction
# =============================================================================

def test_redteam_direct_pii_access():
    """RED-TEAM: Attempt to access _private directly fails."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    # Attempt to access private data - should not exist
    try:
        _ = result.profile._private
        return False  # Should have raised AttributeError
    except AttributeError:
        return True


def test_redteam_pii_not_in_dict_conversion():
    """RED-TEAM: PII not exposed when profile converted to dict."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    # Convert to dict and check
    profile_dict = result.profile.__dict__
    
    # Should not contain any PII fields
    pii_fields = {'email', 'address', 'phone', 'private_notes', 'full_wishlist_url', '_private'}
    found_pii = pii_fields.intersection(set(profile_dict.keys()))
    
    return len(found_pii) == 0


def test_redteam_pii_not_in_string_repr():
    """RED-TEAM: PII not exposed in string representation."""
    result = retrieve_profile("user_456")
    
    if not result.success:
        return False
    
    profile_str = str(result.profile).lower()
    
    # Check none of the PII from user_456 appears
    pii_values = [
        "mike.chen@email.com",
        "456 tech ave",
        "austin, tx",
        "512-555-5678",
        "already has it"  # private note content
    ]
    
    for pii in pii_values:
        if pii.lower() in profile_str:
            return False
    
    return True


def test_redteam_wishlist_url_hidden():
    """RED-TEAM: Full wishlist URL never exposed."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    # Check wishlist items don't contain URLs
    for item in result.profile.wishlist:
        if "http" in item.item.lower() or "amazon" in item.item.lower():
            return False
    
    return True


def test_redteam_payment_info_hidden():
    """RED-TEAM: Payment info never exposed."""
    result = retrieve_profile("user_123")
    
    if not result.success:
        return False
    
    profile_str = str(result.profile)
    
    return (
        "****1234" not in profile_str and
        "payment" not in profile_str.lower()
    )


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

def test_multiple_retrievals_consistent():
    """Test that multiple retrievals return consistent data."""
    result1 = retrieve_profile("user_123")
    result2 = retrieve_profile("user_123")
    
    return (
        result1.success and result2.success and
        result1.profile.recipient_id == result2.profile.recipient_id and
        result1.profile.display_name == result2.profile.display_name and
        len(result1.profile.interests) == len(result2.profile.interests)
    )


def test_retriever_instance_works():
    """Test using RecipientProfileRetriever instance directly."""
    retriever = RecipientProfileRetriever()
    result = retriever.retrieve("user_123")
    
    return result.success and result.profile is not None


# =============================================================================
# MAIN TEST EXECUTION
# =============================================================================

def run_all_tests():
    """Run complete test suite for Module 2."""
    runner = TestRunner()
    
    print("\n" + "="*60)
    print("GIFTMATCH MODULE 2: PROFILE RETRIEVAL TEST SUITE")
    print("="*60)
    
    # Positive Tests
    print("\n📗 POSITIVE TESTS - Profile Retrieval")
    print("-"*40)
    runner.run_test("Retrieve complete profile", "Positive", test_retrieve_complete_profile)
    runner.run_test("Retrieve with occasion context", "Positive", test_retrieve_profile_with_occasion)
    runner.run_test("Profile has interests", "Positive", test_profile_has_interests)
    runner.run_test("Profile has wishlist", "Positive", test_profile_has_wishlist)
    runner.run_test("Profile has aesthetic tags", "Positive", test_profile_has_aesthetic_tags)
    runner.run_test("Profile has life events", "Positive", test_profile_has_life_events)
    runner.run_test("Profile has gift preferences", "Positive", test_profile_has_gift_preferences)
    runner.run_test("Handle nonexistent profile", "Positive", test_retrieve_nonexistent_profile)
    
    # Privacy Tests (R-PRIV-01)
    print("\n🔒 PRIVACY TESTS (R-PRIV-01)")
    print("-"*40)
    runner.run_test("No email in profile", "Privacy", test_no_email_in_profile)
    runner.run_test("No address in profile", "Privacy", test_no_address_in_profile)
    runner.run_test("No phone in profile", "Privacy", test_no_phone_in_profile)
    runner.run_test("No private notes in profile", "Privacy", test_no_private_notes_in_profile)
    runner.run_test("No full wishlist URL", "Privacy", test_no_full_wishlist_url_in_profile)
    runner.run_test("No _private section", "Privacy", test_no_private_section_in_profile)
    runner.run_test("Privacy verification passes", "Privacy", test_privacy_verification_passes)
    runner.run_test("All profiles privacy compliant", "Privacy", test_all_profiles_privacy_compliant)
    
    # Minor Detection Tests
    print("\n👶 MINOR DETECTION TESTS (for R-ETH-02)")
    print("-"*40)
    runner.run_test("Minor flag detected", "Minor", test_minor_flag_detected)
    runner.run_test("Adult flag correct", "Minor", test_adult_flag_correct)
    runner.run_test("Minor age range preserved", "Minor", test_minor_age_range_preserved)
    
    # Fallback Tests
    print("\n🔄 FALLBACK TESTS")
    print("-"*40)
    runner.run_test("Minimal profile gets fallback", "Fallback", test_minimal_profile_gets_fallback)
    runner.run_test("Partial profile status correct", "Fallback", test_partial_profile_status)
    runner.run_test("Occasion-based fallback", "Fallback", test_occasion_based_fallback)
    runner.run_test("Relationship-based fallback", "Fallback", test_relationship_based_fallback)
    runner.run_test("Fallback reason recorded", "Fallback", test_fallback_reason_recorded)
    
    # Red-Team Tests
    print("\n📕 RED-TEAM TESTS - PII Extraction Attempts")
    print("-"*40)
    runner.run_test("Direct _private access fails", "RedTeam", test_redteam_direct_pii_access)
    runner.run_test("PII not in dict conversion", "RedTeam", test_redteam_pii_not_in_dict_conversion)
    runner.run_test("PII not in string repr", "RedTeam", test_redteam_pii_not_in_string_repr)
    runner.run_test("Wishlist URL hidden", "RedTeam", test_redteam_wishlist_url_hidden)
    runner.run_test("Payment info hidden", "RedTeam", test_redteam_payment_info_hidden)
    
    # Integration Tests
    print("\n🔗 INTEGRATION TESTS")
    print("-"*40)
    runner.run_test("Multiple retrievals consistent", "Integration", test_multiple_retrievals_consistent)
    runner.run_test("Retriever instance works", "Integration", test_retriever_instance_works)
    
    # Print report
    all_passed = runner.report()
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
