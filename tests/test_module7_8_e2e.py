"""
Test Suite for Module 7 (Analytics) and Module 8 (End-to-End Pipeline)
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.analytics import (
    AnalyticsDashboard, get_dashboard, reset_dashboard,
    RequestMetrics, AggregateMetrics
)
from modules.pipeline import GiftMatchPipeline, recommend_gifts, PipelineResult


# ============== Module 7: Analytics Tests ==============

class TestAnalyticsDashboard:
    """Test analytics dashboard functionality."""
    
    def setup_method(self):
        """Reset dashboard before each test."""
        reset_dashboard()
    
    def test_record_request(self):
        """Recording a request creates metrics."""
        dashboard = get_dashboard()
        metrics = dashboard.record_request(
            request_id="TEST-001",
            duration_ms=150.0,
            modules_invoked=["InputValidator", "ProfileRetriever"],
            rules_triggered=["R-PRIV-01"],
            products_considered=20,
            products_filtered=5,
            products_recommended=3,
            success=True
        )
        
        assert isinstance(metrics, RequestMetrics)
        assert metrics.request_id == "TEST-001"
        assert metrics.success is True
    
    def test_aggregate_metrics(self):
        """Aggregates calculate correctly."""
        dashboard = get_dashboard()
        
        # Record multiple requests
        for i in range(5):
            dashboard.record_request(
                request_id=f"TEST-{i}",
                duration_ms=100.0 + i * 10,
                modules_invoked=["M1", "M2"],
                rules_triggered=["R-PRIV-01"],
                products_considered=20,
                products_filtered=5,
                products_recommended=3,
                success=i < 4  # 4 success, 1 failure
            )
        
        agg = dashboard.get_aggregate_metrics()
        
        assert agg.total_requests == 5
        assert agg.successful_requests == 4
        assert agg.failed_requests == 1
    
    def test_rule_compliance_tracking(self):
        """Rules are tracked correctly."""
        dashboard = get_dashboard()
        
        dashboard.record_request(
            request_id="TEST-001",
            duration_ms=100.0,
            modules_invoked=["M1"],
            rules_triggered=["R-PRIV-01", "R-ETH-02"],
            products_considered=10,
            products_filtered=2,
            products_recommended=3,
            success=True
        )
        
        compliance = dashboard.check_rule_compliance()
        
        assert "R-PRIV-01" in compliance
        assert compliance["R-PRIV-01"]["triggers"] == 1
    
    def test_performance_summary(self):
        """Performance summary calculates correctly."""
        dashboard = get_dashboard()
        
        # Fast request
        dashboard.record_request(
            request_id="FAST",
            duration_ms=500.0,
            modules_invoked=["M1"],
            rules_triggered=[],
            products_considered=10,
            products_filtered=2,
            products_recommended=3,
            success=True
        )
        
        # Slow request
        dashboard.record_request(
            request_id="SLOW",
            duration_ms=3000.0,
            modules_invoked=["M1"],
            rules_triggered=[],
            products_considered=10,
            products_filtered=2,
            products_recommended=3,
            success=True
        )
        
        perf = dashboard.get_performance_summary()
        
        assert perf["requests_meeting_target"] == 1  # Only fast one
        assert perf["target_ms"] == 2000
    
    def test_generate_report(self):
        """Full report generates correctly."""
        dashboard = get_dashboard()
        
        dashboard.record_request(
            request_id="TEST-001",
            duration_ms=100.0,
            modules_invoked=["M1", "M2"],
            rules_triggered=["R-PRIV-01"],
            products_considered=20,
            products_filtered=5,
            products_recommended=3,
            success=True
        )
        
        report = dashboard.generate_report()
        
        assert "generated_at" in report
        assert "summary" in report
        assert "performance" in report
        assert "filtering" in report
        assert "rule_compliance" in report
    
    def test_filter_analysis(self):
        """Filter analysis works correctly."""
        dashboard = get_dashboard()
        
        dashboard.record_request(
            request_id="TEST-001",
            duration_ms=100.0,
            modules_invoked=["M1"],
            rules_triggered=[],
            products_considered=50,
            products_filtered=30,
            products_recommended=5,
            success=True
        )
        
        analysis = dashboard.get_filter_analysis()
        
        assert analysis["total_products_considered"] == 50
        assert analysis["total_products_filtered"] == 30
        assert analysis["overall_filter_rate"] == 0.6
    
    def test_error_summary(self):
        """Error summary tracks failures."""
        dashboard = get_dashboard()
        
        dashboard.record_request(
            request_id="FAIL-001",
            duration_ms=100.0,
            modules_invoked=["M1"],
            rules_triggered=[],
            products_considered=0,
            products_filtered=0,
            products_recommended=0,
            success=False,
            error_message="Validation failed"
        )
        
        errors = dashboard.get_error_summary()
        
        assert errors["total_errors"] == 1
        assert "Validation failed" in errors["error_breakdown"]
    
    def test_singleton_dashboard(self):
        """get_dashboard returns same instance."""
        d1 = get_dashboard()
        d2 = get_dashboard()
        
        assert d1 is d2
    
    def test_clear_history(self):
        """Clear history removes all records."""
        dashboard = get_dashboard()
        
        dashboard.record_request(
            request_id="TEST-001",
            duration_ms=100.0,
            modules_invoked=["M1"],
            rules_triggered=[],
            products_considered=10,
            products_filtered=2,
            products_recommended=3,
            success=True
        )
        
        dashboard.clear_history()
        
        assert len(dashboard.request_history) == 0


# ============== Module 8: End-to-End Pipeline Tests ==============

class TestGiftMatchPipeline:
    """Test end-to-end pipeline."""
    
    def setup_method(self):
        """Reset analytics before each test."""
        reset_dashboard()
    
    def test_successful_recommendation(self):
        """Pipeline generates recommendations for valid request."""
        result = recommend_gifts(
            recipient_id="user_123",
            occasion="birthday",
            budget=100.0
        )
        
        assert isinstance(result, PipelineResult)
        assert result.success is True
        assert result.output is not None
        assert len(result.output.recommendations) > 0
    
    def test_pipeline_assigns_request_id(self):
        """Each request gets unique ID."""
        result1 = recommend_gifts("user_123", "birthday", 100.0)
        result2 = recommend_gifts("user_123", "birthday", 100.0)
        
        assert result1.request_id != result2.request_id
    
    def test_pipeline_tracks_duration(self):
        """Duration is tracked."""
        result = recommend_gifts("user_123", "birthday", 100.0)
        
        assert result.duration_ms > 0
    
    def test_pipeline_completes_all_stages(self):
        """Successful request completes all 7 stages."""
        result = recommend_gifts("user_123", "birthday", 100.0)
        
        assert result.stages_completed == 7
    
    def test_invalid_budget_fails_validation(self):
        """Invalid budget fails at validation stage."""
        result = recommend_gifts("user_123", "birthday", -50.0)
        
        assert result.success is False
        assert result.stages_completed == 0
        assert "Validation" in result.error_message or "budget" in result.error_message.lower()
    
    def test_invalid_occasion_fails(self):
        """Invalid occasion fails validation."""
        result = recommend_gifts("user_123", "invalid_occasion", 100.0)
        
        assert result.success is False
    
    def test_minor_gets_age_appropriate_gifts(self):
        """Minor recipient gets age-appropriate recommendations."""
        result = recommend_gifts(
            recipient_id="user_789",  # Emma is a minor
            occasion="birthday",
            budget=200.0
        )
        
        assert result.success is True
        # Check no age-restricted items
        for rec in result.output.recommendations:
            assert "wine" not in rec.product_name.lower()
            assert "whiskey" not in rec.product_name.lower()
            assert "cigar" not in rec.product_name.lower()
    
    def test_adult_can_get_all_items(self):
        """Adult recipient can receive all appropriate items."""
        result = recommend_gifts(
            recipient_id="user_123",  # Alice is an adult
            occasion="birthday",
            budget=200.0
        )
        
        assert result.success is True
        assert len(result.output.recommendations) > 0
    
    def test_pipeline_records_analytics(self):
        """Pipeline records to analytics dashboard."""
        reset_dashboard()
        dashboard = get_dashboard()
        
        recommend_gifts("user_123", "birthday", 100.0)
        
        assert len(dashboard.request_history) == 1
    
    def test_output_has_rationales(self):
        """R-UX-01: All recommendations have rationales."""
        result = recommend_gifts("user_123", "birthday", 100.0)
        
        for rec in result.output.recommendations:
            assert rec.rationale is not None
            assert len(rec.rationale) > 10
    
    def test_different_occasions_work(self):
        """Multiple occasion types work."""
        occasions = ["birthday", "wedding", "holiday", "graduation"]
        
        for occasion in occasions:
            result = recommend_gifts("user_123", occasion, 100.0)
            assert result.success is True, f"Failed for {occasion}"
    
    def test_low_budget_still_finds_options(self):
        """Low budget still returns some options."""
        result = recommend_gifts("user_123", "birthday", 30.0)
        
        assert result.success is True
        assert len(result.output.recommendations) > 0
    
    def test_high_budget_works(self):
        """High budget works correctly."""
        result = recommend_gifts("user_123", "wedding", 500.0)
        
        assert result.success is True


class TestPipelineRuleCompliance:
    """Test rule compliance across the pipeline."""
    
    def setup_method(self):
        reset_dashboard()
    
    def test_r_priv_01_pii_protected(self):
        """R-PRIV-01: No PII in output."""
        result = recommend_gifts("user_123", "birthday", 100.0)
        
        assert result.success is True
        # Check output doesn't contain email/phone
        output_str = str(result.output)
        assert "@" not in output_str or "amazon.com" in output_str  # URLs OK
        assert "555-" not in output_str
    
    def test_r_eth_02_minor_protection(self):
        """R-ETH-02: Minors protected from restricted items."""
        result = recommend_gifts("user_789", "birthday", 200.0)
        
        assert result.success is True
        
        for rec in result.output.recommendations:
            name_lower = rec.product_name.lower()
            assert "alcohol" not in name_lower
            assert "wine" not in name_lower
            assert "whiskey" not in name_lower
            assert "cigar" not in name_lower
    
    def test_r_ux_01_friendly_rationales(self):
        """R-UX-01: Rationales are user-friendly."""
        result = recommend_gifts("user_123", "birthday", 100.0)
        
        for rec in result.output.recommendations:
            # Should be a sentence (capital letter, period)
            assert rec.rationale[0].isupper()
            assert rec.rationale.endswith(".")
    
    def test_r_data_03_budget_validated(self):
        """R-DATA-03: Budget properly validated."""
        # Negative budget
        result = recommend_gifts("user_123", "birthday", -100.0)
        assert result.success is False
        
        # Zero budget
        result = recommend_gifts("user_123", "birthday", 0.0)
        assert result.success is False
    
    def test_rules_tracked_in_analytics(self):
        """Rules are tracked in analytics."""
        reset_dashboard()
        dashboard = get_dashboard()
        
        recommend_gifts("user_789", "birthday", 100.0)
        
        metrics = dashboard.get_aggregate_metrics()
        
        # Should have triggered multiple rules
        assert "R-PRIV-01" in metrics.rules_trigger_counts
        assert "R-ETH-02" in metrics.rules_trigger_counts  # Minor protection


class TestPipelineEdgeCases:
    """Test edge cases in the pipeline."""
    
    def setup_method(self):
        reset_dashboard()
    
    def test_unknown_recipient_handled_gracefully(self):
        """Unknown recipient fails gracefully with clear error."""
        result = recommend_gifts("UNKNOWN-USER-123", "birthday", 100.0)
        
        # Should fail gracefully with clear message
        assert result.success is False
        assert "profile" in result.error_message.lower()
    
    def test_very_low_budget(self):
        """Very low budget handled gracefully."""
        result = recommend_gifts("user_123", "birthday", 10.0)
        
        # May succeed with limited options or fail gracefully
        assert isinstance(result, PipelineResult)
    
    def test_top_n_parameter(self):
        """top_n parameter limits recommendations."""
        pipeline = GiftMatchPipeline()
        result = pipeline.recommend(
            recipient_id="user_123",
            occasion="birthday",
            budget=100.0,
            top_n=3
        )
        
        assert result.success is True
        assert len(result.output.recommendations) <= 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
