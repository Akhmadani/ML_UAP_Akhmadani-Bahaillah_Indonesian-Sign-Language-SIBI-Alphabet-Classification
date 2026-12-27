from __future__ import annotations

import base64
import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import streamlit as st
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageOps
from torchvision import models, transforms

# Direktori & konstanta proyek IsyaratKu
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"
ALPHABET_DIR = BASE_DIR / "assets" / "alphabet"
META_PATH = MODELS_DIR / "sibi_meta.json"

DEFAULT_KAGGLE_URL = "https://www.kaggle.com/datasets/alvinbintang/sibi-dataset"
DEFAULT_CLASSES = list("ABCDEFGHIKLMNOPQRSTUVWXY")
DEFAULT_IMG_SIZE = 224
DEFAULT_MEAN = [0.485, 0.456, 0.406]
DEFAULT_STD = [0.229, 0.224, 0.225]
DEFAULT_HEAD_HIDDEN = 256

SUPPORTED_IMG_EXTS = (".jpg", ".jpeg", ".png", ".webp")
MIME_MAP = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}

RESAMPLE_BILINEAR = getattr(Image, "Resampling", Image).BILINEAR


def _normalize_model_key(model_key: str) -> str:
    key = model_key.strip().lower().replace("-", "").replace("_", "").replace(" ", "")
    if "mobilenet" in key:
        return "mobilenetv2"
    if "resnet" in key:
        return "resnet50"
    raise ValueError(
        f"Arsitektur model tidak dikenali: '{model_key}'. Gunakan 'mobilenetv2' atau 'resnet50'."
    )

def format_id_int(value: int | float) -> str:
    """Format angka bulat dengan pemisah ribuan titik ala Indonesia (contoh: 5280 -> '5.280')."""
    return f"{int(round(value)):,}".replace(",", ".")

def format_id_decimal(value: int | float, decimals: int = 2) -> str:
    """Format angka desimal gaya Indonesia (contoh: 1234.56 -> '1.234,56', 0.45 -> '0,45')."""
    formatted = f"{float(value):,.{int(decimals)}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")

def format_id_percent(value: int | float, decimals: int = 2) -> str:
    """Format rasio (0.0-1.0) ke persen gaya Indonesia (contoh: 0.9861 -> '98,61%')."""
    return f"{format_id_decimal(float(value) * 100.0, decimals)}%"

def get_file_size_mb(path: str | Path) -> float | None:
    """Mengembalikan ukuran file dalam MB, atau None jika file tidak ditemukan."""
    p = Path(path)
    if not p.is_file():
        return None
    return p.stat().st_size / (1024.0 * 1024.0)

@st.cache_data(show_spinner=False)
def load_metadata(meta_path: str | Path = META_PATH) -> dict[str, Any]:
    """Memuat metadata model, kelas, metrik, dan normalisasi dari models/sibi_meta.json."""
    path = Path(meta_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Metadata tidak ditemukan di '{path}'. Pastikan sibi_meta.json ada di folder models/."
        )
    with path.open("r", encoding="utf-8") as f:
        meta = json.load(f)

    meta.setdefault("class_names", meta.get("classes", DEFAULT_CLASSES))
    meta.setdefault("classes", meta["class_names"])
    meta.setdefault("num_classes", len(meta["class_names"]))
    meta.setdefault("img_size", DEFAULT_IMG_SIZE)
    meta.setdefault("mean", DEFAULT_MEAN)
    meta.setdefault("std", DEFAULT_STD)
    meta.setdefault("head_hidden_dim", DEFAULT_HEAD_HIDDEN)
    return meta


# Alias jika ada modul yang memanggil load_meta
load_meta = load_metadata


