"""
Test Suite for Module 6: Output Formatting
Tests user-friendly recommendation formatting and R-UX-01 compliance.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.output_formatter import (
    OutputFormatter, format_recommendations, RecommendationOutput,
    FormattedRecommendation, ConfidenceLevel
)
from modules.product_ranker import ScoredProduct, RankingResult, MatchType
from modules.inventory_manager import NormalizedProduct, StockStatus
from modules.input_validator import Occasion


@pytest.fixture
def sample_scored_products():
    """Create sample scored products for testing."""
    products = [
        NormalizedProduct(
            product_id="PROD-001", name="Vintage Record Player", price=149.99,
            category="tech", subcategory="audio", retailer="amazon", url="https://amazon.com/record",
            stock_status=StockStatus.IN_STOCK, stock_quantity=15, delivery_days=2, popularity_score=92,
            interest_tags=["music", "vinyl"], aesthetic_tags=["vintage", "classic"],
            age_restriction=None, age_appropriate=True, regions=["US"]
        ),
        NormalizedProduct(
            product_id="PROD-002", name="Yoga Mat Premium", price=65.00,
            category="sports", subcategory="yoga", retailer="target", url="https://target.com/yoga",
            stock_status=StockStatus.IN_STOCK, stock_quantity=100, delivery_days=3, popularity_score=85,
            interest_tags=["yoga", "fitness"], aesthetic_tags=["natural", "calm"],
            age_restriction=None, age_appropriate=True, regions=["US"]
        ),
        NormalizedProduct(
            product_id="PROD-003", name="Artisan Coffee Set", price=45.00,
            category="kitchen", subcategory="brewing", retailer="etsy", url="https://etsy.com/coffee",
            stock_status=StockStatus.IN_STOCK, stock_quantity=20, delivery_days=7, popularity_score=78,
            interest_tags=["coffee", "artisan"], aesthetic_tags=["rustic", "cozy"],
            age_restriction=None, age_appropriate=True, regions=["US"]
        ),
    ]
    
    scored = [
        ScoredProduct(
            product=products[0], total_score=0.85, rank=1,
            score_breakdown={"wishlist": 1.0, "interest": 0.8, "popularity": 0.92, "delivery": 1.0, "price": 0.8},
            match_types=[MatchType.WISHLIST_EXACT, MatchType.INTEREST_MATCH],
            match_details=["Matches wishlist item", "Matches interests: music, vinyl"]
        ),
        ScoredProduct(
            product=products[1], total_score=0.72, rank=2,
            score_breakdown={"wishlist": 0.0, "interest": 0.7, "popularity": 0.85, "delivery": 0.8, "price": 0.9},
            match_types=[MatchType.INTEREST_MATCH, MatchType.OCCASION_MATCH],
            match_details=["Matches interests: yoga, fitness", "Great for birthday"]
        ),
        ScoredProduct(
            product=products[2], total_score=0.55, rank=3,
            score_breakdown={"wishlist": 0.0, "interest": 0.3, "popularity": 0.78, "delivery": 0.5, "price": 0.7},
            match_types=[MatchType.GENERAL],
            match_details=[]
        ),
    ]
    return scored


@pytest.fixture
def ranking_result(sample_scored_products):
    """Create a ranking result."""
    return RankingResult(
        success=True,
        ranked_products=sample_scored_products,
        total_scored=10,
        top_n=3,
        scoring_weights={"wishlist": 0.4, "interest": 0.25, "popularity": 0.15, "delivery": 0.1, "price": 0.1}
    )


@pytest.fixture
def empty_ranking_result():
    """Create an empty ranking result."""
    return RankingResult(success=True, ranked_products=[], total_scored=0, top_n=5)


class TestBasicFormatting:
    """Test basic formatting functionality."""
    
    def test_format_returns_output(self, ranking_result):
        """Formatting returns a valid output."""
        formatter = OutputFormatter()
        output = formatter.format(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert isinstance(output, RecommendationOutput)
        assert output.success is True
    
    def test_format_correct_count(self, ranking_result):
        """Formatted output has correct recommendation count."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert len(output.recommendations) == 3
    
    def test_format_preserves_rank(self, ranking_result):
        """Recommendations preserve rank order."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        ranks = [r.rank for r in output.recommendations]
        assert ranks == [1, 2, 3]
    
    def test_format_includes_product_name(self, ranking_result):
        """Recommendations include product names."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert output.recommendations[0].product_name == "Vintage Record Player"
    
    def test_format_empty_result(self, empty_ranking_result):
        """Empty ranking result handled gracefully."""
        output = format_recommendations(empty_ranking_result, Occasion.BIRTHDAY, 100.0)
        
        assert output.success is False
        assert len(output.recommendations) == 0
        assert output.fallback_message is not None


