"""
GiftMatch Mock Inventory Data
Simulates product catalogs from Target, Amazon, and Etsy.

Each product includes:
- product_id, name, price, category
- aesthetic_tags, age_appropriate, age_restriction
- popularity_score, stock_status, delivery_days
- region availability
"""

from typing import Dict, List, Any, Optional
from datetime import datetime

# Retailer identifiers
RETAILERS = ["target", "amazon", "etsy"]

# Mock inventory database organized by retailer
MOCK_INVENTORY: Dict[str, List[Dict[str, Any]]] = {
    "target": [
        {
            "product_id": "TGT-001",
            "name": "Lodge Cast Iron Skillet 12-inch",
            "price": 44.99,
            "category": "kitchen",
            "subcategory": "cookware",
            "aesthetic_tags": ["classic", "rustic", "durable"],
            "interest_tags": ["cooking", "home"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 92,
            "stock_status": "in_stock",
            "stock_quantity": 150,
            "delivery_days": 3,
            "regions": ["US", "CA"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-001"
        },
        {
            "product_id": "TGT-002",
            "name": "Threshold Cozy Throw Blanket",
            "price": 25.00,
            "category": "home",
            "subcategory": "bedding",
            "aesthetic_tags": ["cozy", "minimalist", "soft"],
            "interest_tags": ["home", "comfort"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 88,
            "stock_status": "in_stock",
            "stock_quantity": 200,
            "delivery_days": 2,
            "regions": ["US"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-002"
        },
        {
            "product_id": "TGT-003",
            "name": "Nintendo Switch Gaming Console",
            "price": 299.99,
            "category": "electronics",
            "subcategory": "gaming",
            "aesthetic_tags": ["modern", "tech-forward", "fun"],
            "interest_tags": ["gaming", "tech", "entertainment"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 95,
            "stock_status": "in_stock",
            "stock_quantity": 45,
            "delivery_days": 3,
            "regions": ["US", "CA"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-003"
        },
        {
            "product_id": "TGT-004",
            "name": "Manduka PRO Yoga Mat",
            "price": 120.00,
            "category": "fitness",
            "subcategory": "yoga",
            "aesthetic_tags": ["natural", "wellness", "premium"],
            "interest_tags": ["yoga", "fitness", "wellness"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 85,
            "stock_status": "in_stock",
            "stock_quantity": 60,
            "delivery_days": 4,
            "regions": ["US"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-004"
        },
        {
            "product_id": "TGT-005",
            "name": "Wine Enthusiast 12-Bottle Wine Cooler",
            "price": 189.99,
            "category": "home",
            "subcategory": "appliances",
            "aesthetic_tags": ["refined", "classic", "elegant"],
            "interest_tags": ["wine", "home", "entertaining"],
            "age_appropriate": False,  # Age-restricted item
            "age_restriction": 21,
            "popularity_score": 78,
            "stock_status": "in_stock",
            "stock_quantity": 25,
            "delivery_days": 5,
            "regions": ["US"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-005"
        },
        {
            "product_id": "TGT-006",
            "name": "Crayola Art Supply Set 150-Piece",
            "price": 24.99,
            "category": "art",
            "subcategory": "supplies",
            "aesthetic_tags": ["colorful", "creative", "fun"],
            "interest_tags": ["art", "creativity", "crafts"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 90,
            "stock_status": "in_stock",
            "stock_quantity": 300,
            "delivery_days": 2,
            "regions": ["US", "CA"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-006"
        },
        {
            "product_id": "TGT-007",
            "name": "Cuisinart Coffee Maker 14-Cup",
            "price": 79.99,
            "category": "kitchen",
            "subcategory": "appliances",
            "aesthetic_tags": ["modern", "sleek", "practical"],
            "interest_tags": ["coffee", "kitchen", "home"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 87,
            "stock_status": "low_stock",
            "stock_quantity": 8,
            "delivery_days": 3,
            "regions": ["US"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-007"
        },
        {
            "product_id": "TGT-008",
            "name": "Outdoor Garden Tool Set 5-Piece",
            "price": 34.99,
            "category": "garden",
            "subcategory": "tools",
            "aesthetic_tags": ["natural", "practical", "earthy"],
            "interest_tags": ["gardening", "outdoor", "home"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 82,
            "stock_status": "in_stock",
            "stock_quantity": 75,
            "delivery_days": 3,
            "regions": ["US"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-008"
        },
        {
            "product_id": "TGT-009",
            "name": "Premium Whiskey Decanter Set",
            "price": 49.99,
            "category": "home",
            "subcategory": "barware",
            "aesthetic_tags": ["elegant", "refined", "classic"],
            "interest_tags": ["entertaining", "home", "whiskey"],
            "age_appropriate": False,  # Age-restricted
            "age_restriction": 21,
            "popularity_score": 75,
            "stock_status": "in_stock",
            "stock_quantity": 40,
            "delivery_days": 4,
            "regions": ["US"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-009"
        },
        {
            "product_id": "TGT-010",
            "name": "Polaroid Now I-Type Instant Camera",
            "price": 99.99,
            "category": "photography",
            "subcategory": "cameras",
            "aesthetic_tags": ["retro", "fun", "creative", "trendy"],
            "interest_tags": ["photography", "art", "memories"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 91,
            "stock_status": "in_stock",
            "stock_quantity": 55,
            "delivery_days": 3,
            "regions": ["US", "CA"],
            "retailer": "target",
            "url": "https://target.com/p/TGT-010"
        },
    ],
    
    "amazon": [
        {
            "product_id": "AMZ-001",
            "name": "Kindle Paperwhite E-Reader",
            "price": 139.99,
            "category": "electronics",
            "subcategory": "e-readers",
            "aesthetic_tags": ["modern", "minimalist", "sleek"],
            "interest_tags": ["reading", "books", "tech"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 94,
            "stock_status": "in_stock",
            "stock_quantity": 500,
            "delivery_days": 2,
            "regions": ["US", "CA", "UK", "EU"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-001"
        },
        {
            "product_id": "AMZ-002",
            "name": "Mechanical Gaming Keyboard RGB",
            "price": 89.99,
            "category": "tech",
            "subcategory": "peripherals",
            "aesthetic_tags": ["modern", "tech-forward", "gaming"],
            "interest_tags": ["gaming", "tech", "coding"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 88,
            "stock_status": "in_stock",
            "stock_quantity": 200,
            "delivery_days": 2,
            "regions": ["US", "CA"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-002"
        },
        {
            "product_id": "AMZ-003",
            "name": "Le Creuset Dutch Oven 5.5 Qt",
            "price": 369.99,
            "category": "kitchen",
            "subcategory": "cookware",
            "aesthetic_tags": ["classic", "premium", "elegant"],
            "interest_tags": ["cooking", "kitchen", "home"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 96,
            "stock_status": "in_stock",
            "stock_quantity": 30,
            "delivery_days": 3,
            "regions": ["US", "CA", "UK"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-003"
        },
        {
            "product_id": "AMZ-004",
            "name": "Bose QuietComfort Headphones",
            "price": 329.00,
            "category": "electronics",
            "subcategory": "audio",
            "aesthetic_tags": ["premium", "modern", "sleek"],
            "interest_tags": ["music", "tech", "travel"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 93,
            "stock_status": "in_stock",
            "stock_quantity": 120,
            "delivery_days": 2,
            "regions": ["US", "CA", "UK", "EU"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-004"
        },
        {
            "product_id": "AMZ-005",
            "name": "Indoor Herb Garden Starter Kit",
            "price": 29.99,
            "category": "garden",
            "subcategory": "indoor",
            "aesthetic_tags": ["natural", "earthy", "sustainable"],
            "interest_tags": ["gardening", "cooking", "sustainable living"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 86,
            "stock_status": "in_stock",
            "stock_quantity": 180,
            "delivery_days": 3,
            "regions": ["US"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-005"
        },
        {
            "product_id": "AMZ-006",
            "name": "LEGO Star Wars Millennium Falcon",
            "price": 169.99,
            "category": "toys",
            "subcategory": "building",
            "aesthetic_tags": ["creative", "detailed", "collectible"],
            "interest_tags": ["sci-fi", "building", "collecting"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 92,
            "stock_status": "in_stock",
            "stock_quantity": 65,
            "delivery_days": 2,
            "regions": ["US", "CA", "UK"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-006"
        },
        {
            "product_id": "AMZ-007",
            "name": "Professional Chef Knife Set",
            "price": 149.99,
            "category": "kitchen",
            "subcategory": "cutlery",
            "aesthetic_tags": ["professional", "sleek", "quality"],
            "interest_tags": ["cooking", "kitchen", "culinary"],
            "age_appropriate": True,
            "age_restriction": 18,  # Sharp knives
            "popularity_score": 89,
            "stock_status": "in_stock",
            "stock_quantity": 45,
            "delivery_days": 3,
            "regions": ["US", "CA"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-007"
        },
        {
            "product_id": "AMZ-008",
            "name": "Leather Journal with Lock",
            "price": 18.99,
            "category": "stationery",
            "subcategory": "journals",
            "aesthetic_tags": ["vintage", "personal", "classic"],
            "interest_tags": ["journaling", "writing", "art"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 84,
            "stock_status": "in_stock",
            "stock_quantity": 400,
            "delivery_days": 2,
            "regions": ["US", "CA", "UK", "EU"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-008"
        },
        {
            "product_id": "AMZ-009",
            "name": "Golf Training Aid Swing Trainer",
            "price": 59.99,
            "category": "sports",
            "subcategory": "golf",
            "aesthetic_tags": ["athletic", "practical", "quality"],
            "interest_tags": ["golf", "sports", "fitness"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 81,
            "stock_status": "in_stock",
            "stock_quantity": 90,
            "delivery_days": 3,
            "regions": ["US"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-009"
        },
        {
            "product_id": "AMZ-010",
            "name": "LED Desk Lamp with USB Charging",
            "price": 35.99,
            "category": "office",
            "subcategory": "lighting",
            "aesthetic_tags": ["modern", "minimalist", "functional"],
            "interest_tags": ["office", "tech", "home"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 85,
            "stock_status": "in_stock",
            "stock_quantity": 250,
            "delivery_days": 2,
            "regions": ["US", "CA"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-010"
        },
        {
            "product_id": "AMZ-011",
            "name": "Premium Cigar Humidor",
            "price": 79.99,
            "category": "home",
            "subcategory": "specialty",
            "aesthetic_tags": ["refined", "classic", "luxury"],
            "interest_tags": ["cigars", "collecting"],
            "age_appropriate": False,  # Age-restricted
            "age_restriction": 21,
            "popularity_score": 72,
            "stock_status": "in_stock",
            "stock_quantity": 35,
            "delivery_days": 4,
            "regions": ["US"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-011"
        },
        {
            "product_id": "AMZ-012",
            "name": "Woodworking Chisel Set 6-Piece",
            "price": 45.99,
            "category": "tools",
            "subcategory": "woodworking",
            "aesthetic_tags": ["traditional", "craftsmanship", "quality"],
            "interest_tags": ["woodworking", "crafts", "DIY"],
            "age_appropriate": True,
            "age_restriction": 18,  # Sharp tools
            "popularity_score": 83,
            "stock_status": "in_stock",
            "stock_quantity": 60,
            "delivery_days": 3,
            "regions": ["US", "CA"],
            "retailer": "amazon",
            "url": "https://amazon.com/dp/AMZ-012"
        },
    ],
    
    "etsy": [
        {
            "product_id": "ETSY-001",
            "name": "Handmade Ceramic Planter Set",
            "price": 42.00,
            "category": "home",
            "subcategory": "decor",
            "aesthetic_tags": ["artisan", "natural", "earthy", "bohemian"],
            "interest_tags": ["gardening", "home", "plants"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 88,
            "stock_status": "in_stock",
            "stock_quantity": 15,
            "delivery_days": 7,
            "regions": ["US"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-001"
        },
        {
            "product_id": "ETSY-002",
            "name": "Custom Name Necklace - Sterling Silver",
            "price": 38.00,
            "category": "jewelry",
            "subcategory": "necklaces",
            "aesthetic_tags": ["personalized", "elegant", "minimal"],
            "interest_tags": ["jewelry", "fashion", "personal"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 91,
            "stock_status": "in_stock",
            "stock_quantity": 50,
            "delivery_days": 10,
            "regions": ["US", "CA", "UK"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-002"
        },
        {
            "product_id": "ETSY-003",
            "name": "Hand-Poured Soy Candle Gift Set",
            "price": 32.00,
            "category": "home",
            "subcategory": "candles",
            "aesthetic_tags": ["cozy", "artisan", "natural", "relaxing"],
            "interest_tags": ["home", "relaxation", "aromatherapy"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 89,
            "stock_status": "in_stock",
            "stock_quantity": 40,
            "delivery_days": 5,
            "regions": ["US"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-003"
        },
        {
            "product_id": "ETSY-004",
            "name": "Personalized Cutting Board - Engraved",
            "price": 55.00,
            "category": "kitchen",
            "subcategory": "accessories",
            "aesthetic_tags": ["personalized", "rustic", "handmade"],
            "interest_tags": ["cooking", "home", "kitchen"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 87,
            "stock_status": "in_stock",
            "stock_quantity": 25,
            "delivery_days": 8,
            "regions": ["US", "CA"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-004"
        },
        {
            "product_id": "ETSY-005",
            "name": "Watercolor Art Print Set - Botanical",
            "price": 28.00,
            "category": "art",
            "subcategory": "prints",
            "aesthetic_tags": ["artistic", "natural", "elegant", "botanical"],
            "interest_tags": ["art", "home", "nature"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 85,
            "stock_status": "in_stock",
            "stock_quantity": 100,
            "delivery_days": 4,
            "regions": ["US", "CA", "UK", "EU"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-005"
        },
        {
            "product_id": "ETSY-006",
            "name": "Hand-Knit Wool Scarf",
            "price": 65.00,
            "category": "clothing",
            "subcategory": "accessories",
            "aesthetic_tags": ["cozy", "artisan", "warm", "handmade"],
            "interest_tags": ["fashion", "winter", "handmade"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 82,
            "stock_status": "in_stock",
            "stock_quantity": 12,
            "delivery_days": 7,
            "regions": ["US", "CA"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-006"
        },
        {
            "product_id": "ETSY-007",
            "name": "Custom Pet Portrait - Digital Art",
            "price": 75.00,
            "category": "art",
            "subcategory": "custom",
            "aesthetic_tags": ["personalized", "artistic", "meaningful"],
            "interest_tags": ["pets", "art", "personalized"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 93,
            "stock_status": "in_stock",
            "stock_quantity": 999,  # Digital product
            "delivery_days": 14,
            "regions": ["US", "CA", "UK", "EU"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-007"
        },
        {
            "product_id": "ETSY-008",
            "name": "Macrame Wall Hanging - Large",
            "price": 89.00,
            "category": "home",
            "subcategory": "decor",
            "aesthetic_tags": ["bohemian", "artisan", "textured", "natural"],
            "interest_tags": ["home", "decor", "boho"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 86,
            "stock_status": "in_stock",
            "stock_quantity": 8,
            "delivery_days": 10,
            "regions": ["US"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-008"
        },
        {
            "product_id": "ETSY-009",
            "name": "Vintage Vinyl Record Coasters Set",
            "price": 22.00,
            "category": "home",
            "subcategory": "accessories",
            "aesthetic_tags": ["retro", "fun", "musical", "quirky"],
            "interest_tags": ["music", "home", "vintage"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 80,
            "stock_status": "in_stock",
            "stock_quantity": 45,
            "delivery_days": 5,
            "regions": ["US", "CA"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-009"
        },
        {
            "product_id": "ETSY-010",
            "name": "Embroidered Denim Jacket - Custom",
            "price": 125.00,
            "category": "clothing",
            "subcategory": "outerwear",
            "aesthetic_tags": ["trendy", "personalized", "artistic", "unique"],
            "interest_tags": ["fashion", "art", "personalized"],
            "age_appropriate": True,
            "age_restriction": None,
            "popularity_score": 84,
            "stock_status": "low_stock",
            "stock_quantity": 3,
            "delivery_days": 14,
            "regions": ["US"],
            "retailer": "etsy",
            "url": "https://etsy.com/listing/ETSY-010"
        },
    ],
}

# Products that are out of stock or unavailable (for testing)
UNAVAILABLE_PRODUCTS: List[Dict[str, Any]] = [
    {
        "product_id": "TGT-999",
        "name": "Discontinued Kitchen Gadget",
        "price": 29.99,
        "category": "kitchen",
        "subcategory": "gadgets",
        "aesthetic_tags": ["modern"],
        "interest_tags": ["cooking"],
        "age_appropriate": True,
        "age_restriction": None,
        "popularity_score": 70,
        "stock_status": "out_of_stock",
        "stock_quantity": 0,
        "delivery_days": None,
        "regions": ["US"],
        "retailer": "target",
        "url": "https://target.com/p/TGT-999"
    },
    {
        "product_id": "AMZ-999",
        "name": "Backordered Tech Item",
        "price": 199.99,
        "category": "tech",
        "subcategory": "gadgets",
        "aesthetic_tags": ["modern", "tech-forward"],
        "interest_tags": ["tech"],
        "age_appropriate": True,
        "age_restriction": None,
        "popularity_score": 85,
        "stock_status": "backordered",
        "stock_quantity": 0,
        "delivery_days": 30,
        "regions": ["US"],
        "retailer": "amazon",
        "url": "https://amazon.com/dp/AMZ-999"
    },
]


def get_retailer_inventory(retailer: str) -> List[Dict[str, Any]]:
    """
    Get inventory for a specific retailer.
    
    Args:
        retailer: One of 'target', 'amazon', 'etsy'
        
    Returns:
        List of product dictionaries
    """
    return MOCK_INVENTORY.get(retailer.lower(), [])


def get_all_inventory() -> List[Dict[str, Any]]:
    """
    Get combined inventory from all retailers.
    
    Returns:
        List of all products from all retailers
    """
    all_products = []
    for retailer in RETAILERS:
        all_products.extend(MOCK_INVENTORY.get(retailer, []))
    return all_products


def get_product_by_id(product_id: str) -> Optional[Dict[str, Any]]:
    """
    Find a specific product by ID across all retailers.
    
    Args:
        product_id: The product identifier
        
    Returns:
        Product dict or None if not found
    """
    for retailer in RETAILERS:
        for product in MOCK_INVENTORY.get(retailer, []):
            if product["product_id"] == product_id:
                return product
    return None


def get_inventory_stats() -> Dict[str, Any]:
    """Get statistics about the mock inventory."""
    all_products = get_all_inventory()
    
    categories = {}
    for p in all_products:
        cat = p.get("category", "unknown")
        categories[cat] = categories.get(cat, 0) + 1
    
    return {
        "total_products": len(all_products),
        "by_retailer": {r: len(MOCK_INVENTORY.get(r, [])) for r in RETAILERS},
        "by_category": categories,
        "price_range": {
            "min": min(p["price"] for p in all_products),
            "max": max(p["price"] for p in all_products),
        }
    }
