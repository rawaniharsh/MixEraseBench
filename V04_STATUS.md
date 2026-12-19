# v0.4 execution status

- Provider: Groq
- Model: `openai/gpt-oss-120b`
- Tasks: 180
- JSON parse success: 180/180
- API errors: 0
- Corrected exact recoveries: 84/180 (46.7%)
- Corrected response categories: 84 exact recoveries, 36 explicit abstentions, 60 invalid non-null outputs.
- Corrected analysis: `V04_GROQ_FULLRUN_ANALYSIS.md`
- Corrected trial-level data: `results/v04_groq_trials_published.csv`

The seven additional recoveries compared with the first-pass parser are equivalent spoken-identifier responses recovered by the revised normalization logic. The archived trial data preserves initial and corrected scoring fields.

**Interpretation:** This is one model/provider/prompt on a small synthetic benchmark. It is not an estimate of deployed-system leakage prevalence and should not be presented as a general causal result.
