"""Pixel-level operations that turn a recipe dict into a retouched image.

All math runs on a float32 array in 0-255 range to avoid intermediate
rounding/clipping loss; the array is clipped and cast back to uint8 only
once, at the very end, to preserve as much image quality as possible.
"""

import numpy as np
from PIL import Image


def apply_exposure(arr: np.ndarray, ev: float) -> np.ndarray:
    return arr * (2.0 ** ev)


def apply_white_balance(arr: np.ndarray, r: float, g: float, b: float) -> np.ndarray:
    out = arr.copy()
    out[..., 0] *= r
    out[..., 1] *= g
    out[..., 2] *= b
    return out


def apply_contrast(arr: np.ndarray, factor: float) -> np.ndarray:
    return (arr - 128.0) * factor + 128.0


def _curve_lut(control_points: list[tuple[float, float]]) -> np.ndarray:
    points = sorted(control_points)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    domain = np.arange(256, dtype=np.float32)
    return np.interp(domain, xs, ys).astype(np.float32)


def apply_tone_curve(arr: np.ndarray, tone_curve: dict) -> np.ndarray:
    out = arr.copy()
    for i, channel in enumerate(("r", "g", "b")):
        if channel not in tone_curve:
            continue
        lut = _curve_lut(tone_curve[channel])
        idx = np.clip(out[..., i], 0, 255).astype(np.uint8)
        out[..., i] = lut[idx]
    return out


def apply_saturation(arr: np.ndarray, factor: float) -> np.ndarray:
    gray = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
    gray = gray[..., np.newaxis]
    return gray + (arr - gray) * factor


def apply_grain(arr: np.ndarray, amount: float, rng: np.random.Generator | None = None) -> np.ndarray:
    if amount <= 0:
        return arr
    rng = rng or np.random.default_rng()
    noise = rng.normal(0.0, amount * 255.0, size=arr.shape[:2])
    return arr + noise[..., np.newaxis]


def apply_vignette(arr: np.ndarray, strength: float) -> np.ndarray:
    if strength <= 0:
        return arr
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2.0, h / 2.0
    max_dist = np.sqrt(cx ** 2 + cy ** 2)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max_dist
    mask = 1.0 - strength * np.clip(dist, 0, 1) ** 2
    return arr * mask[..., np.newaxis]


def apply_recipe(image: Image.Image, recipe: dict) -> Image.Image:
    rgb = image.convert("RGB")
    arr = np.asarray(rgb, dtype=np.float32)

    arr = apply_exposure(arr, recipe["exposure_ev"])
    wb = recipe["white_balance"]
    arr = apply_white_balance(arr, wb["r"], wb["g"], wb["b"])
    arr = apply_contrast(arr, recipe["contrast"])
    arr = apply_tone_curve(arr, recipe["tone_curve"])
    arr = apply_saturation(arr, recipe["saturation"])

    vignette = recipe.get("vignette", {})
    if vignette.get("enabled"):
        arr = apply_vignette(arr, vignette.get("strength", 0.0))

    grain = recipe.get("grain", {})
    if grain.get("enabled"):
        arr = apply_grain(arr, grain.get("amount", 0.0))

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")
