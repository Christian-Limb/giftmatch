"""
GiftMatch Module 8: End-to-End Pipeline
Orchestrates the complete gift recommendation flow.

Pipeline stages:
1. Input Validation (Module 1)
2. Profile Retrieval (Module 2)
3. Inventory Fetch (Module 3)
4. Product Filtering (Module 4)
5. Ranking (Module 5)
6. Output Formatting (Module 6)
7. Analytics Recording (Module 7)
"""

import sys
import os
import time
import uuid
from typing import Optional, Dict, Any
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.trace_logger import get_logger, LogStatus
from modules.input_validator import InputValidator, ValidationResult, Occasion, RelationshipType
from modules.profile_retriever import RecipientProfileRetriever, ProfileRetrievalResult
from modules.inventory_manager import InventoryManager, InventoryResult
from modules.product_filter import ProductFilter, FilterResult
from modules.product_ranker import ProductRanker, RankingResult
from modules.output_formatter import OutputFormatter, RecommendationOutput
from modules.analytics import get_dashboard, AnalyticsDashboard


@dataclass
class PipelineResult:
    """Result of the complete recommendation pipeline."""
    success: bool
    request_id: str
    output: Optional[RecommendationOutput] = None
    error_message: Optional[str] = None
    duration_ms: float = 0.0
    stages_completed: int = 0


