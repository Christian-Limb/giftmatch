"""
GiftMatch Module 5: Ranking
Scores and ranks filtered products for recommendation.

Scoring Factors (from spec):
- Wishlist match: 40%
- Interest similarity: 25%
- Popularity: 15%
- Delivery speed: 10%
- Price-to-budget ratio: 10%

Output: Top 3-5 ranked items
"""

import sys
import os
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.trace_logger import get_logger, LogStatus
from modules.inventory_manager import NormalizedProduct
from modules.profile_retriever import SafeRecipientProfile, WishlistItem
from modules.input_validator import ValidatedInput, Occasion


class MatchType(Enum):
    """Type of match between product and recipient."""
    WISHLIST_EXACT = "wishlist_exact"
    WISHLIST_SIMILAR = "wishlist_similar"
    INTEREST_MATCH = "interest_match"
    AESTHETIC_MATCH = "aesthetic_match"
    CATEGORY_PREFERRED = "category_preferred"
    OCCASION_MATCH = "occasion_match"
    GENERAL = "general"


class ScoringWeights:
    """Configurable scoring weights."""
    WISHLIST_MATCH = 0.40      # 40% - Highest priority
    INTEREST_SIMILARITY = 0.25 # 25% - Strong signal
    POPULARITY = 0.15          # 15% - Social proof
    DELIVERY_SPEED = 0.10      # 10% - Convenience factor
    PRICE_VALUE = 0.10         # 10% - Budget optimization
    
    @classmethod
    def get_all(cls) -> Dict[str, float]:
        return {
            "wishlist_match": cls.WISHLIST_MATCH,
            "interest_similarity": cls.INTEREST_SIMILARITY,
            "popularity": cls.POPULARITY,
            "delivery_speed": cls.DELIVERY_SPEED,
            "price_value": cls.PRICE_VALUE
        }


@dataclass
class ScoredProduct:
    """A product with its relevance score and breakdown."""
    product: NormalizedProduct
    total_score: float
    score_breakdown: Dict[str, float]
    match_types: List[MatchType]
    match_details: List[str]
    rank: int = 0
    
    def __lt__(self, other):
        """For sorting - higher scores come first."""
        return self.total_score > other.total_score


@dataclass
class RankingResult:
    """Result of ranking operation."""
    success: bool
    ranked_products: List[ScoredProduct] = field(default_factory=list)
    total_scored: int = 0
    top_n: int = 5
    scoring_weights: Dict[str, float] = field(default_factory=dict)


