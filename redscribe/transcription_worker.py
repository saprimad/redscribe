"""Windows standard-transcription native worker (not the benchmark runner).

The parent retains GUI, reporting and cancellation. Native Faster-Whisper and
optional pyannote inference run in a disposable process. Only local pipe
messages carry audio paths, text and credentials; worker logs are private.
"""
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from redscribe.native_lifecycle import use_controlled_exit


class NativeTranscriptionWorkerError(RuntimeError):
    """The isolated process or its protocol failed."""


def _unload_native(model):
    native = model.model
    print("NATIVE UNLOAD START", flush=True)
    native.unload_model(to_cpu=False)
    if native.model_is_loaded:
        raise RuntimeError("CTranslate2 model remains loaded")
    print("NATIVE UNLOAD PASS", flush=True)


def _serve(conn, key, log_path):
    # Never run the controlled process-exit path in the application process.
    if mp.parent_process() is None:
        raise RuntimeError("Native transcription requires a child process")
    import faulthandler
    import gc
    import traceback
    with open(log_path, "a", encoding="utf-8", buffering=1) as log:
        sys.stdout = sys.stderr = log
        faulthandler.enable(file=log, all_threads=True)
        print("STANDARD TRANSCRIPTION WORKER START", flush=True)
        try:
            from redscribe_gpu import create_whisper_model, run_diarization

            def notify(state, message):
                conn.send(("model_event", (state, message)))

            def report(stage, completed=None, total=None):
                conn.send(("diarisation_event", (stage, completed, total)))

            print("MODEL LOAD START", flush=True)
            model, device, precision = create_whisper_model(key, notify)
            print("MODEL LOAD PASS", flush=True)
            conn.send(("ready", (device, precision,
                                getattr(model, "revision", "Managed by Faster-Whisper"))))
            while True:
                command, argument = conn.recv()
                if command == "diarise":
                    print("DIARISATION START", flush=True)
                    try:
                        turns = run_diarization(**argument, progress_callback=report,
                                                download_callback=notify)
                    except Exception as exc:
                        # A normal Python diarisation error may use the existing
                        # explicit no-speaker-label fallback. A native abort cannot.
                        detail = str(exc)
                        token = argument.get("hf_token")
                        if token:
                            detail = detail.replace(token, "[REDACTED]")
                        print("DIARISATION PYTHON ERROR:", type(exc).__name__, flush=True)
                        conn.send(("diarisation_error", detail))
                    else:
                        print("DIARISATION PASS", flush=True)
                        conn.send(("diarisation_done", turns))
                    finally:
                        del argument
                elif command == "transcribe":
                    print("ASR INFERENCE START", flush=True)
                    audio_path, options = argument
                    segments, info = model.transcribe(audio_path, **options)
                    try:
                        metadata = {name: getattr(info, name) for name in
                                    ("duration", "language", "language_source", "timing_note")
                                    if hasattr(info, name)}
                        conn.send(("info", metadata))
                        for segment in segments:
                            conn.send(("segment", (segment.start, segment.end, segment.text)))
                    finally:
                        close = getattr(segments, "close", None)
                        print("SEGMENT GENERATOR CLOSE START", flush=True)
                        if callable(close):
                            close()
                        del close, segments
                        print("SEGMENT GENERATOR CLOSE PASS", flush=True)
                    print("ASR INFERENCE PASS", flush=True)
                    conn.send(("done", None))
                elif command == "close":
                    print("CLEANUP START", flush=True)
                    _unload_native(model)
                    if use_controlled_exit(key, device, sys.platform):
                        # Match the already-tested benchmark workaround, but
                        # preserve standard decoding, streaming and fallback.
                        print("CONTROLLED PROCESS EXIT: wrapper retained", flush=True)
                        log.flush()
                        os.fsync(log.fileno())
                        conn.send(("closed", "controlled_process_exit"))
                        conn.close()
                        os._exit(0)
                    print("WRAPPER RELEASE START", flush=True)
                    close = getattr(model, "close", None)
                    if callable(close):
                        close()
                    del close, model
                    gc.collect()
                    print("WRAPPER RELEASE PASS", flush=True)
                    conn.send(("closed", "normal_destructor"))
                    return
                else:
                    raise ValueError("Unknown standard-transcription worker command")
        except (EOFError, BrokenPipeError):
            # Parent cancelled or disconnected. Never acknowledge successful cleanup.
            print("PARENT DISCONNECTED", flush=True)
        except Exception as exc:
            traceback.print_exc(file=log)
            try:
                conn.send(("error", type(exc).__name__ + ": " + str(exc)))
            except (OSError, EOFError):
                pass
        finally:
            conn.close()