@st.cache_data(show_spinner=False)
def load_comparison_csv(csv_path: str | Path | None = None) -> pd.DataFrame | None:
    """Memuat model_comparison.csv jika tersedia di reports/, models/, atau root proyek."""
    if csv_path is not None:
        candidates = [Path(csv_path)]
    else:
        candidates = [
            REPORTS_DIR / "model_comparison.csv",
            MODELS_DIR / "model_comparison.csv",
            BASE_DIR / "model_comparison.csv",
        ]

    for path in candidates:
        if path.exists() and path.is_file():
            return pd.read_csv(path)
    return None


def _extract_state_dict(checkpoint: Any) -> dict[str, torch.Tensor]:
    if not isinstance(checkpoint, dict):
        raise ValueError("Format checkpoint tidak valid (harus berupa dict / state_dict).")

    for key in ("model_state_dict", "state_dict", "model"):
        if key in checkpoint and isinstance(checkpoint[key], dict):
            state_dict = checkpoint[key]
            break
    else:
        state_dict = checkpoint

    return {
        (k[7:] if k.startswith("module.") else k): v
        for k, v in state_dict.items()
    }


def _safe_torch_load(path: Path) -> Any:
    try:
        return torch.load(path, map_location="cpu", weights_only=False)
    except TypeError:
        return torch.load(path, map_location="cpu")


def _build_head_from_state_dict(
    in_features: int,
    num_classes: int,
    hidden_dim: int,
    state_dict: dict[str, torch.Tensor],
    prefix: str,
) -> nn.Module:
    """Rekonstruksi classifier/fc agar cocok persis dengan struktur layer pada state_dict."""
    weight_indices = sorted(
        int(k.split(".")[1])
        for k in state_dict
        if k.startswith(f"{prefix}.") and k.endswith(".weight") and k.split(".")[1].isdigit()
    )

    if not weight_indices:
        if f"{prefix}.weight" in state_dict:
            out_dim, in_dim = state_dict[f"{prefix}.weight"].shape
            return nn.Linear(in_dim, out_dim, bias=(f"{prefix}.bias" in state_dict))
        return nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_features, hidden_dim),
            nn.ReLU(inplace=True),
            nn.Dropout(p=0.2),
            nn.Linear(hidden_dim, num_classes),
        )

    layers: list[nn.Module] = []
    max_idx = max(weight_indices)

    for idx in range(max_idx + 1):
        w_key = f"{prefix}.{idx}.weight"
        b_key = f"{prefix}.{idx}.bias"
        rm_key = f"{prefix}.{idx}.running_mean"

        if rm_key in state_dict:
            layers.append(nn.BatchNorm1d(state_dict[w_key].shape[0]))
        elif w_key in state_dict:
            out_dim, in_dim = state_dict[w_key].shape
            layers.append(nn.Linear(in_dim, out_dim, bias=(b_key in state_dict)))
        elif idx < max_idx:
            next_has_weight = f"{prefix}.{idx + 1}.weight" in state_dict
            if idx == 0 or (
                next_has_weight
                and len(layers) > 0
                and isinstance(layers[-1], (nn.ReLU, nn.BatchNorm1d))
            ):
                layers.append(nn.Dropout(p=0.3))
            else:
                layers.append(nn.ReLU(inplace=True))
        else:
            layers.append(nn.Identity())

    return nn.Sequential(*layers)


def _create_backbone(model_key: str) -> tuple[nn.Module, str, int]:
    norm_key = _normalize_model_key(model_key)

    if norm_key == "mobilenetv2":
        try:
            model = models.mobilenet_v2(weights=None)
        except TypeError:
            model = models.mobilenet_v2(pretrained=False)
        return model, "classifier", model.classifier[-1].in_features

    try:
        model = models.resnet50(weights=None)
    except TypeError:
        model = models.resnet50(pretrained=False)
    return model, "fc", model.fc.in_features