class ProductRanker:
    """
    Ranks products based on relevance to recipient profile.
    
    Scoring weights (configurable):
    - Wishlist proximity: 40%
    - Interest similarity: 25%
    - Popularity: 15%
    - Delivery speed: 10%
    - Price efficiency: 10%
    """
    
    # Default scoring weights
    DEFAULT_WEIGHTS = {
        "wishlist": 0.40,
        "interest": 0.25,
        "popularity": 0.15,
        "delivery": 0.10,
        "price": 0.10,
    }
    
    # Occasion-specific tag boosts
    OCCASION_TAGS = {
        Occasion.BIRTHDAY: ["fun", "personal", "festive", "creative", "celebration"],
        Occasion.WEDDING: ["elegant", "classic", "timeless", "premium", "romantic"],
        Occasion.GRADUATION: ["professional", "aspirational", "modern", "success"],
        Occasion.HOLIDAY: ["cozy", "warm", "festive", "traditional", "seasonal"],
        Occasion.BABY_SHOWER: ["soft", "cute", "practical", "baby", "nursery"],
        Occasion.HOUSEWARMING: ["homey", "functional", "welcoming", "home"],
        Occasion.ANNIVERSARY: ["romantic", "meaningful", "elegant", "personalized"],
        Occasion.RETIREMENT: ["comfortable", "quality", "leisurely", "relaxation"],
        Occasion.JUST_BECAUSE: ["thoughtful", "fun", "surprise", "personal"],
        Occasion.THANK_YOU: ["thoughtful", "elegant", "artisan", "appreciation"],
        Occasion.GET_WELL: ["cozy", "relaxing", "soft", "comforting", "wellness"],
        Occasion.VALENTINES: ["romantic", "elegant", "love", "meaningful"],
        Occasion.MOTHERS_DAY: ["elegant", "thoughtful", "natural", "relaxing"],
        Occasion.FATHERS_DAY: ["quality", "practical", "classic", "rugged"],
    }
    
    def __init__(self, weights: Dict[str, float] = None):
        self.logger = get_logger()
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self._validate_weights()
    
    def _validate_weights(self):
        """Ensure weights sum to 1.0."""
        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.01:
            # Normalize weights
            for key in self.weights:
                self.weights[key] /= total
    
    def rank(
        self,
        products: List[NormalizedProduct],
        recipient_profile: SafeRecipientProfile,
        validated_input: ValidatedInput,
        top_n: int = 5
    ) -> RankingResult:
        """
        Score and rank products for recommendation.
        
        Args:
            products: Filtered products to rank
            recipient_profile: Recipient's profile
            validated_input: Gift-giver's input (budget, occasion)
            top_n: Number of top products to return (3-5)
            
        Returns:
            RankingResult with scored and ranked products
        """
        self.logger.log(
            module="Ranking",
            action="Starting product ranking",
            status=LogStatus.INFO,
            input_data={
                "product_count": len(products),
                "top_n": top_n,
                "occasion": validated_input.occasion.value
            }
        )
        
        if not products:
            self.logger.log(
                module="Ranking",
                action="No products to rank",
                status=LogStatus.WARN
            )
            return RankingResult(
                success=True,
                ranked_products=[],
                total_scored=0,
                top_n=top_n,
                scoring_weights=self.weights
            )
        
        # Score each product
        scored_products: List[ScoredProduct] = []
        
        for product in products:
            scored = self._score_product(
                product, 
                recipient_profile, 
                validated_input
            )
            scored_products.append(scored)
        
        # Sort by score (highest first)
        scored_products.sort()
        
        # Assign ranks
        for i, scored in enumerate(scored_products):
            scored.rank = i + 1
        
        # Get top N
        top_products = scored_products[:top_n]
        
        self.logger.log(
            module="Ranking",
            action="Ranking complete",
            status=LogStatus.PASS,
            output_data={
                "total_scored": len(scored_products),
                "top_n_returned": len(top_products),
                "top_score": top_products[0].total_score if top_products else 0,
                "top_product": top_products[0].product.name if top_products else None
            },
            details=f"Ranked {len(products)} products, returning top {len(top_products)}"
        )
        
        return RankingResult(
            success=True,
            ranked_products=top_products,
            total_scored=len(scored_products),
            top_n=top_n,
            scoring_weights=self.weights
        )
    
    def _score_product(
        self,
        product: NormalizedProduct,
        profile: SafeRecipientProfile,
        validated_input: ValidatedInput
    ) -> ScoredProduct:
        """Calculate total score for a product."""
        scores = {}
        match_types = []
        match_details = []
        
        # 1. Wishlist score (40%)
        wishlist_score, wishlist_matches = self._score_wishlist(
            product, profile.wishlist
        )
        scores["wishlist"] = wishlist_score
        if wishlist_score > 0:
            match_types.extend(wishlist_matches)
            if wishlist_score >= 0.8:
                match_details.append(f"Matches wishlist item")
            elif wishlist_score > 0:
                match_details.append(f"Similar to wishlist items")
        
        # 2. Interest score (25%)
        interest_score, interest_matches = self._score_interests(
            product, profile.interests, profile.aesthetic_tags
        )
        scores["interest"] = interest_score
        if interest_score > 0:
            match_types.extend(interest_matches)
            matched = self._get_matched_interests(product, profile.interests)
            if matched:
                match_details.append(f"Matches interests: {', '.join(matched[:2])}")
        
        # 3. Popularity score (15%)
        popularity_score = self._score_popularity(product)
        scores["popularity"] = popularity_score
        
        # 4. Delivery score (10%)
        delivery_score = self._score_delivery(product)
        scores["delivery"] = delivery_score
        
        # 5. Price efficiency score (10%)
        price_score = self._score_price(product, validated_input.budget)
        scores["price"] = price_score
        
        # Bonus: Occasion match
        occasion_bonus = self._score_occasion(product, validated_input.occasion)
        if occasion_bonus > 0:
            match_types.append(MatchType.OCCASION_MATCH)
            match_details.append(f"Great for {validated_input.occasion.value}")
        
        # Bonus: Preferred category
        category_bonus = self._score_preferred_category(
            product, profile.gift_preferences.preferred_categories
        )
        if category_bonus > 0:
            match_types.append(MatchType.CATEGORY_PREFERRED)
        
        # Calculate weighted total
        total = 0.0
        for key, weight in self.weights.items():
            total += scores.get(key, 0) * weight
        
        # Add bonuses (up to 10% extra)
        total += min(occasion_bonus * 0.05, 0.05)
        total += min(category_bonus * 0.05, 0.05)
        
        # Cap at 1.0
        total = min(total, 1.0)
        
        # Default match type if none found
        if not match_types:
            match_types.append(MatchType.GENERAL)
        
        return ScoredProduct(
            product=product,
            total_score=round(total, 4),
            score_breakdown=scores,
            match_types=match_types,
            match_details=match_details
        )
    
    def _score_wishlist(
        self,
        product: NormalizedProduct,
        wishlist: List[WishlistItem]
    ) -> Tuple[float, List[MatchType]]:
        """Score product against wishlist items."""
        if not wishlist:
            return 0.0, []
        
        best_score = 0.0
        match_types = []
        
        product_name_lower = product.name.lower()
        product_category = product.category.lower()
        product_tags = set(t.lower() for t in product.interest_tags + product.aesthetic_tags)
        
        for wish_item in wishlist:
            item_name_lower = wish_item.item.lower()
            item_category = wish_item.category.lower()
            
            # Exact name match
            if item_name_lower in product_name_lower or product_name_lower in item_name_lower:
                score = 1.0
                if MatchType.WISHLIST_EXACT not in match_types:
                    match_types.append(MatchType.WISHLIST_EXACT)
            # Category match
            elif item_category == product_category:
                # Check for keyword overlap
                item_words = set(item_name_lower.split())
                product_words = set(product_name_lower.split())
                overlap = item_words.intersection(product_words)
                if overlap:
                    score = 0.7
                else:
                    score = 0.4
                if MatchType.WISHLIST_SIMILAR not in match_types:
                    match_types.append(MatchType.WISHLIST_SIMILAR)
            # Tag match
            elif item_category in product_tags:
                score = 0.3
                if MatchType.WISHLIST_SIMILAR not in match_types:
                    match_types.append(MatchType.WISHLIST_SIMILAR)
            else:
                score = 0.0
            
            # Priority boost
            if score > 0 and wish_item.priority == "high":
                score = min(score * 1.2, 1.0)
            
            best_score = max(best_score, score)
        
        return best_score, match_types
    
    def _score_interests(
        self,
        product: NormalizedProduct,
        interests: List[str],
        aesthetic_tags: List[str]
    ) -> Tuple[float, List[MatchType]]:
        """Score product against recipient interests and aesthetics."""
        if not interests and not aesthetic_tags:
            return 0.3, []  # Neutral score
        
        match_types = []
        product_tags = set(t.lower() for t in product.interest_tags + product.aesthetic_tags)
        product_category = product.category.lower()
        
        # Interest matching
        interest_set = set(i.lower() for i in interests)
        interest_overlap = interest_set.intersection(product_tags)
        
        # Also check if category matches an interest
        if product_category in interest_set:
            interest_overlap.add(product_category)
        
        # Aesthetic matching
        aesthetic_set = set(a.lower() for a in aesthetic_tags)
        aesthetic_overlap = aesthetic_set.intersection(product_tags)
        
        # Calculate score
        interest_score = len(interest_overlap) / max(len(interest_set), 1) if interest_set else 0
        aesthetic_score = len(aesthetic_overlap) / max(len(aesthetic_set), 1) if aesthetic_set else 0
        
        # Weighted combination (interests more important)
        total = interest_score * 0.7 + aesthetic_score * 0.3
        
        if interest_overlap:
            match_types.append(MatchType.INTEREST_MATCH)
        if aesthetic_overlap:
            match_types.append(MatchType.AESTHETIC_MATCH)
        
        return min(total, 1.0), match_types
    
    def _get_matched_interests(
        self,
        product: NormalizedProduct,
        interests: List[str]
    ) -> List[str]:
        """Get list of matched interest names."""
        product_tags = set(t.lower() for t in product.interest_tags + product.aesthetic_tags)
        product_tags.add(product.category.lower())
        
        matched = []
        for interest in interests:
            if interest.lower() in product_tags:
                matched.append(interest)
        
        return matched
    
    def _score_popularity(self, product: NormalizedProduct) -> float:
        """Score based on product popularity (0-100 scale)."""
        # Normalize to 0-1
        return product.popularity_score / 100.0
    
    def _score_delivery(self, product: NormalizedProduct) -> float:
        """Score based on delivery speed (faster is better)."""
        if product.delivery_days is None:
            return 0.5  # Unknown - neutral
        
        # Scoring: 1-2 days = 1.0, 3-5 days = 0.8, 6-10 days = 0.5, 10+ days = 0.3
        days = product.delivery_days
        if days <= 2:
            return 1.0
        elif days <= 5:
            return 0.8
        elif days <= 10:
            return 0.5
        else:
            return 0.3
    
    def _score_price(self, product: NormalizedProduct, budget: float) -> float:
        """
        Score based on price efficiency.
        Sweet spot is 60-80% of budget.
        """
        if budget <= 0:
            return 0.5
        
        ratio = product.price / budget
        
        # Scoring curve:
        # < 30% of budget: 0.5 (might seem too cheap)
        # 30-60%: 0.7
        # 60-80%: 1.0 (sweet spot)
        # 80-95%: 0.8
        # 95-100%: 0.6
        
        if ratio < 0.3:
            return 0.5
        elif ratio < 0.6:
            return 0.7
        elif ratio <= 0.8:
            return 1.0
        elif ratio <= 0.95:
            return 0.8
        else:
            return 0.6
    
    def _score_occasion(
        self,
        product: NormalizedProduct,
        occasion: Occasion
    ) -> float:
        """Score product's fit for the occasion."""
        if occasion not in self.OCCASION_TAGS:
            return 0.0
        
        occasion_tags = set(self.OCCASION_TAGS[occasion])
        product_tags = set(t.lower() for t in product.aesthetic_tags + product.interest_tags)
        
        overlap = occasion_tags.intersection(product_tags)
        
        if overlap:
            return min(len(overlap) / 3, 1.0)  # 3+ matches = full bonus
        
        return 0.0
    
    def _score_preferred_category(
        self,
        product: NormalizedProduct,
        preferred_categories: List[str]
    ) -> float:
        """Score bonus for preferred categories."""
        if not preferred_categories:
            return 0.0
        
        if product.category.lower() in [c.lower() for c in preferred_categories]:
            return 1.0
        
        return 0.0
    
    def get_ranking_explanation(self, scored_product: ScoredProduct) -> str:
        """Generate human-readable explanation of ranking."""
        explanations = []
        
        breakdown = scored_product.score_breakdown
        
        if breakdown.get("wishlist", 0) > 0.5:
            explanations.append("matches wishlist")
        
        if breakdown.get("interest", 0) > 0.5:
            explanations.append("aligns with interests")
        
        if breakdown.get("popularity", 0) > 0.8:
            explanations.append("highly popular")
        
        if breakdown.get("delivery", 0) > 0.8:
            explanations.append("fast delivery")
        
        if not explanations:
            explanations.append("good general match")
        
        return ", ".join(explanations)


def rank_products(
    products: List[NormalizedProduct],
    recipient_profile: SafeRecipientProfile,
    validated_input: ValidatedInput,
    top_n: int = 5
) -> RankingResult:
    """
    Convenience function to rank products.
    
    Args:
        products: Filtered products to rank
        recipient_profile: Recipient's profile
        validated_input: Gift-giver's input
        top_n: Number of top products to return
        
    Returns:
        RankingResult with ranked products
    """
    ranker = ProductRanker()
    return ranker.rank(products, recipient_profile, validated_input, top_n)