class GiftMatchPipeline:
    """
    End-to-end gift recommendation pipeline.
    
    Orchestrates all modules to produce recommendations
    while tracking analytics and ensuring rule compliance.
    """
    
    def __init__(self):
        self.logger = get_logger()
        self.validator = InputValidator()
        self.profile_retriever = RecipientProfileRetriever()
        self.inventory_manager = InventoryManager()
        self.filter = ProductFilter()
        self.ranker = ProductRanker()
        self.formatter = OutputFormatter()
        self.analytics = get_dashboard()
    
    def recommend(
        self,
        recipient_id: str,
        occasion: str,
        budget: float,
        relationship_type: Optional[str] = None,
        location: Optional[str] = None,
        notes: Optional[str] = None,
        top_n: int = 5
    ) -> PipelineResult:
        """
        Generate gift recommendations for a recipient.
        
        Args:
            recipient_id: ID of gift recipient
            occasion: Gift occasion (birthday, wedding, etc.)
            budget: Maximum budget
            relationship_type: Relationship to recipient
            location: Delivery location
            notes: Additional notes
            top_n: Number of recommendations to return
            
        Returns:
            PipelineResult with recommendations or error
        """
        request_id = str(uuid.uuid4())[:8]
        start_time = time.time()
        stages_completed = 0
        modules_invoked = []
        rules_triggered = []
        
        self.logger.log(
            module="Pipeline",
            action="Starting recommendation request",
            status=LogStatus.INFO,
            input_data={
                "request_id": request_id,
                "recipient_id": recipient_id,
                "occasion": occasion,
                "budget": budget
            }
        )
        
        try:
            # Stage 1: Input Validation
            modules_invoked.append("InputValidator")
            validation = self.validator.validate({
                "recipient_id": recipient_id,
                "occasion": occasion,
                "budget": budget,
                "relationship_type": relationship_type,
                "location": location,
                "notes": notes
            })
            
            if not validation.success:
                return self._create_error_result(
                    request_id, start_time, 
                    f"Validation failed: {validation.errors[0].message}",
                    stages_completed, modules_invoked, rules_triggered
                )
            
            stages_completed = 1
            rules_triggered.append("R-DATA-03")  # Budget validated
            
            # Stage 2: Profile Retrieval
            modules_invoked.append("ProfileRetriever")
            profile_result = self.profile_retriever.retrieve(validation.data.recipient_id)
            
            if not profile_result.success:
                return self._create_error_result(
                    request_id, start_time,
                    "Failed to retrieve recipient profile",
                    stages_completed, modules_invoked, rules_triggered
                )
            
            stages_completed = 2
            rules_triggered.append("R-PRIV-01")  # PII protected
            
            profile = profile_result.profile
            
            # Stage 3: Inventory Fetch
            modules_invoked.append("InventoryManager")
            inventory = self.inventory_manager.fetch_inventory()
            
            if not inventory.success or not inventory.products:
                return self._create_error_result(
                    request_id, start_time,
                    "No products available",
                    stages_completed, modules_invoked, rules_triggered
                )
            
            stages_completed = 3
            rules_triggered.append("R-PERF-01")  # Cached for performance
            products_considered = len(inventory.products)
            
            # Stage 4: Filtering
            modules_invoked.append("ProductFilter")
            filter_result = self.filter.filter(
                products=inventory.products,
                validated_input=validation.data,
                recipient_profile=profile
            )
            
            stages_completed = 4
            if profile.is_minor:
                rules_triggered.append("R-ETH-02")  # Age restrictions applied
            
            products_filtered = filter_result.total_before - filter_result.total_after
            
            # Check if we need fallback
            fallback_applied = filter_result.substitution_applied
            filtered_products = filter_result.products
            
            if not filtered_products:
                return self._create_error_result(
                    request_id, start_time,
                    "No products match the recipient's criteria",
                    stages_completed, modules_invoked, rules_triggered
                )
            
            # Stage 5: Ranking
            modules_invoked.append("ProductRanker")
            ranking_result = self.ranker.rank(
                products=filtered_products,
                recipient_profile=profile,
                validated_input=validation.data,
                top_n=top_n
            )
            
            stages_completed = 5
            products_recommended = len(ranking_result.ranked_products)
            
            # Stage 6: Output Formatting
            modules_invoked.append("OutputFormatter")
            output = self.formatter.format(
                ranking_result=ranking_result,
                occasion=validation.data.occasion,
                budget=validation.data.budget,
                recipient_name=profile.display_name,
                fallback_applied=fallback_applied
            )
            
            stages_completed = 6
            rules_triggered.append("R-UX-01")  # Friendly rationales
            
            # Stage 7: Record Analytics
            modules_invoked.append("Analytics")
            duration_ms = (time.time() - start_time) * 1000
            
            self.analytics.record_request(
                request_id=request_id,
                duration_ms=duration_ms,
                modules_invoked=modules_invoked,
                rules_triggered=rules_triggered,
                products_considered=products_considered,
                products_filtered=products_filtered,
                products_recommended=products_recommended,
                success=True
            )
            
            stages_completed = 7
            
            self.logger.log(
                module="Pipeline",
                action="Request completed successfully",
                status=LogStatus.PASS,
                output_data={
                    "request_id": request_id,
                    "recommendations": products_recommended,
                    "duration_ms": round(duration_ms, 2)
                },
                rules_triggered=rules_triggered
            )
            
            return PipelineResult(
                success=True,
                request_id=request_id,
                output=output,
                duration_ms=duration_ms,
                stages_completed=stages_completed
            )
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = str(e)
            
            self.logger.log(
                module="Pipeline",
                action="Request failed with exception",
                status=LogStatus.FAIL,
                output_data={
                    "request_id": request_id,
                    "error": error_msg,
                    "stages_completed": stages_completed
                }
            )
            
            # Record failed request
            self.analytics.record_request(
                request_id=request_id,
                duration_ms=duration_ms,
                modules_invoked=modules_invoked,
                rules_triggered=rules_triggered,
                products_considered=0,
                products_filtered=0,
                products_recommended=0,
                success=False,
                error_message=error_msg
            )
            
            return PipelineResult(
                success=False,
                request_id=request_id,
                error_message=error_msg,
                duration_ms=duration_ms,
                stages_completed=stages_completed
            )
    
    def _create_error_result(
        self,
        request_id: str,
        start_time: float,
        error_message: str,
        stages_completed: int,
        modules_invoked: list,
        rules_triggered: list
    ) -> PipelineResult:
        """Create an error result and record analytics."""
        duration_ms = (time.time() - start_time) * 1000
        
        self.logger.log(
            module="Pipeline",
            action="Request failed",
            status=LogStatus.FAIL,
            output_data={
                "request_id": request_id,
                "error": error_message,
                "stages_completed": stages_completed
            }
        )
        
        self.analytics.record_request(
            request_id=request_id,
            duration_ms=duration_ms,
            modules_invoked=modules_invoked,
            rules_triggered=rules_triggered,
            products_considered=0,
            products_filtered=0,
            products_recommended=0,
            success=False,
            error_message=error_message
        )
        
        return PipelineResult(
            success=False,
            request_id=request_id,
            error_message=error_message,
            duration_ms=duration_ms,
            stages_completed=stages_completed
        )


