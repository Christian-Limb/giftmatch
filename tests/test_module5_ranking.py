"""
Test Suite for Module 5: Product Ranking
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.product_ranker import ProductRanker, rank_products, RankingResult, ScoredProduct, MatchType
from modules.inventory_manager import NormalizedProduct, StockStatus
from modules.profile_retriever import SafeRecipientProfile, WishlistItem, GiftPreferences, ProfileStatus
from modules.input_validator import ValidatedInput, Occasion, RelationshipType


@pytest.fixture
def sample_products():
    return [
        NormalizedProduct(
            product_id="PROD-001", name="Wireless Earbuds Pro", price=79.99,
            category="tech", subcategory="audio", retailer="amazon", url="https://amazon.com/earbuds",
            stock_status=StockStatus.IN_STOCK, stock_quantity=50, delivery_days=2, popularity_score=92,
            interest_tags=["music", "tech", "portable"], aesthetic_tags=["modern", "sleek"],
            age_restriction=None, age_appropriate=True, regions=["US", "CA", "UK"]
        ),
        NormalizedProduct(
            product_id="PROD-002", name="Artisan Coffee Set", price=45.00,
            category="kitchen", subcategory="brewing", retailer="etsy", url="https://etsy.com/coffee",
            stock_status=StockStatus.IN_STOCK, stock_quantity=20, delivery_days=7, popularity_score=78,
            interest_tags=["coffee", "artisan", "brewing"], aesthetic_tags=["rustic", "handmade", "cozy"],
            age_restriction=None, age_appropriate=True, regions=["US"]
        ),
        NormalizedProduct(
            product_id="PROD-003", name="Yoga Mat Premium", price=65.00,
            category="sports", subcategory="yoga", retailer="target", url="https://target.com/yoga",
            stock_status=StockStatus.IN_STOCK, stock_quantity=100, delivery_days=3, popularity_score=85,
            interest_tags=["yoga", "fitness", "wellness"], aesthetic_tags=["natural", "calm", "eco"],
            age_restriction=None, age_appropriate=True, regions=["US", "CA"]
        ),
        NormalizedProduct(
            product_id="PROD-004", name="Vintage Record Player", price=149.99,
            category="tech", subcategory="audio", retailer="amazon", url="https://amazon.com/record",
            stock_status=StockStatus.IN_STOCK, stock_quantity=15, delivery_days=5, popularity_score=88,
            interest_tags=["music", "vinyl", "retro"], aesthetic_tags=["vintage", "classic", "warm"],
            age_restriction=None, age_appropriate=True, regions=["US", "UK"]
        ),
        NormalizedProduct(
            product_id="PROD-005", name="Cooking Masterclass Book", price=35.00,
            category="books", subcategory="cooking", retailer="amazon", url="https://amazon.com/cookbook",
            stock_status=StockStatus.IN_STOCK, stock_quantity=200, delivery_days=2, popularity_score=90,
            interest_tags=["cooking", "culinary", "learning"], aesthetic_tags=["professional", "elegant"],
            age_restriction=None, age_appropriate=True, regions=["US", "CA", "UK"]
        ),
    ]


@pytest.fixture
def music_lover_profile():
    return SafeRecipientProfile(
        recipient_id="RCP-MUSIC", display_name="Music Fan", age_range="25-34", is_minor=False,
        interests=["music", "vinyl", "concerts"], aesthetic_tags=["vintage", "retro", "classic"],
        lifestyle_tags=["audiophile", "collector"],
        wishlist=[
            WishlistItem(item="Record Player", category="tech", priority="high"),
            WishlistItem(item="Vinyl Records", category="music", priority="medium"),
        ],
        life_events=[],
        gift_preferences=GiftPreferences(preferred_categories=["tech", "music"], avoid_categories=[], price_preference="any"),
        profile_status=ProfileStatus.COMPLETE
    )


@pytest.fixture
def fitness_profile():
    return SafeRecipientProfile(
        recipient_id="RCP-FIT", display_name="Fitness Fan", age_range="25-34", is_minor=False,
        interests=["yoga", "fitness", "wellness", "meditation"], aesthetic_tags=["natural", "calm", "minimalist"],
        lifestyle_tags=["active", "healthy"],
        wishlist=[WishlistItem(item="Yoga Mat", category="sports", priority="high")],
        life_events=[],
        gift_preferences=GiftPreferences(preferred_categories=["sports", "wellness"], avoid_categories=["tech"], price_preference="any"),
        profile_status=ProfileStatus.COMPLETE
    )


@pytest.fixture
def empty_profile():
    return SafeRecipientProfile(
        recipient_id="RCP-EMPTY", display_name="New User", age_range="25-34", is_minor=False,
        interests=[], aesthetic_tags=[], lifestyle_tags=[], wishlist=[], life_events=[],
        gift_preferences=GiftPreferences(preferred_categories=[], avoid_categories=[], price_preference="any"),
        profile_status=ProfileStatus.COMPLETE
    )


@pytest.fixture
def birthday_input():
    return ValidatedInput(budget=100.0, occasion=Occasion.BIRTHDAY, recipient_id="RCP-001",
                          relationship_type=RelationshipType.FRIEND)


@pytest.fixture
def holiday_input():
    return ValidatedInput(budget=150.0, occasion=Occasion.HOLIDAY, recipient_id="RCP-001",
                          relationship_type=RelationshipType.FAMILY)


class TestBasicRanking:
    def test_rank_returns_result(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        assert result.success is True
        assert isinstance(result, RankingResult)
        assert len(result.ranked_products) <= 5

    def test_rank_orders_by_score(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        scores = [p.total_score for p in result.ranked_products]
        assert scores == sorted(scores, reverse=True)

    def test_rank_assigns_ranks(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        ranks = [p.rank for p in result.ranked_products]
        assert ranks == [1, 2, 3, 4, 5]

    def test_top_n_limits_results(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input, top_n=3)
        assert len(result.ranked_products) == 3

    def test_empty_products_returns_empty(self, music_lover_profile, birthday_input):
        result = ProductRanker().rank([], music_lover_profile, birthday_input)
        assert result.success is True
        assert len(result.ranked_products) == 0


class TestWishlistMatching:
    def test_wishlist_match_scores_high(self, sample_products, fitness_profile, birthday_input):
        result = ProductRanker().rank(sample_products, fitness_profile, birthday_input)
        yoga_mat = next(p for p in result.ranked_products if "Yoga" in p.product.name)
        assert yoga_mat.score_breakdown["wishlist"] > 0.5

    def test_wishlist_match_boosts_ranking(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        assert "Record" in result.ranked_products[0].product.name

    def test_high_priority_wishlist_boosted(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        record_player = next(p for p in result.ranked_products if "Record" in p.product.name)
        assert record_player.score_breakdown["wishlist"] >= 0.8


class TestInterestMatching:
    def test_interest_overlap_increases_score(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        earbuds = next(p for p in result.ranked_products if "Earbuds" in p.product.name)
        assert earbuds.score_breakdown["interest"] > 0

    def test_aesthetic_match_contributes(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        record = next(p for p in result.ranked_products if "Record" in p.product.name)
        assert MatchType.AESTHETIC_MATCH in record.match_types

    def test_no_interests_gets_neutral_score(self, sample_products, empty_profile, birthday_input):
        result = ProductRanker().rank(sample_products, empty_profile, birthday_input)
        for product in result.ranked_products:
            assert 0.2 <= product.score_breakdown["interest"] <= 0.4


class TestScoringComponents:
    def test_popularity_score_normalized(self, sample_products, empty_profile, birthday_input):
        result = ProductRanker().rank(sample_products, empty_profile, birthday_input)
        for product in result.ranked_products:
            assert 0 <= product.score_breakdown["popularity"] <= 1

    def test_delivery_fast_scores_high(self, sample_products, empty_profile, birthday_input):
        result = ProductRanker().rank(sample_products, empty_profile, birthday_input)
        earbuds = next(p for p in result.ranked_products if "Earbuds" in p.product.name)
        assert earbuds.score_breakdown["delivery"] == 1.0

    def test_delivery_slow_scores_low(self, sample_products, empty_profile, birthday_input):
        result = ProductRanker().rank(sample_products, empty_profile, birthday_input)
        coffee = next(p for p in result.ranked_products if "Coffee" in p.product.name)
        assert coffee.score_breakdown["delivery"] < 0.8

    def test_price_sweet_spot_scores_high(self, sample_products, empty_profile, birthday_input):
        result = ProductRanker().rank(sample_products, empty_profile, birthday_input)
        earbuds = next(p for p in result.ranked_products if "Earbuds" in p.product.name)
        assert earbuds.score_breakdown["price"] == 1.0

    def test_price_too_cheap_scores_medium(self, sample_products, empty_profile, holiday_input):
        result = ProductRanker().rank(sample_products, empty_profile, holiday_input)
        cookbook = next(p for p in result.ranked_products if "Cooking" in p.product.name)
        assert cookbook.score_breakdown["price"] == 0.5


class TestWeightConfiguration:
    def test_custom_weights_applied(self, sample_products, music_lover_profile, birthday_input):
        custom_weights = {"wishlist": 0.80, "interest": 0.10, "popularity": 0.05, "delivery": 0.025, "price": 0.025}
        result = ProductRanker(weights=custom_weights).rank(sample_products, music_lover_profile, birthday_input)
        assert "Record" in result.ranked_products[0].product.name

    def test_weights_normalize_to_one(self):
        unnormalized = {"wishlist": 2.0, "interest": 1.0, "popularity": 0.5, "delivery": 0.25, "price": 0.25}
        ranker = ProductRanker(weights=unnormalized)
        assert abs(sum(ranker.weights.values()) - 1.0) < 0.01


class TestMatchDetails:
    def test_match_types_populated(self, sample_products, music_lover_profile, birthday_input):
        result = ProductRanker().rank(sample_products, music_lover_profile, birthday_input)
        for product in result.ranked_products:
            assert len(product.match_types) > 0

    def test_general_match_for_no_specific_match(self, sample_products, empty_profile, birthday_input):
        result = ProductRanker().rank(sample_products, empty_profile, birthday_input)
        general_count = sum(1 for p in result.ranked_products if MatchType.GENERAL in p.match_types)
        assert general_count >= 1


class TestRankingExplanation:
    def test_explanation_for_wishlist_match(self, sample_products, music_lover_profile, birthday_input):
        ranker = ProductRanker()
        result = ranker.rank(sample_products, music_lover_profile, birthday_input)
        record = next(p for p in result.ranked_products if "Record" in p.product.name)
        explanation = ranker.get_ranking_explanation(record)
        assert "wishlist" in explanation.lower()

    def test_explanation_never_empty(self, sample_products, empty_profile, birthday_input):
        ranker = ProductRanker()
        result = ranker.rank(sample_products, empty_profile, birthday_input)
        for product in result.ranked_products:
            assert len(ranker.get_ranking_explanation(product)) > 0


class TestConvenienceFunction:
    def test_rank_products_works(self, sample_products, music_lover_profile, birthday_input):
        result = rank_products(sample_products, music_lover_profile, birthday_input)
        assert result.success is True
        assert len(result.ranked_products) > 0

    def test_rank_products_with_top_n(self, sample_products, music_lover_profile, birthday_input):
        result = rank_products(sample_products, music_lover_profile, birthday_input, top_n=3)
        assert len(result.ranked_products) == 3


class TestEdgeCases:
    def test_single_product(self, music_lover_profile, birthday_input):
        single = [NormalizedProduct(
            product_id="SINGLE", name="Single Item", price=50.0, category="misc", subcategory="other",
            retailer="test", url="http://test.com", stock_status=StockStatus.IN_STOCK, stock_quantity=10,
            delivery_days=3, popularity_score=50, interest_tags=[], aesthetic_tags=[],
            age_restriction=None, age_appropriate=True, regions=["US"]
        )]
        result = rank_products(single, music_lover_profile, birthday_input)
        assert len(result.ranked_products) == 1
        assert result.ranked_products[0].rank == 1

    def test_zero_budget_handled(self, sample_products, empty_profile):
        zero_budget = ValidatedInput(budget=0.0, occasion=Occasion.BIRTHDAY, recipient_id="RCP-001",
                                     relationship_type=RelationshipType.FRIEND)
        result = rank_products(sample_products, empty_profile, zero_budget)
        assert result.success is True

    def test_score_capped_at_one(self, sample_products, music_lover_profile, birthday_input):
        result = rank_products(sample_products, music_lover_profile, birthday_input)
        for product in result.ranked_products:
            assert product.total_score <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
