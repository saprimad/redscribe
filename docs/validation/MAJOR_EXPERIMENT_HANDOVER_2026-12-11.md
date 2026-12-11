# Software operational acceptance and 25-recording benchmark handover

**Decision date:** 11 December 2026 (Malaysia time)  
**Audited software baseline:** `7a3b11c2d40371392d53b102240d769756be50ea`  
**Software operational decision: GO — benchmark execution.**  
**Development disposition:** maintain feature freeze; no additional development or repetitive software audit is requested absent a reproduced defect, a material change, or a previously agreed acceptance requirement that has not been met.

This is a software operating decision, not institutional ethics approval, independent scientific certification, or a claim that the 175 native observations have already been run.

## Evidence and scope

| Evidence | Recorded outcome and boundary |
|---|---|
| Physical seven-model pilot | Candidate `c16c8f0adbf6bc592e161bec51c09fc827fc612d`: seven completed CUDA FP16 observations, seven zero worker exits and completed cleanup, with scientific PDF and workbook. The runtime register records 21 arithmetic rechecks. |
| Operator confirmation | The researcher reports prior individual audio processing tests and confirms the audio was processed. Accept this as operator-reported operational evidence for the tested inputs, not an independently inspected sample ledger or verification of every future study observation. Do not require duplicate tests solely because this audit cannot access private recordings. |
| Preliminary human evaluation | The researcher reports that Prof. Dr. Ts. Murizah Kassim tried the software and found it functioning satisfactorily. Exact test scope, revision and a structured validation report were not supplied. This is informal human feedback, not independent formal validation or endorsement of the entire study. |
| Automated verification | Historical 228-test regression and 107-test benchmark subset are recorded in the readiness documentation. All three PR #35 checks passed, and the subsequent software/documentation push checks passed. The 25-by-7 synthetic fixtures exercise scheduling, persisted artifacts and resume; they do not represent 175 native GPU executions. |
| AI-assisted technical audit | Read-only review of scoring, aggregation, dataset verification, strict precision checks, checkpoint identity, prediction integrity and reporting. No new critical software blocker identified. No new GPU execution, private transcript inspection or independent experimental certification in this review. |
| Change control | Comparison of the physical candidate to the audited baseline found no changes to benchmark engine, scoring or adapters. The only application source change was expansion of the standard transcription file-picker extensions in `redscribe_gpu.py`. Other changes were documentation and CI. |

