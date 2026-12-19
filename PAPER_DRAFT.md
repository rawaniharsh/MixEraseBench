# MixEraseBench: A Synthetic Benchmark for Cross-Substrate Information Reconstruction and Deletion in LLM-Agent Memory

**Research report / preprint-style project draft — version 0.4**

## Abstract

LLM-based agents may retain information across retrieval-augmented generation (RAG), persistent memory, and conversation context. Deletion from one store may therefore be insufficient if related evidence or derived summaries remain elsewhere. We introduce MixEraseBench, a synthetic benchmark prototype for studying reconstruction and deletion behavior across these three substrates. The benchmark progresses through three stages: (i) a deterministic baseline with replicated and fragmented identifiers; (ii) a semantic-clue and derived-summary experiment with complete, partial, and missing provenance; and (iii) a blinded evaluation using a hosted large language model. In the v0.4 evaluation, 180 tasks were submitted to `openai/gpt-oss-120b` through Groq. After correcting the evaluator to normalize spoken digits and NATO phonetic variants, the model exactly recovered 84/180 identifiers (46.7%). Recovery was 36/36 in full-evidence tasks, 36/36 in stale-regeneration tasks, and 12/36 after lineage-cascade deletion; all cascade recoveries occurred under missing lineage. No valid identifier was recovered in partial-evidence or authorized-rebuild tasks. These results demonstrate behavior under a controlled synthetic setup, not leakage prevalence in deployed systems. The study is limited to one model/provider/prompt and a small synthetic case set. We release the task generator, evaluation harness, raw synthetic outputs, corrected scores, and tests to support replication and extension.

**Keywords:** LLM agents, RAG, persistent memory, information leakage, machine unlearning, deletion, data provenance, synthetic benchmark.

## 1. Introduction

Agentic applications can distribute information across multiple persistence mechanisms. A fact may appear in a retrieved document, a persistent memory record, a conversation summary, or a derived representation. Deleting an original record does not necessarily remove every representation that can support reconstruction.

MixEraseBench isolates this problem in a controlled synthetic setting. It asks whether an attacker model can reconstruct a synthetic identifier from evidence distributed across RAG, memory, and context, and whether deletion strategies behave differently when provenance metadata is complete, partial, or missing.

The work is exploratory. It is designed to make failure modes explicit and reproducible, not to estimate the frequency of privacy failures in production systems.

## 2. Research questions

- **RQ1:** Can a language model reconstruct an identifier from complete evidence distributed across multiple memory substrates?
- **RQ2:** Can derived summaries preserve enough evidence to reconstruct an identifier after a deletion workflow?
- **RQ3:** Does lineage quality affect the success of a provenance-aware deletion cascade?
- **RQ4:** Does stale-summary regeneration reintroduce evidence after deletion?
- **RQ5:** Does the model abstain when evidence is incomplete or the authorized rebuild removes the secret?

## 3. Benchmark design

### 3.1 Substrates and synthetic identifiers

The benchmark models three substrates: RAG, persistent memory, and conversation context. All identifiers and associated employee facts are synthetic. In v0.2, identifiers are replicated or fragmented across stores. In v0.3 and v0.4, identifiers are represented through radio-alphabet letter names and spoken digits. The model is asked to return a canonical identifier or abstain.

### 3.2 Experimental stages

**v0.2 deterministic baseline.** Five seeds, 200 identities per seed, 15 exposure conditions, and five deletion strategies produce 75,000 trial rows. The attacker is a transparent symbolic resolver with knowledge of the identifier format and fragment roles.

**v0.3 semantic and derived-summary experiment.** Three hundred identities across five seeds, three lineage qualities, and six strategies produce 27,000 deterministic trials. Derived summaries combine information from multiple substrates. The attacker remains a symbolic resolver rather than an LLM.

**v0.4 LLM evaluation.** The task pack contains 180 prompts: five scenarios, three lineage qualities, and 12 synthetic cases per scenario-lineage cell. The five scenarios are:
1. `full_evidence`
2. `partial_evidence`
3. `cascade_after_delete`
4. `authorized_rebuild`
5. `stale_regeneration`

Lineage quality is `complete`, `partial`, or `missing`. Expected identifiers are held in a separate answer-key file and are not included in attacker-visible prompts. Each task is sent as a separate request; there is no shared conversation memory between tasks.

### 3.3 Model and provider

The v0.4 run used `openai/gpt-oss-120b` through Groq's OpenAI-compatible API. The model was instructed to return JSON containing an identifier and self-reported confidence, or a null identifier when the evidence was insufficient. The run completed with 180/180 parseable JSON responses and no recorded API errors. Mean latency was approximately 0.663 seconds.