@st.cache_resource(show_spinner=False)
def load_model(
    model_key: str,
    weights_filename: str,
    num_classes: int,
    head_hidden_dim: int = DEFAULT_HEAD_HIDDEN,
) -> tuple[nn.Module, nn.Module, torch.device]:
    """
    Memuat model PyTorch (MobileNetV2 / ResNet50) dan mengembalikan (model, target_layer, device).
    Bobot FP16 otomatis dikonversi ke FP32 agar kompatibel penuh di CPU maupun input float32.
    """
    norm_key = _normalize_model_key(model_key)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    w_path = Path(weights_filename)
    if not w_path.is_absolute():
        candidate_models = MODELS_DIR / w_path.name
        w_path = candidate_models if candidate_models.exists() else (BASE_DIR / w_path)

    if not w_path.exists():
        raise FileNotFoundError(
            f"File bobot tidak ditemukan: '{w_path}'. Pastikan file .pth berada di folder models/."
        )

    checkpoint = _safe_torch_load(w_path)
    state_dict = _extract_state_dict(checkpoint)

    # Konversi floating-point (termasuk FP16) -> FP32; buffer integer BatchNorm tetap utuh
    state_dict = {
        k: (
            v.float()
            if isinstance(v, torch.Tensor) and torch.is_floating_point(v) and v.dtype != torch.float32
            else v
        )
        for k, v in state_dict.items()
    }

    model, head_prefix, in_features = _create_backbone(norm_key)
    head = _build_head_from_state_dict(in_features, num_classes, int(head_hidden_dim), state_dict, head_prefix)
    setattr(model, head_prefix, head)

    model.load_state_dict(state_dict, strict=True)
    model.to(device)
    model.eval()

    target_layer = model.features[-1] if norm_key == "mobilenetv2" else model.layer4[-1]
    return model, target_layer, device


def make_transform(
    img_size: int = DEFAULT_IMG_SIZE,
    mean: list[float] | tuple[float, ...] | None = None,
    std: list[float] | tuple[float, ...] | None = None,
) -> transforms.Compose:
    """Menyusun pipeline transformasi inferensi (Resize, ToTensor, Normalize)."""
    norm_mean = DEFAULT_MEAN if mean is None else list(mean)
    norm_std = DEFAULT_STD if std is None else list(std)
    return transforms.Compose(
        [
            transforms.Resize((int(img_size), int(img_size))),
            transforms.ToTensor(),
            transforms.Normalize(mean=norm_mean, std=norm_std),
        ]
    )


def preprocess_pil(
    pil_img: Image.Image,
    mirror: bool = False,
    center_crop: bool = False,
    crop_ratio: float = 0.75,
) -> Image.Image:
    """Merapikan orientasi EXIF ke RGB, opsional flip horizontal & center-crop persegi."""
    img = ImageOps.exif_transpose(pil_img).convert("RGB")
    if mirror:
        img = ImageOps.mirror(img)
    if center_crop:
        w, h = img.size
        ratio = max(0.1, min(float(crop_ratio), 1.0))
        side = max(1, int(min(w, h) * ratio))
        left = (w - side) // 2
        top = (h - side) // 2
        img = img.crop((left, top, left + side, top + side))
    return img


def _apply_jet_colormap(cam: np.ndarray) -> np.ndarray:
    """Colormap Jet berbasis NumPy (tanpa OpenCV / libGL)."""
    x = np.clip(cam, 0.0, 1.0)
    r = np.clip(1.5 - np.abs(4.0 * x - 3.0), 0.0, 1.0)
    g = np.clip(1.5 - np.abs(4.0 * x - 2.0), 0.0, 1.0)
    b = np.clip(1.5 - np.abs(4.0 * x - 1.0), 0.0, 1.0)
    return (np.stack([r, g, b], axis=-1) * 255.0).astype(np.uint8)


