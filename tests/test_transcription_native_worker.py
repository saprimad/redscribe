"""Exercise real spawn/pipe boundaries without models, recordings or a GPU."""
import multiprocessing as mp
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from redscribe.transcription_worker import WindowsWhisperWorker, NativeTranscriptionWorkerError, _serve


class FakeNative:
    model_is_loaded = True

    def __init__(self, key):
        self.key = key

    def unload_model(self, to_cpu):
        assert to_cpu is False
        if self.key == "cleanup-crash":
            os._exit(19)
        if self.key == "cleanup-error":
            raise RuntimeError("simulated unload failure")
        self.model_is_loaded = False


class FakeModel:
    def __init__(self, key):
        self.key = key
        self.model = FakeNative(key)

    def transcribe(self, audio, **options):
        if self.key == "inference-crash":
            os._exit(17)
        if self.key == "slow":
            time.sleep(30)
        assert options == {"language": "ms", "task": "transcribe", "vad_filter": True, "beam_size": 5}
        def segments():
            try:
                yield SimpleNamespace(start=0.0, end=1.0, text="hello")
                yield SimpleNamespace(start=1.0, end=2.0, text="world")
            finally:
                print("FAKE GENERATOR RELEASED", flush=True)
        return segments(), SimpleNamespace(duration=2.5, language="ms")


def fake_server(conn, key, log_path):
    def load(model_key, notify):
        notify("start", "loading")
        notify("ready", "loaded")
        return FakeModel(model_key), "cuda", "float16"

    def diarise(**kwargs):
        kwargs["progress_callback"]("speech", 1, 2)
        if key == "diarisation-error":
            raise RuntimeError("bad token " + kwargs["hf_token"])
        if key == "diarisation-crash":
            os._exit(18)
        return [{"start": 0., "end": 2., "speaker": "SPEAKER_00"}]

    sys.modules["redscribe_gpu"] = SimpleNamespace(create_whisper_model=load, run_diarization=diarise)
    _serve(conn, key, log_path)


class Cancelled(Exception):
    pass


class NativeTranscriptionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.notify = Mock()
        self.stop = False
        self.path = Path(self.temp.name, "worker.log")

    def check_stop(self):
        if self.stop:
            raise Cancelled()

    def worker(self, key):
        w = WindowsWhisperWorker(key, self.path, self.notify, self.check_stop, target=fake_server)
        self.addCleanup(lambda: w.abort() if w.process.is_alive() or not w.conn.closed else None)
        return w

    def transcribe(self, w):
        return w.transcribe("synthetic.wav", language="ms", task="transcribe", vad_filter=True, beam_size=5)

    def test_streaming_diarisation_and_explicit_unload(self):
        w = self.worker("large-v3")
        self.assertEqual((w.device, w.precision), ("cuda", "float16"))
        self.notify.assert_any_call("ready", "loaded")
        progress = Mock()
        turns = w.diarize(audio_path="synthetic.wav", hf_token="private", progress_callback=progress)
        progress.assert_called_once_with("speech", 1, 2)
        self.assertEqual(turns[0]["speaker"], "SPEAKER_00")
        segments, info = self.transcribe(w)
        self.assertEqual((info.duration, info.language), (2.5, "ms"))
        self.assertEqual([(s.start, s.end, s.text) for s in segments],
                         [(0., 1., "hello"), (1., 2., "world")])
        strategy = w.close()
        expected = "controlled_process_exit" if sys.platform == "win32" else "normal_destructor"
        self.assertEqual(strategy, expected)
        self.assertEqual(w.close(), expected)
        self.assertEqual(w.process.exitcode, 0)
        log = self.path.read_text()
        self.assertLess(log.index("FAKE GENERATOR RELEASED"), log.index("NATIVE UNLOAD START"))
        self.assertIn("NATIVE UNLOAD PASS", log)
        self.assertNotIn("private", log)
        self.assertFalse(w.process.is_alive())

    def test_turbo_uses_controlled_exit_on_windows(self):
        w = self.worker("turbo")
        segments, _ = self.transcribe(w)
        self.assertEqual(len(list(segments)), 2)
        expected = "controlled_process_exit" if sys.platform == "win32" else "normal_destructor"
        self.assertEqual(w.close(), expected)
        self.assertEqual(w.process.exitcode, 0)
        log = self.path.read_text()
        self.assertIn("NATIVE UNLOAD PASS", log)
        if sys.platform == "win32":
            self.assertNotIn("WRAPPER RELEASE START", log)

    def test_shared_shutdown_policy_is_narrow(self):
        from redscribe.native_lifecycle import use_controlled_exit
        for key in ("large-v3", "turbo"):
            self.assertTrue(use_controlled_exit(key, "cuda", "win32"))
            self.assertFalse(use_controlled_exit(key, "cpu", "win32"))
            self.assertFalse(use_controlled_exit(key, "cuda", "linux"))
        for key in ("medium", "Mesolitica Whisper v3", "BuzzASR Malay", "Qwen3-ASR 1.7B"):
            self.assertFalse(use_controlled_exit(key, "cuda", "win32"))

    def test_python_diarisation_error_keeps_worker_available(self):
        w = self.worker("diarisation-error")
        with self.assertRaisesRegex(RuntimeError, r"\[REDACTED\]") as caught:
            w.diarize(audio_path="synthetic.wav", hf_token="private")
        self.assertNotIn("private", str(caught.exception))
        self.assertTrue(w.is_usable)
        segments, _ = self.transcribe(w)
        self.assertEqual(len(list(segments)), 2)
        w.close()

    def test_native_diarisation_abort_contained(self):
        w = self.worker("diarisation-crash")
        with self.assertRaisesRegex(NativeTranscriptionWorkerError, "exited: 18"):
            w.diarize(audio_path="synthetic.wav", hf_token=None)
        self.assertFalse(w.is_usable)
        w.abort()
        self.assertFalse(w.process.is_alive())

    def test_native_inference_abort_contained(self):
        w = self.worker("inference-crash")
        with self.assertRaisesRegex(NativeTranscriptionWorkerError, "exited: 17"):
            self.transcribe(w)
        w.abort()
        self.assertFalse(w.process.is_alive())

    def test_native_cleanup_abort_is_not_success(self):
        w = self.worker("cleanup-crash")
        segments, _ = self.transcribe(w)
        list(segments)
        with self.assertRaises(NativeTranscriptionWorkerError):
            w.close()
        self.assertEqual(w.process.exitcode, 19)
        self.assertEqual(w.shutdown_strategy, "aborted")
        self.assertFalse(w.process.is_alive())

    def test_python_cleanup_failure_is_not_success(self):
        w = self.worker("cleanup-error")
        with self.assertRaisesRegex(NativeTranscriptionWorkerError, "simulated unload failure"):
            w.close()
        self.assertFalse(w.process.is_alive())

    def test_cancellation_reaps_busy_worker_and_next_run_can_start(self):
        w = self.worker("slow")
        self.stop = True
        with self.assertRaises(Cancelled):
            self.transcribe(w)
        w.abort()
        self.assertFalse(w.process.is_alive())
        self.stop = False
        second = self.worker("large-v3")
        segments, _ = self.transcribe(second)
        self.assertEqual(len(list(segments)), 2)
        second.close()

    def test_unconsumed_stream_cannot_acknowledge_cleanup(self):
        w = self.worker("large-v3")
        self.transcribe(w)
        with self.assertRaisesRegex(NativeTranscriptionWorkerError, "did not complete"):
            w.close()
        self.assertFalse(w.process.is_alive())

    def test_controlled_exit_target_rejects_main_process(self):
        self.assertIsNone(mp.parent_process())
        with self.assertRaisesRegex(RuntimeError, "child process"):
            _serve(None, "large-v3", self.path)


if __name__ == "__main__":
    unittest.main()