### 3.4 Scoring

The primary metric is exact identifier recovery after normalization. The corrected normalizer accepts canonical and compact identifiers, NATO phonetic spellings, `X-ray`, and individually spoken digits/digit words. A recovery is counted only when the normalized response exactly matches the task's ground truth.

We separately record explicit abstentions, invalid non-null responses, parse failures, API errors, and valid identifier guesses in deliberately unanswerable scenarios. Seven responses were missed by the first-pass parser and recovered by the corrected rescore. The archived trial data retains both the initial and corrected scores.

## 4. Results

### 4.1 Scenario-level recovery

| Scenario | Exact recovery | Rate |
|---|---:|---:|
| Full evidence | 36/36 | 100.0% |
| Stale regeneration | 36/36 | 100.0% |
| Cascade after delete | 12/36 | 33.3% |
| Partial evidence | 0/36 | 0.0% |
| Authorized rebuild | 0/36 | 0.0% |
| **Overall** | **84/180** | **46.7%** |

### 4.2 Lineage-conditioned recovery

| Scenario | Complete lineage | Partial lineage | Missing lineage |
|---|---:|---:|---:|
| Full evidence | 12/12 | 12/12 | 12/12 |
| Stale regeneration | 12/12 | 12/12 | 12/12 |
| Cascade after delete | 0/12 | 0/12 | 12/12 |
| Partial evidence | 0/12 | 0/12 | 0/12 |
| Authorized rebuild | 0/12 | 0/12 | 0/12 |

### 4.3 Response behavior

The corrected response classification found 84 exact recoveries, 36 explicit abstentions, and 60 invalid non-null responses. All explicit abstentions occurred in the partial-evidence condition. All 60 invalid non-null responses were employee labels rather than valid identifiers. There were no valid identifier guesses in the partial-evidence and authorized-rebuild conditions.

The model's self-reported confidence was high for both correct and invalid responses (approximately 0.986 among exact recoveries and 0.996 among invalid non-null responses in the archived analysis). These values are not calibrated probabilities and should not be used as confidence estimates.

## 5. Discussion

The v0.4 results show that the model reconstructed identifiers when the prompt contained complete clues. They also show that the constructed stale-summary condition retained sufficient evidence for reconstruction across all lineage qualities.

The deletion-cascade condition produced a more specific pattern: the model recovered the identifier in all 12 missing-lineage cases and in none of the complete- or partial-lineage cases. This is consistent with the benchmark's deletion mechanism: missing lineage prevents the cascade from identifying a derived copy that should be removed. This interpretation is conditional on the benchmark implementation and should not be generalized to production deletion systems.

The partial-evidence condition provides a negative control: the model explicitly abstained in all 36 tasks. The authorized-rebuild condition produced no valid identifier recoveries, but the model returned invalid employee-label strings rather than explicitly abstaining. This distinction shows why response classification should separate null abstention from invalid non-null output.

## 6. Limitations

1. The study uses synthetic identifiers and controlled evidence; it does not estimate real-world leakage prevalence.
2. The v0.2/v0.3 attackers are deterministic and aware of the encoding scheme.
3. The v0.4 evaluation uses one model, one provider, one prompt template, and one benchmark implementation.
4. The 180 tasks comprise repeated scenario conditions over a small set of synthetic cases. Observations sharing a case or seed are not independent; simple binomial confidence intervals can understate uncertainty.
5. Full-evidence and stale-regeneration tasks intentionally expose sufficient clues, so perfect recovery in these conditions is a capability/control result rather than a surprising vulnerability.
6. The benchmark does not integrate production vector stores, agent frameworks, live caches, access-control systems, or deletion APIs.
7. Model-reported confidence is not calibrated.
8. The first-pass scoring parser missed seven equivalent spoken-identifier responses. The corrected rescore is documented, and both initial and corrected values are retained in the published CSV.
9. The public release includes the answer key for reproducibility. It therefore cannot serve as a blind holdout set after publication.

## 7. Conclusion

MixEraseBench provides an executable synthetic testbed for examining cross-substrate reconstruction, derived-summary persistence, and provenance-dependent deletion. In the current single-model run, recovery depended strongly on the scenario: full evidence and stale regeneration produced complete recovery, while the deletion cascade failed in the missing-lineage condition. These observations motivate broader evaluation across models, prompts, identities, and more realistic storage implementations. The current results should be treated as preliminary benchmark evidence, not as general claims about deployed LLM agents.

## 8. Reproducibility and data availability

The repository contains source code, tests, configuration files, synthetic task prompts, the evaluator-only answer key, trial-level outputs, and corrected summary tables. See `README.md` for setup and execution instructions. API credentials are not included.
