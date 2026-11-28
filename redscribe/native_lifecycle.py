"""Narrow shutdown policy for observed Windows CUDA Faster-Whisper failures."""


def use_controlled_exit(key, device, platform):
    return key in ("large-v3", "turbo") and device == "cuda" and platform == "win32"
