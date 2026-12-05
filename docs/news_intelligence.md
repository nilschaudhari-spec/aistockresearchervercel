# News Intelligence (`app/news_intelligence/`)

- **Pipeline**: Normalization -> SHA-256 Deduplication -> Entity/Instrument/Sector Extraction -> Deterministic Financial Sentiment -> Source Credibility -> Event Classification (`earnings`, `regulatory`, `corporate_action`, `macro`, `order_or_capex`, `general`) -> Recency-Weighted Impact Score -> Contradictory News Detection.
- **External Provider**: `NewsProviderAdapter` checks `NEWS_API_KEY` and reports `unconfigured` when missing.
