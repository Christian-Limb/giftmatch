"""
GiftMatch Trace Logger Module
Logs all system actions, rule checks, and test outcomes.
Location: /logs/giftmatch_trace.md
"""

import os
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class LogStatus(Enum):
    PASS = "✅ PASS"
    FAIL = "❌ FAIL"
    INFO = "ℹ️ INFO"
    WARN = "⚠️ WARN"


class TraceLogger:
    """Centralized trace logging for GiftMatch system."""
    
    def __init__(self, log_path: str = None):
        if log_path is None:
            # Default to project logs directory
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            log_path = os.path.join(base_dir, "logs", "giftmatch_trace.md")
        
        self.log_path = log_path
        self._ensure_log_file()
    
    def _ensure_log_file(self):
        """Create log file with header if it doesn't exist."""
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        
        if not os.path.exists(self.log_path):
            with open(self.log_path, 'w') as f:
                f.write("# GiftMatch Trace Log\n\n")
                f.write("This file records all prompts, responses, rule applications, and test outcomes.\n\n")
                f.write("---\n\n")
    
    def log(
        self,
        module: str,
        action: str,
        status: LogStatus,
        input_data: Optional[Dict[str, Any]] = None,
        output_data: Optional[Dict[str, Any]] = None,
        rules_triggered: Optional[list] = None,
        details: Optional[str] = None
    ):
        """
        Log an entry to the trace file.
        
        Args:
            module: Name of the module (e.g., "InputValidation")
            action: Description of the action performed
            status: LogStatus enum value (PASS, FAIL, INFO, WARN)
            input_data: Input received (will be sanitized for PII)
            output_data: Output returned
            rules_triggered: List of rule IDs that were checked/applied
            details: Additional details or error messages
        """
        timestamp = datetime.now().isoformat()
        
        entry = f"## [{timestamp}] {module}\n\n"
        entry += f"**Action:** {action}\n\n"
        entry += f"**Status:** {status.value}\n\n"
        
        if input_data:
            # Sanitize PII before logging
            sanitized_input = self._sanitize_for_logging(input_data)
            entry += f"**Input:** `{sanitized_input}`\n\n"
        
        if output_data:
            sanitized_output = self._sanitize_for_logging(output_data)
            entry += f"**Output:** `{sanitized_output}`\n\n"
        
        if rules_triggered:
            entry += f"**Rules Triggered:** {', '.join(rules_triggered)}\n\n"
        
        if details:
            entry += f"**Details:** {details}\n\n"
        
        entry += "---\n\n"
        
        with open(self.log_path, 'a') as f:
            f.write(entry)
    
    def _sanitize_for_logging(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize data to prevent PII exposure in logs.
        Implements R-PRIV-01.
        """
        if not isinstance(data, dict):
            return data
        
        sanitized = {}
        pii_fields = {'email', 'address', 'phone', 'full_name', 'ssn', 'credit_card'}
        
        for key, value in data.items():
            if key.lower() in pii_fields:
                sanitized[key] = "[REDACTED]"
            elif isinstance(value, dict):
                sanitized[key] = self._sanitize_for_logging(value)
            else:
                sanitized[key] = value
        
        return sanitized
    
    def log_test_result(
        self,
        test_name: str,
        test_type: str,
        passed: bool,
        details: str = ""
    ):
        """Log a test result specifically."""
        status = LogStatus.PASS if passed else LogStatus.FAIL
        self.log(
            module="TestSuite",
            action=f"{test_type}: {test_name}",
            status=status,
            details=details
        )


# Global logger instance
_logger = None


def get_logger() -> TraceLogger:
    """Get or create the global trace logger instance."""
    global _logger
    if _logger is None:
        _logger = TraceLogger()
    return _logger