def recommend_gifts(
    recipient_id: str,
    occasion: str,
    budget: float,
    relationship_type: Optional[str] = None,
    top_n: int = 5
) -> PipelineResult:
    """
    Convenience function for gift recommendations.
    
    Args:
        recipient_id: ID of gift recipient
        occasion: Gift occasion
        budget: Maximum budget
        relationship_type: Relationship to recipient
        top_n: Number of recommendations
        
    Returns:
        PipelineResult with recommendations
    """
    pipeline = GiftMatchPipeline()
    return pipeline.recommend(
        recipient_id=recipient_id,
        occasion=occasion,
        budget=budget,
        relationship_type=relationship_type,
        top_n=top_n
    )


def recommend_gifts_dynamic(
    recipient_info: Dict[str, Any],
    occasion: str,
    budget_min: float = 0,
    budget_max: float = 100,
    top_n: int = 5
) -> PipelineResult:
    """
    Generate gift recommendations using dynamic recipient info.
    
    Args:
        recipient_info: Dict with name, age, gender, hobbies, etc.
        occasion: Gift occasion
        budget_min: Minimum budget
        budget_max: Maximum budget
        top_n: Number of recommendations
        
    Returns:
        PipelineResult with recommendations
    """
    from modules.profile_retriever import create_dynamic_profile, SafeRecipientProfile
    
    request_id = f"REQ-{uuid.uuid4().hex[:8].upper()}"
    start_time = time.time()
    logger = get_logger()
    
    # Create dynamic profile from inputs
    profile = create_dynamic_profile(recipient_info)
    
    # Determine if recipient is a minor based on age
    age_str = str(recipient_info.get('age', ''))
    is_minor = False
    if age_str.isdigit():
        age = int(age_str)
        is_minor = age < 18
        profile.is_minor = is_minor
        if age < 13:
            profile.age_range = "under-13"
        elif age < 18:
            profile.age_range = "13-17"
        elif age < 25:
            profile.age_range = "18-24"
        elif age < 35:
            profile.age_range = "25-34"
        elif age < 50:
            profile.age_range = "35-49"
        else:
            profile.age_range = "50+"
    
    # Parse hobbies into interests
    hobbies_str = recipient_info.get('hobbies', '')
    if hobbies_str:
        interests = [h.strip().lower() for h in hobbies_str.replace(',', ' ').split() if h.strip()]
        profile.interests = list(set(interests))  # Remove duplicates
    
    # Set preferred colors and food preferences as aesthetic tags
    colors = recipient_info.get('preferred_colors', [])
    food_prefs = recipient_info.get('food_preferences', [])
    profile.aesthetic_tags = colors + food_prefs
    
    logger.log(
        module="Pipeline",
        action="Dynamic recommendation started",
        status=LogStatus.INFO,
        input_data={
            "recipient_name": recipient_info.get('name', 'Unknown'),
            "occasion": occasion,
            "budget_range": f"${budget_min}-${budget_max}"
        }
    )
    
    # Initialize pipeline components
    inventory_manager = InventoryManager()
    filter_engine = ProductFilter()
    ranker = ProductRanker()
    formatter = OutputFormatter()
    analytics = get_dashboard()
    
    modules_invoked = ["DynamicProfileCreator"]
    rules_triggered = ["R-PRIV-01"]  # Privacy always applies
    
    if is_minor:
        rules_triggered.append("R-ETH-02")
    
    try:
        # Stage 3: Fetch Inventory
        inventory_result = inventory_manager.fetch_inventory()
        modules_invoked.append("InventoryManager")
        
        if not inventory_result.success:
            raise Exception("Failed to fetch inventory")
        
        # Stage 4: Filter Products
        # Create a simplified validated input for filtering
        from modules.input_validator import ValidatedInput, Occasion as OccasionEnum
        
        try:
            occasion_enum = OccasionEnum(occasion.upper())
        except ValueError:
            occasion_enum = OccasionEnum.BIRTHDAY
        
        validated_input = ValidatedInput(
            recipient_id=request_id,
            occasion=occasion_enum,
            budget=budget_max,
            relationship_type=None,
            location=recipient_info.get('location'),
            notes=None
        )
        
        # Apply shipping filter
        max_shipping = recipient_info.get('max_shipping_days', 14)
        filter_engine = ProductFilter(max_delivery_days=max_shipping)
        
        filter_result = filter_engine.filter(
            inventory_result.products,
            validated_input,
            profile,
            region=recipient_info.get('location', 'US')[:2].upper() if recipient_info.get('location') else 'US'
        )
        modules_invoked.append("ProductFilter")
        
        # Additional filter: budget minimum
        filtered_products = [p for p in filter_result.products if p.price >= budget_min]
        
        # Additional filter: minimum rating
        min_rating = recipient_info.get('min_rating', 0)
        if min_rating > 0:
            # Convert rating (0-5) to popularity score (0-100)
            min_popularity = min_rating * 20
            filtered_products = [p for p in filtered_products if p.popularity_score >= min_popularity]
        
        if not filtered_products:
            # Relax filters and try again
            filtered_products = filter_result.products[:20]  # Take top 20 from original
        
        # Stage 5: Rank Products
        ranking_result = ranker.rank(
            filtered_products,
            profile,
            validated_input,
            top_n=top_n
        )
        modules_invoked.append("ProductRanker")
        
        # Stage 6: Format Output
        recipient_name = recipient_info.get('name', 'your recipient')
        output = formatter.format(
            ranking_result,
            occasion_enum,
            budget_max,
            recipient_name=recipient_name,
            fallback_applied=len(filtered_products) < 5
        )
        modules_invoked.append("OutputFormatter")
        rules_triggered.append("R-UX-01")
        
        duration_ms = (time.time() - start_time) * 1000
        
        # Record analytics
        analytics.record_request(
            request_id=request_id,
            duration_ms=duration_ms,
            modules_invoked=modules_invoked,
            rules_triggered=rules_triggered,
            products_considered=len(inventory_result.products),
            products_filtered=len(inventory_result.products) - len(filtered_products),
            products_recommended=len(ranking_result.ranked_products),
            success=True
        )
        
        logger.log(
            module="Pipeline",
            action="Dynamic recommendation completed",
            status=LogStatus.PASS,
            output_data={
                "duration_ms": duration_ms,
                "recommendations": len(output.recommendations)
            }
        )
        
        return PipelineResult(
            success=True,
            request_id=request_id,
            output=output,
            duration_ms=duration_ms,
            stages_completed=6
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        error_message = str(e)
        
        analytics.record_request(
            request_id=request_id,
            duration_ms=duration_ms,
            modules_invoked=modules_invoked,
            rules_triggered=rules_triggered,
            products_considered=0,
            products_filtered=0,
            products_recommended=0,
            success=False,
            error_message=error_message
        )
        
        return PipelineResult(
            success=False,
            request_id=request_id,
            error_message=error_message,
            duration_ms=duration_ms,
            stages_completed=len(modules_invoked)
        )
