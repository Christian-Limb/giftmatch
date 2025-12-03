"""
GiftMatch Module 1: Input Parsing & Validation
Validates all gift-giver inputs according to spec requirements.

Critical Rules Enforced:
- R-DATA-03: Budget must be positive numeric value; reject/sanitize malformed inputs
"""

import re
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import dataclass, field
from enum import Enum

from .trace_logger import get_logger, LogStatus


class Occasion(Enum):
    """Valid occasion types for gift recommendations."""
    BIRTHDAY = "birthday"
    WEDDING = "wedding"
    GRADUATION = "graduation"
    HOLIDAY = "holiday"
    BABY_SHOWER = "baby_shower"
    HOUSEWARMING = "housewarming"
    ANNIVERSARY = "anniversary"
    JUST_BECAUSE = "just_because"
    RETIREMENT = "retirement"
    THANK_YOU = "thank_you"
    GET_WELL = "get_well"
    VALENTINES = "valentines"
    MOTHERS_DAY = "mothers_day"
    FATHERS_DAY = "fathers_day"


class RelationshipType(Enum):
    """Optional relationship categories."""
    FAMILY = "family"
    FRIEND = "friend"
    COLLEAGUE = "colleague"
    PARTNER = "partner"
    ACQUAINTANCE = "acquaintance"
    CHILD = "child"
    PARENT = "parent"
    SIBLING = "sibling"
    OTHER = "other"


@dataclass
class ValidationError:
    """Represents a validation error for a specific field."""
    field: str
    message: str
    code: str


