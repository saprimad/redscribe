# RedScribe

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22941754.svg)](https://doi.org/10.5281/zenodo.22941754)

RedScribe is a local desktop application for researchers working with recorded interviews. **Transcription** produces an editable Word transcript and an Excel workbook for checking the speech and speaker labels against the recording. **Benchmarking** compares selected automatic speech recognition (ASR) systems against a researcher-approved verbatim reference and reports recognition errors and processing time.

Developed at the Faculty of Pharmacy, Universiti Teknologi MARA (UiTM), Malaysia. The integrated main branch contains the **v2.1.0 candidate**. The DOI above identifies the archived transcription software. Both modes process speech locally. Model acquisition may require network access. Researchers control access to recordings, reference text, predictions and diagnostic files throughout the workflow.

## Contents

- [Research purpose](#research-purpose)
- [Architecture and capabilities](#architecture-and-capabilities)
- [Standard Transcription Mode](#standard-transcription-mode)
- [Scientific Benchmarking Mode](#scientific-benchmarking-mode)
- [Model inventory](#model-inventory)
- [Speech recognition foundations](#speech-recognition-foundations)
- [Error measurement and efficiency](#error-measurement-and-efficiency)
- [Benchmark interface walkthrough](#benchmark-interface-walkthrough)
- [Scientific reports and structured outputs](#scientific-reports-and-structured-outputs)
- [Reliability and validation](#reliability-and-validation)
- [Reproducibility and research integrity](#reproducibility-and-research-integrity)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Documentation centre](#documentation-centre)
- [Selected scientific references](#selected-scientific-references)
- [Citation](#citation)
- [Authors](#authors)
- [Licence](#licence)

## Research purpose

In a qualitative interview, a hesitation, repetition or switch between Malay and English can change how a researcher interprets an answer. Preparing a verbatim transcript requires repeated listening, particularly when speakers overlap or use regional forms for which written conventions vary. A fluent machine transcript can obscure an omitted phrase. RedScribe gives the researcher an editable first draft and a separate way to measure how much a model output differs from an agreed reference.

The modes answer different questions. For qualitative analysis, verify the speaker, words and context against the recording. For model comparison, freeze the same speech-only reference for every system, preserve the original prediction, and account for every attempted observation. A fast decoder may omit speech; a slow decoder may faithfully reproduce it. Measure recognition error and elapsed time separately.

## Architecture and capabilities

| Component | Standard Transcription Mode | Scientific Benchmarking Mode |
|---|---|---|
| Input and configuration | Recording, model, language and optional speaker settings | Matched audio and approved DOCX-derived reference, selected models and strict CUDA FP16 configuration |
| Execution | Live transcript, progress, cancellation and performance logging | Model-major scheduling, worker isolation, progress, sampled resources and resumable checkpoints |
| Output | Timestamped Word transcript and Excel verification workbook | Preserved predictions, edit counts, WER, CER, timing, PDF, workbook and integrity manifest |

![Overview of the desktop transcription and evaluation workflow](docs/images/redscribe-system-workflow.svg)

*Figure 1. System overview. Model selection and audio decoding serve two workflows with different output and verification requirements.*

The Tkinter desktop controller handles user input and progress. The transcription controller assembles utterances and optional speaker turns. The benchmark controller validates pairings, starts the selected model worker and receives predictions. The parent owns scoring, checkpoint state and report generation. This boundary lets a researcher inspect a saved prediction even when the worker later encounters a cleanup error.

![Benchmark components and data paths](docs/architecture/benchmark_architecture.svg)

*Figure 2. Benchmark component map. The source-traced architecture atlas documents the current structured path and distinguishes retained pilot routes.*

## Standard Transcription Mode

Select an MP3, WAV, M4A or MP4 containing a decodable audio stream. Choose the model and language, enter the study metadata needed for export, and start transcription. The ASR backend handles decoding; optional diarisation prepares its own mono 16 kHz audio. In the live panel, check progress and the reported device or error state. A successful text export can coexist with unavailable speaker attribution.

![Transcription stages from media selection through document export](docs/images/RedScribe_Workflow.svg)

*Figure 3. Standard workflow. Human verification follows the automatic production of timed utterances.*

![Desktop recording controls beside the live transcription panel](docs/images/redscribe-desktop.png)

*Figure 4. Transcription workspace. Select the recording and monitor the draft while processing runs.*

![Settings for speaker diarisation and credentials](docs/images/redscribe-settings.png)

*Figure 5. Diarisation settings. Record the chosen pipeline and inspect its run status before using speaker labels.*

Open the Word document for continuous reading and the Excel workbook for utterance-level checking. Listen at speaker changes and chunk boundaries. Estimated sentence times divide longer intervals; chunk-derived timestamps may span pauses. Anonymous speaker labels require checking against the voices, particularly during interruptions. Verify filler words and dialect expressions before coding qualitative data.

## Scientific Benchmarking Mode

![Academic benchmark workflow from dataset preparation to scientific reporting](docs/benchmark/RedScribe_Benchmark_Workflow_Academic_v8.svg)

*Figure 6. Academic workflow v8. This design diagram provides the study-level overview. The implementation details below identify the route available from the current desktop.*

The visible setup accepts one recording at a time. The internal batch scheduler accepts multiple approved pairs and processes pending recordings within a model session. The retained pilot and legacy batch interfaces have different scoring and execution paths. Record the route and revision when comparing experiments.

Prepare a speech-only verbatim reference, verify it against the entire recording, and freeze a separate scoring copy. Select the model set, review effective language and decoding choices, and initialise the experiment. The worker performs inference. The parent preserves and reads back the prediction before scoring. Raw scoring retains case, punctuation, fillers and dialect spelling. Whitespace splitting defines word units; character scoring includes spaces. Additional editorial normalisation would define a different experiment.

The parent records counts, timing and available sensor readings in the experiment state. On resume it checks identity and saved artefacts before reusing completed work. Report generation reads the eligible observations and retains failures and unavailable measurements for interpretation.

## Model inventory

The seven principal options compare complete recognition pipelines. Parameter counts below describe published checkpoints or model families. The exact weights loaded on a workstation require separate verification. Standard Faster-Whisper supports a CPU fallback; the five additional adapters require CUDA FP16. Structured benchmarking requests CUDA FP16 for every selected model.

| Model | Publisher and checkpoint | Architecture and backend | Scale and language |
|---|---|---|---|
| OpenAI Whisper Large-v3 | OpenAI [Whisper large-v3](https://huggingface.co/openai/whisper-large-v3), [SYSTRAN conversion](https://huggingface.co/Systran/faster-whisper-large-v3) | Whisper encoder–decoder, Faster-Whisper/CTranslate2 | About 1.55B, multilingual including Malay |
| OpenAI Whisper Large-v3 Turbo | OpenAI [Whisper large-v3-turbo](https://huggingface.co/openai/whisper-large-v3-turbo), [converted distribution](https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo), publisher URL redirects to dropbox-dash | Whisper encoder–decoder, Faster-Whisper/CTranslate2 | 809M, multilingual including Malay |
| Mesolitica Malaysian Whisper Large-v3 Turbo v3 | Mesolitica [Malaysian-whisper-large-v3-turbo-v3](https://huggingface.co/mesolitica/Malaysian-whisper-large-v3-turbo-v3) | Whisper encoder–decoder, Transformers | Hub displays 0.8B, Malaysian adaptation with Malay, Manglish, Mandarin and Tamil contexts discussed |
| Mesolitica Wav2Vec2 XLS-R 300M Mixed | Mesolitica [wav2vec2-xls-r-300m-mixed](https://huggingface.co/mesolitica/wav2vec2-xls-r-300m-mixed) | XLS-R encoder, Transformers CTC | 300M is the parent designation. Exact fine-tune count unconfirmed. Training includes Malay, Singlish and Mandarin |
| Meta MMS-1B-All — Malay | Meta [facebook/mms-1b-all](https://huggingface.co/facebook/mms-1b-all) | MMS encoder, Transformers CTC | 1B per card, multilingual adapter collection. RedScribe selects `zlm` exclusively |
| Qwen3-ASR 1.7B | Qwen [Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B) | Qwen3-ASR, qwen-asr | 1.7B designation, card lists 30 languages including Malay |
| BuzzASR Malay — Whisper Large-v3 | BuzzASR / lemn-lab [malay](https://huggingface.co/BuzzASR/malay) | Whisper encoder–decoder, Transformers | Malay monolingual fine-tune of large-v3. Hub tensor summary rounds to 2B. Exact count unverified |

**Supplementary legacy Whisper models.** These four multilingual options are outside the seven-model study shortlist.

| Model | Publisher and checkpoint | Architecture and backend | Scale and language |
|---|---|---|---|
| OpenAI Whisper Medium (Legacy) | OpenAI Whisper multilingual medium, [SYSTRAN conversion](https://huggingface.co/Systran/faster-whisper-medium) | Whisper encoder–decoder, Faster-Whisper/CTranslate2 | 769M, multilingual including Malay |
| OpenAI Whisper Small (Legacy) | OpenAI Whisper multilingual small, [SYSTRAN conversion](https://huggingface.co/Systran/faster-whisper-small) | Whisper encoder–decoder, Faster-Whisper/CTranslate2 | 244M, multilingual including Malay |
| OpenAI Whisper Base (Legacy) | OpenAI Whisper multilingual base, [SYSTRAN conversion](https://huggingface.co/Systran/faster-whisper-base) | Whisper encoder–decoder, Faster-Whisper/CTranslate2 | 74M, multilingual including Malay |
| OpenAI Whisper Tiny (Legacy) | OpenAI Whisper multilingual tiny, [SYSTRAN conversion](https://huggingface.co/Systran/faster-whisper-tiny) | Whisper encoder–decoder, Faster-Whisper/CTranslate2 | 39M, multilingual including Malay |

The [model inventory and licence register](docs/scientific/MODELS.md) distinguishes upstream weights from converted distributions, language adapters and unresolved checkpoint terms.

## Speech recognition foundations

A digital waveform is a sequence of amplitude samples. A decoder first needs a representation of how speech changes over time. Whisper uses time–frequency features; wav2vec-family encoders learn representations from waveform samples. Transformer attention relates acoustic evidence across frames. Whisper generates text tokens autoregressively, conditioning each decision on encoded audio and preceding tokens. Language selection can influence decoding. A wrong early token or an unfamiliar regional expression may affect later words.

![Comparison of recognition pipelines and their decoding stages](docs/images/asr-science-pipelines.svg)

*Figure 7. Recognition architectures. Shared audio can produce different sequences because feature extraction, tokenisation and decoding differ.*

Connectionist temporal classification (CTC) permits a sequence of frame labels and blanks to map to a shorter transcript by collapsing repetitions and removing blanks. The local CTC route uses the highest-scoring label per frame. Long recordings require backend-specific windows or chunks; their boundaries can divide words or remove linguistic context. Diarisation estimates who spoke when. It answers a different question from lexical recognition, and reference speaker names without time intervals cannot establish diarisation error rate.

## Error measurement and efficiency

For each sequence let $S$, $D$ and $I$ count substitutions, deletions and insertions along a minimum-cost alignment. Replacing a reference word contributes one substitution; an omitted reference word contributes one deletion; an extra hypothesis word contributes one insertion. With positive reference lengths $N_w$ words and $N_c$ Unicode code points, the reported percentages are

$$
\mathrm{WER}=100\frac{S_w+D_w+I_w}{N_w}
$$

$$
\mathrm{CER}=100\frac{S_c+D_c+I_c}{N_c}
$$

Insertions have no upper bound relative to the reference length. For example, aligning “a b c” to the one-word reference “a” gives two insertions and 200% WER. The output length ratio is hypothesis length divided by reference length. It can equal one even when many words are substituted. An empty reference has no defined percentage. Alignments can tie on total cost while assigning different individual edit types.

![Sequence comparison, scoring and validation stages](docs/images/asr-science-validation.svg)

*Figure 8. Evaluation design. Reference construction, scoring and interpretation each affect what an error rate can support.*

A corpus rate divides summed edit counts by summed reference units. A macro-average gives each valid recording equal weight. For principal model comparisons use the common completed cohort with valid scores for every compared model. Report model-specific available observations, missingness and reasons for failure separately. A failed run contributes no score. One recording supports a descriptive comparison; inference across interviews requires paired recording-level analysis. Orthographic agreement alone cannot establish semantic fidelity, clinical suitability or complete acoustic coverage.

Real-time factor is dimensionless when both durations use the same unit:

$$
\mathrm{RTF}=\frac{t_{\mathrm{inference}}}{t_{\mathrm{audio}}}
$$

An RTF of 0.2 means a 60-second recording took 12 seconds over the measured inference interval. Loading and warm-up are distinct stages. Host wall-clock request time includes communication and controller overhead. GPU-synchronised kernel timing requires additional instrumentation. Resource monitoring samples GPU memory, utilisation and temperature, and system RAM where available. System-wide peaks can include other processes and can miss short spikes. Report sensor availability, hardware and software revisions alongside the timing cohort.

## Benchmark interface walkthrough

**Ground Truth Review**

Select the audio and matched DOCX. Review the separate scoring copy against the complete audio. Remove only verified non-spoken labels and annotations; preserve dialect, fillers and repetitions. Complete all four verification checks and the approval acknowledgement, then select **Approve & freeze reference**. The original document is unchanged. The screenshot has its transcript and local path deliberately obscured.

![Ground Truth Review in the Windows benchmark interface](docs/user-guide/screenshots/01-ground-truth-review.png)

*Figure 9. Ground Truth Review. Historical single-recording interface at df8d6a3.*

**Configuration Review**

Select the models, language and resource monitoring. Review the recording ID, audio, approved reference, requested CUDA/FP16 settings and output location. Complete the three confirmation checks, then select **Confirm configuration**. The local folder path has been obscured.

![Configuration Review in the Windows benchmark interface](docs/user-guide/screenshots/02-configuration-review.png)

*Figure 10. Configuration Review. Historical single-recording interface at df8d6a3.*

**Benchmark initialisation**

Select **Start benchmark**. RedScribe validates the output directory, locks the experiment, verifies the approved dataset, records runtime provenance and initialises the checkpoint. The live monitor shows pending/loading statuses.

![Benchmark initialisation in the Windows benchmark interface](docs/user-guide/screenshots/03-benchmark-initialisation.png)

*Figure 11. Benchmark initialisation. Historical single-recording interface at df8d6a3.*

**Live benchmark monitoring**

Models run sequentially. The live monitor displays WER/CER, edit counts, reference and ASR lengths, inference and loading times, RTF, device, precision and sampled resource peaks. Configuration is locked while running. Stop is available. A completed worker does not itself prove complete audio coverage.

![Live benchmark monitoring in the Windows benchmark interface](docs/user-guide/screenshots/04-live-benchmark-monitor.png)

*Figure 12. Live benchmark monitoring. Historical single-recording interface at df8d6a3.*

**Completion and reporting**

In the illustrated run the monitor shows seven completed models. Check the status of each selected model and the export before closing the window. RedScribe exports CSV data, Excel results, figures and a scientific report. Inspect the results before starting another run.

![Completion and reporting in the Windows benchmark interface](docs/user-guide/screenshots/05-benchmark-completed.png)

*Figure 13. Completion and reporting. Historical single-recording interface at df8d6a3.*

**Structured output**

Select **Open output folder** to inspect the four principal outputs. The file-list screenshot is cropped and dates are obscured to avoid revealing workstation navigation or exact run timestamps.

![Structured output in the Windows benchmark interface](docs/user-guide/screenshots/06-structured-output.png)

*Figure 14. Structured output. Historical single-recording interface at df8d6a3.*

## Scientific reports and structured outputs

The executive summary identifies the recording scope and counts completed, failed and unavailable observations. Subsequent sections identify models and provenance, compare recognition rates, show absolute edit counts and output lengths, and report efficiency, resource observations and scientific figures. Read the interpretation section alongside the denominators. The workbook separates model summaries, recording results and efficiency so that readers can recompute displayed rates from unrounded counts.

![Structured output routes into public report artefacts and restricted experiment material](docs/scientific/figures/10.svg)

*Figure 15. Reporting architecture. The scientific report and workbook are accompanied by supporting tables and figures. Keep the restricted experiment material in authorised storage.*

[Historical sample PDF](docs/user-guide/sample-outputs/Sample%20Scientific%20Report.pdf) · [Paired Excel workbook](docs/user-guide/sample-outputs/Sample%20Scientific%20Results.xlsx) · [Sample provenance and checksums](docs/user-guide/sample-outputs/README.md). These existing examples illustrate one run; review permissions before onward distribution.

## Reliability and validation

Native worker isolation protects the desktop from some backend failures. Record the outcome of inference, preservation of the prediction, worker exit code and cleanup as separate events. A cancellation may terminate a worker with a non-zero code. A cleanup failure after a checkpoint calls for checking the saved prediction and score integrity even when inference completed.

![Resume decision based on experiment identity and verified completed cells](docs/scientific/figures/08.svg)

*Figure 16. Checkpoint recovery. A preserved prediction can be reused only after the experiment and cell checks succeed.*

On Windows, an earlier Turbo run saved a checkpoint but failed during cleanup. A Standard Turbo run later completed exports and explicit unload before native wrapper release aborted. The parent survived. At benchmark candidate `c16c8f0`, Large-v3 and Turbo used controlled process exit and the other five models used normal destructor shutdown. The final observed seven-model run on the RTX 5070 recorded **7/7 completed observations, 7/7 CUDA FP16, completed cleanup and 7/7 worker exit codes of zero**. The scientific PDF and workbook were generated. All 21 WER, CER and RTF values recalculated from workbook cells agreed within absolute tolerance 0.000001. System-visible RAM was 31.8 GiB. Standard Turbo after the latest correction remains unverified. [Physical runtime register](docs/validation/PHYSICAL_RUNTIME_TEST_REGISTER.md) · [Native failure investigation](docs/validation/TRANSCRIPTION_NATIVE_CRASH.md)

The earlier PR #29 regression recorded 228 tests on each of Windows and Ubuntu, including nine display-enabled Tk tests. The 107 benchmark tests were a subset. Dependency checks exercised base and benchmark packages with CPU PyTorch. The later native candidate also passed its [full regression and documentation](https://github.com/saprimad/redscribe/actions/runs/46186015352), [benchmark](https://github.com/saprimad/redscribe/actions/runs/46186015318) and [dependency](https://github.com/saprimad/redscribe/actions/runs/46186015344) workflows. These tests and one authorised workstation run address different acceptance questions.

## Reproducibility and research integrity

Freeze the code commit, paired inputs, approved reference, effective model revisions, decoder settings and dependencies. Preserve predictions, checkpoint identity, file digests and failure logs privately. Verify publication manifest entries against their own directory. A matching digest establishes byte agreement. It establishes neither consent nor scientific validity. Exact model identity, full audio consumption, independently timed resource use, same-identity repeatability and interrupted-run recovery still require the evidence specified in the [workstation protocol](docs/validation/WINDOWS_GPU_ACCEPTANCE.md). The intended 25-recording, seven-model study requires a frozen protocol and appropriate authorisation. The pilot alone cannot establish general performance for Kelantan Malay.

## Installation

These instructions are for the v2.1.0 candidate, with both Transcription and Benchmarking modes. The archived v2.0.0 remains separately citable; merging source does not constitute a formal release. For formal workstation acceptance use the [pinned Windows GPU procedure](docs/validation/WINDOWS_GPU_ACCEPTANCE.md).

### Windows

Install Git, Python 3.11 with Tkinter, and FFmpeg. In PowerShell, create a dedicated environment.

```powershell
git clone https://github.com/saprimad/redscribe.git
cd redscribe
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If FFmpeg is missing, install it with `winget install Gyan.FFmpeg`, reopen PowerShell and reactivate the environment. For NVIDIA acceleration, install a compatible PyTorch build in this environment before installing the application dependencies. [PyTorch installation selector](https://pytorch.org/get-started/locally/)

### macOS

The transcription application can use Faster-Whisper on CPU. The five optional ASR adapters require NVIDIA CUDA with FP16. With Homebrew installed, run the following in Terminal.

```bash
brew install git python@3.11 python-tk@3.11 ffmpeg
git clone https://github.com/saprimad/redscribe.git
cd redscribe
"$(brew --prefix python@3.11)/bin/python3.11" -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### Install and launch

With the environment active, install the desktop dependencies and check FFmpeg.

```bash
python -m pip install -r requirements.txt
ffmpeg -version
```

For benchmarking, also run `python -m pip install -r requirements-benchmark.txt`. If using optional models, install `requirements-models.txt` for the Transformers adapters or `requirements-qwen.txt` for the full optional set, following the [adapter installation instructions](docs/MULTI_MODEL_ASR.md). Model weights may download on first use. Start either mode from the same application.

```bash
python redscribe_gpu.py
```

## Quick start

1. **Transcribe.** Launch the desktop, select a recording, model and language, configure diarisation, and choose Start. Open both exports and check words and speaker turns against the audio.
2. **Benchmark.** Switch to Benchmark, pair the audio with its verified DOCX, approve the scoring copy and confirm the model configuration. Start the run, inspect completion and cleanup for each model, then compare the PDF and workbook in the experiment output folder.

## Documentation centre

| Audience or task | Resources |
|---|---|
| New users | [Illustrated guide](docs/user-guide/README.md) · [Settings and troubleshooting](docs/user-guide/desktop-settings.md) |
| Software developers | [Technical reference](docs/scientific/TECHNICAL_REFERENCE.md) · [Architecture figures and sources](docs/scientific/figures/README.md) |
| ASR researchers | [Model documentation](docs/scientific/MODELS.md) · [Ground truth preparation](docs/benchmark/GROUND_TRUTH_PRO## Contents

- [Research purpose](#research-purpose)
- [Architecture and capabilities](#architecture-and-capabilities)
- [Standard Transcription Mode](#standard-transcription-mode)
- [Scientific Benchmarking Mode](#scientific-benchmarking-mode)
- [Model inventory](#model-inventory)
- [Speech recognition foundations](#speech-recognition-foundations)
- [Error measurement and efficiency](#error-measurement-and-efficiency)
- [Benchmark interface walkthrough](#benchmark-interface-walkthrough)
- [Scientific reports and structured outputs](#scientific-reports-and-structured-outputs)
- [Reliability and validation](#reliability-and-validation)
- [Reproducibility and research integrity](#reproducibility-and-research-integrity)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Documentation centre](#documentation-centre)
- [Selected scientific references](#selected-scientific-references)
- [Citation](#citation)
- [Authors](#authors)
- [Licence](#licence)OL.md) · [Benchmark methodology](docs/scientific/BENCHMARK_METHODOLOGY.md) |
| Reviewers | [Validation evidence](docs/scientific/VALIDATION_EVIDENCE.md) · [Requirements matrix](docs/scientific/REQUIREMENTS_MATRIX.md) · [Readiness assessment](docs/scientific/RELEASE_READINESS.md) |
| Study team | [Integrity gates](docs/scientific/INTEGRITY.md) · [Statistical protocol](docs/scientific/STATISTICS.md) · [Supervisor briefing and publication plan](docs/scientific/SUPERVISOR_BRIEFING.md) |

## Selected scientific references

1. Radford A et al. Robust speech recognition via large-scale weak supervision. *ICML*, 2023. [Proceedings](https://proceedings.mlr.press/v202/radford23a.html)
2. Pratap V et al. Scaling speech technology to 1,000+ languages. *Journal of Machine Learning Research*, 2024. [Article](https://jmlr.org/papers/v25/23-1318.html)
3. Bisani M, Ney H. Bootstrap estimates for confidence intervals in ASR performance evaluation. *ICASSP*, 2004. [DOI](https://doi.org/10.1109/ICASSP.2004.1326009)

The [citation verification register](docs/scientific/REFERENCES.md) identifies which scientific and implementation claims each source supports.

## Citation

When citing the archived transcription software, use the recorded version 2.0.0 and DOI. For a study using the candidate source, also identify the exact Git commit and effective model configurations. [Citation metadata](CITATION.cff) · [Zenodo record](https://doi.org/10.5281/zenodo.22941754) · [Change history](CHANGELOG.md)

## Authors

Mad Sapri bin Tumiran; Mohd Shahezwan bin Abd Wahab; Janattul Ain binti Jamal; Nursyuhadah binti Othman<br>
Malaysia copyright notification: CRDV2026W02110<br>
Faculty of Pharmacy, Universiti Teknologi MARA (UiTM), Malaysia<br>
Support: saprimad@moh.gov.my

## Licence

RedScribe's original code and documentation are available under the [PolyForm Noncommercial License 1.0.0](LICENSE). The licence permits noncommercial use, modification and redistribution under its terms. It also expressly permits use by charitable organisations, educational institutions, public research, public safety or health, environmental protection and government organisations, regardless of their funding source or obligations arising from funding. A grant alone does not trigger a fee for those organisations.

For a purpose outside the licence's permissions, contact **saprimad@moh.gov.my** to discuss a separate written paid licence before use. Sending an enquiry does not itself grant permission. PolyForm Noncommercial is a source-available licence, not an OSI-approved open-source licence. Third-party dependencies and models retain their own licence terms.

## Planned Kelantanese Malay benchmark

A separate [FP16 benchmark protocol](benchmarks/kelantan_fp16/PROTOCOL.md) defines a planned comparison of seven local ASR checkpoints against 25 existing human-verified verbatim references. This is a research plan; it does not add a model-comparison mode or integrate the additional models into the current desktop application. The protocol includes a model registry and a private dataset-mapping template. A [supplementary controlled read-speech plan](benchmarks/kelantan_fp16/CONTROLLED_READ_SPEECH.md) describes fictional SSIG-based passages read by Kelantanese speakers, independent reference checking and a consented public reproduction package; its results will be reported separately from the 25 interviews.
