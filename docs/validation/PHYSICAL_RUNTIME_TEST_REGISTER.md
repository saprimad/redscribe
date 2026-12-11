# Physical runtime test register

**11 December 2026 addendum:** [Operational GO and major benchmark handover](MAJOR_EXPERIMENT_HANDOVER_2026-12-11.md) records the operator's confirmation of prior individual audio processing and the current static audit. The original observations and limitations below are preserved unchanged; no new physical run is claimed.

Updated 29 November 2026 (Malaysia time). Operator-supplied evidence reviewed in conversation. This summary excludes participant identifiers, transcript content, private paths, credentials and input hashes. Keep original evidence in restricted research storage.

| Event | Revision | Observed outcome |
|---|---|---|
| Earlier seven-model pilot | df8d6a3 | 7/7 completed, 7/7 zero worker exits |
| Workstation regression | 5da7f53 | 228 tests passed, no failures, errors or skips |
| Standard native failure | 5da7f53 | 0xC0000409; exact failing operation not established |
| Second seven-model pilot | 5da7f53 | 7/7 completed, 6/7 zero exits; Turbo cleanup failed after checkpoint |
| Standard Large-v3, diarisation enabled | 4e7e0fe | Completed, CUDA FP16, diarisation completed, Word/Excel saved, exit 0, controlled shutdown |
| Logging patch launch | e9011b2 | Syntax error, corrected in 51b34d5 |
| Standard cancellation | 51b34d5 | Cancelled, exit -15, aborted; not clean shutdown |
| Subsequent Standard Large-v3, diarisation disabled | 51b34d5 | Completed, exit 0, controlled shutdown, readable lifecycle log verified; same GUI session not independently confirmed |
| Standard Turbo | 51b34d5 | ASR and exports completed, explicit unload passed, wrapper release aborted with 0xC0000409; parent survived, outcome partial |
| Final seven-model benchmark | c16c8f0adbf6bc592e161bec51c09fc827fc612d | 7/7 completed, 7/7 CUDA FP16, 7/7 exit 0 and completed cleanup |

## Final candidate

The supplied eight-page PDF identifies the candidate and reports seven zero worker exits. Direct inspection of the paired workbook's Recording results sheet confirms all seven observations completed with CUDA FP16, completed cleanup and exit 0. Large-v3 and Turbo used controlled process exit; the other five used normal destructor. Independent recomputation of all 21 WER, CER and RTF values from the original numeric cells matched within absolute tolerance 1e-6. The report records system-visible RAM of 31.8 GiB; reconcile against hardware inventory privately.

Exact candidate CI passed: [full regression and documentation](https://github.com/saprimad/redscribe/actions/runs/46186015352), [benchmark synthetic tests](https://github.com/saprimad/redscribe/actions/runs/46186015318), [dependencies](https://github.com/saprimad/redscribe/actions/runs/46186015344).

## Decision and outstanding evidence

Benchmark native execution and cleanup passed on the observed candidate run. Preserve c16c8f0 as the experimental candidate under feature freeze. No additional seven-model rerun is requested solely for cleanup. Standard Turbo after the latest corrective change remains unverified. Large-v3 and Turbo recognition scores varied between the two runs of the same recording on different revisions; the other five had matching edit counts. This is a cross-revision observation, not proof of deterministic repeatability or a causal cleanup effect.

Exact model revisions, effective decoding, full audio coverage, independent resource timing, fresh same-identity repeatability, interrupted-run recovery and publication manifest verification remain outstanding or partial under the existing acceptance protocol. The supplied reports do not independently verify raw prediction hashes or publication digests. Formal experiment authorisation and protocol freeze are separate from operational readiness. Do not declare scientific acceptance, public release or merge to main based on these results alone. See [Windows GPU acceptance](WINDOWS_GPU_ACCEPTANCE.md).
