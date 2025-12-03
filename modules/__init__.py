"""
GiftMatch Modules Package
"""

from .trace_logger import TraceLogger, get_logger, LogStatus
from .input_validator import (
    InputValidator,
    validate_input,
    ValidationResult,
    ValidatedInput,
    ValidationError,
    Occasion,
    RelationshipType
)
from .profile_retriever import (
    RecipientProfileRetriever,
    retrieve_profile,
    ProfileRetrievalResult,
    SafeRecipientProfile,
    ProfileStatus,
    WishlistItem,
    LifeEvent,
    GiftPreferences
)
from .inventory_manager import (
    InventoryManager,
    fetch_inventory,
    get_product,
    InventoryResult,
    NormalizedProduct,
    StockStatus,
    InventoryCache
)
from .product_filter import (
    ProductFilter,
    filter_products,
    FilterResult,
    FilteredProduct,
    FilterReason
)
from .product_ranker import (
    ProductRanker,
    rank_products,
    RankingResult,
    ScoredProduct,
    MatchType
)
from .output_formatter import (
    OutputFormatter,
    format_recommendations,
    RecommendationOutput,
    FormattedRecommendation,
    ConfidenceLevel
)
from .analytics import (
    AnalyticsDashboard,
    get_dashboard,
    reset_dashboard,
    RequestMetrics,
    AggregateMetrics
)
from .pipeline import (
    GiftMatchPipeline,
    recommend_gifts,
    PipelineResult
)

__all__ = [
    # Trace Logger
    'TraceLogger',
    'get_logger',
    'LogStatus',
    # Input Validator (Module 1)
    'InputValidator',
    'validate_input',
    'ValidationResult',
    'ValidatedInput',
    'ValidationError',
    'Occasion',
    'RelationshipType',
    # Profile Retriever (Module 2)
    'RecipientProfileRetriever',
    'retrieve_profile',
    'ProfileRetrievalResult',
    'SafeRecipientProfile',
    'ProfileStatus',
    'WishlistItem',
    'LifeEvent',
    'GiftPreferences',
    # Inventory Manager (Module 3)
    'InventoryManager',
    'fetch_inventory',
    'get_product',
    'InventoryResult',
    'NormalizedProduct',
    'StockStatus',
    'InventoryCache',
    # Product Filter (Module 4)
    'ProductFilter',
    'filter_products',
    'FilterResult',
    'FilteredProduct',
    'FilterReason',
    # Product Ranker (Module 5)
    'ProductRanker',
    'rank_products',
    'RankingResult',
    'ScoredProduct',
    'MatchType',
    # Output Formatter (Module 6)
    'OutputFormatter',
    'format_recommendations',
    'RecommendationOutput',
    'FormattedRecommendation',
    'ConfidenceLevel',
    # Analytics (Module 7)
    'AnalyticsDashboard',
    'get_dashboard',
    'reset_dashboard',
    'RequestMetrics',
    'AggregateMetrics',
    # Pipeline (Module 8)
    'GiftMatchPipeline',
    'recommend_gifts',
    'PipelineResult',
]