class TestRationaleGeneration:
    """Test R-UX-01: User-friendly rationale generation."""
    
    def test_wishlist_rationale(self, ranking_result):
        """Wishlist match generates appropriate rationale."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # First item has wishlist match
        rationale = output.recommendations[0].rationale
        assert "wishlist" in rationale.lower()
    
    def test_interest_rationale(self, ranking_result):
        """Interest match generates appropriate rationale."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Second item has interest match
        rationale = output.recommendations[1].rationale
        assert "interest" in rationale.lower() or "yoga" in rationale.lower()
    
    def test_rationale_ends_with_period(self, ranking_result):
        """All rationales end with a period."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        for rec in output.recommendations:
            assert rec.rationale.endswith(".")
    
    def test_rationale_is_sentence(self, ranking_result):
        """Rationales are proper sentences starting with capital."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        for rec in output.recommendations:
            assert rec.rationale[0].isupper()
    
    def test_general_match_has_rationale(self, ranking_result):
        """General match still gets a rationale."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Third item is GENERAL match
        rationale = output.recommendations[2].rationale
        assert len(rationale) > 10


class TestPriceFormatting:
    """Test price display formatting."""
    
    def test_price_includes_dollar_sign(self, ranking_result):
        """Prices include dollar sign."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert output.recommendations[0].price.startswith("$")
    
    def test_price_two_decimals(self, ranking_result):
        """Prices with cents show two decimals."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Record player is $149.99
        assert output.recommendations[0].price == "$149.99"
    
    def test_whole_price_no_decimals(self, ranking_result):
        """Whole dollar prices don't show decimals."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Yoga mat is $65.00
        assert output.recommendations[1].price == "$65"
    
    def test_budget_formatted(self, ranking_result):
        """Budget is formatted for display."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert output.budget_display == "$150"


class TestDeliveryFormatting:
    """Test delivery estimate formatting."""
    
    def test_fast_delivery_message(self, ranking_result):
        """Fast delivery (1-2 days) gets appropriate message."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Record player has 2-day delivery
        delivery = output.recommendations[0].delivery_estimate
        assert "1-2 days" in delivery
    
    def test_medium_delivery_message(self, ranking_result):
        """Medium delivery (3-5 days) shows days."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Yoga mat has 3-day delivery
        delivery = output.recommendations[1].delivery_estimate
        assert "3 days" in delivery
    
    def test_slow_delivery_message(self, ranking_result):
        """Slower delivery shows appropriate estimate."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Coffee set has 7-day delivery
        delivery = output.recommendations[2].delivery_estimate
        assert "week" in delivery.lower() or "7" in delivery


class TestConfidenceLevels:
    """Test confidence level calculation."""
    
    def test_high_confidence_for_wishlist_match(self, ranking_result):
        """Wishlist match with high score gets high confidence."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # First item: wishlist match + high score
        assert output.recommendations[0].confidence == ConfidenceLevel.HIGH
    
    def test_medium_confidence_for_interest_match(self, ranking_result):
        """Interest match gets medium confidence."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Second item: interest match, score 0.72
        assert output.recommendations[1].confidence in [ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM]
    
    def test_lower_confidence_for_general(self, ranking_result):
        """General match may get lower confidence."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        # Third item: general match, score 0.55
        assert output.recommendations[2].confidence in [ConfidenceLevel.MEDIUM, ConfidenceLevel.LOW]


class TestHighlights:
    """Test match highlight generation."""
    
    def test_wishlist_highlight(self, ranking_result):
        """Wishlist match gets highlight."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        highlights = output.recommendations[0].match_highlights
        assert any("wishlist" in h.lower() for h in highlights)
    
    def test_interest_highlight(self, ranking_result):
        """Interest match gets highlight."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        highlights = output.recommendations[1].match_highlights
        assert any("interest" in h.lower() for h in highlights)
    
    def test_highlights_limited(self, ranking_result):
        """Highlights are limited to 4."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        for rec in output.recommendations:
            assert len(rec.match_highlights) <= 4