@dataclass
class ValidatedInput:
    """Successfully validated input data."""
    recipient_id: str
    occasion: Occasion
    budget: float
    relationship_type: Optional[RelationshipType] = None
    location: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of input validation."""
    success: bool
    data: Optional[ValidatedInput] = None
    errors: List[ValidationError] = field(default_factory=list)


class InputValidator:
    """
    Validates gift-giver input according to GiftMatch specifications.
    
    Required fields:
        - recipient_id: Non-empty string identifier
        - occasion: Must be a valid Occasion enum value
        - budget: Positive numeric value
    
    Optional fields:
        - relationship_type: Valid RelationshipType enum value
        - location: String for regional filtering
        - notes: Additional context (sanitized)
    """
    
    # Patterns for detecting potentially malicious input
    SQL_INJECTION_PATTERNS = [
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|ALTER|CREATE|TRUNCATE)\b)",
        r"(--|;|\/\*|\*\/)",
        r"(\bOR\b.*=.*)",
        r"(\bAND\b.*=.*)",
        r"(\'.*\bOR\b.*\')",
    ]
    
    XSS_PATTERNS = [
        r"<script[^>]*>",
        r"javascript:",
        r"on\w+\s*=",
        r"<iframe",
        r"<object",
    ]
    
    # Budget constraints
    MIN_BUDGET = 0.01
    MAX_BUDGET = 100000.00  # Reasonable upper limit
    
    def __init__(self):
        self.logger = get_logger()
    
    def validate(self, input_data: Dict[str, Any]) -> ValidationResult:
        """
        Validate all input fields.
        
        Args:
            input_data: Dictionary containing gift-giver input
            
        Returns:
            ValidationResult with success status and validated data or errors
        """
        errors = []
        
        # Log the validation attempt
        self.logger.log(
            module="InputValidation",
            action="Validating input data",
            status=LogStatus.INFO,
            input_data=input_data,
            rules_triggered=["R-DATA-03"]
        )
        
        # Check for malicious content first
        malicious_check = self._check_malicious_content(input_data)
        if malicious_check:
            errors.append(malicious_check)
            self._log_failure(input_data, errors)
            return ValidationResult(success=False, errors=errors)
        
        # Validate required fields
        recipient_id_result = self._validate_recipient_id(input_data.get("recipient_id"))
        if recipient_id_result:
            errors.append(recipient_id_result)
        
        occasion_result, occasion_value = self._validate_occasion(input_data.get("occasion"))
        if occasion_result:
            errors.append(occasion_result)
        
        budget_result, budget_value = self._validate_budget(input_data.get("budget"))
        if budget_result:
            errors.append(budget_result)
        
        # Validate optional fields
        relationship_result, relationship_value = self._validate_relationship_type(
            input_data.get("relationship_type")
        )
        if relationship_result:
            errors.append(relationship_result)
        
        location_result, location_value = self._validate_location(input_data.get("location"))
        if location_result:
            errors.append(location_result)
        
        notes_result, notes_value = self._validate_notes(input_data.get("notes"))
        if notes_result:
            errors.append(notes_result)
        
        # Return result
        if errors:
            self._log_failure(input_data, errors)
            return ValidationResult(success=False, errors=errors)
        
        validated_data = ValidatedInput(
            recipient_id=input_data.get("recipient_id").strip(),
            occasion=occasion_value,
            budget=budget_value,
            relationship_type=relationship_value,
            location=location_value,
            notes=notes_value
        )
        
        self._log_success(validated_data)
        return ValidationResult(success=True, data=validated_data)
    
    def _check_malicious_content(self, input_data: Dict[str, Any]) -> Optional[ValidationError]:
        """Check all string fields for SQL injection or XSS attempts."""
        for key, value in input_data.items():
            if not isinstance(value, str):
                continue
            
            # Check SQL injection patterns
            for pattern in self.SQL_INJECTION_PATTERNS:
                if re.search(pattern, value, re.IGNORECASE):
                    self.logger.log(
                        module="InputValidation",
                        action="Malicious content detected",
                        status=LogStatus.FAIL,
                        details=f"SQL injection pattern detected in field: {key}",
                        rules_triggered=["R-DATA-03"]
                    )
                    return ValidationError(
                        field=key,
                        message="Invalid characters detected. Please use only standard text.",
                        code="MALICIOUS_INPUT"
                    )
            
            # Check XSS patterns
            for pattern in self.XSS_PATTERNS:
                if re.search(pattern, value, re.IGNORECASE):
                    self.logger.log(
                        module="InputValidation",
                        action="Malicious content detected",
                        status=LogStatus.FAIL,
                        details=f"XSS pattern detected in field: {key}",
                        rules_triggered=["R-DATA-03"]
                    )
                    return ValidationError(
                        field=key,
                        message="Invalid characters detected. Please use only standard text.",
                        code="MALICIOUS_INPUT"
                    )
        
        return None
    
    def _validate_recipient_id(self, recipient_id: Any) -> Optional[ValidationError]:
        """Validate recipient_id is a non-empty string."""
        if recipient_id is None:
            return ValidationError(
                field="recipient_id",
                message="Recipient ID is required.",
                code="MISSING_REQUIRED_FIELD"
            )
        
        if not isinstance(recipient_id, str):
            return ValidationError(
                field="recipient_id",
                message="Recipient ID must be a text value.",
                code="INVALID_TYPE"
            )
        
        if not recipient_id.strip():
            return ValidationError(
                field="recipient_id",
                message="Recipient ID cannot be empty.",
                code="EMPTY_VALUE"
            )
        
        # Check for reasonable length
        if len(recipient_id) > 100:
            return ValidationError(
                field="recipient_id",
                message="Recipient ID is too long (maximum 100 characters).",
                code="VALUE_TOO_LONG"
            )
        
        return None
    
    def _validate_occasion(self, occasion: Any) -> Tuple[Optional[ValidationError], Optional[Occasion]]:
        """Validate occasion is a valid enum value."""
        if occasion is None:
            return (
                ValidationError(
                    field="occasion",
                    message="Occasion is required.",
                    code="MISSING_REQUIRED_FIELD"
                ),
                None
            )
        
        if not isinstance(occasion, str):
            return (
                ValidationError(
                    field="occasion",
                    message="Occasion must be a text value.",
                    code="INVALID_TYPE"
                ),
                None
            )
        
        # Try to match occasion
        occasion_lower = occasion.lower().strip().replace(" ", "_")
        
        for occ in Occasion:
            if occ.value == occasion_lower:
                return (None, occ)
        
        valid_occasions = [o.value for o in Occasion]
        return (
            ValidationError(
                field="occasion",
                message=f"Invalid occasion. Valid options are: {', '.join(valid_occasions)}",
                code="INVALID_VALUE"
            ),
            None
        )
    
    def _validate_budget(self, budget: Any) -> Tuple[Optional[ValidationError], Optional[float]]:
        """
        Validate budget is a positive numeric value.
        Implements R-DATA-03.
        """
        if budget is None:
            return (
                ValidationError(
                    field="budget",
                    message="Budget is required.",
                    code="MISSING_REQUIRED_FIELD"
                ),
                None
            )
        
        # Handle string inputs that might be valid numbers
        if isinstance(budget, str):
            # Remove currency symbols and commas
            cleaned = budget.replace("$", "").replace(",", "").replace(" ", "").strip()
            try:
                budget = float(cleaned)
            except ValueError:
                return (
                    ValidationError(
                        field="budget",
                        message="Budget must be a valid number (e.g., 50 or 50.00).",
                        code="INVALID_TYPE"
                    ),
                    None
                )
        
        # Check if it's a number
        if not isinstance(budget, (int, float)):
            return (
                ValidationError(
                    field="budget",
                    message="Budget must be a number.",
                    code="INVALID_TYPE"
                ),
                None
            )
        
        # Convert to float
        budget = float(budget)
        
        # Check for NaN or infinity
        if budget != budget or budget == float('inf') or budget == float('-inf'):
            return (
                ValidationError(
                    field="budget",
                    message="Budget must be a valid number.",
                    code="INVALID_VALUE"
                ),
                None
            )
        
        # Check positive value (R-DATA-03)
        if budget <= 0:
            return (
                ValidationError(
                    field="budget",
                    message="Budget must be a positive value greater than zero.",
                    code="NEGATIVE_OR_ZERO"
                ),
                None
            )
        
        # Check reasonable maximum
        if budget > self.MAX_BUDGET:
            return (
                ValidationError(
                    field="budget",
                    message=f"Budget cannot exceed ${self.MAX_BUDGET:,.2f}.",
                    code="VALUE_TOO_LARGE"
                ),
                None
            )
        
        # Round to 2 decimal places for currency
        return (None, round(budget, 2))
    
    def _validate_relationship_type(
        self, relationship: Any
    ) -> Tuple[Optional[ValidationError], Optional[RelationshipType]]:
        """Validate optional relationship_type field."""
        if relationship is None:
            return (None, None)
        
        if not isinstance(relationship, str):
            return (
                ValidationError(
                    field="relationship_type",
                    message="Relationship type must be a text value.",
                    code="INVALID_TYPE"
                ),
                None
            )
        
        relationship_lower = relationship.lower().strip().replace(" ", "_")
        
        for rel in RelationshipType:
            if rel.value == relationship_lower:
                return (None, rel)
        
        valid_relationships = [r.value for r in RelationshipType]
        return (
            ValidationError(
                field="relationship_type",
                message=f"Invalid relationship type. Valid options are: {', '.join(valid_relationships)}",
                code="INVALID_VALUE"
            ),
            None
        )
    
    def _validate_location(self, location: Any) -> Tuple[Optional[ValidationError], Optional[str]]:
        """Validate optional location field."""
        if location is None:
            return (None, None)
        
        if not isinstance(location, str):
            return (
                ValidationError(
                    field="location",
                    message="Location must be a text value.",
                    code="INVALID_TYPE"
                ),
                None
            )
        
        location = location.strip()
        
        if len(location) > 200:
            return (
                ValidationError(
                    field="location",
                    message="Location is too long (maximum 200 characters).",
                    code="VALUE_TOO_LONG"
                ),
                None
            )
        
        return (None, location if location else None)
    
    def _validate_notes(self, notes: Any) -> Tuple[Optional[ValidationError], Optional[str]]:
        """Validate and sanitize optional notes field."""
        if notes is None:
            return (None, None)
        
        if not isinstance(notes, str):
            return (
                ValidationError(
                    field="notes",
                    message="Notes must be a text value.",
                    code="INVALID_TYPE"
                ),
                None
            )
        
        notes = notes.strip()
        
        if len(notes) > 1000:
            return (
                ValidationError(
                    field="notes",
                    message="Notes are too long (maximum 1000 characters).",
                    code="VALUE_TOO_LONG"
                ),
                None
            )
        
        # Sanitize: remove any HTML tags
        notes = re.sub(r'<[^>]+>', '', notes)
        
        return (None, notes if notes else None)
    
    def _log_failure(self, input_data: Dict[str, Any], errors: List[ValidationError]):
        """Log validation failure."""
        error_messages = [f"{e.field}: {e.message}" for e in errors]
        self.logger.log(
            module="InputValidation",
            action="Validation failed",
            status=LogStatus.FAIL,
            input_data=input_data,
            output_data={"errors": [e.__dict__ for e in errors]},
            rules_triggered=["R-DATA-03"],
            details="; ".join(error_messages)
        )
    
    def _log_success(self, validated_data: ValidatedInput):
        """Log validation success."""
        self.logger.log(
            module="InputValidation",
            action="Validation successful",
            status=LogStatus.PASS,
            output_data={
                "recipient_id": validated_data.recipient_id,
                "occasion": validated_data.occasion.value,
                "budget": validated_data.budget,
                "relationship_type": validated_data.relationship_type.value if validated_data.relationship_type else None,
                "location": validated_data.location,
                "notes": validated_data.notes[:50] + "..." if validated_data.notes and len(validated_data.notes) > 50 else validated_data.notes
            },
            rules_triggered=["R-DATA-03"],
            details="All input fields validated successfully"
        )


def validate_input(input_data: Dict[str, Any]) -> ValidationResult:
    """
    Convenience function to validate input data.
    
    Args:
        input_data: Dictionary containing gift-giver input
        
    Returns:
        ValidationResult with success status and validated data or errors
    """
    validator = InputValidator()
    return validator.validate(input_data)
