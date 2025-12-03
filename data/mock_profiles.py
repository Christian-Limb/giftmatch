"""
GiftMatch Mock Recipient Profiles
For MVP development and testing.

Note: In production, this would be replaced with a database connection.
"""

from typing import Dict, Any, Optional, List

# Mock recipient profiles database
# Contains both public (shareable) and private (PII) data
MOCK_PROFILES: Dict[str, Dict[str, Any]] = {
    "user_123": {
        # Public data (can be used for recommendations)
        "recipient_id": "user_123",
        "display_name": "Sarah",
        "age_range": "30-40",
        "is_minor": False,
        "interests": ["gardening", "cooking", "yoga", "reading", "sustainable living"],
        "wishlist": [
            {"item": "Cast iron skillet", "category": "kitchen", "priority": "high"},
            {"item": "Herb garden kit", "category": "gardening", "priority": "medium"},
            {"item": "Yoga mat", "category": "fitness", "priority": "low"},
        ],
        "aesthetic_tags": ["minimalist", "natural", "earthy", "cozy"],
        "lifestyle_tags": ["eco-conscious", "homebody", "wellness-focused"],
        "life_events": [
            {"event": "new_home", "date": "2024-06"},
        ],
        "gift_preferences": {
            "preferred_categories": ["home", "kitchen", "garden", "books"],
            "avoid_categories": ["jewelry", "electronics"],
            "price_preference": "mid-range",
        },
        # PRIVATE DATA - Must never be exposed (R-PRIV-01)
        "_private": {
            "email": "sarah.johnson@email.com",
            "address": "123 Oak Street, Portland, OR 97201",
            "phone": "503-555-1234",
            "full_wishlist_url": "https://amazon.com/wishlist/private/abc123",
            "private_notes": "Doesn't like surprises. Allergic to lavender.",
            "payment_info": "****1234",
        }
    },
    "user_456": {
        "recipient_id": "user_456",
        "display_name": "Mike",
        "age_range": "25-30",
        "is_minor": False,
        "interests": ["gaming", "tech", "sci-fi", "basketball", "coding"],
        "wishlist": [
            {"item": "Mechanical keyboard", "category": "tech", "priority": "high"},
            {"item": "LED desk lamp", "category": "office", "priority": "medium"},
        ],
        "aesthetic_tags": ["modern", "tech-forward", "minimalist"],
        "lifestyle_tags": ["gamer", "remote-worker", "night-owl"],
        "life_events": [
            {"event": "new_job", "date": "2024-09"},
        ],
        "gift_preferences": {
            "preferred_categories": ["tech", "gaming", "books"],
            "avoid_categories": ["clothing", "food"],
            "price_preference": "any",
        },
        "_private": {
            "email": "mike.chen@email.com",
            "address": "456 Tech Ave, Austin, TX 78701",
            "phone": "512-555-5678",
            "full_wishlist_url": "https://amazon.com/wishlist/private/def456",
            "private_notes": "Wants the new PS5 game but already has it.",
        }
    },
    "user_789": {
        "recipient_id": "user_789",
        "display_name": "Emma",
        "age_range": "13-17",
        "is_minor": True,  # IMPORTANT: Minor flag for R-ETH-02
        "interests": ["art", "music", "K-pop", "journaling", "photography"],
        "wishlist": [
            {"item": "Art supplies set", "category": "art", "priority": "high"},
            {"item": "Polaroid camera", "category": "photography", "priority": "high"},
            {"item": "Journal with lock", "category": "stationery", "priority": "medium"},
        ],
        "aesthetic_tags": ["colorful", "creative", "trendy", "cute"],
        "lifestyle_tags": ["student", "creative", "social"],
        "life_events": [
            {"event": "birthday_16", "date": "2024-12"},
        ],
        "gift_preferences": {
            "preferred_categories": ["art", "music", "stationery", "photography"],
            "avoid_categories": ["books", "clothing"],
            "price_preference": "budget-friendly",
        },
        "_private": {
            "email": "emma.parent@email.com",
            "address": "789 Maple Lane, Seattle, WA 98101",
            "phone": "206-555-9012",
            "private_notes": "Parent contact for minor.",
        }
    },
    "user_101": {
        "recipient_id": "user_101",
        "display_name": "Robert",
        "age_range": "60-70",
        "is_minor": False,
        "interests": ["golf", "woodworking", "history", "gardening", "wine"],
        "wishlist": [
            {"item": "Golf gloves", "category": "sports", "priority": "medium"},
            {"item": "Woodworking tools", "category": "tools", "priority": "high"},
        ],
        "aesthetic_tags": ["classic", "traditional", "refined"],
        "lifestyle_tags": ["retired", "outdoorsy", "craftsman"],
        "life_events": [
            {"event": "retirement", "date": "2024-01"},
            {"event": "anniversary_40", "date": "2024-08"},
        ],
        "gift_preferences": {
            "preferred_categories": ["tools", "sports", "books", "wine"],
            "avoid_categories": ["tech", "fashion"],
            "price_preference": "quality-focused",
        },
        "_private": {
            "email": "robert.smith@email.com",
            "address": "101 Country Club Dr, Naples, FL 34102",
            "phone": "239-555-3456",
            "private_notes": "Prefers experiences over things.",
        }
    },
    "user_minimal": {
        # Minimal profile - tests fallback logic
        "recipient_id": "user_minimal",
        "display_name": "Alex",
        "age_range": "unknown",
        "is_minor": False,
        "interests": [],
        "wishlist": [],
        "aesthetic_tags": [],
        "lifestyle_tags": [],
        "life_events": [],
        "gift_preferences": {},
        "_private": {
            "email": "alex@email.com",
        }
    },
    "user_partial": {
        # Partial profile - tests partial fallback
        "recipient_id": "user_partial",
        "display_name": "Jordan",
        "age_range": "20-25",
        "is_minor": False,
        "interests": ["music", "travel"],
        "wishlist": [],  # No wishlist
        "aesthetic_tags": ["bohemian"],
        "lifestyle_tags": [],
        "life_events": [],
        "gift_preferences": {
            "preferred_categories": ["music", "travel"],
        },
        "_private": {
            "email": "jordan@email.com",
            "address": "555 Nomad St, Denver, CO 80202",
        }
    },
}


def get_mock_profile(recipient_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve a mock profile by recipient_id.
    Returns None if not found.
    """
    return MOCK_PROFILES.get(recipient_id)


def get_all_recipient_ids() -> list:
    """Get list of all available recipient IDs for testing."""
    return list(MOCK_PROFILES.keys())