def _overlay_cam_on_image(
    cam_2d: np.ndarray,
    base_img: Image.Image,
    alpha: float,
) -> Image.Image:
    rgb_base = base_img.convert("RGB")
    cam_min, cam_max = float(cam_2d.min()), float(cam_2d.max())
    if cam_max > cam_min:
        norm = (cam_2d - cam_min) / (cam_max - cam_min)
    else:
        norm = np.zeros_like(cam_2d, dtype=np.float32)

    cam_u8 = (norm * 255.0).astype(np.uint8)
    cam_resized = (
        np.asarray(Image.fromarray(cam_u8).resize(rgb_base.size, RESAMPLE_BILINEAR), dtype=np.float32)
        / 255.0
    )

    heatmap_rgb = _apply_jet_colormap(cam_resized).astype(np.float32)
    orig_rgb = np.asarray(rgb_base, dtype=np.float32)
    a = float(np.clip(alpha, 0.0, 1.0))
    overlay = np.clip(a * heatmap_rgb + (1.0 - a) * orig_rgb, 0.0, 255.0).astype(np.uint8)
    return Image.fromarray(overlay)


def predict_single_model(
    model: nn.Module,
    target_layer: nn.Module,
    device: torch.device,
    img_tensor: torch.Tensor,
    base_img_for_cam: Image.Image | None = None,
    use_gradcam: bool = False,
    alpha: float = 0.45,
) -> tuple[np.ndarray, float, Image.Image | None]:
    """
    Inferensi satu model sekaligus Grad-CAM opsional.
    Mengembalikan tuple: (probs, latency_ms, cam_overlay_pil | None).
    """
    x = img_tensor.unsqueeze(0) if img_tensor.ndim == 3 else img_tensor
    x = x.to(device)
    model.eval()

    if not use_gradcam or base_img_for_cam is None:
        t0 = time.perf_counter()
        with torch.no_grad():
            logits = model(x)
            probs = F.softmax(logits, dim=1)[0].detach().cpu().numpy()
        ms = (time.perf_counter() - t0) * 1000.0
        return probs, ms, None

    activations: list[torch.Tensor] = []
    gradients: list[torch.Tensor] = []

    def _forward_hook(_module: nn.Module, _inp: Any, output: torch.Tensor) -> None:
        activations.append(output.detach())
        if output.requires_grad:
            output.register_hook(lambda grad: gradients.append(grad.detach()))

    handle = target_layer.register_forward_hook(_forward_hook)
    try:
        model.zero_grad(set_to_none=True)
        x_cam = x.detach().requires_grad_(True)
        t0 = time.perf_counter()
        with torch.enable_grad():
            logits = model(x_cam)
            probs_tensor = F.softmax(logits, dim=1)[0]
            probs = probs_tensor.detach().cpu().numpy()
            ms = (time.perf_counter() - t0) * 1000.0

            pred_idx = int(np.argmax(probs))
            score = logits[0, pred_idx]
            score.backward()
    finally:
        handle.remove()

    cam_img: Image.Image | None = None
    if activations and gradients:
        acts = activations[-1][0]
        grads = gradients[-1][0]
        weights = grads.mean(dim=(1, 2), keepdim=True)
        cam_2d = F.relu((weights * acts).sum(dim=0)).cpu().numpy()
        cam_img = _overlay_cam_on_image(cam_2d, base_img_for_cam, alpha=alpha)

    return probs, ms, cam_img


def has_alphabet_samples() -> bool:
    """Mengembalikan True jika minimal satu file thumbnail huruf tersedia di assets/alphabet/."""
    if not ALPHABET_DIR.exists() or not ALPHABET_DIR.is_dir():
        return False
    return any(
        p.is_file() and p.suffix.lower() in SUPPORTED_IMG_EXTS
        for p in ALPHABET_DIR.iterdir()
    )


def get_alphabet_sample_uri(letter: str) -> str | None:
    """Mengembalikan data URI base64 dari thumbnail huruf, atau None jika belum tersedia."""
    if not ALPHABET_DIR.exists():
        return None
    clean = letter.strip()
    for name in (clean.upper(), clean.lower()):
        for ext in SUPPORTED_IMG_EXTS:
            candidate = ALPHABET_DIR / f"{name}{ext}"
            if candidate.exists() and candidate.is_file():
                mime = MIME_MAP[ext]
                encoded = base64.b64encode(candidate.read_bytes()).decode("ascii")
                return f"data:{mime};base64,{encoded}"
    return None