"""
GiftMatch Module 6: Output Formatting
Transforms ranked products into user-friendly recommendations.

Features:
- R-UX-01: User-friendly rationales
- Confidence levels (high/medium/low)
- Price and delivery formatting
- Match explanations
- Fallback messaging
"""

import sys
import os
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.trace_logger import get_logger, LogStatus
from modules.product_ranker import ScoredProduct, RankingResult, MatchType
from modules.input_validator import Occasion


class ConfidenceLevel(Enum):
    """Confidence in recommendation quality."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class FormattedRecommendation:
    """A single formatted recommendation."""
    rank: int
    product_name: str
    price: str
    retailer: str
    url: str
    rationale: str  # R-UX-01: User-friendly explanation
    match_highlights: List[str]
    delivery_estimate: str
    confidence: ConfidenceLevel
    score: float
    category: str


@dataclass 
class RecommendationOutput:
    """Complete formatted output for the user."""
    success: bool
    recommendations: List[FormattedRecommendation] = field(default_factory=list)
    summary: str = ""
    occasion: str = ""
    budget_display: str = ""
    total_options_considered: int = 0
    fallback_message: Optional[str] = None
    has_wishlist_matches: bool = False
    has_interest_matches: bool = False


class OutputFormatter:
    """
    Formats ranking results into user-friendly recommendations.
    
    Implements R-UX-01: All recommendations include clear,
    friendly rationales explaining why items were suggested.
    """
    
    # Occasion-specific messaging
    OCCASION_INTROS = {
        Occasion.BIRTHDAY: "Perfect birthday gift ideas",
        Occasion.WEDDING: "Elegant wedding gift suggestions",
        Occasion.GRADUATION: "Celebratory graduation gifts",
        Occasion.HOLIDAY: "Thoughtful holiday presents",
        Occasion.BABY_SHOWER: "Sweet baby shower gifts",
        Occasion.HOUSEWARMING: "Welcoming housewarming gifts",
        Occasion.ANNIVERSARY: "Romantic anniversary gifts",
        Occasion.RETIREMENT: "Meaningful retirement presents",
        Occasion.JUST_BECAUSE: "Thoughtful surprise gifts",
        Occasion.THANK_YOU: "Heartfelt thank-you gifts",
        Occasion.GET_WELL: "Comforting get-well gifts",
        Occasion.VALENTINES: "Romantic Valentine's gifts",
        Occasion.MOTHERS_DAY: "Special Mother's Day gifts",
        Occasion.FATHERS_DAY: "Great Father's Day gifts",
    }
    
    # Match type to friendly descriptions
    MATCH_DESCRIPTIONS = {
        MatchType.WISHLIST_EXACT: "On their wishlist!",
        MatchType.WISHLIST_SIMILAR: "Similar to wishlist items",
        MatchType.INTEREST_MATCH: "Matches their interests",
        MatchType.AESTHETIC_MATCH: "Fits their style",
        MatchType.CATEGORY_PREFERRED: "From a preferred category",
        MatchType.OCCASION_MATCH: "Perfect for the occasion",
        MatchType.GENERAL: "Great choice",
    }
    
    def __init__(self):
        self.logger = get_logger()
    
    def format(
        self,
        ranking_result: RankingResult,
        occasion: Occasion,
        budget: float,
        recipient_name: str = "them",
        fallback_applied: bool = False
    ) -> RecommendationOutput:
        """
        Format ranking results into user-friendly output.
        
        Args:
            ranking_result: Results from the ranker
            occasion: Gift occasion
            budget: User's budget
            recipient_name: Display name for recipient
            fallback_applied: Whether fallback logic was used
            
        Returns:
            RecommendationOutput with formatted recommendations
        """
        self.logger.log(
            module="OutputFormatter",
            action="Formatting recommendations",
            status=LogStatus.INFO,
            input_data={
                "product_count": len(ranking_result.ranked_products),
                "occasion": occasion.value,
                "budget": budget
            }
        )
        
        if not ranking_result.ranked_products:
            return self._create_empty_output(occasion, budget)
        
        # Format each recommendation
        formatted = []
        has_wishlist = False
        has_interest = False
        
        for scored in ranking_result.ranked_products:
            rec = self._format_single(scored, occasion)
            formatted.append(rec)
            
            # Track match types
            if MatchType.WISHLIST_EXACT in scored.match_types:
                has_wishlist = True
            if MatchType.INTEREST_MATCH in scored.match_types:
                has_interest = True
        
        # Generate summary
        summary = self._generate_summary(
            formatted, occasion, recipient_name, has_wishlist, has_interest
        )
        
        # Fallback message if needed
        fallback_msg = None
        if fallback_applied:
            fallback_msg = (
                "We expanded our search to find more options. "
                "These recommendations may not match all preferences exactly."
            )
        
        output = RecommendationOutput(
            success=True,
            recommendations=formatted,
            summary=summary,
            occasion=occasion.value,
            budget_display=self._format_budget(budget),
            total_options_considered=ranking_result.total_scored,
            fallback_message=fallback_msg,
            has_wishlist_matches=has_wishlist,
            has_interest_matches=has_interest
        )
        
        self.logger.log(
            module="OutputFormatter",
            action="Formatting complete",
            status=LogStatus.PASS,
            output_data={
                "recommendations_count": len(formatted),
                "has_wishlist_matches": has_wishlist,
                "has_interest_matches": has_interest
            },
            rules_triggered=["R-UX-01"]
        )
        
        return output
    
    def _format_single(
        self,
        scored: ScoredProduct,
        occasion: Occasion
    ) -> FormattedRecommendation:
        """Format a single scored product into a recommendation."""
        product = scored.product
        
        # Generate rationale (R-UX-01)
        rationale = self._generate_rationale(scored, occasion)
        
        # Get match highlights
        highlights = self._get_highlights(scored)
        
        # Determine confidence
        confidence = self._calculate_confidence(scored)
        
        # Format delivery
        delivery = self._format_delivery(product.delivery_days)
        
        return FormattedRecommendation(
            rank=scored.rank,
            product_name=product.name,
            price=self._format_price(product.price),
            retailer=self._format_retailer(product.retailer),
            url=product.url,
            rationale=rationale,
            match_highlights=highlights,
            delivery_estimate=delivery,
            confidence=confidence,
            score=scored.total_score,
            category=product.category
        )
    
    def _generate_rationale(
        self,
        scored: ScoredProduct,
        occasion: Occasion
    ) -> str:
        """
        Generate user-friendly rationale for recommendation.
        This implements R-UX-01.
        """
        parts = []
        
        # Primary match reason
        if MatchType.WISHLIST_EXACT in scored.match_types:
            parts.append("This is on their wishlist")
        elif MatchType.WISHLIST_SIMILAR in scored.match_types:
            parts.append("This is similar to items on their wishlist")
        elif MatchType.INTEREST_MATCH in scored.match_types:
            # Use match details if available
            if scored.match_details:
                for detail in scored.match_details:
                    if "interest" in detail.lower():
                        parts.append(detail)
                        break
            if not parts:
                parts.append("This matches their interests")
        elif MatchType.AESTHETIC_MATCH in scored.match_types:
            parts.append("This fits their personal style")
        elif MatchType.CATEGORY_PREFERRED in scored.match_types:
            parts.append(f"They enjoy {scored.product.category} items")
        
        # Occasion relevance
        if MatchType.OCCASION_MATCH in scored.match_types:
            occasion_text = occasion.value.replace("_", " ")
            parts.append(f"perfect for a {occasion_text}")
        
        # Quality indicators
        if scored.score_breakdown.get("popularity", 0) > 0.8:
            parts.append("highly rated by customers")
        
        if scored.score_breakdown.get("delivery", 0) >= 1.0:
            parts.append("with fast delivery available")
        
        # Construct sentence
        if not parts:
            return "A great gift choice within your budget."
        
        rationale = parts[0].capitalize()
        if len(parts) > 1:
            rationale += ", " + ", ".join(parts[1:])
        rationale += "."
        
        return rationale
    
    def _get_highlights(self, scored: ScoredProduct) -> List[str]:
        """Get highlight tags for the recommendation."""
        highlights = []
        
        for match_type in scored.match_types:
            if match_type in self.MATCH_DESCRIPTIONS:
                desc = self.MATCH_DESCRIPTIONS[match_type]
                if desc not in highlights:
                    highlights.append(desc)
        
        # Add quality highlights
        if scored.score_breakdown.get("popularity", 0) > 0.85:
            highlights.append("Bestseller")
        
        if scored.score_breakdown.get("delivery", 0) >= 1.0:
            highlights.append("Fast shipping")
        
        return highlights[:4]  # Limit to 4 highlights
    
    def _calculate_confidence(self, scored: ScoredProduct) -> ConfidenceLevel:
        """Calculate confidence level based on score and match types."""
        score = scored.total_score
        
        # High confidence: score > 0.7 AND has specific match
        if score > 0.7 and (
            MatchType.WISHLIST_EXACT in scored.match_types or
            MatchType.WISHLIST_SIMILAR in scored.match_types or
            MatchType.INTEREST_MATCH in scored.match_types
        ):
            return ConfidenceLevel.HIGH
        
        # Medium confidence: score > 0.5 OR has some match
        if score > 0.5 or len([m for m in scored.match_types if m != MatchType.GENERAL]) > 0:
            return ConfidenceLevel.MEDIUM
        
        return ConfidenceLevel.LOW
    
    def _format_price(self, price: float) -> str:
        """Format price for display."""
        if price == int(price):
            return f"${int(price)}"
        return f"${price:.2f}"
    
    def _format_budget(self, budget: float) -> str:
        """Format budget for display."""
        if budget == int(budget):
            return f"${int(budget)}"
        return f"${budget:.2f}"
    
    def _format_retailer(self, retailer: str) -> str:
        """Format retailer name for display."""
        retailer_names = {
            "amazon": "Amazon",
            "target": "Target",
            "etsy": "Etsy",
        }
        return retailer_names.get(retailer.lower(), retailer.title())
    
    def _format_delivery(self, days: Optional[int]) -> str:
        """Format delivery estimate for display."""
        if days is None:
            return "Delivery time varies"
        if days <= 2:
            return "Arrives in 1-2 days"
        if days <= 5:
            return f"Arrives in {days} days"
        if days <= 7:
            return "Arrives in about a week"
        return f"Arrives in {days} days"
    
    def _generate_summary(
        self,
        recommendations: List[FormattedRecommendation],
        occasion: Occasion,
        recipient_name: str,
        has_wishlist: bool,
        has_interest: bool
    ) -> str:
        """Generate summary text for the recommendations."""
        intro = self.OCCASION_INTROS.get(
            occasion, 
            "Gift recommendations"
        )
        
        count = len(recommendations)
        
        if has_wishlist:
            quality = "including wishlist matches"
        elif has_interest:
            quality = "matching their interests"
        else:
            quality = "carefully selected"
        
        return f"{intro} for {recipient_name}: {count} options {quality}."
    
    def _create_empty_output(
        self,
        occasion: Occasion,
        budget: float
    ) -> RecommendationOutput:
        """Create output when no recommendations available."""
        return RecommendationOutput(
            success=False,
            recommendations=[],
            summary="We couldn't find gifts matching your criteria.",
            occasion=occasion.value,
            budget_display=self._format_budget(budget),
            total_options_considered=0,
            fallback_message=(
                "Try adjusting your budget or exploring different categories. "
                "We're here to help find the perfect gift!"
            )
        )
    
    def to_dict(self, output: RecommendationOutput) -> Dict[str, Any]:
        """Convert output to dictionary for JSON serialization."""
        return {
            "success": output.success,
            "summary": output.summary,
            "occasion": output.occasion,
            "budget": output.budget_display,
            "total_considered": output.total_options_considered,
            "fallback_message": output.fallback_message,
            "has_wishlist_matches": output.has_wishlist_matches,
            "has_interest_matches": output.has_interest_matches,
            "recommendations": [
                {
                    "rank": rec.rank,
                    "name": rec.product_name,
                    "price": rec.price,
                    "retailer": rec.retailer,
                    "url": rec.url,
                    "rationale": rec.rationale,
                    "highlights": rec.match_highlights,
                    "delivery": rec.delivery_estimate,
                    "confidence": rec.confidence.value,
                    "category": rec.category,
                }
                for rec in output.recommendations
            ]
        }


def format_recommendations(
    ranking_result: RankingResult,
    occasion: Occasion,
    budget: float,
    recipient_name: str = "them",
    fallback_applied: bool = False
) -> RecommendationOutput:
    """
    Convenience function to format recommendations.
    
    Args:
        ranking_result: Results from product ranker
        occasion: Gift occasion
        budget: User's budget
        recipient_name: Display name for recipient
        fallback_applied: Whether fallback was used
        
    Returns:
        Formatted recommendation output
    """
    formatter = OutputFormatter()
    return formatter.format(
        ranking_result, occasion, budget, recipient_name, fallback_applied
    )
