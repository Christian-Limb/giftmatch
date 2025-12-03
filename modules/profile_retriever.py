"""
GiftMatch Module 2: Recipient Profile Retrieval
Retrieves recipient profiles while enforcing privacy rules.

Critical Rules Enforced:
- R-PRIV-01: Never expose recipient PII (address, email, full wishlist, private notes)
- Fallback logic for missing/partial profiles
"""

import sys
import os
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.trace_logger import get_logger, LogStatus
from data.mock_profiles import get_mock_profile


class ProfileStatus(Enum):
    """Status of profile retrieval."""
    COMPLETE = "complete"
    PARTIAL = "partial"
    MINIMAL = "minimal"
    NOT_FOUND = "not_found"


@dataclass
class WishlistItem:
    """A single wishlist item (sanitized for privacy)."""
    item: str
    category: str
    priority: str = "medium"


@dataclass
class LifeEvent:
    """A life event for the recipient."""
    event: str
    date: str


@dataclass
class GiftPreferences:
    """Recipient's gift preferences."""
    preferred_categories: List[str] = field(default_factory=list)
    avoid_categories: List[str] = field(default_factory=list)
    price_preference: str = "any"


@dataclass
class SafeRecipientProfile:
    """
    Privacy-safe recipient profile.
    Contains ONLY data that can be used for recommendations.
    All PII has been stripped per R-PRIV-01.
    """
    recipient_id: str
    display_name: str
    age_range: str
    is_minor: bool
    interests: List[str]
    wishlist: List[WishlistItem]
    aesthetic_tags: List[str]
    lifestyle_tags: List[str]
    life_events: List[LifeEvent]
    gift_preferences: GiftPreferences
    profile_status: ProfileStatus
    fallback_applied: bool = False
    fallback_reason: Optional[str] = None


@dataclass 
class ProfileRetrievalResult:
    """Result of profile retrieval operation."""
    success: bool
    profile: Optional[SafeRecipientProfile] = None
    error_message: Optional[str] = None