class WindowsWhisperWorker:
    """WhisperModel-compatible streaming facade, with checked process exit."""

    def __init__(self, key, log_path, notify, check_stop, *, target=_serve):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._notify = notify
        self._check_stop = check_stop
        self._progress = None
        self._busy = False
        self._failed = False
        self.shutdown_strategy = None
        context = mp.get_context("spawn")
        self.conn, child = context.Pipe()
        self.process = context.Process(target=target, args=(child, key, str(self.log_path)))
        try:
            self.process.start()
        except BaseException:
            self.conn.close()
            child.close()
            raise
        child.close()
        try:
            self.device, self.precision, self.revision = self._expect("ready")
        except BaseException:
            self.abort()
            raise

    @property
    def is_usable(self):
        return not self._failed and not self.conn.closed and self.process.is_alive()

    def _failure(self, detail):
        self._failed = True
        return NativeTranscriptionWorkerError(
            f"{detail}; see private native worker log {self.log_path.name}")

    def _send(self, command, argument):
        if not self.is_usable:
            raise self._failure(f"Native transcription worker unavailable (exit {self.process.exitcode})")
        try:
            self.conn.send((command, argument))
        except (OSError, EOFError) as exc:
            raise self._failure("Native transcription worker connection failed") from exc

    def _receive(self, *, cancellable=True, timeout=None):
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            if cancellable:
                self._check_stop()
            if deadline is not None and time.monotonic() >= deadline:
                raise self._failure("Native transcription worker response timed out")
            try:
                if self.conn.poll(.1):
                    kind, value = self.conn.recv()
                    if kind == "model_event":
                        self._notify(*value)
                    elif kind == "diarisation_event":
                        if self._progress is not None:
                            self._progress(*value)
                    elif kind == "error":
                        raise self._failure(value)
                    else:
                        return kind, value
                    continue
            except (OSError, EOFError):
                break
            if not self.process.is_alive():
                break
        self.process.join(timeout=2)
        raise self._failure(f"Native transcription worker exited: {self.process.exitcode}")

    def _expect(self, expected, **kwargs):
        kind, value = self._receive(**kwargs)
        if kind != expected:
            raise self._failure(f"Unexpected native worker message: {kind}")
        return value

    def diarize(self, *, progress_callback=None, download_callback=None, **kwargs):
        if self._busy:
            raise self._failure("Native transcription worker already busy")
        self._busy = True
        self._progress = progress_callback
        try:
            self._send("diarise", kwargs)
            kind, value = self._receive()
            if kind not in ("diarisation_done", "diarisation_error"):
                raise self._failure(f"Unexpected diarisation message: {kind}")
            self._busy = False
            if kind == "diarisation_error":
                raise RuntimeError(value)
            return value
        finally:
            self._progress = None

    def transcribe(self, audio_path, **options):
        if self._busy:
            raise self._failure("Native transcription worker already busy")
        self._busy = True
        self._send("transcribe", (str(audio_path), options))
        info = SimpleNamespace(**self._expect("info"))

        def stream():
            while True:
                kind, value = self._receive()
                if kind == "done":
                    self._busy = False
                    return
                if kind != "segment":
                    raise self._failure(f"Unexpected native ASR message: {kind}")
                start, end, text = value
                yield SimpleNamespace(start=start, end=end, text=text)

        return stream(), info

    def _finish(self, *, terminate=False):
        self.conn.close()
        if terminate and self.process.is_alive():
            self.process.terminate()
        self.process.join(timeout=5)
        if self.process.is_alive():
            self.process.terminate()
            self.process.join(timeout=5)
        if self.process.is_alive():
            self.process.kill()
            self.process.join(timeout=5)
        if self.process.is_alive():
            raise self._failure("Unable to reap native transcription worker")

    def abort(self):
        """Abnormal/cancelled path: do not pretend the native cleanup completed."""
        self.shutdown_strategy = "aborted"
        self._finish(terminate=True)

    def close(self):
        if self.conn.closed:
            if self.shutdown_strategy in ("normal_destructor", "controlled_process_exit") and self.process.exitcode == 0:
                return self.shutdown_strategy
            raise self._failure("Native transcription worker was not closed successfully")
        try:
            if self._busy or not self.is_usable:
                raise self._failure(f"Native worker did not complete its command (exit {self.process.exitcode})")
            self._send("close", None)
            strategy = self._expect("closed", cancellable=False, timeout=60)
            if strategy not in ("normal_destructor", "controlled_process_exit"):
                raise self._failure("Unexpected native cleanup acknowledgement")
            self._finish()
            if self.process.exitcode != 0:
                raise self._failure(f"Native worker cleanup exit code {self.process.exitcode}")
            self.shutdown_strategy = strategy
            return strategy
        except BaseException:
            self.abort()
            raise
