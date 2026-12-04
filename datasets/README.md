# TrustChain AI — Real-World Datasets

## Provenance Policy
TrustChain AI strictly distinguishes between:
- `original_real_world`: Unmodified records retrieved from public open-data APIs/archives.
- `preprocessed_real_world`: Cleaned or normalized real-world records.
- `derived_features`: Engineered features computed from real-world records.
- `synthetic_test_data`: Clearly labeled synthetic data used only for unit/stress testing.

## Integrated Public Sources
1. **CFPB Consumer Complaint Database**
   - Provider: Consumer Financial Protection Bureau (U.S. Government)
   - URL: https://www.consumerfinance.gov/data-research/consumer-complaints/
   - License: Public Domain (U.S. Government Work)
   - Limitations: Reflects submitted consumer complaints rather than a random sample of all financial accounts.

2. **Manual Real-World Ingestion**
   - Use `POST /api/v1/datasets/upload` or the **Real-World Datasets** UI page to ingest and validate CSV/JSON datasets with automatic null, duplicate, and schema quality reports.
