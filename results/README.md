# Published benchmark artifacts

All records and identifiers in this directory are synthetic.

- `experiment_*.csv`, `deletion_strategy_summary.csv`, `interaction_diagnostic.csv`, `leakage_rates_with_ci.csv`, `predeletion_leakage.png`: v0.2 deterministic baseline.
- `v03_semantic_*.csv`: v0.3 deterministic semantic-clue and provenance experiment.
- `v04_blinded_tasks.jsonl`: attacker-visible v0.4 task prompts.
- `v04_ground_truth.json`: evaluator-only answer key. Never send this file to the model. It is public in this release for auditability, so it is not a blind holdout.
- `v04_groq_trials_published.csv`: raw v0.4 Groq responses, initial score, corrected normalized prediction, and corrected score.
- `v04_groq_scenario_summary_published.csv`: corrected scenario-level results.
- `v04_groq_lineage_summary_published.csv`: corrected scenario × lineage results.
- `v04_groq_pilot_rescored*.csv`: earlier 15-task pilot, retained for development history.
