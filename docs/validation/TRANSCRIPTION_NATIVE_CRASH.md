# Standard Transcription Mode — Windows native crash corrective validation

## Observed incident

The physical workstation run of candidate 5da7f53 completed 228 automated
tests with zero failures, errors or skips. The subsequent Standard
Transcription Mode run aborted with Windows exit code -1073740791
(0xC0000409). The traceback identified the call into the transcription
pipeline, not the exact native operation. Pyannote warnings, including
a TorchCodec DLL-load warning, were present. They do not independently
establish causation. No participant data or raw logs are included here.

## Corrective design

The benchmark's Windows CUDA Large-v3 workaround explicitly unloads
CTranslate2 weights and exits a disposable native process without destroying
the wrapper. Standard Transcription Mode previously used the native model
inside the GUI process. The proposed Windows Faster-Whisper path now
uses a separate spawned process and a private pipe, with normal decoding
options, segment timing, live updates, optional diarisation, CPU fallback
and parent-side Word/Excel exports preserved. Optional pyannote inference
for that path uses the same native worker. A Python diarisation exception
retains the existing explicit no-label fallback; an actual native abort
fails the run without presenting a false success. Cancellation reaps the
worker. Completion requires a checked cleanup acknowledgement and exit
code. The controlled exit applies only to Windows CUDA Large-v3 and is
guarded against execution in the main process.

Benchmarking Mode and its scoring, configuration and reporting are not
changed. Non-Windows standard transcription and the separate LocalASR
adapters are not migrated by this corrective change. Native inference
and memory behaviour must be validated on the workstation. The isolated
process adds IPC/startup overhead; standard timing records include the
worker lifecycle and should not be equated with benchmark inference
timings. Worker diagnostic logs are local and restricted.

## Acceptance

- Synthetic tests must cover streamed segments, diarisation progress,
  Python error fallback, abnormal child exits, failed unload, cancellation,
  subsequent execution, and successful cleanup before the completion popup.
- On the RTX 5070 workstation, use an authorised non-study clip in Standard
  Transcription Mode: CUDA Large-v3 without diarisation, then with the
  intended diarisation option; inspect Word/Excel output, labels and the
  private native worker log. Repeat normal completion, cancellation and
  restart. Confirm the GUI remains responsive and the native worker exits.
- Record native unload acknowledgement, exit code, device/precision and
  the stage of any failure. Do not interpret the isolated synthetic tests
  as native CUDA acceptance. TorchCodec warning and diarisation behaviour
  remain separately observable.
- Do not update the active checkout during the P2 benchmark. Test this
  branch in a separate checkout only after the GPU is free. Preserve P2
  results and their original software identity.

Status: benchmark native runtime passed on c16c8f0; Standard Turbo corrective retest and remaining scientific gates open. See [physical runtime register](PHYSICAL_RUNTIME_TEST_REGISTER.md).

### Readable lifecycle evidence

The standard transcription performance JSON already records available native worker details. The paired text log now exposes the recorded exit code, shutdown strategy, cleanup status, elapsed cleanup time and diagnostic log basename. Missing evidence is labelled UNVERIFIED; an aborted worker is not a successful cleanup. Non-isolated backends do not receive fabricated worker metrics. Existing logs are not retroactively modified. No participant transcript or private diagnostic log is included in repository documentation.

### Turbo physical incident and corrective scope

On 29 November 2026 (Malaysia time), standard Turbo on 51b34d5 completed ASR and exports, then exited with 0xC0000409 after NATIVE UNLOAD PASS and WRAPPER RELEASE START. The parent survived and reported partial completion. This localises the observed failure to wrapper release, without establishing the upstream native defect. The shared shutdown policy now selects controlled exit for Windows CUDA Faster-Whisper Large-v3 and Turbo in both modes, only after explicit unload. Other runtimes are unchanged. The earlier P2 benchmark Turbo cleanup failure is a separate observation, not proof of an identical native stack. Physical Turbo acceptance in both modes remains pending; preserve existing predictions and private logs. No decoding, scoring or output changes are intended.

Final candidate benchmark evidence: all seven workers exited zero with completed cleanup; see the [physical runtime register](PHYSICAL_RUNTIME_TEST_REGISTER.md). This supersedes the pending benchmark Turbo cleanup observation above, but not the pending Standard Turbo retest.