Evidence: [physical runtime register](PHYSICAL_RUNTIME_TEST_REGISTER.md), [candidate-to-baseline comparison](https://github.com/saprimad/redscribe/compare/c16c8f0adbf6bc592e161bec51c09fc827fc612d...7a3b11c2d40371392d53b102240d769756be50ea), [PR #35](https://github.com/saprimad/redscribe/pull/35), [full artifact matrix test](../../tests/test_benchmark_full_artifact_matrix.py), [scoring test](../../tests/test_benchmark_fast_metrics.py).

## Operational decision versus research responsibilities

GO permits normal use of the frozen software for benchmarking. Audio coverage and repeatability concerns remain documented evidence boundaries, not newly discovered software defects. Review actual outputs and record effective model revisions, decoding settings and configuration as part of the experiment. Do not reinterpret a completed job as proof that every spoken word was recognised. Timing is host inference-request wall time; sampled system-wide GPU resources are not GPU kernel timings or continuous model-exclusive allocation. These are measurement definitions, not demands for new instrumentation.

External expert invitations have not yet received a response according to the researcher. External validation is not asserted to be complete or universally mandatory; comply with any applicable supervisory, ethics, study or publication requirement. The researcher retains responsibility for research authorisation, prospective protocol and analysis freeze, private dataset preparation, model rights, and applicable verification gates in [research integrity](../scientific/INTEGRITY.md). Existing scientific gates are not waived by this operational decision. If applicable pre-study requirements are already satisfied, retain their evidence rather than repeat the work. No new scientific gate is introduced here.

## Major benchmark: planned 25 recordings by seven models

The target is 175 model-recording observations, not 175 independent participants. Use the same approved reference and recording for all seven core models: Large-v3, Turbo, Mesolitica Whisper v3, Mesolitica XLS-R 300M, Meta MMS 1B (Malay), Qwen3-ASR 1.7B and BuzzASR Malay. Use the existing strict CUDA FP16 route, fixed language and monitoring policy, and record actual configuration and model identities. Preserve the operator's approved study settings; do not tune them after viewing scored outputs.

1. Use a clean MAIN checkout and the working validated Python environment. Record the actual run commit and environment. Do not pull, switch branches, update packages or model weights during the experiment or compatible resume.
2. Prepare 25 distinct authorised audio/DOCX pairs in private storage; verify pairing, coverage and speech-only reference extraction, then approve and freeze each reference. Retain source and reference hashes. The full-length runner accepts decoded duration up to 7,200 seconds per recording.
3. Use the existing **Benchmark** workflow with **Default 7**, the frozen language and resource monitoring setting. Review configuration before starting. The present desktop Start benchmark path creates a single-recording experiment: repeat for each of the 25 approved pairs if using this GUI. Keep outputs separate and use the prespecified aggregation and timing design; repeated single-recording sessions and one model-major cohort are different scheduling/timing designs.
4. For a single 25-recording model-major matrix, the existing backend supports an approved dataset manifest with multiple pairs and structured reports. Prepare the manifest using `approve_dataset(..., researcher_acknowledged=True, expected_count=25)` or the existing `new_experiment` helper with 25 explicitly approved rows (each row contains `participant_id`, `audio` and `reference_manifest`). The existing `run_structured_batch` accepts the manifest, core models, output, language and monitoring policy. This is a programmatic route, not an assertion that the current GUI offers a bulk selector. See [dataset source](../../redscribe/benchmark/benchmark_dataset.py), [experiment source](../../redscribe/benchmark/benchmark_experiments.py) and [structured runner](../../redscribe/benchmark/benchmark_structured_output.py). Use the route chosen in the frozen study design; no source change is needed merely to expose a new button. Native 25-recording execution is the intended experiment, not a completed validation claim.
5. Keep all 175 attempted statuses, even failures. Retain raw prediction/checkpoint evidence in restricted storage, and resume only compatible identities. Do not reset, delete or mix incompatible outputs. A failure must be recorded, not replaced with zero error or silently discarded.
6. Inspect the scientific PDF, Excel, supporting material, integrity manifest and per-recording/model statuses. Keep sensitive data out of GitHub. Verify report arithmetic and use the prespecified comparable cohort, with incomplete coverage explicitly reported.

## Frozen scoring and interpretation

The current structured route uses RapidFuzz raw edit operations (`rapidfuzz-levenshtein-editops-v1`): whitespace-token WER, Unicode-codepoint CER including whitespace, case and punctuation, no automatic dialect standardisation or text normalisation. Report corpus rates using summed errors divided by summed reference units. Retain errors over 100%, failed/empty distinctions and paired coverage. This differs from the archived JiWER normalisation/whitespace-free CER plan; the final study protocol must explicitly adopt its chosen definition before viewing formal scores. Do not silently substitute the archived method or change the frozen engine. See [benchmark methodology](../scientific/BENCHMARK_METHODOLOGY.md) and [archived plan](https://github.com/saprimad/redscribe/issues/36).

## Change control and handover

MAIN remains the stable operating branch; DEV is for justified future fixes. See [operating SOP](https://github.com/saprimad/redscribe/issues/33). No engine, scoring, model adapters, decoding or test fixtures are modified by this handover. If a reproducible blocker is encountered, retain the affected run evidence, open an issue and resolve on DEV rather than patching a live experiment. Otherwise proceed with the authorised frozen study; do not restart software development solely to satisfy repeated speculative audits.
