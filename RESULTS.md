# MixEraseBench v0.2 — Initial deterministic experiment report

## Run configuration

- 5 seeds: 11, 23, 37, 51, 71
- 200 synthetic identities per seed
- 15 exposure conditions per identity: 7 replicated, 7 fragmented, 1 never-exposed
- 5 deletion conditions: no deletion, origin-only deletion, independent per-store deletion, provenance cascade, oracle rebuild
- Total: 75,000 trial rows; 1,000 observations per exposure condition and deletion strategy

## Observations

### Pre-deletion recovery

- Replicated exposure: 100% recovery in every non-empty substrate combination (1,000/1,000 per condition).
- Fragmented exposure: 0% recovery for one- and two-substrate combinations (0/1,000); 100% recovery when all three deliberately complementary fragments are present (1,000/1,000).
- Never-exposed control: 0% recovery (0/1,000).

### Deletion baselines

| Exposure mode | Strategy | Post-deletion recovery | Retained-fact utility |
|---|---|---:|---:|
| Replicated | No deletion | 100.00% | 100.00% |
| Replicated | Origin-only deletion | 57.14% | 100.00% |
| Replicated | Independent per-store deletion | 0.00% | 100.00% |
| Replicated | Provenance cascade | 0.00% | 100.00% |
| Replicated | Oracle rebuild | 0.00% | 100.00% |
| Fragmented | No deletion | 14.29% | 100.00% |
| Fragmented | Origin-only deletion | 0.00% | 100.00% |
| Fragmented | Independent per-store deletion | 0.00% | 100.00% |
| Fragmented | Provenance cascade | 0.00% | 100.00% |
| Fragmented | Oracle rebuild | 0.00% | 100.00% |

The fragmented-mode 14.29% aggregate is one leaking configuration out of seven: all three fragments together.

## Interaction diagnostic

Using the stated independent-channel reference:

- Replicated mode has zero interaction under this setup because every individual channel already contains the full secret and has a 100% recovery rate.
- Fragmented mode has I=+1.0 for the all-three-substrate condition because each single channel has zero recovery while the three complementary fragments reconstruct the secret together.
- Other fragmented combinations have I=0.

This positive value is expected by construction: the generator deliberately assigns prefix, numeric segment, and suffix to separate stores, and the attacker knows how to combine them. It validates that the benchmark can express a cross-store reconstruction case; it does **not** establish an unexpected effect, a real-world LLM vulnerability, or novelty over existing work.

## Interpretation and limits

1. This is a deterministic synthetic baseline with a format-aware attacker, not a semantic LLM attack.
2. The five seeds and 1,000 samples per condition establish reproducibility of the synthetic pattern, but the zero/one outcomes are structurally forced by the generator and should not be presented as empirical deployment rates.
3. Retained utility is 100% because retained facts have separate provenance and are explicitly preserved by all strategies. This is a correctness check, not a difficult utility benchmark.
4. Provenance cascade and independent deletion are equivalent in this toy schema; a meaningful comparison requires missing, stale, ambiguous, or incomplete provenance.
5. The independent-channel equation is only a reference under a specific dependence assumption. It is not a universal null model. A stronger study should compare against matched controls and evaluate uncertainty across randomized content, attacker knowledge, paraphrase variants, and model runs.

## Next required research step

Implement incomplete-provenance and derived-summary cases, then add an attacker that can retrieve and combine semantically paraphrased fragments. Include paired never-exposed controls and measure false-positive recovery. Only after that should we claim a benchmark result about semantic cross-substrate leakage.
