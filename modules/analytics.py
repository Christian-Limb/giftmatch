"""
GiftMatch Module 7: Analytics & Logging
Aggregates trace logs and provides analytics for monitoring.

Features:
- Log aggregation and analysis
- Request metrics
- Rule trigger tracking
- Performance monitoring
- Error tracking
"""

import sys
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.trace_logger import TraceLogger, get_logger, LogStatus


@dataclass
class RequestMetrics:
    """Metrics for a single recommendation request."""
    request_id: str
    timestamp: datetime
    duration_ms: float
    modules_invoked: List[str]
    rules_triggered: List[str]
    products_considered: int
    products_filtered: int
    products_recommended: int
    success: bool
    error_message: Optional[str] = None


@dataclass
class AggregateMetrics:
    """Aggregated metrics across multiple requests."""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    avg_duration_ms: float = 0.0
    avg_products_considered: float = 0.0
    avg_products_recommended: float = 0.0
    rules_trigger_counts: Dict[str, int] = field(default_factory=dict)
    module_invocation_counts: Dict[str, int] = field(default_factory=dict)
    error_counts: Dict[str, int] = field(default_factory=dict)
    filter_reason_counts: Dict[str, int] = field(default_factory=dict)


class AnalyticsDashboard:
    """
    Analytics dashboard for GiftMatch system.
    
    Aggregates logs and provides insights into:
    - System performance
    - Rule compliance
    - Filtering patterns
    - Error rates
    """
    
    # Critical rules to track
    TRACKED_RULES = [
        "R-PRIV-01",  # PII protection
        "R-DATA-03",  # Budget validation
        "R-PERF-01",  # Performance target
        "R-ETH-02",   # Age restrictions
        "R-UX-01",    # User-friendly rationales
    ]
    
    def __init__(self):
        self.logger = get_logger()
        self.request_history: List[RequestMetrics] = []
    
    def record_request(
        self,
        request_id: str,
        duration_ms: float,
        modules_invoked: List[str],
        rules_triggered: List[str],
        products_considered: int,
        products_filtered: int,
        products_recommended: int,
        success: bool,
        error_message: Optional[str] = None
    ) -> RequestMetrics:
        """Record metrics for a completed request."""
        metrics = RequestMetrics(
            request_id=request_id,
            timestamp=datetime.now(),
            duration_ms=duration_ms,
            modules_invoked=modules_invoked,
            rules_triggered=rules_triggered,
            products_considered=products_considered,
            products_filtered=products_filtered,
            products_recommended=products_recommended,
            success=success,
            error_message=error_message
        )
        
        self.request_history.append(metrics)
        
        self.logger.log(
            module="Analytics",
            action="Request recorded",
            status=LogStatus.INFO,
            input_data={
                "request_id": request_id,
                "duration_ms": duration_ms,
                "success": success
            }
        )
        
        return metrics
    
    def get_aggregate_metrics(
        self,
        last_n_requests: Optional[int] = None
    ) -> AggregateMetrics:
        """Get aggregated metrics across requests."""
        history = self.request_history
        if last_n_requests:
            history = history[-last_n_requests:]
        
        if not history:
            return AggregateMetrics()
        
        # Calculate aggregates
        total = len(history)
        successful = sum(1 for r in history if r.success)
        failed = total - successful
        
        durations = [r.duration_ms for r in history]
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        considered = [r.products_considered for r in history]
        avg_considered = sum(considered) / len(considered) if considered else 0
        
        recommended = [r.products_recommended for r in history]
        avg_recommended = sum(recommended) / len(recommended) if recommended else 0
        
        # Count rule triggers
        rules_counter = Counter()
        for r in history:
            rules_counter.update(r.rules_triggered)
        
        # Count module invocations
        module_counter = Counter()
        for r in history:
            module_counter.update(r.modules_invoked)
        
        # Count errors
        error_counter = Counter()
        for r in history:
            if r.error_message:
                error_counter[r.error_message] += 1
        
        return AggregateMetrics(
            total_requests=total,
            successful_requests=successful,
            failed_requests=failed,
            avg_duration_ms=round(avg_duration, 2),
            avg_products_considered=round(avg_considered, 2),
            avg_products_recommended=round(avg_recommended, 2),
            rules_trigger_counts=dict(rules_counter),
            module_invocation_counts=dict(module_counter),
            error_counts=dict(error_counter)
        )
    
    def check_rule_compliance(self) -> Dict[str, Any]:
        """Check compliance with tracked rules."""
        compliance = {}
        
        for rule in self.TRACKED_RULES:
            trigger_count = sum(
                1 for r in self.request_history 
                if rule in r.rules_triggered
            )
            compliance[rule] = {
                "triggers": trigger_count,
                "compliance_rate": 1.0 if trigger_count > 0 else 0.0,
                "description": self._get_rule_description(rule)
            }
        
        return compliance
    
    def _get_rule_description(self, rule: str) -> str:
        """Get human-readable rule description."""
        descriptions = {
            "R-PRIV-01": "PII protection - sensitive data never exposed",
            "R-DATA-03": "Budget validation - positive numeric values required",
            "R-PERF-01": "Performance target - responses under 2 seconds",
            "R-ETH-02": "Age restrictions - minors blocked from restricted items",
            "R-UX-01": "User experience - friendly rationales provided",
        }
        return descriptions.get(rule, "Unknown rule")
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        metrics = self.get_aggregate_metrics()
        
        # Check if we're meeting R-PERF-01 (< 2000ms)
        perf_target_ms = 2000
        requests_under_target = sum(
            1 for r in self.request_history 
            if r.duration_ms < perf_target_ms
        )
        total = len(self.request_history) or 1
        
        return {
            "avg_response_time_ms": metrics.avg_duration_ms,
            "target_ms": perf_target_ms,
            "requests_meeting_target": requests_under_target,
            "performance_rate": round(requests_under_target / total, 4),
            "rule": "R-PERF-01"
        }
    
    def get_filter_analysis(self) -> Dict[str, Any]:
        """Analyze filtering patterns."""
        if not self.request_history:
            return {"message": "No data available"}
        
        total_considered = sum(r.products_considered for r in self.request_history)
        total_filtered = sum(r.products_filtered for r in self.request_history)
        total_recommended = sum(r.products_recommended for r in self.request_history)
        
        return {
            "total_products_considered": total_considered,
            "total_products_filtered": total_filtered,
            "total_products_recommended": total_recommended,
            "overall_filter_rate": round(total_filtered / max(total_considered, 1), 4),
            "avg_recommendations_per_request": round(
                total_recommended / len(self.request_history), 2
            )
        }
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get summary of errors."""
        metrics = self.get_aggregate_metrics()
        
        return {
            "total_errors": metrics.failed_requests,
            "error_rate": round(
                metrics.failed_requests / max(metrics.total_requests, 1), 4
            ),
            "error_breakdown": metrics.error_counts
        }
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive analytics report."""
        return {
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_requests": len(self.request_history),
                "success_rate": round(
                    sum(1 for r in self.request_history if r.success) / 
                    max(len(self.request_history), 1), 4
                )
            },
            "performance": self.get_performance_summary(),
            "filtering": self.get_filter_analysis(),
            "errors": self.get_error_summary(),
            "rule_compliance": self.check_rule_compliance(),
            "aggregate_metrics": {
                "avg_duration_ms": self.get_aggregate_metrics().avg_duration_ms,
                "avg_products_considered": self.get_aggregate_metrics().avg_products_considered,
                "avg_products_recommended": self.get_aggregate_metrics().avg_products_recommended,
            }
        }
    
    def clear_history(self):
        """Clear request history."""
        self.request_history.clear()


# Singleton instance
_dashboard: Optional[AnalyticsDashboard] = None


def get_dashboard() -> AnalyticsDashboard:
    """Get the global analytics dashboard instance."""
    global _dashboard
    if _dashboard is None:
        _dashboard = AnalyticsDashboard()
    return _dashboard


def reset_dashboard():
    """Reset the global dashboard (for testing)."""
    global _dashboard
    _dashboard = None