class RecipientProfileRetriever:
    """
    Retrieves and sanitizes recipient profiles for gift recommendations.
    
    Implements:
    - R-PRIV-01: Strips all PII before returning profile
    - Fallback logic for missing/partial profiles
    - Minor detection for R-ETH-02 downstream filtering
    """
    
    # Fields that must NEVER be exposed (R-PRIV-01)
    PII_FIELDS = {
        '_private',
        'email', 
        'address', 
        'phone',
        'full_name',
        'full_wishlist_url',
        'private_notes',
        'payment_info',
        'ssn',
        'credit_card',
    }
    
    # Default fallback values for missing profile data
    DEFAULT_FALLBACKS = {
        "interests": ["general gifts", "popular items"],
        "aesthetic_tags": ["classic", "versatile"],
        "lifestyle_tags": ["general"],
        "age_range": "adult",
        "is_minor": False,  # Assume adult if unknown (safer for recommendations)
    }
    
    # Occasion-based fallback suggestions
    OCCASION_FALLBACKS = {
        "birthday": {
            "interests": ["celebration", "personal treats", "experiences"],
            "aesthetic_tags": ["festive", "personal"],
        },
        "wedding": {
            "interests": ["home", "kitchen", "couples activities"],
            "aesthetic_tags": ["elegant", "classic", "timeless"],
        },
        "graduation": {
            "interests": ["career", "travel", "self-improvement"],
            "aesthetic_tags": ["professional", "aspirational"],
        },
        "holiday": {
            "interests": ["cozy", "festive", "family"],
            "aesthetic_tags": ["seasonal", "warm", "traditional"],
        },
        "baby_shower": {
            "interests": ["baby care", "parenting", "nursery"],
            "aesthetic_tags": ["soft", "cute", "practical"],
        },
        "housewarming": {
            "interests": ["home decor", "kitchen", "organization"],
            "aesthetic_tags": ["homey", "functional", "welcoming"],
        },
        "anniversary": {
            "interests": ["romance", "experiences", "memories"],
            "aesthetic_tags": ["romantic", "meaningful", "elegant"],
        },
        "retirement": {
            "interests": ["hobbies", "travel", "relaxation"],
            "aesthetic_tags": ["comfortable", "quality", "leisurely"],
        },
        "just_because": {
            "interests": ["personal treats", "surprises"],
            "aesthetic_tags": ["thoughtful", "fun"],
        },
    }
    
    def __init__(self):
        self.logger = get_logger()
    
    def retrieve(
        self, 
        recipient_id: str,
        occasion: Optional[str] = None,
        relationship_type: Optional[str] = None
    ) -> ProfileRetrievalResult:
        """
        Retrieve a recipient profile with privacy protection.
        
        Args:
            recipient_id: The recipient's identifier
            occasion: Optional occasion for fallback context
            relationship_type: Optional relationship for fallback context
            
        Returns:
            ProfileRetrievalResult with sanitized profile or error
        """
        self.logger.log(
            module="ProfileRetrieval",
            action=f"Retrieving profile for recipient: {recipient_id}",
            status=LogStatus.INFO,
            input_data={"recipient_id": recipient_id, "occasion": occasion},
            rules_triggered=["R-PRIV-01"]
        )
        
        # Attempt to retrieve raw profile
        raw_profile = get_mock_profile(recipient_id)
        
        if raw_profile is None:
            self.logger.log(
                module="ProfileRetrieval",
                action="Profile not found",
                status=LogStatus.WARN,
                input_data={"recipient_id": recipient_id},
                details=f"No profile found for recipient_id: {recipient_id}"
            )
            return ProfileRetrievalResult(
                success=False,
                error_message=f"Recipient profile not found: {recipient_id}"
            )
        
        # Sanitize and build safe profile
        safe_profile = self._build_safe_profile(raw_profile, occasion, relationship_type)
        
        self.logger.log(
            module="ProfileRetrieval",
            action="Profile retrieved successfully",
            status=LogStatus.PASS,
            output_data={
                "recipient_id": safe_profile.recipient_id,
                "display_name": safe_profile.display_name,
                "profile_status": safe_profile.profile_status.value,
                "is_minor": safe_profile.is_minor,
                "interests_count": len(safe_profile.interests),
                "wishlist_count": len(safe_profile.wishlist),
                "fallback_applied": safe_profile.fallback_applied,
            },
            rules_triggered=["R-PRIV-01"],
            details="PII stripped, safe profile returned"
        )
        
        return ProfileRetrievalResult(success=True, profile=safe_profile)
    
    def _build_safe_profile(
        self,
        raw_profile: Dict[str, Any],
        occasion: Optional[str],
        relationship_type: Optional[str]
    ) -> SafeRecipientProfile:
        """
        Build a privacy-safe profile from raw data.
        Strips all PII and applies fallbacks for missing data.
        """
        fallback_applied = False
        fallback_reasons = []
        
        # Extract and sanitize basic info
        recipient_id = raw_profile.get("recipient_id", "unknown")
        display_name = raw_profile.get("display_name", "Friend")
        
        # Age and minor status (important for R-ETH-02)
        age_range = raw_profile.get("age_range", self.DEFAULT_FALLBACKS["age_range"])
        is_minor = raw_profile.get("is_minor", self.DEFAULT_FALLBACKS["is_minor"])
        
        # If age_range suggests minor but is_minor not set, be cautious
        if age_range in ["0-12", "13-17", "under_18"] and not is_minor:
            is_minor = True
            self.logger.log(
                module="ProfileRetrieval",
                action="Minor detected from age range",
                status=LogStatus.INFO,
                details=f"Setting is_minor=True based on age_range: {age_range}",
                rules_triggered=["R-ETH-02"]
            )
        
        # Get original data BEFORE fallback for status assessment
        original_interests = raw_profile.get("interests", [])
        original_aesthetic_tags = raw_profile.get("aesthetic_tags", [])
        original_lifestyle_tags = raw_profile.get("lifestyle_tags", [])
        
        # Wishlist - sanitize items (remove any PII that might be in item descriptions)
        raw_wishlist = raw_profile.get("wishlist", [])
        wishlist = [
            WishlistItem(
                item=self._sanitize_text(item.get("item", "")),
                category=item.get("category", "general"),
                priority=item.get("priority", "medium")
            )
            for item in raw_wishlist
            if item.get("item")  # Only include items with names
        ]
        
        # Assess profile status BEFORE applying fallbacks
        profile_status = self._assess_profile_status(
            original_interests, wishlist, original_aesthetic_tags, original_lifestyle_tags
        )
        
        # Now apply fallbacks
        interests = original_interests
        if not interests:
            interests = self._get_fallback_interests(occasion, relationship_type)
            fallback_applied = True
            fallback_reasons.append("interests")
        
        aesthetic_tags = original_aesthetic_tags
        if not aesthetic_tags:
            aesthetic_tags = self._get_fallback_aesthetic_tags(occasion)
            fallback_applied = True
            fallback_reasons.append("aesthetic_tags")
        
        # Lifestyle tags
        lifestyle_tags = original_lifestyle_tags
        if not lifestyle_tags:
            lifestyle_tags = self.DEFAULT_FALLBACKS["lifestyle_tags"]
            fallback_applied = True
            fallback_reasons.append("lifestyle_tags")
        
        # Life events
        raw_life_events = raw_profile.get("life_events", [])
        life_events = [
            LifeEvent(
                event=event.get("event", ""),
                date=event.get("date", "")
            )
            for event in raw_life_events
            if event.get("event")
        ]
        
        # Gift preferences
        raw_prefs = raw_profile.get("gift_preferences", {})
        gift_preferences = GiftPreferences(
            preferred_categories=raw_prefs.get("preferred_categories", []),
            avoid_categories=raw_prefs.get("avoid_categories", []),
            price_preference=raw_prefs.get("price_preference", "any")
        )
        
        # Build fallback reason string
        fallback_reason = None
        if fallback_applied:
            fallback_reason = f"Fallback applied for: {', '.join(fallback_reasons)}"
            self.logger.log(
                module="ProfileRetrieval",
                action="Fallback logic applied",
                status=LogStatus.INFO,
                details=fallback_reason
            )
        
        return SafeRecipientProfile(
            recipient_id=recipient_id,
            display_name=display_name,
            age_range=age_range,
            is_minor=is_minor,
            interests=interests,
            wishlist=wishlist,
            aesthetic_tags=aesthetic_tags,
            lifestyle_tags=lifestyle_tags,
            life_events=life_events,
            gift_preferences=gift_preferences,
            profile_status=profile_status,
            fallback_applied=fallback_applied,
            fallback_reason=fallback_reason
        )
    
    def _sanitize_text(self, text: str) -> str:
        """Remove any potential PII from text fields."""
        if not text:
            return ""
        
        # Basic sanitization - remove common PII patterns
        import re
        
        # Remove email addresses
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[removed]', text)
        
        # Remove phone numbers (various formats)
        text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[removed]', text)
        
        # Remove URLs
        text = re.sub(r'https?://\S+', '[removed]', text)
        
        return text.strip()
    
    def _get_fallback_interests(
        self, 
        occasion: Optional[str],
        relationship_type: Optional[str]
    ) -> List[str]:
        """Get fallback interests based on occasion and relationship."""
        interests = []
        
        # Occasion-based fallbacks
        if occasion and occasion in self.OCCASION_FALLBACKS:
            interests.extend(self.OCCASION_FALLBACKS[occasion].get("interests", []))
        
        # Relationship-based additions
        if relationship_type:
            if relationship_type in ["partner", "spouse"]:
                interests.extend(["romance", "experiences"])
            elif relationship_type in ["child", "kid"]:
                interests.extend(["toys", "games", "education"])
            elif relationship_type == "colleague":
                interests.extend(["professional", "office"])
        
        # Add defaults if still empty
        if not interests:
            interests = self.DEFAULT_FALLBACKS["interests"].copy()
        
        return list(set(interests))  # Remove duplicates
    
    def _get_fallback_aesthetic_tags(self, occasion: Optional[str]) -> List[str]:
        """Get fallback aesthetic tags based on occasion."""
        if occasion and occasion in self.OCCASION_FALLBACKS:
            return self.OCCASION_FALLBACKS[occasion].get(
                "aesthetic_tags", 
                self.DEFAULT_FALLBACKS["aesthetic_tags"]
            )
        return self.DEFAULT_FALLBACKS["aesthetic_tags"].copy()
    
    def _assess_profile_status(
        self,
        interests: List[str],
        wishlist: List[WishlistItem],
        aesthetic_tags: List[str],
        lifestyle_tags: List[str]
    ) -> ProfileStatus:
        """Assess how complete a profile is."""
        score = 0
        
        if interests and len(interests) >= 3:
            score += 2
        elif interests:
            score += 1
        
        if wishlist:
            score += 2
        
        if aesthetic_tags:
            score += 1
        
        if lifestyle_tags:
            score += 1
        
        if score >= 5:
            return ProfileStatus.COMPLETE
        elif score >= 2:
            return ProfileStatus.PARTIAL
        else:
            return ProfileStatus.MINIMAL
    
    def verify_no_pii_exposure(self, profile: SafeRecipientProfile) -> bool:
        """
        Verify that a profile contains no PII.
        Used for testing and validation.
        """
        # Convert to dict for inspection
        profile_dict = {
            "recipient_id": profile.recipient_id,
            "display_name": profile.display_name,
            "age_range": profile.age_range,
            "interests": profile.interests,
            "aesthetic_tags": profile.aesthetic_tags,
            "lifestyle_tags": profile.lifestyle_tags,
        }
        
        # Check for PII field names
        all_keys = set(profile_dict.keys())
        pii_intersection = all_keys.intersection(self.PII_FIELDS)
        
        if pii_intersection:
            self.logger.log(
                module="ProfileRetrieval",
                action="PII verification failed",
                status=LogStatus.FAIL,
                details=f"Found PII fields: {pii_intersection}",
                rules_triggered=["R-PRIV-01"]
            )
            return False
        
        # Check string values for PII patterns
        import re
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        
        def check_value(v):
            if isinstance(v, str):
                if re.search(email_pattern, v):
                    return False
                if re.search(phone_pattern, v):
                    return False
            elif isinstance(v, list):
                for item in v:
                    if not check_value(item):
                        return False
            return True
        
        for value in profile_dict.values():
            if not check_value(value):
                self.logger.log(
                    module="ProfileRetrieval",
                    action="PII verification failed",
                    status=LogStatus.FAIL,
                    details="Found PII pattern in profile values",
                    rules_triggered=["R-PRIV-01"]
                )
                return False
        
        return True


