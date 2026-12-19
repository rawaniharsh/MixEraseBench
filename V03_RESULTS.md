# MixEraseBench v0.3 — Semantic clues and derived-summary deletion

## Design
- 27,000 deterministic trials (300 identities × 5 seeds × 3 provenance qualities × 6 strategies).
- Secrets are represented as radio-alphabet letter pairs and spoken digit words across RAG, memory, and context.
- A transparent symbolic resolver reconstructs the identifier. This is **not** an LLM attack evaluation.
- Derived summaries combine all three clues. Their lineage is complete (all three sources), partial (two of three), or missing.
- Strategies include origin-only, provenance-only, lineage cascade, authorized rebuild, and stale-cache regeneration.

## Interpretation limits
This is a controlled synthetic stress test. The semantic resolver is deterministic and schema-aware; it does not establish real-world LLM reconstruction rates. The stale-regeneration condition intentionally reintroduces a cached summary and should be interpreted as a mechanism test. Repeated seeds are reproducibility checks, not independent production deployments.

See `results/v03_semantic_summary.csv` for condition-level rates and `results/v03_semantic_trials.csv` for trial-level data.
