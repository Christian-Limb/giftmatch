"""
GiftMatch Data Package
Contains mock data for MVP development.
"""

from .mock_profiles import get_mock_profile, get_all_recipient_ids, MOCK_PROFILES
from .mock_inventory import (
    get_retailer_inventory,
    get_all_inventory,
    get_product_by_id,
    get_inventory_stats,
    MOCK_INVENTORY,
    RETAILERS,
    UNAVAILABLE_PRODUCTS
)

__all__ = [
    # Profiles
    'get_mock_profile',
    'get_all_recipient_ids', 
    'MOCK_PROFILES',
    # Inventory
    'get_retailer_inventory',
    'get_all_inventory',
    'get_product_by_id',
    'get_inventory_stats',
    'MOCK_INVENTORY',
    'RETAILERS',
    'UNAVAILABLE_PRODUCTS',
]