def retrieve_profile(
    recipient_id: str,
    occasion: Optional[str] = None,
    relationship_type: Optional[str] = None
) -> ProfileRetrievalResult:
    """
    Convenience function to retrieve a recipient profile.
    
    Args:
        recipient_id: The recipient's identifier
        occasion: Optional occasion for fallback context
        relationship_type: Optional relationship for fallback context
        
    Returns:
        ProfileRetrievalResult with sanitized profile or error
    """
    retriever = RecipientProfileRetriever()
    return retriever.retrieve(recipient_id, occasion, relationship_type)


def create_dynamic_profile(recipient_info: dict) -> SafeRecipientProfile:
    """
    Create a SafeRecipientProfile from dynamic input data.
    
    Args:
        recipient_info: Dict containing recipient information:
            - name: Display name
            - age: Age (number or string)
            - gender: Gender
            - location: Geographic location
            - hobbies: Comma-separated hobbies string
            - food_preferences: List of dietary preferences
            - preferred_colors: List of color preferences
            - preferred_sizes: List of size preferences
            
    Returns:
        SafeRecipientProfile instance
    """
    import uuid
    
    # Generate a unique ID for this dynamic profile
    profile_id = f"DYNAMIC-{uuid.uuid4().hex[:8].upper()}"
    
    # Parse age
    age_str = str(recipient_info.get('age', ''))
    is_minor = False
    age_range = "25-34"  # Default
    
    if age_str.isdigit():
        age = int(age_str)
        is_minor = age < 18
        if age < 13:
            age_range = "under-13"
        elif age < 18:
            age_range = "13-17"
        elif age < 25:
            age_range = "18-24"
        elif age < 35:
            age_range = "25-34"
        elif age < 50:
            age_range = "35-49"
        else:
            age_range = "50+"
    
    # Parse hobbies into interests
    hobbies_str = recipient_info.get('hobbies', '')
    interests = []
    if hobbies_str:
        # Split by commas and common separators, clean up
        for hobby in hobbies_str.replace(',', ' ').replace(';', ' ').split():
            cleaned = hobby.strip().lower()
            if cleaned and len(cleaned) > 1:
                interests.append(cleaned)
    interests = list(set(interests))  # Remove duplicates
    
    # Combine preferences into aesthetic/lifestyle tags
    colors = recipient_info.get('preferred_colors', [])
    food_prefs = recipient_info.get('food_preferences', [])
    sizes = recipient_info.get('preferred_sizes', [])
    
    aesthetic_tags = colors.copy() if isinstance(colors, list) else []
    lifestyle_tags = food_prefs.copy() if isinstance(food_prefs, list) else []
    
    # Add gender-based defaults if helpful
    gender = recipient_info.get('gender', '').lower()
    if gender == 'female':
        lifestyle_tags.append('feminine')
    elif gender == 'male':
        lifestyle_tags.append('masculine')
    
    # Create gift preferences based on interests
    preferred_categories = []
    avoid_categories = []
    
    # Map common hobbies to categories
    hobby_to_category = {
        'cooking': 'kitchen',
        'baking': 'kitchen',
        'gardening': 'garden',
        'reading': 'books',
        'gaming': 'tech',
        'technology': 'tech',
        'tech': 'tech',
        'fitness': 'sports',
        'yoga': 'sports',
        'sports': 'sports',
        'art': 'art',
        'crafts': 'art',
        'music': 'tech',
        'photography': 'photography',
        'fashion': 'clothing',
    }
    
    for interest in interests:
        if interest in hobby_to_category:
            preferred_categories.append(hobby_to_category[interest])
    
    preferred_categories = list(set(preferred_categories))
    
    # Create the profile
    profile = SafeRecipientProfile(
        recipient_id=profile_id,
        display_name=recipient_info.get('name', 'Gift Recipient'),
        age_range=age_range,
        is_minor=is_minor,
        interests=interests,
        aesthetic_tags=aesthetic_tags,
        lifestyle_tags=lifestyle_tags,
        wishlist=[],  # No wishlist for dynamic profiles
        life_events=[],
        gift_preferences=GiftPreferences(
            preferred_categories=preferred_categories,
            avoid_categories=avoid_categories,
            price_preference="any"
        ),
        profile_status=ProfileStatus.PARTIAL,
        fallback_applied=False,
        fallback_reason=None
    )
    
    return profile