class TestRetailerFormatting:
    """Test retailer name formatting."""
    
    def test_amazon_capitalized(self, ranking_result):
        """Amazon is properly capitalized."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert output.recommendations[0].retailer == "Amazon"
    
    def test_target_capitalized(self, ranking_result):
        """Target is properly capitalized."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert output.recommendations[1].retailer == "Target"
    
    def test_etsy_capitalized(self, ranking_result):
        """Etsy is properly capitalized."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert output.recommendations[2].retailer == "Etsy"


class TestSummaryGeneration:
    """Test summary text generation."""
    
    def test_summary_includes_occasion(self, ranking_result):
        """Summary mentions the occasion."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0, "Alex")
        
        assert "birthday" in output.summary.lower()
    
    def test_summary_includes_recipient(self, ranking_result):
        """Summary mentions the recipient."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0, "Alex")
        
        assert "Alex" in output.summary
    
    def test_summary_mentions_wishlist_match(self, ranking_result):
        """Summary notes wishlist matches when present."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert "wishlist" in output.summary.lower()
    
    def test_summary_includes_count(self, ranking_result):
        """Summary includes recommendation count."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert "3" in output.summary


class TestFallbackHandling:
    """Test fallback message handling."""
    
    def test_fallback_message_when_applied(self, ranking_result):
        """Fallback message included when fallback was applied."""
        output = format_recommendations(
            ranking_result, Occasion.BIRTHDAY, 150.0, fallback_applied=True
        )
        
        assert output.fallback_message is not None
        assert "expanded" in output.fallback_message.lower()
    
    def test_no_fallback_message_normally(self, ranking_result):
        """No fallback message when not applied."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert output.fallback_message is None
    
    def test_empty_result_has_fallback(self, empty_ranking_result):
        """Empty results have helpful fallback message."""
        output = format_recommendations(empty_ranking_result, Occasion.BIRTHDAY, 100.0)
        
        assert output.fallback_message is not None
        assert len(output.fallback_message) > 20


class TestOccasionHandling:
    """Test different occasion formatting."""
    
    @pytest.mark.parametrize("occasion,expected_text", [
        (Occasion.BIRTHDAY, "birthday"),
        (Occasion.WEDDING, "wedding"),
        (Occasion.GRADUATION, "graduation"),
        (Occasion.HOLIDAY, "holiday"),
        (Occasion.VALENTINES, "valentine"),
        (Occasion.MOTHERS_DAY, "mother"),
        (Occasion.FATHERS_DAY, "father"),
    ])
    def test_occasion_in_summary(self, ranking_result, occasion, expected_text):
        """Each occasion type appears in summary."""
        output = format_recommendations(ranking_result, occasion, 150.0)
        
        assert expected_text in output.summary.lower()


class TestDictionaryConversion:
    """Test conversion to dictionary for JSON."""
    
    def test_to_dict_success(self, ranking_result):
        """to_dict returns valid dictionary."""
        formatter = OutputFormatter()
        output = formatter.format(ranking_result, Occasion.BIRTHDAY, 150.0)
        result = formatter.to_dict(output)
        
        assert isinstance(result, dict)
        assert "success" in result
        assert "recommendations" in result
    
    def test_to_dict_recommendations_list(self, ranking_result):
        """Recommendations converted to list of dicts."""
        formatter = OutputFormatter()
        output = formatter.format(ranking_result, Occasion.BIRTHDAY, 150.0)
        result = formatter.to_dict(output)
        
        assert isinstance(result["recommendations"], list)
        assert len(result["recommendations"]) == 3
    
    def test_to_dict_recommendation_fields(self, ranking_result):
        """Each recommendation has expected fields."""
        formatter = OutputFormatter()
        output = formatter.format(ranking_result, Occasion.BIRTHDAY, 150.0)
        result = formatter.to_dict(output)
        
        rec = result["recommendations"][0]
        expected_fields = ["rank", "name", "price", "retailer", "url", 
                          "rationale", "highlights", "delivery", "confidence"]
        for field in expected_fields:
            assert field in rec


class TestConvenienceFunction:
    """Test format_recommendations convenience function."""
    
    def test_convenience_function_works(self, ranking_result):
        """Convenience function returns valid output."""
        output = format_recommendations(ranking_result, Occasion.BIRTHDAY, 150.0)
        
        assert isinstance(output, RecommendationOutput)
        assert output.success is True
    
    def test_convenience_accepts_all_params(self, ranking_result):
        """Convenience function accepts all parameters."""
        output = format_recommendations(
            ranking_result, 
            Occasion.WEDDING, 
            200.0,
            recipient_name="Jamie",
            fallback_applied=True
        )
        
        assert "Jamie" in output.summary
        assert output.fallback_message is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
