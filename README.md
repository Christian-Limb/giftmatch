# GiftMatch 🎁

AI-powered gift recommendation engine with 8 modules and 225 tests.

## Quick Start

```bash
# 1. Unzip the project
unzip giftmatch_complete.zip
cd giftmatch

# 2. (Optional) Install pytest for running tests
pip install pytest

# 3. Run the demo
python main.py

# 4. Or run interactive mode
python main.py --interactive
```

## Run Tests

```bash
# Run all tests (225 total)
pytest tests/ -v

# Run specific module tests
pytest tests/test_module1_input_validation.py -v
pytest tests/test_module5_ranking.py -v
pytest tests/test_module7_8_e2e.py -v
```

## Project Structure

```
giftmatch/
├── main.py                    # Demo entry point
├── requirements.txt           # Dependencies (just pytest)
├── modules/                   # Core application (8 modules)
│   ├── __init__.py
│   ├── input_validator.py     # Module 1: Input validation
│   ├── profile_retriever.py   # Module 2: Profile retrieval
│   ├── inventory_manager.py   # Module 3: Inventory ingestion
│   ├── product_filter.py      # Module 4: Product filtering
│   ├── product_ranker.py      # Module 5: Scoring & ranking
│   ├── output_formatter.py    # Module 6: User-friendly output
│   ├── analytics.py           # Module 7: Analytics dashboard
│   ├── pipeline.py            # Module 8: End-to-end pipeline
│   └── trace_logger.py        # Logging infrastructure
├── data/                      # Mock data
│   ├── __init__.py
│   ├── mock_profiles.py       # 6 user profiles
│   └── mock_inventory.py      # 32 products, 3 retailers
├── tests/                     # Test suite (225 tests)
│   ├── test_module1_*.py      # 30 tests
│   ├── test_module2_*.py      # 31 tests
│   ├── test_module3_*.py      # 36 tests
│   ├── test_module4_*.py      # 26 tests
│   ├── test_module5_*.py      # 27 tests
│   ├── test_module6_*.py      # 45 tests
│   └── test_module7_8_*.py    # 30 tests
└── logs/                      # Trace logs
```

## Usage Examples

### Python API

```python
from modules.pipeline import recommend_gifts

# Get recommendations
result = recommend_gifts(
    recipient_id="user_123",
    occasion="birthday",
    budget=100.0
)

if result.success:
    print(result.output.summary)
    for rec in result.output.recommendations:
        print(f"{rec.rank}. {rec.product_name} - {rec.price}")
        print(f"   {rec.rationale}")
```

### Available Recipients
- `user_123` - Sarah (adult, gardening/cooking)
- `user_456` - Mike (adult, tech enthusiast)  
- `user_789` - Emma (minor, art/gaming)
- `user_minimal` - Minimal profile (tests fallbacks)

### Available Occasions
birthday, wedding, graduation, holiday, baby_shower, housewarming, 
anniversary, just_because, retirement, thank_you, get_well, 
valentines, mothers_day, fathers_day

## Key Rules Implemented

- **R-PRIV-01**: PII never exposed in outputs
- **R-ETH-02**: Age-restricted items filtered for minors
- **R-UX-01**: User-friendly rationales for all recommendations
- **R-DATA-03**: Budget validation (no negative/zero values)
- **R-PERF-01**: Inventory caching for performance

## Requirements

- Python 3.8+
- pytest (for tests only)

No other dependencies - pure Python!
