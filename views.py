from __future__ import annotations

import base64
import html
import io
import json
import time

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import matplotlib
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import torch
import torch.nn as nn
import torch.nn.functional as F

from PIL import Image, ImageOps

from model_utils import (
    DEFAULT_KAGGLE_URL,
    MODELS_DIR,
    REPORTS_DIR,
    format_id_decimal,
    format_id_int,
    format_id_percent,
    get_file_size_mb,
    load_model,
    make_transform,
    preprocess_pil,
)
from ui_styles import (
    BASE_DIR,
    DEFAULT_DATASET_LABEL,
    DEFAULT_DATASET_URL,
    DEMO_LETTERS,
    STATIC_LETTERS,
    _get_letter_svg,
    _sample_uri,
    inject_camera_mirror_css,
    render_html,
)

# ==============================================================================
# DATA KAMUS & KONSTANTA
# ==============================================================================
SIBI_CATEGORIES = (
    "Semua",
    "Vokal",
    "Genggaman",
    "Jari Terbuka",
    "Telunjuk & Jempol",
)

SIBI_DICTIONARY: list[dict] = [
    {
        "letter": "A",
        "category": "Vokal",
        "summary": "Genggaman tertutup dengan ibu jari tegak di samping telunjuk.",
        "steps": [
            "Tekuk keempat jari (telunjuk, tengah, manis, kelingking) ke arah telapak tangan.",
            "Rapatkan ibu jari secara lurus dan tegak di sisi luar jari telunjuk.",
            "Arahkan telapak tangan lurus menghadap kamera.",
        ],
        "confused_with": ["S", "T"],
    },
    {
        "letter": "B",
        "category": "Jari Terbuka",
        "summary": "Empat jari tegak lurus rapat dengan ibu jari dilipat melintang.",
        "steps": [
            "Luruskan dan rapatkan keempat jari ke atas.",
            "Lipat ibu jari secara mendatar melintasi bagian depan telapak tangan.",
            "Hadapkan telapak tangan penuh ke depan.",
        ],
        "confused_with": ["D"],
    },
    {
        "letter": "C",
        "category": "Jari Terbuka",
        "summary": "Keempat jari dan ibu jari melengkung membentuk huruf C.",
        "steps": [
            "Posisikan tangan sedikit menyamping agar profil lengkungan terlihat jelas.",
            "Lengkungkan keempat jari bersamaan menyerupai busur atas huruf C.",
            "Lengkungkan ibu jari di bawah sehingga menyisakan celah terbuka di tengah.",
        ],
        "confused_with": ["O"],
    },
    {
        "letter": "D",
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk lurus ke atas, tiga jari lain melingkar menyentuh jempol.",
        "steps": [
            "Angkat jari telunjuk lurus vertikal ke atas.",
            "Pertemukan ujung ibu jari dengan ujung jari tengah, manis, dan kelingking membentuk lingkaran.",
            "Jaga agar lengan tetap stabil menghadap depan.",
        ],
        "confused_with": ["B", "K"],
    },
    {
        "letter": "E",
        "category": "Vokal",
        "summary": "Keempat ujung jari menekuk ke dalam di atas ibu jari yang dilipat.",
        "steps": [
            "Lipat ibu jari secara horizontal menempel pada telapak tangan.",
            "Tekuk keempat jari di atas ibu jari hingga ujung jari menyentuh sisi atas jempol.",
            "Arahkan bagian dalam genggaman menghadap ke depan.",
        ],
        "confused_with": ["S"],
    },
    {
        "letter": "F",
        "category": "Jari Terbuka",
        "summary": "Telunjuk dan jempol membentuk lingkaran, tiga jari lainnya tegak.",
        "steps": [
            "Tempelkan ujung jari telunjuk dan ujung ibu jari hingga membentuk lingkaran.",
            "Luruskan dan sedikit renggangkan jari tengah, manis, dan kelingking ke atas.",
            "Hadapkan telapak tangan ke arah kamera.",
        ],
        "confused_with": ["W"],
    },
    {
        "letter": "G",
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk menunjuk mendatar ke samping sejajar dengan ibu jari.",
        "steps": [
            "Putar pergelangan tangan menyamping.",
            "Luruskan jari telunjuk sejajar secara horizontal dengan ibu jari di bawahnya.",
            "Tekuk jari tengah, manis, dan kelingking rapat ke telapak tangan.",
        ],
        "confused_with": ["H", "Q"],
    },
    {
        "letter": "H",
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk dan jari tengah menunjuk mendatar rapat ke samping.",
        "steps": [
            "Luruskan dan rapatkan jari telunjuk serta jari tengah ke arah samping.",
            "Tekuk jari manis dan kelingking ke telapak tangan, tahan dengan ibu jari.",
            "Pastikan punggung atau sisi telapak sejajar dengan bidang horizontal.",
        ],
        "confused_with": ["G"],
    },
    {
        "letter": "I",
        "category": "Vokal",
        "summary": "Kelingking tegak lurus ke atas sementara jari lainnya menggenggam.",
        "steps": [
            "Genggam jari telunjuk, tengah, dan manis ke telapak tangan.",
            "Kunci ketiga jari tersebut dengan ibu jari yang melintang di depannya.",
            "Luruskan jari kelingking tegak vertikal ke atas.",
        ],
        "confused_with": ["Y"],
    },
    {
        "letter": "K",
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk dan jari tengah membentuk huruf V dengan jempol di tengah.",
        "steps": [
            "Angkat telunjuk lurus ke atas dan arahkan jari tengah sedikit miring ke depan.",
            "Selipkan ibu jari di antara pangkal telunjuk dan jari tengah.",
            "Tekuk jari manis dan kelingking ke telapak tangan.",
        ],
        "confused_with": ["V", "U"],
    },
    {
        "letter": "L",
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk tegak dan ibu jari terentang membentuk sudut siku-siku.",
        "steps": [
            "Luruskan jari telunjuk ke atas dan bentangkan ibu jari ke samping hingga membentuk huruf L.",
            "Tekuk jari tengah, manis, dan kelingking rapat ke dalam telapak.",
            "Hadapkan telapak tangan penuh ke depan.",
        ],
        "confused_with": ["G"],
    },
    {
        "letter": "M",
        "category": "Genggaman",
        "summary": "Genggaman tertutup dengan ibu jari terselip di bawah tiga jari.",
        "steps": [
            "Lipat ibu jari melintang ke arah pangkal kelingking.",
            "Tekuk jari telunjuk, tengah, dan manis menutupi ibu jari.",
            "Biarkan ujung ibu jari sedikit tampak di antara jari manis dan kelingking.",
        ],
        "confused_with": ["N", "S"],
    },
    {
        "letter": "N",
        "category": "Genggaman",
        "summary": "Genggaman tertutup dengan ibu jari terselip di bawah dua jari.",
        "steps": [
            "Lipat ibu jari ke dalam telapak tangan.",
            "Tekuk jari telunjuk dan jari tengah menutupi bagian atas ibu jari.",
            "Ujung ibu jari tampak sedikit di antara jari tengah dan jari manis.",
        ],
        "confused_with": ["M", "T"],
    },
    {
        "letter": "O",
        "category": "Vokal",
        "summary": "Semua ujung jari melengkung menyentuh ibu jari membentuk lingkaran.",
        "steps": [
            "Lengkungkan keempat jari dan ibu jari secara merata.",
            "Pertemukan seluruh ujung jari dengan ujung ibu jari membentuk huruf O.",
            "Posisikan tangan sedikit menyerong agar ruang lingkaran terlihat jelas.",
        ],
        "confused_with": ["C"],
    },
    {
        "letter": "P",
        "category": "Telunjuk & Jempol",
        "summary": "Bentuk mirip huruf K tetapi diarahkan menunjuk miring ke bawah.",
        "steps": [
            "Bentuk posisi jari seperti huruf K (telunjuk, jari tengah, dan ibu jari di antaranya).",
            "Putar pergelangan tangan ke bawah sehingga telunjuk mengarah miring ke bawah.",
            "Tampilkan sisi tangan agar siluet jari terlihat tegas.",
        ],
        "confused_with": ["Q", "K"],
    },
    {
        "letter": "Q",
        "category": "Telunjuk & Jempol",
        "summary": "Bentuk mirip huruf G dengan telunjuk dan jempol mengarah ke bawah.",
        "steps": [
            "Luruskan jari telunjuk dan ibu jari secara sejajar namun saling berjarak.",
            "Arahkan keduanya tegak lurus atau sedikit miring ke bawah.",
            "Lipat tiga jari sisanya rapat ke dalam telapak tangan.",
        ],
        "confused_with": ["P", "G"],
    },
    {
        "letter": "R",
        "category": "Jari Terbuka",
        "summary": "Telunjuk dan jari tengah saling menyilang tegak ke atas.",
        "steps": [
            "Luruskan jari telunjuk dan jari tengah ke atas.",
            "Silangkan jari tengah sedikit ke belakang jari telunjuk.",
            "Tekuk jari manis dan kelingking lalu tahan dengan ibu jari.",
        ],
        "confused_with": ["U", "V"],
    },
    {
        "letter": "S",
        "category": "Genggaman",
        "summary": "Genggaman rapat dengan ibu jari melintang di depan jari-jari.",
        "steps": [
            "Kepalkan keempat jari dengan rapat menghadap ke depan.",
            "Lipat ibu jari melintang di depan ruas tengah jari telunjuk dan tengah.",
            "Berbeda dengan huruf A, ibu jari tidak menempel di sisi samping.",
        ],
        "confused_with": ["A", "M", "E"],
    },
    {
        "letter": "T",
        "category": "Genggaman",
        "summary": "Genggaman dengan ibu jari terselip di antara telunjuk dan jari tengah.",
        "steps": [
            "Selipkan ibu jari tepat di antara jari telunjuk dan jari tengah.",
            "Tutup kepalan keempat jari hingga ujung ibu jari tampak di sela jari.",
            "Arahkan kepalan menghadap lurus ke depan.",
        ],
        "confused_with": ["N", "S", "A"],
    },
    {
        "letter": "U",
        "category": "Vokal",
        "summary": "Telunjuk dan jari tengah tegak rapat lurus ke atas.",
        "steps": [
            "Angkat dan rapatkan jari telunjuk serta jari tengah secara lurus vertikal.",
            "Tekuk jari manis dan kelingking ke dalam telapak tangan.",
            "Tahan jari yang tertekuk dengan ibu jari.",
        ],
        "confused_with": ["V", "R"],
    },
    {
        "letter": "V",
        "category": "Jari Terbuka",
        "summary": "Telunjuk dan jari tengah terbuka tegak membentuk huruf V.",
        "steps": [
            "Luruskan jari telunjuk dan jari tengah ke atas sambil merenggangkannya.",
            "Lipat jari manis dan kelingking rapat ke telapak tangan.",
            "Kunci kedua jari yang tertekuk dengan ibu jari.",
        ],
        "confused_with": ["U", "K"],
    },
    {
        "letter": "W",
        "category": "Jari Terbuka",
        "summary": "Tiga jari (telunjuk, tengah, manis) terbuka membentuk huruf W.",
        "steps": [
            "Luruskan dan renggangkan jari telunjuk, tengah, dan manis ke atas.",
            "Tekuk jari kelingking ke telapak tangan dan tahan dengan ibu jari.",
            "Hadapkan telapak tangan menghadap penuh ke kamera.",
        ],
        "confused_with": ["V", "F"],
    },
    {
        "letter": "X",
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk menekuk menyerupai kait, tiga jari lain menggenggam.",
        "steps": [
            "Kepalkan jari tengah, manis, dan kelingking lalu kunci dengan ibu jari.",
            "Angkat jari telunjuk namun tekuk kedua ruas atasnya seperti bentuk kait.",
            "Putar sedikit agar lengkungan kait mudah terlihat.",
        ],
        "confused_with": ["D"],
    },
    {
        "letter": "Y",
        "category": "Jari Terbuka",
        "summary": "Ibu jari dan kelingking terentang, tiga jari tengah terlipat.",
        "steps": [
            "Rentangkan ibu jari dan jari kelingking ke arah luar secara seimbang.",
            "Tekuk jari telunjuk, tengah, dan manis rapat ke telapak tangan.",
            "Hadapkan telapak tangan lurus ke arah kamera.",
        ],
        "confused_with": ["I"],
    },
]

DICT_BY_LETTER = {entry["letter"]: entry for entry in SIBI_DICTIONARY}

COLORMAP_GRADIENTS: dict[str, str] = {
    "turbo": (
        "linear-gradient(90deg, #30123b 0%, #4145ab 18%, #28bceb 36%, "
        "#a4fc3c 55%, #fb8022 76%, #7a0403 100%)"
    ),
    "inferno": (
        "linear-gradient(90deg, #000004 0%, #420a68 25%, #932667 50%, "
        "#dd513a 75%, #fca50a 90%, #fcffa4 100%)"
    ),
    "viridis": (
        "linear-gradient(90deg, #440154 0%, #3b528b 25%, #21918c 50%, "
        "#5ec962 75%, #fde725 100%)"
    ),
    "jet": (
        "linear-gradient(90deg, #00007f 0%, #0000ff 18%, #00ffff 42%, "
        "#ffff00 66%, #ff0000 88%, #7f0000 100%)"
    ),
}

COLORMAP_LABELS: dict[str, str] = {
    "Turbo": "turbo",
    "Inferno": "inferno",
    "Viridis": "viridis",
    "Jet": "jet",
}

# ==============================================================================
# HELPER UMUM & GRAD-CAM
# ==============================================================================
def _get_query_str(key: str, default: str = "") -> str:
    val = st.query_params.get(key, default)
    if isinstance(val, list):
        val = val[0] if val else default
    return str(val).strip()


def _metric_float(
    metrics: dict,
    keys: tuple[str, ...],
    default: float = 0.0,
) -> float:
    if not isinstance(metrics, dict):
        return default
    lower_map = {str(k).strip().lower(): v for k, v in metrics.items()}
    for key in keys:
        raw = lower_map.get(key.lower())
        if raw is not None:
            try:
                return float(raw)
            except (TypeError, ValueError):
                continue
    return default


def _as_ratio(val: float) -> float:
    if val > 1.0:
        return val / 100.0
    return val


def _get_source_url(meta: dict) -> str:
    url = str(meta.get("dataset_info", {}).get("source_url", "")).strip()
    if url.startswith("http"):
        return url
    return DEFAULT_KAGGLE_URL or DEFAULT_DATASET_URL


def _show_report_image(filename: str, caption: str) -> None:
    path = REPORTS_DIR / filename
    if path.is_file():
        st.image(str(path), caption=caption, use_container_width=True)
    else:
        st.info(f"File grafik `{filename}` belum tersedia di folder `reports/`.")


def _find_sample_image_path(letter: str) -> Optional[Path]:
    ch = letter.upper()
    exts = ("jpg", "jpeg", "png", "webp")
    candidates = [BASE_DIR / "assets" / "ui" / f"sample_{ch}.{e}" for e in exts]
    candidates += [BASE_DIR / "assets" / "samples" / f"{ch}.{e}" for e in exts]
    candidates += [BASE_DIR / "assets" / "alphabet" / f"{ch}.{e}" for e in exts]
    for path in candidates:
        if path.is_file():
            return path
    return None


def _page_header(title: str, subtitle: str) -> None:
    render_html(
        f"""
        <div class="ik-page-head">
            <h1 class="ik-page-title">{html.escape(title)}</h1>
            <p class="ik-page-sub">{html.escape(subtitle)}</p>
        </div>
        """
    )


def _bar_row_html(name: str, val_ratio: float, color: str, low: float = 0.0) -> str:
    pct = max(0.0, min(100.0, val_ratio * 100.0))
    span = max(1e-6, 100.0 - low)
    width = max(0.0, min(100.0, ((pct - low) / span) * 100.0))
    return (
        f'<div class="ik-bar-row">'
        f'<div class="ik-bar-top">'
        f'<span class="ik-bar-name">{html.escape(name)}</span>'
        f'<span class="ik-bar-val">{format_id_percent(val_ratio, 2)}</span>'
        f"</div>"
        f'<div class="ik-bar-track">'
        f'<div class="ik-bar-fill" style="width:{width:.1f}%;background:{color};"></div>'
        f"</div>"
        f"</div>"
    )


def _get_colormap(name: str):
    key = name.lower()
    if key in matplotlib.colormaps:
        return matplotlib.colormaps[key]
    return matplotlib.colormaps["jet"]


def _colorize_cam(
    cam_2d: np.ndarray,
    cmap_name: str,
    target_size: tuple[int, int],
) -> np.ndarray:
    arr = np.clip(cam_2d.astype(np.float32), 0.0, 1.0)
    cmap = _get_colormap(cmap_name)
    heatmap_rgb = (cmap(arr)[..., :3] * 255.0).astype(np.uint8)
    if (heatmap_rgb.shape[1], heatmap_rgb.shape[0]) != target_size:
        heatmap_rgb = np.asarray(
            Image.fromarray(heatmap_rgb).resize(target_size, Image.Resampling.BILINEAR),
            dtype=np.uint8,
        )
    return heatmap_rgb


def _render_cam_image(
    base_img: Image.Image,
    cam_2d: np.ndarray,
    cmap_name: str,
    alpha: float,
    overlay_only_map: bool = False,
) -> Image.Image:
    base_rgb = np.asarray(base_img.convert("RGB"), dtype=np.float32)
    heatmap_rgb = _colorize_cam(cam_2d, cmap_name, base_img.size).astype(np.float32)
    if overlay_only_map:
        return Image.fromarray(np.clip(heatmap_rgb, 0, 255).astype(np.uint8))
    blended = (1.0 - alpha) * base_rgb + alpha * heatmap_rgb
    return Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8))


def _normalize_cam(cam_np: np.ndarray) -> np.ndarray:
    cam_min = float(cam_np.min())
    cam_max = float(cam_np.max())
    if cam_max - cam_min > 1e-8:
        return ((cam_np - cam_min) / (cam_max - cam_min)).astype(np.float32)
    return np.zeros_like(cam_np, dtype=np.float32)


def _predict_with_cam(
    model: nn.Module,
    target_layer: nn.Module,
    device: torch.device,
    img_tensor: torch.Tensor,
    cam_size: tuple[int, int],
    use_gradcam: bool = True,
    target_class: Optional[int] = None,
) -> tuple[np.ndarray, float, Optional[np.ndarray]]:
    """Jalankan inferensi 1 model dan kembalikan (probs, latency_ms, cam_2d_0_to_1)."""
    x = img_tensor.unsqueeze(0).to(device)
    t0 = time.perf_counter()

    if not use_gradcam:
        with torch.no_grad():
            logits = model(x)
            probs = F.softmax(logits, dim=1)[0].cpu().numpy()
        return probs, (time.perf_counter() - t0) * 1000.0, None

    activations: list[torch.Tensor] = []
    gradients: list[torch.Tensor] = []

    def _forward_hook(_module, _inp, output) -> None:
        out_tensor = output[0] if isinstance(output, (tuple, list)) else output
        activations.append(out_tensor.detach())
        if out_tensor.requires_grad:
            out_tensor.register_hook(lambda grad: gradients.append(grad.detach()))

    handle = target_layer.register_forward_hook(_forward_hook)
    try:
        model.zero_grad(set_to_none=True)
        x = x.clone().detach().requires_grad_(True)
        with torch.enable_grad():
            logits = model(x)
            probs_tensor = F.softmax(logits, dim=1)[0]
            idx = int(torch.argmax(probs_tensor).item()) if target_class is None else int(target_class)
            score = logits[0, idx]
            score.backward()
            probs = probs_tensor.detach().cpu().numpy()
    finally:
        handle.remove()
        model.zero_grad(set_to_none=True)

    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    cam_np: Optional[np.ndarray] = None
    if activations and gradients:
        act = activations[-1]
        grad = gradients[-1]
        weights = grad.mean(dim=(2, 3), keepdim=True)
        cam = F.relu((weights * act).sum(dim=1, keepdim=True))
        cam = F.interpolate(
            cam,
            size=(cam_size[1], cam_size[0]),
            mode="bilinear",
            align_corners=False,
        )[0, 0]
        cam_np = _normalize_cam(cam.cpu().numpy())

    return probs, elapsed_ms, cam_np


# ==============================================================================
# HALAMAN 1: DETEKSI HURUF LANGSUNG
# ==============================================================================
_SIBI_GUIDE_MAP: dict[str, dict] = {item["letter"]: item for item in SIBI_DICTIONARY}
_WIB_TZ = timezone(timedelta(hours=7))


def _append_word(text: str) -> None:
    st.session_state["word_buffer"] = st.session_state.get("word_buffer", "") + text


def _backspace_word() -> None:
    cur = st.session_state.get("word_buffer", "")
    st.session_state["word_buffer"] = cur[:-1]


def _clear_word() -> None:
    st.session_state["word_buffer"] = ""


def _capture_letter(letter: str, confidence: float, source_label: str) -> None:
    if not letter:
        return
    st.session_state["word_buffer"] = st.session_state.get("word_buffer", "") + letter
    ts = datetime.now(_WIB_TZ).strftime("%H:%M:%S")
    history = list(st.session_state.get("recent_captures", []))
    history.insert(
        0,
        {
            "letter": letter,
            "confidence": float(confidence),
            "source": source_label,
            "time": ts,
        },
    )
    st.session_state["recent_captures"] = history[:6]


def _select_detect_sample(letter: str) -> None:
    st.session_state["detect_selected_sample"] = letter


def _switch_to_source(target_source: str) -> None:
    st.session_state["detect_selected_sample"] = None
    st.session_state["detect_source"] = target_source


def _go_to_gradcam(preset_letter: Optional[str] = None) -> None:
    st.query_params["page"] = "gradcam"
    if preset_letter and preset_letter in DEMO_LETTERS:
        st.session_state["gradcam_preset"] = preset_letter
        st.query_params["preset"] = preset_letter
    elif "preset" in st.query_params:
        del st.query_params["preset"]


def _pil_to_data_uri(img: Image.Image, max_side: int = 720) -> str:
    preview = img.copy()
    preview.thumbnail((max_side, max_side), Image.Resampling.BILINEAR)
    if preview.mode != "RGB":
        preview = preview.convert("RGB")
    buf = io.BytesIO()
    preview.save(buf, format="JPEG", quality=90)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def _file_signature(uploaded_file, prefix: str) -> str:
    fid = getattr(uploaded_file, "file_id", "")
    name = getattr(uploaded_file, "name", "")
    size = getattr(uploaded_file, "size", 0)
    return f"{prefix}:{fid}:{name}:{size}"


def _detect_bar_row_html(letter: str, val_ratio: float, is_top: bool) -> str:
    pct = max(0.0, min(100.0, val_ratio * 100.0))
    width = max(1.5, pct) if pct > 0 else 0.0
    color = "#0F5C52" if is_top else "#8FA5AD"
    tag = '<span class="ik-det-bar-tag">Terpilih</span>' if is_top else ""
    return (
        f'<div class="ik-det-bar-row">'
        f'<div class="ik-det-bar-top">'
        f'<span><span class="ik-det-bar-name">{html.escape(letter)}</span>{tag}</span>'
        f'<span class="ik-det-bar-val">{format_id_percent(val_ratio, 2)}</span>'
        f"</div>"
        f'<div class="ik-det-bar-track">'
        f'<div class="ik-det-bar-fill" style="width:{width:.1f}%;background:{color};"></div>'
        f"</div>"
        f"</div>"
    )


def _render_copy_button(text: str) -> None:
    if not text:
        render_html(
            """
            <div style="
                height:38px;
                border-radius:8px;
                background:#E6F2F0;
                border:1px solid #CFE3DF;
                color:#0F5C52;
                opacity:0.48;
                font-size:0.85rem;
                font-weight:600;
                display:flex;
                align-items:center;
                justify-content:center;
                box-sizing:border-box;
                user-select:none;
            ">Salin</div>
            """
        )
        return

    safe_js = json.dumps(text).replace("</", "<\\/")
    components.html(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8" />
          <style>
            html, body {{
              margin: 0;
              padding: 0;
              overflow: hidden;
              background: transparent;
              font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            }}
            button {{
              width: 100%;
              height: 38px;
              border: 1px solid #CFE3DF;
              border-radius: 8px;
              background: #E6F2F0;
              color: #0F5C52;
              font-family: inherit;
              font-size: 0.85rem;
              font-weight: 600;
              cursor: pointer;
              display: inline-flex;
              align-items: center;
              justify-content: center;
              transition: background 0.15s ease;
              box-sizing: border-box;
            }}
            button:hover {{ background: #D7EAE7; }}
          </style>
        </head>
        <body>
          <button id="copy-btn" type="button">Salin</button>
          <script>
            const btn = document.getElementById("copy-btn");
            const payload = {safe_js};
            btn.addEventListener("click", async () => {{
              try {{
                await navigator.clipboard.writeText(payload);
              }} catch (err) {{
                const ta = document.createElement("textarea");
                ta.value = payload;
                ta.style.position = "fixed";
                ta.style.opacity = "0";
                document.body.appendChild(ta);
                ta.select();
                document.execCommand("copy");
                document.body.removeChild(ta);
              }}
              btn.textContent = "Tersalin";
              setTimeout(() => {{ btn.textContent = "Salin"; }}, 1800);
            }});
          </script>
        </body>
        </html>
        """,
        height=40,
        scrolling=False,
    )


def render_detect(meta: dict) -> None:
    class_names: list[str] = meta["class_names"]
    num_classes = int(meta["num_classes"])
    img_size = int(meta["img_size"])
    mean: list[float] = meta["mean"]
    std: list[float] = meta["std"]
    head_hidden_dim = int(meta.get("head_hidden_dim", 256))

    mv2_file = meta["models"]["mobilenetv2"]["weights_file"]
    r50_file = meta["models"]["resnet50"]["weights_file"]

    st.session_state.setdefault("word_buffer", "")
    st.session_state.setdefault("recent_captures", [])
    st.session_state.setdefault("detect_mode", "Soft Voting (Dual AI)")
    st.session_state.setdefault("detect_alpha", 0.45)
    st.session_state.setdefault("detect_show_cam", True)
    st.session_state.setdefault("detect_source", "Kamera")
    if "detect_selected_sample" not in st.session_state:
        default_sample = DEMO_LETTERS[0] if _find_sample_image_path(DEMO_LETTERS[0]) is not None else None
        st.session_state["detect_selected_sample"] = default_sample

    selected_mode: str = st.session_state["detect_mode"]
    alpha_mv2: float = float(st.session_state["detect_alpha"])
    show_gradcam: bool = bool(st.session_state["detect_show_cam"])
    active_sample: Optional[str] = st.session_state.get("detect_selected_sample")
    input_source: str = st.session_state.get("detect_source", "Kamera")

    render_html(
        f"""
        <div class="ik-det-head">
            <div>
                <h1 class="ik-page-title">Deteksi Huruf Langsung</h1>
                <p class="ik-page-sub" style="margin-top:8px;max-width:44rem;">
                    Arahkan tangan kanan ke dalam bingkai persegi {img_size}×{img_size} piksel, unggah foto gestur,
                    atau pilih sampel citra cepat untuk membandingkan keluaran Soft Voting Ensemble secara langsung.
                </p>
            </div>
            <div class="ik-det-meta">
                {num_classes} kelas statis · Input {img_size}×{img_size} px · Bobot lokal .pth
            </div>
        </div>
        """
    )

    col_left, col_right = st.columns([1.35, 1.0], gap="medium")

    processed_image: Optional[Image.Image] = None
    source_short = "Kamera"
    cam_photo = None
    uploaded = None

    # ==========================================================================
    # KOLOM KIRI: BIDANG INPUT (KAMERA / UNGGAH / SAMPEL CEPAT)
    # ==========================================================================
    with col_left:
        with st.container(border=True):
            render_html('<div class="ik-det-marker"></div>')

            tb_left, tb_mid, tb_right = st.columns([1.45, 0.72, 1.05], gap="small")
            if active_sample is not None:
                status_html = f'Sumber aktif: <strong>Sampel Huruf {html.escape(active_sample)}</strong>'
                source_short = f"Sampel {active_sample}"
            elif input_source == "Kamera":
                status_html = f'<span class="ik-det-live">Kamera aktif</span> · Input {img_size}×{img_size} px'
                source_short = "Kamera"
            else:
                status_html = f'Sumber aktif: <strong>Unggah Foto</strong> · Input {img_size}×{img_size} px'
                source_short = "Unggah Foto"
            upload_active = active_sample is None and input_source == "Unggah Foto"
            with tb_left:
                render_html(f'<div class="ik-det-toolbar-status">{status_html}</div>')
            with tb_mid:
                st.button(
                    "Unggah",
                    type="primary" if upload_active else "secondary",
                    use_container_width=True,
                    key="det_tb_upload",
                    on_click=_switch_to_source,
                    args=("Unggah Foto",),
                )
            with tb_right:
                st.button(
                    "Aktifkan Kamera",
                    type="secondary" if upload_active else "primary",
                    use_container_width=True,
                    key="det_tb_cam",
                    on_click=_switch_to_source,
                    args=("Kamera",),
                )

            mirror_preview = st.session_state.get("det_mirror_prev", True)
            crop_cam = st.session_state.get("det_crop_cam", True)
            mirror_input = st.session_state.get("det_mirror_ai", False)
            ratio_cam = st.session_state.get("det_ratio_cam", 0.75)
            mirror_up = st.session_state.get("det_mirror_up", False)
            crop_up = st.session_state.get("det_crop_up", False)
            ratio_up = st.session_state.get("det_ratio_up", 0.80)

            if active_sample is not None:
                sample_path = _find_sample_image_path(active_sample)
                if sample_path is not None:
                    raw_img = Image.open(sample_path)
                    processed_image = preprocess_pil(
                        raw_img, mirror=False, center_crop=False
                    )
            elif input_source == "Kamera":
                if mirror_preview:
                    inject_camera_mirror_css()
                cam_photo = st.camera_input(
                    "Ambil foto gestur tangan kanan",
                    key="det_cam_input",
                    label_visibility="collapsed",
                )
                if cam_photo is not None:
                    sig = _file_signature(cam_photo, "cam")
                    if sig != st.session_state.get("det_last_cam_sig"):
                        st.session_state["det_last_cam_sig"] = sig
                    raw_img = Image.open(cam_photo)
                    processed_image = preprocess_pil(
                        raw_img,
                        mirror=mirror_input,
                        center_crop=crop_cam,
                        crop_ratio=ratio_cam,
                    )
            else:
                uploaded = st.file_uploader(
                    "Pilih file gambar tangan (JPG, PNG, WEBP)",
                    type=["jpg", "jpeg", "png", "webp"],
                    key="det_uploader",
                )
                if uploaded is not None:
                    sig = _file_signature(uploaded, "up")
                    if sig != st.session_state.get("det_last_up_sig"):
                        st.session_state["det_last_up_sig"] = sig
                    raw_img = Image.open(uploaded)
                    processed_image = preprocess_pil(
                        raw_img,
                        mirror=mirror_up,
                        center_crop=crop_up,
                        crop_ratio=ratio_up,
                    )

            if processed_image is not None:
                preview_uri = _pil_to_data_uri(processed_image)
                render_html(
                    f"""
                    <div class="ik-det-viewport">
                        <img src="{preview_uri}" alt="Input gestur SIBI siap diproses" />
                        <div class="ik-roi-box">
                            <span class="ik-roi-corner ik-roi-tl"></span>
                            <span class="ik-roi-corner ik-roi-tr"></span>
                            <span class="ik-roi-corner ik-roi-bl"></span>
                            <span class="ik-roi-corner ik-roi-br"></span>
                            <span class="ik-roi-pill">ROI {img_size}×{img_size} px</span>
                        </div>
                    </div>
                    """
                )
            elif active_sample is None and input_source == "Unggah Foto":
                render_html(
                    f"""
                    <div class="ik-det-viewport ik-det-viewport-empty">
                        <div style="text-align:center;color:var(--ink-muted);padding:24px;max-width:340px;">
                            <div style="font-family:var(--font-display);font-weight:700;font-size:17px;color:var(--ink);">
                                Belum Ada Foto Dipilih
                            </div>
                            <p style="font-size:13px;margin:8px 0 0 0;line-height:1.55;">
                                Unggah gambar tangan kanan di atas atau klik salah satu sampel cepat di bawah.
                            </p>
                        </div>
                        <div class="ik-roi-box" style="width:170px;height:170px;">
                            <span class="ik-roi-corner ik-roi-tl"></span>
                            <span class="ik-roi-corner ik-roi-tr"></span>
                            <span class="ik-roi-corner ik-roi-bl"></span>
                            <span class="ik-roi-corner ik-roi-br"></span>
                            <span class="ik-roi-pill">ROI {img_size}×{img_size} px</span>
                        </div>
                    </div>
                    """
                )

            if active_sample is None:
                if input_source == "Kamera":
                    with st.expander("Opsi kamera & potong ROI", expanded=False):
                        o1, o2, o3 = st.columns(3)
                        with o1:
                            st.checkbox("Pratinjau cermin", value=True, key="det_mirror_prev")
                        with o2:
                            st.checkbox("Crop tengah", value=True, key="det_crop_cam")
                        with o3:
                            st.checkbox(
                                "Balik input AI",
                                value=False,
                                key="det_mirror_ai",
                                help="Biarkan nonaktif untuk tangan kanan.",
                            )
                        st.slider(
                            "Ukuran area potong tengah (ROI)",
                            min_value=0.45,
                            max_value=1.0,
                            value=0.75,
                            step=0.05,
                            disabled=not st.session_state.get("det_crop_cam", True),
                            key="det_ratio_cam",
                        )
                else:
                    with st.expander("Opsi penyesuaian foto", expanded=False):
                        u1, u2 = st.columns(2)
                        with u1:
                            st.checkbox("Balik horizontal foto", value=False, key="det_mirror_up")
                        with u2:
                            st.checkbox("Crop tengah persegi", value=False, key="det_crop_up")
                        st.slider(
                            "Rasio area crop",
                            min_value=0.45,
                            max_value=1.0,
                            value=0.80,
                            step=0.05,
                            disabled=not st.session_state.get("det_crop_up", False),
                            key="det_ratio_up",
                        )

            render_html(
                """
                <div class="ik-det-sample-head">
                    <span class="ik-det-sample-title">Sampel Citra Studio</span>
                    <span class="ik-det-sample-hint">Pilih untuk menguji keluaran ensemble tanpa kamera</span>
                </div>
                """
            )
            sample_cols = st.columns(len(DEMO_LETTERS), gap="small")
            for sc, ch in zip(sample_cols, DEMO_LETTERS):
                s_path = _find_sample_image_path(ch)
                s_uri = _sample_uri(ch, max_side=240)
                is_active = active_sample == ch
                tile_cls = (
                    "ik-det-sample-tile ik-det-sample-tile-active"
                    if is_active
                    else "ik-det-sample-tile"
                )
                thumb_html = (
                    f'<img src="{s_uri}" alt="Sampel huruf {ch}" />'
                    if s_uri
                    else _get_letter_svg(ch, 96)
                )
                with sc:
                    render_html(
                        f'<div class="ik-det-sample-wrap">'
                        f'<div class="{tile_cls}">{thumb_html}</div>'
                        f'</div>'
                    )
                    st.button(
                        f"Huruf {ch}",
                        type="primary" if is_active else "secondary",
                        disabled=s_path is None,
                        use_container_width=True,
                        key=f"det_sample_{ch}",
                        on_click=_select_detect_sample,
                        args=(ch,),
                    )

    # ==========================================================================
    # INFERENSI MODEL (SEBELUM RENDER PANEL KANAN)
    # ==========================================================================
    res_mv2 = None
    res_r50 = None
    cam_base = None
    pred_letter = ""
    pred_conf = 0.0
    margin = 0.0
    latency_ms = 0.0
    mode_tag = ""
    top5 = np.array([], dtype=np.int64)
    probs_final = None
    infer_error: Optional[str] = None

    if processed_image is not None:
        tf = make_transform(img_size, mean, std)
        img_tensor = tf(processed_image)
        cam_base = processed_image.resize((img_size, img_size), Image.Resampling.BILINEAR)
        try:
            with st.spinner("Menjalankan inferensi..."):
                if selected_mode in ("Soft Voting (Dual AI)", "MobileNetV2 (Cepat)"):
                    mv2_model, mv2_layer, mv2_dev = load_model(
                        "mobilenetv2", mv2_file, num_classes, head_hidden_dim
                    )
                    res_mv2 = _predict_with_cam(
                        mv2_model,
                        mv2_layer,
                        mv2_dev,
                        img_tensor,
                        cam_base.size,
                        use_gradcam=show_gradcam,
                    )
                if selected_mode in ("Soft Voting (Dual AI)", "ResNet50 (Detail)"):
                    r50_model, r50_layer, r50_dev = load_model(
                        "resnet50", r50_file, num_classes, head_hidden_dim
                    )
                    res_r50 = _predict_with_cam(
                        r50_model,
                        r50_layer,
                        r50_dev,
                        img_tensor,
                        cam_base.size,
                        use_gradcam=show_gradcam,
                    )

            if selected_mode == "Soft Voting (Dual AI)" and res_mv2 and res_r50:
                probs_final = alpha_mv2 * res_mv2[0] + (1.0 - alpha_mv2) * res_r50[0]
                latency_ms = res_mv2[1] + res_r50[1]
                mode_tag = "Prediksi Soft Voting Ensemble"
            elif selected_mode == "ResNet50 (Detail)" and res_r50:
                probs_final = res_r50[0]
                latency_ms = res_r50[1]
                mode_tag = "Prediksi ResNet50"
            elif res_mv2:
                probs_final = res_mv2[0]
                latency_ms = res_mv2[1]
                mode_tag = "Prediksi MobileNetV2"
            else:
                raise RuntimeError("Tidak ada output model yang tersedia.")

            top5 = np.argsort(probs_final)[::-1][:5]
            pred_idx = int(top5[0])
            pred_letter = class_names[pred_idx]
            pred_conf = float(probs_final[pred_idx])
            margin = (
                float(probs_final[int(top5[0])] - probs_final[int(top5[1])])
                if len(top5) > 1
                else pred_conf
            )
        except Exception as exc:
            infer_error = str(exc)
            res_mv2 = None
            res_r50 = None

    # ==========================================================================
    # KOLOM KANAN: HASIL PREDIKSI, KONTROL MODEL, TOP-5
    # ==========================================================================
    with col_right:
        with st.container(border=True):
            render_html('<div class="ik-det-marker"></div>')

            if infer_error:
                st.error(f"Gagal memuat model atau menjalankan deteksi: {infer_error}")
                st.caption("Pastikan file bobot `.pth` di folder `models/` cocok dengan `sibi_meta.json`.")
            elif probs_final is not None and pred_letter:
                p_left, p_right = st.columns([1.4, 1.0], gap="small")
                with p_left:
                    render_html(
                        f"""
                        <div class="ik-det-pred-label">{html.escape(mode_tag)}</div>
                        <div class="ik-det-pred-row">
                            <span class="ik-det-pred-letter">{html.escape(pred_letter)}</span>
                            <div>
                                <div class="ik-det-pred-conf">{format_id_percent(pred_conf, 2)}</div>
                                <div class="ik-det-pred-sub">
                                    Margin +{format_id_percent(margin, 1)} dari peringkat 2 · {format_id_int(latency_ms)} ms
                                </div>
                            </div>
                        </div>
                        """
                    )
                with p_right:
                    st.button(
                        "+ Tangkap Huruf",
                        type="primary",
                        use_container_width=True,
                        key="det_capture_btn",
                        on_click=_capture_letter,
                        args=(pred_letter, pred_conf, source_short),
                    )

                desc = _SIBI_GUIDE_MAP.get(pred_letter, {}).get("summary", "")
                if desc:
                    render_html(f'<p class="ik-det-pred-desc">{html.escape(desc)}</p>')

                if selected_mode == "Soft Voting (Dual AI)" and res_mv2 and res_r50:
                    mv2_i = int(np.argmax(res_mv2[0]))
                    r50_i = int(np.argmax(res_r50[0]))
                    agree = mv2_i == r50_i
                    render_html(
                        f"""
                        <div class="ik-det-model-compare">
                            <span>MobileNetV2: <strong class="ik-det-mnet">{class_names[mv2_i]} ({format_id_percent(float(res_mv2[0][mv2_i]), 1)})</strong></span>
                            <span>ResNet50: <strong class="ik-det-rnet">{class_names[r50_i]} ({format_id_percent(float(res_r50[0][r50_i]), 1)})</strong></span>
                            <span>Konsensus: <strong>{'Sepakat' if agree else 'Berbeda'}</strong></span>
                        </div>
                        """
                    )

                if pred_conf < 0.60:
                    render_html(
                        """
                        <div class="ik-warn-box" style="margin-top:10px;padding:11px 14px;font-size:13px;">
                            <strong>Keyakinan di bawah 60%.</strong>
                            Dekatkan tangan kanan ke kamera, perbaiki pencahayaan, dan pastikan gestur termasuk 24 huruf statis (A–I, K–Y).
                        </div>
                        """
                    )
            else:
                render_html(
                    """
                    <div class="ik-det-pred-label">Tips Akurasi Maksimal</div>
                    <h3 style="font-family:var(--font-display);font-size:18.5px;font-weight:700;color:var(--ink);margin:4px 0 6px 0;">
                        Siap Mendeteksi Huruf SIBI
                    </h3>
                    <ol class="ik-step-list" style="margin-top:8px;">
                        <li><strong>Gunakan tangan kanan &amp; cahaya cukup</strong> — model dilatih pada pose tangan kanan dengan pencahayaan depan yang merata.</li>
                        <li><strong>Latar kontras</strong> — hindari dinding yang mirip warna kulit agar kontur jari tetap tajam.</li>
                        <li><strong>Fokus di tengah bingkai</strong> — aktifkan crop tengah saat memakai webcam atau coba sampel cepat di kiri.</li>
                    </ol>
                    """
                )

            render_html('<hr class="ik-det-divider" />')
            st.radio(
                "Mode Inferensi",
                options=["Soft Voting (Dual AI)", "MobileNetV2 (Cepat)", "ResNet50 (Detail)"],
                horizontal=True,
                key="detect_mode",
            )
            mnet_pct = int(round(alpha_mv2 * 100))
            rnet_pct = 100 - mnet_pct
            alpha_note = (
                f"MNet {mnet_pct}% / ResNet {rnet_pct}%"
                if selected_mode == "Soft Voting (Dual AI)"
                else "Nonaktif (mode tunggal)"
            )
            render_html(
                f"""
                <div class="ik-det-sec-head" style="margin-top:2px;margin-bottom:0;">
                    <span class="ik-det-sec-title" style="font-size:13.5px;">Bobot Soft Voting (α)</span>
                    <span class="ik-det-sec-note">{alpha_note}</span>
                </div>
                """
            )
            st.slider(
                "Bobot α MobileNetV2",
                min_value=0.0,
                max_value=1.0,
                step=0.05,
                disabled=selected_mode != "Soft Voting (Dual AI)",
                label_visibility="collapsed",
                key="detect_alpha",
                help="Sisa bobot (1 − α) diberikan kepada ResNet50.",
            )
            st.toggle(
                "Tampilkan peta fokus Grad-CAM",
                key="detect_show_cam",
            )

            render_html('<hr class="ik-det-divider" />')
            softmax_note = (
                "Softmax gabungan"
                if selected_mode == "Soft Voting (Dual AI)"
                else ("Softmax MobileNetV2" if selected_mode == "MobileNetV2 (Cepat)" else "Softmax ResNet50")
            )
            render_html(
                f"""
                <div class="ik-det-sec-head">
                    <span class="ik-det-sec-title">Distribusi Probabilitas Top-5</span>
                    <span class="ik-det-sec-note" style="font-weight:500;">{softmax_note}</span>
                </div>
                """
            )
            if probs_final is not None and len(top5) > 0:
                bars_html = "".join(
                    _detect_bar_row_html(
                        class_names[int(idx)],
                        float(probs_final[int(idx)]),
                        is_top=(rank == 0),
                    )
                    for rank, idx in enumerate(top5)
                )
                render_html(bars_html)
            else:
                render_html(
                    '<p style="font-size:13px;color:var(--ink-muted);margin:4px 0 2px 0;">'
                    "Ambil foto, unggah citra, atau pilih sampel cepat untuk menampilkan distribusi probabilitas Top-5."
                    "</p>"
                )

            preset_target = (
                active_sample
                if active_sample in DEMO_LETTERS
                else (pred_letter if pred_letter in DEMO_LETTERS else None)
            )
            st.button(
                "Analisis Peta Fitur di Grad-CAM →",
                type="secondary",
                use_container_width=True,
                key="det_goto_gradcam",
                on_click=_go_to_gradcam,
                args=(preset_target,),
            )

    # ==========================================================================
    # BARIS BAWAH: SUSUN KATA + TANGKAPAN TERAKHIR
    # ==========================================================================
    bot_left, bot_right = col_left, col_right

    with bot_left:
        with st.container(border=True):
            render_html('<div class="ik-det-marker"></div>')
            render_html(
                """
                <div>
                    <h2 style="font-family:var(--font-display);font-size:16.5px;font-weight:700;color:var(--ink);margin:0;">
                        Susun Kata
                    </h2>
                    <p style="font-size:13px;color:var(--ink-muted);margin:3px 0 0 0;">
                        Rangkai huruf hasil tangkapan menjadi ejaan teks Bahasa Indonesia.
                    </p>
                </div>
                """
            )
            word_text = st.session_state.get("word_buffer", "")
            ac1, ac2, ac3, ac4, _ = st.columns([0.92, 0.92, 1.12, 0.88, 1.15], gap="small")
            with ac1:
                st.button(
                    "Spasi",
                    type="secondary",
                    use_container_width=True,
                    key="wb_space",
                    on_click=_append_word,
                    args=(" ",),
                )
            with ac2:
                st.button(
                    "Hapus",
                    type="secondary",
                    disabled=not bool(word_text),
                    use_container_width=True,
                    key="wb_back",
                    on_click=_backspace_word,
                )
            with ac3:
                st.button(
                    "Bersihkan",
                    type="secondary",
                    disabled=not bool(word_text),
                    use_container_width=True,
                    key="wb_clear",
                    on_click=_clear_word,
                )
            with ac4:
                _render_copy_button(word_text)

            if word_text:
                word_inner = f'<span class="ik-det-word-text">{html.escape(word_text)}</span>'
            else:
                word_inner = (
                    '<span class="ik-det-word-empty">'
                    "Belum ada huruf. Tekan “+ Tangkap Huruf” untuk mulai menyusun kata."
                    "</span>"
                )
            render_html(f'<div class="ik-det-word-box">{word_inner}</div>')

    with bot_right:
        with st.container(border=True):
            render_html('<div class="ik-det-marker"></div>')
            render_html(
                """
                <h2 style="font-family:var(--font-display);font-size:16.5px;font-weight:700;color:var(--ink);margin:0;">
                    Tangkapan Terakhir
                </h2>
                """
            )
            history = st.session_state.get("recent_captures", [])
            if not history:
                render_html(
                    '<p style="font-size:13px;color:var(--ink-muted);margin:6px 0 2px 0;">'
                    "Riwayat akan terisi setiap kali Anda menekan “+ Tangkap Huruf”."
                    "</p>"
                )
            else:
                rows_html = "".join(
                    f"""
                    <div class="ik-det-log-item">
                        <div class="ik-det-log-left">
                            <span class="ik-det-log-letter">{html.escape(item["letter"])}</span>
                            <span class="ik-det-log-src">{html.escape(item["source"])}</span>
                        </div>
                        <div class="ik-det-log-right">
                            <span class="ik-det-log-conf">{format_id_percent(float(item["confidence"]), 1)}</span>
                            <span class="ik-det-log-time">{html.escape(item["time"])}</span>
                        </div>
                    </div>
                    """
                    for item in history
                )
                render_html(rows_html)

    # ==========================================================================
    # PANEL GRAD-CAM RINGKAS (FITUR BAWAAN)
    # ==========================================================================
    if processed_image is not None and show_gradcam and cam_base is not None and (res_mv2 or res_r50):
        st.write("")
        with st.container(border=True):
            render_html('<div class="ik-det-marker"></div>')
            render_html(
                """
                <div class="ik-det-sec-head" style="margin-bottom:2px;">
                    <h2 style="font-family:var(--font-display);font-size:16.5px;font-weight:700;color:var(--ink);margin:0;">
                        Area Fokus AI (Grad-CAM)
                    </h2>
                    <span class="ik-det-sec-note" style="font-weight:500;">Colormap turbo · Lapisan konvolusi akhir</span>
                </div>
                <p style="font-size:13px;color:var(--ink-muted);margin:0 0 8px 0;">
                    Bagian hangat menandai kontur jari dan telapak tangan yang paling memengaruhi skor prediksi.
                </p>
                """
            )
            if selected_mode == "Soft Voting (Dual AI)" and res_mv2 and res_r50:
                gc1, gc2, gc3 = st.columns(3, gap="medium")
                with gc1:
                    st.image(
                        cam_base,
                        caption=f"Input ({img_size}×{img_size})",
                        use_container_width=True,
                    )
                with gc2:
                    if res_mv2[2] is not None:
                        p_m = int(np.argmax(res_mv2[0]))
                        st.image(
                            _render_cam_image(cam_base, res_mv2[2], "turbo", 0.48),
                            caption=f"MobileNetV2: {class_names[p_m]} ({format_id_percent(float(res_mv2[0][p_m]), 1)})",
                            use_container_width=True,
                        )
                with gc3:
                    if res_r50[2] is not None:
                        p_r = int(np.argmax(res_r50[0]))
                        st.image(
                            _render_cam_image(cam_base, res_r50[2], "turbo", 0.48),
                            caption=f"ResNet50: {class_names[p_r]} ({format_id_percent(float(res_r50[0][p_r]), 1)})",
                            use_container_width=True,
                        )
            else:
                active_res = res_r50 if selected_mode == "ResNet50 (Detail)" else res_mv2
                active_lbl = "ResNet50" if selected_mode == "ResNet50 (Detail)" else "MobileNetV2"
                if active_res and active_res[2] is not None:
                    p_a = int(np.argmax(active_res[0]))
                    gc1, gc2 = st.columns(2, gap="medium")
                    with gc1:
                        st.image(
                            cam_base,
                            caption=f"Input ({img_size}×{img_size})",
                            use_container_width=True,
                        )
                    with gc2:
                        st.image(
                            _render_cam_image(cam_base, active_res[2], "turbo", 0.48),
                            caption=f"{active_lbl}: {class_names[p_a]} ({format_id_percent(float(active_res[0][p_a]), 1)})",
                            use_container_width=True,
                        )

# ==============================================================================
# HALAMAN 2: PETA FOKUS GRAD-CAM
# ==============================================================================
def _set_gradcam_preset(letter: str) -> None:
    st.session_state["gradcam_preset"] = letter
    # ganti key uploader agar unggahan lama tidak menimpa sampel
    st.session_state["gc_up_n"] = st.session_state.get("gc_up_n", 0) + 1
    st.query_params["page"] = "gradcam"
    st.query_params["preset"] = letter


_GC_CSS = """<style>
.st-key-gc_src, .st-key-gc_view, .st-key-gc_param {background:var(--surface);border-radius:14px;padding:18px 20px;}
.st-key-gc_src [data-testid="stMarkdownContainer"], .st-key-gc_view [data-testid="stMarkdownContainer"],
.st-key-gc_param [data-testid="stMarkdownContainer"] {margin-bottom:0 !important;}
.st-key-gc_src [data-testid="stFileUploaderDropzone"] {border:1px dashed var(--line);}
.st-key-gc_src [data-testid="stFileUploaderDropzone"] {background:var(--canvas);border-radius:10px;padding:14px 16px;min-height:74px;}
.st-key-gc_src [data-testid="stFileUploaderDropzone"]:has([data-testid="stFileUploaderDropzoneInstructions"]) button {font-size:0 !important;width:44px;height:44px;min-height:44px;padding:0;}
.st-key-gc_src [data-testid="stFileUploaderDropzone"]:has([data-testid="stFileUploaderDropzoneInstructions"]) button * {display:none;}
.st-key-gc_src [data-testid="stFileUploaderDropzone"]:has([data-testid="stFileUploaderDropzoneInstructions"]) button::after {content:"\\2912";font-size:22px;}
.st-key-gc_src [data-testid="stFileUploaderDropzoneInstructions"] > * {display:none;}
.st-key-gc_src [data-testid="stFileUploaderDropzoneInstructions"]::after {white-space:pre-line;font-size:12.5px;line-height:1.7;color:var(--ink-muted);content:"Unggah gambar tangan (JPG, PNG, WebP)\\A Klik atau seret berkas ke sini · Dipotong otomatis persegi";}
.st-key-gc_param button, .st-key-gc_view button {padding:0 4px !important;min-height:36px;}
.st-key-gc_param button p, .st-key-gc_view button p {font-size:13px !important;white-space:nowrap;}
.st-key-gc_param [data-testid="stHorizontalBlock"], .st-key-gc_view [data-testid="stHorizontalBlock"] {gap:6px;}
.gc-line {height:1px;background:var(--line);margin:6px 0;}
[data-testid="stColumn"]:has(.st-key-gc_view) > div, [data-testid="stColumn"]:has(.st-key-gc_param) > div,
[data-testid="stLayoutWrapper"]:has(> .st-key-gc_view), [data-testid="stLayoutWrapper"]:has(> .st-key-gc_param),
.st-key-gc_view, .st-key-gc_param {flex:1 !important;}
.st-key-gc_param [data-testid="stSliderThumbValue"], .st-key-gc_param [data-testid="stSliderTickBar"],
.st-key-gc_param [data-testid="stSliderTickBarMin"], .st-key-gc_param [data-testid="stSliderTickBarMax"] {display:none;}
.st-key-gc_view img {border-radius:8px;}
.gc-muted {font-size:13px;color:var(--ink-muted);}
.gc-row {display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;}
.gc-bar {height:10px;border-radius:6px;width:min(100%,390px);}
.gc-table {width:100%;border-collapse:collapse;font-size:13.5px;}
.gc-table td, .gc-table th {border:0 !important;padding:6px 0 !important;text-align:right;}
.gc-table td:first-child, .gc-table th:first-child {text-align:left;font-weight:700;}
.gc-table td:last-child {color:var(--accent);font-weight:700;}
</style>"""


def _gc_pick(key: str, value: str) -> None:
    st.session_state[key] = value


def _gc_choice(label: str, options: list[str], key: str, cols=None) -> str:
    current = st.session_state.setdefault(key, options[0])
    if label:
        render_html(f'<div class="gc-muted">{label}</div>')
    for col, opt in zip(cols or st.columns(len(options), gap="small"), options):
        col.button(
            opt, key=f"{key}_{options.index(opt)}", use_container_width=True,
            type="primary" if opt == current else "secondary",
            on_click=_gc_pick, args=(key, opt),
        )
    return current


def render_gradcam(meta: dict) -> None:
    class_names: list[str] = meta["class_names"]
    num_classes = int(meta["num_classes"])
    img_size = int(meta["img_size"])
    head_dim = int(meta.get("head_hidden_dim", 256))

    url_preset = _get_query_str("preset", "").upper()
    if url_preset in DEMO_LETTERS and st.session_state.get("gradcam_last_url_preset") != url_preset:
        st.session_state["gradcam_preset"] = url_preset
        st.session_state["gradcam_last_url_preset"] = url_preset
    st.session_state.setdefault("gradcam_preset", DEMO_LETTERS[0])

    render_html(_GC_CSS)
    h1, h2 = st.columns([3.0, 1.0], gap="medium", vertical_alignment="center")
    with h1:
        render_html(
            '<div><h1 class="ik-page-title">Unggah Citra &amp; Grad-CAM</h1>'
            '<p class="ik-page-sub">Unggah foto isyarat tangan atau pilih sampel untuk memeriksa area piksel '
            'yang menjadi fokus keputusan MobileNetV2, ResNet50, dan Soft Voting Ensemble.</p></div>'
        )
    download_slot = h2.empty()

    # Kartu sumber citra
    with st.container(border=True, key="gc_src"):
        up_col, sample_col = st.columns([1.0, 1.0], gap="medium")
        with up_col:
            uploaded = st.file_uploader(
                "Unggah gambar tangan (JPG, PNG, WebP)",
                label_visibility="collapsed",
                type=["jpg", "jpeg", "png", "webp"],
                key=f"gc_uploader_{st.session_state.get('gc_up_n', 0)}",
            )
        with sample_col:
            render_html('<div class="gc-muted">Atau gunakan sampel dataset studio:</div>')
            thumbs = ""
            for col, ch in zip(st.columns(len(DEMO_LETTERS), gap="small"), DEMO_LETTERS):
                uri = _sample_uri(ch, max_side=96)
                if uri:
                    thumbs += (
                        f".st-key-gc_preset_{ch} button {{min-height:50px;"
                        f"background-image:url('{uri}') !important;background-repeat:no-repeat !important;"
                        f"background-position:8px center !important;background-size:36px 36px !important;}}"
                    )
                col.button(
                    ch,
                    type="primary" if uploaded is None and st.session_state["gradcam_preset"] == ch else "secondary",
                    use_container_width=True,
                    disabled=_find_sample_image_path(ch) is None,
                    key=f"gc_preset_{ch}",
                    on_click=_set_gradcam_preset,
                    args=(ch,),
                )
            render_html(f"<style>{thumbs}</style>")

    if uploaded is not None:
        image = preprocess_pil(Image.open(uploaded))
        source_label = "Unggahan"
    else:
        sel = st.session_state["gradcam_preset"]
        path = _find_sample_image_path(sel)
        if path is None:
            st.info("Unggah foto gestur tangan, atau tambahkan sampel di folder `assets/alphabet/`.")
            return
        image = preprocess_pil(Image.open(path))
        source_label = f"Sampel Huruf {sel}"

    col_vis, col_par = st.columns([2.1, 1.0], gap="medium")
    options_box = st.container()

    with col_par:
        param_box = st.container(border=True, key="gc_param")
    with param_box:
        st.markdown("**Parameter Interpretabilitas**")
        focus = _gc_choice("Sumber Layer Konvolusi", ["Ensemble", "MNetV2", "ResNet50"], "gc_focus")
        cmap_choice = _gc_choice("Skala Warna (Colormap)", ["Turbo", "Inferno", "Viridis"], "gc_cmap_seg")
        def _label(name: str, value: str) -> None:
            render_html(f'<div class="gc-row gc-muted"><span>{name}</span><b>{value}</b></div>')

        _label("Opasitas Heatmap", f"{st.session_state.get('gc_opacity_pct', 68)}%")
        opacity = st.slider(
            "Opasitas Heatmap", 15, 90, 68, key="gc_opacity_pct", label_visibility="collapsed"
        ) / 100.0
        _label("Bobot Soft Voting (α MNetV2)", format_id_decimal(st.session_state.get("gc_alpha", 0.45), 2))
        alpha_w = st.slider(
            "Bobot Soft Voting", 0.0, 1.0, 0.45, 0.05,
            disabled=focus != "Ensemble", key="gc_alpha", label_visibility="collapsed",
        )

    # Fitur lama tetap tersedia, dilipat agar tampilan tetap bersih
    with options_box:
        with st.expander("Opsi lanjutan", expanded=False):
            mirror = st.checkbox("Balik horizontal", key="gc_mirror")
            crop = st.checkbox("Crop tengah persegi", value=True, key="gc_crop")
            ratio = st.slider("Rasio crop", 0.45, 1.0, 1.0, 0.05, disabled=not crop, key="gc_ratio_adv")
            use_jet = st.checkbox("Pakai colormap Jet", key="gc_jet")
            latency_slot = st.empty()
    if use_jet:
        cmap_choice = "Jet"
    image = preprocess_pil(
        image, mirror=mirror, center_crop=crop and (uploaded is not None or ratio < 1.0), crop_ratio=ratio
    )
    cmap_key = COLORMAP_LABELS[cmap_choice]
    # alpha hanya bisa diubah di mode Ensemble
    alpha_w = alpha_w if focus == "Ensemble" else 0.45

    tensor = make_transform(img_size, meta["mean"], meta["std"])(image)
    cam_base = image.resize((448, 448), Image.Resampling.BILINEAR)

    try:
        results = {}
        with st.spinner("Menghitung peta aktivasi Grad-CAM..."):
            for name in ("mobilenetv2", "resnet50"):
                model, layer, device = load_model(
                    name, meta["models"][name]["weights_file"], num_classes, head_dim
                )
                results[name] = _predict_with_cam(model, layer, device, tensor, cam_base.size)
    except Exception as exc:
        st.error(f"Gagal memproses Grad-CAM: {exc}")
        return

    m_probs, m_ms, m_cam = results["mobilenetv2"]
    r_probs, r_ms, r_cam = results["resnet50"]
    latency_slot.caption(
        f"Latensi: MobileNetV2 {format_id_int(m_ms)} ms · ResNet50 {format_id_int(r_ms)} ms"
    )
    if m_cam is None or r_cam is None:
        st.error("Peta Grad-CAM tidak berhasil dihitung.")
        return
    vote = alpha_w * m_probs + (1.0 - alpha_w) * r_probs

    if focus == "MNetV2":
        probs, cam = m_probs, m_cam
    elif focus == "ResNet50":
        probs, cam = r_probs, r_cam
    else:
        probs, cam = vote, _normalize_cam(alpha_w * m_cam + (1.0 - alpha_w) * r_cam)

    overlay = _render_cam_image(cam_base, cam, cmap_key, opacity)
    buf = io.BytesIO()
    overlay.save(buf, format="PNG")
    download_slot.download_button(
        "Unduh Grad-CAM (PNG)", buf.getvalue(), "gradcam.png", "image/png",
        use_container_width=True,
    )

    peak_y, peak_x = np.unravel_index(int(np.argmax(cam)), cam.shape)
    pos = f"({peak_x / cam.shape[1] * 100:.0f}%, {peak_y / cam.shape[0] * 100:.0f}%)"

    with col_vis:
        with st.container(border=True, key="gc_view"):
            t1, *tabs = st.columns([1.5, 1.0, 0.85, 0.85], vertical_alignment="center")
            with t1:
                render_html(f'<div><b>{html.escape(source_label)}</b> <span class="gc-muted">· {img_size}×{img_size} px</span></div>')
            view = _gc_choice("", ["Berdampingan", "Hamparan", "Peta Saja"], "gc_view_seg", cols=tabs)
            render_html('<div class="gc-line"></div>')
            if view == "Berdampingan":
                v1, v2 = st.columns(2, gap="medium")
                v1.caption("Citra Masukan (Preprocessed)")
                v1.image(cam_base, use_container_width=True)
                v2.caption(f"Overlay Grad-CAM · {focus}")
                v2.image(overlay, use_container_width=True)
            else:
                shown = overlay if view == "Hamparan" else _render_cam_image(cam_base, cam, cmap_key, opacity, True)
                _, mid, _ = st.columns([1, 3, 1])
                mid.image(shown, use_container_width=True)
            render_html(
                f"""
                <div class="gc-line"></div>
                <div class="gc-row">
                    <div style="flex:1;max-width:390px;">
                        <div class="gc-row gc-muted"><span>0,00 (Rendah)</span><span>0,50</span><span>1,00 (Fokus Tinggi)</span></div>
                        <div class="gc-bar" style="background:{COLORMAP_GRADIENTS[cmap_key]};"></div>
                    </div>
                    <div class="gc-muted">Puncak: <b>{pos}</b> &nbsp; Area aktif: <b>{format_id_percent(float((cam >= 0.6).mean()), 0)}</b></div>
                </div>
                <p class="gc-muted" style="margin:10px 0 0 0;">Peta aktivasi dihitung dari gradien lapisan konvolusi terakhir. Mode Ensemble menggabungkan peta kedua model sesuai nilai α.</p>
                """
            )

    with param_box:
        best = int(np.argmax(probs))
        rows = "".join(
            f"<tr><td>{class_names[i]}</td><td>{format_id_percent(float(m_probs[i]), 1)}</td>"
            f"<td>{format_id_percent(float(r_probs[i]), 1)}</td><td>{format_id_percent(float(vote[i]), 1)}</td></tr>"
            for i in np.argsort(vote)[::-1][:5]
        )
        render_html(
            f"""
            <div class="gc-line"></div>
            <div class="gc-row">
                <div><div class="gc-muted">Klasifikasi Akhir</div>
                <div style="font-size:30px;font-weight:800;color:var(--ink);">Huruf {class_names[best]}</div></div>
                <div style="font-size:24px;font-weight:800;color:var(--accent);">{format_id_percent(float(probs[best]), 2)}</div>
            </div>
            <table class="gc-table"><tr><th>Kelas</th><th>MNet</th><th>ResNet</th><th>Vote</th></tr>{rows}</table>
            """
        )


# ==============================================================================
# HALAMAN 3: KAMUS ALFABET VISUAL
# ==============================================================================
_DICT_CSS = """<style>
/* filter kategori */
.st-key-dict_seg {background:#E9EEF0;border:1px solid var(--line);border-radius:10px;padding:4px;}
.st-key-dict_seg [data-testid="stHorizontalBlock"] {gap:2px !important;}
.st-key-dict_seg button {background:transparent !important;border:0 !important;box-shadow:none !important;
  color:var(--ink-secondary) !important;min-height:32px;padding:0 6px !important;border-radius:7px;}
.st-key-dict_seg button p {font-size:13.5px !important;white-space:nowrap;}
.st-key-dict_seg button[kind="primary"], .st-key-dict_seg button[data-testid="stBaseButton-primary"] {
  background:#FFFFFF !important;color:var(--ink) !important;box-shadow:0 1px 3px rgba(16,24,28,.1) !important;}
/* kolom pencarian */
.st-key-dict_search [data-baseweb="input"], .st-key-dict_search [data-baseweb="base-input"] {background:#FFFFFF !important;border-radius:8px;}
.st-key-dict_search input {height:42px;padding-left:40px !important;font-size:13.5px;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='none' stroke='%2364757C' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='7' cy='7' r='5'/%3E%3Cpath d='M11 11l4 4'/%3E%3C/svg%3E") no-repeat 14px center !important;}
</style>"""


def _select_dict_letter(letter: str) -> None:
    st.session_state["dict_selected"] = letter
    st.query_params["page"] = "dictionary"
    st.query_params["letter"] = letter


def render_dictionary(meta: dict) -> None:
    class_names: list[str] = list(meta.get("class_names", STATIC_LETTERS))

    url_letter = _get_query_str("letter", "").upper()
    if url_letter in DICT_BY_LETTER and st.session_state.get("dict_last_url_letter") != url_letter:
        st.session_state["dict_selected"] = url_letter
        st.session_state["dict_last_url_letter"] = url_letter
    st.session_state.setdefault("dict_selected", "A")

    _page_header(
        "Kamus Alfabet Visual SIBI",
        "Telusuri panduan posisi jari untuk 24 huruf statis lengkap dengan kategori bentuk, "
        "langkah pembentukan, dan pasangan huruf yang paling sering tertukar.",
    )

    render_html(_DICT_CSS)
    f1, f2 = st.columns([2.6, 1.0], gap="medium", vertical_alignment="center")
    with f1:
        with st.container(key="dict_seg"):
            selected_cat = _gc_choice(
                "", list(SIBI_CATEGORIES), "dict_category",
                cols=st.columns([0.9, 0.8, 1.15, 1.2, 1.6], gap="small"),
            )
    with f2:
        search_q = st.text_input(
            "Cari huruf",
            placeholder="Cari huruf atau posisi jari...",
            label_visibility="collapsed",
            key="dict_search",
        ).strip().upper()

    filtered = [
        entry
        for entry in SIBI_DICTIONARY
        if entry["letter"] in class_names
        and (selected_cat == "Semua" or entry["category"] == selected_cat)
        and (not search_q or search_q in entry["letter"] or search_q.lower() in entry["summary"].lower())
    ]

    # Detail huruf aktif
    active_letter = st.session_state.get("dict_selected", "A")
    if active_letter not in DICT_BY_LETTER:
        active_letter = filtered[0]["letter"] if filtered else "A"
    active_entry = DICT_BY_LETTER[active_letter]
    active_uri = _sample_uri(active_letter, max_side=640)
    active_media = (
        f'<img src="{active_uri}" alt="Isyarat huruf {active_letter}" />'
        if active_uri
        else _get_letter_svg(active_letter, 180)
    )
    steps_html = "".join(
        f'<div style="display:grid;grid-template-columns:36px 1fr;align-items:baseline;padding:11px 0;'
        f'border-top:1px solid var(--line);font-size:14.5px;color:var(--ink-secondary);">'
        f'<b style="color:var(--accent);">{n}.</b><span>{html.escape(step)}</span></div>'
        for n, step in enumerate(active_entry["steps"], 1)
    )
    confused_chips = "".join(
        f'<a class="ik-chip-soft" style="text-decoration:none;margin-right:6px;" '
        f'href="?page=dictionary&letter={ch}" target="_self">Huruf {ch}</a>'
        for ch in active_entry["confused_with"]
    )

    render_html(
        f"""
        <div class="ik-detail-panel" style="margin-bottom:24px;">
            <div style="display:grid;grid-template-columns:minmax(180px,240px) minmax(0,1fr);gap:28px;align-items:center;">
                <div class="ik-detail-media">{active_media}</div>
                <div>
                    <span class="ik-chip-soft">{html.escape(active_entry['category'])}</span>
                    <h2 style="margin:8px 0 0 0 !important;padding:0 0 10px 0 !important;">Huruf {html.escape(active_letter)}</h2>
                    <div style="border-top:1px solid var(--line);padding:12px 0;font-size:15.5px;font-weight:600;color:var(--ink);">
                        {html.escape(active_entry['summary'])}
                    </div>
                    {steps_html}
                    <div style="border-top:1px solid var(--line);padding-top:12px;display:flex;justify-content:space-between;align-items:center;gap:12px;font-size:13.5px;">
                        <strong style="color:var(--ink);">Sering tertukar dengan:</strong>
                        <span>{confused_chips}</span>
                    </div>
                </div>
            </div>
        </div>
        """
    )

    if not filtered:
        st.warning("Huruf tidak ditemukan. Perlu diingat huruf J dan Z belum didukung pada mode statis.")
    else:
        cols_per_row = 6
        for start in range(0, len(filtered), cols_per_row):
            row = filtered[start : start + cols_per_row]
            cols = st.columns(cols_per_row, gap="small")
            for col, entry in zip(cols, row):
                ch = entry["letter"]
                uri = _sample_uri(ch, max_side=280)
                media = f'<img src="{uri}" alt="Huruf {ch}" />' if uri else _get_letter_svg(ch, 96)
                tile_cls = "ik-dict-tile ik-dict-tile-active" if ch == active_letter else "ik-dict-tile"
                with col:
                    render_html(
                        f"""
                        <div class="{tile_cls}">
                            <div class="ik-dict-thumb">{media}</div>
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;">
                                <strong style="font-family:var(--font-display);font-size:16px;color:var(--ink);">{ch}</strong>
                                <span style="font-size:11.5px;color:var(--ink-muted);">{html.escape(entry['category'])}</span>
                            </div>
                        </div>
                        """
                    )
                    st.button(
                        f"Detail {ch}",
                        type="primary" if ch == active_letter else "secondary",
                        use_container_width=True,
                        key=f"dict_btn_{ch}",
                        on_click=_select_dict_letter,
                        args=(ch,),
                    )

    st.write("")
    render_html(
        """
        <div class="ik-warn-box">
            <strong>Mengapa huruf J dan Z belum tersedia?</strong><br>
            Dalam SIBI, huruf <b>J</b> dan <b>Z</b> melibatkan gerakan tangan yang berpindah posisi.
            Versi ini membaca satu citra diam sehingga cakupan dibatasi pada 24 huruf statis (A–I dan K–Y).
        </div>
        """
    )

    if not any(_sample_uri(ch, max_side=200) for ch in class_names):
        st.info(
            "Foto sampel per huruf belum ditemukan di `assets/alphabet/`. "
            "Jalankan `python generate_thumbnails.py` satu kali untuk menampilkan foto dataset asli."
        )
        with st.expander("Lihat cuplikan 24 huruf dari reports/eda_samples.png", expanded=False):
            _show_report_image("eda_samples.png", "Kumpulan contoh 24 kelas alfabet SIBI.")


# ==============================================================================
# HALAMAN 4: EVALUASI & AKURASI
# ==============================================================================
def render_evaluation(meta: dict, comp_df: Optional[pd.DataFrame]) -> None:
    d_info = meta.get("dataset_info", {})
    split_c = d_info.get("split_counts", {})
    total_img = int(d_info.get("total_clean_images", 5280))
    test_count = int(split_c.get("test", 792))
    val_count = int(split_c.get("val", 792))
    train_count = int(split_c.get("train", 3696))
    num_classes = int(meta.get("num_classes", 24))
    source_url = _get_source_url(meta)

    mv2_m = meta.get("models", {}).get("mobilenetv2", {}).get("metrics", {})
    r50_m = meta.get("models", {}).get("resnet50", {}).get("metrics", {})
    ens_m = meta.get("ensemble_metrics", {})

    acc_keys = ("Test Accuracy", "test_accuracy", "Accuracy", "accuracy")
    f1_keys = ("Macro F1", "macro_f1", "F1")
    prec_keys = ("Precision", "Macro Precision", "precision")
    rec_keys = ("Recall", "Macro Recall", "recall")
    lat_keys = ("Inference (ms/img)", "Inference Time (ms)", "Avg Latency (ms)", "CPU Latency (ms)")
    size_keys = ("Size (MB)", "size_mb")

    mv2_acc = _as_ratio(_metric_float(mv2_m, acc_keys, 0.9684))
    r50_acc = _as_ratio(_metric_float(r50_m, acc_keys, 0.9773))
    ens_acc = _as_ratio(_metric_float(ens_m, acc_keys, 781 / 792))

    mv2_f1 = _as_ratio(_metric_float(mv2_m, f1_keys, 0.9681))
    r50_f1 = _as_ratio(_metric_float(r50_m, f1_keys, 0.9770))
    ens_f1 = _as_ratio(_metric_float(ens_m, f1_keys, 0.9861))

    mv2_prec = _as_ratio(_metric_float(mv2_m, prec_keys, mv2_f1))
    r50_prec = _as_ratio(_metric_float(r50_m, prec_keys, r50_f1))
    ens_prec = _as_ratio(_metric_float(ens_m, prec_keys, 0.9866))

    mv2_rec = _as_ratio(_metric_float(mv2_m, rec_keys, mv2_acc))
    r50_rec = _as_ratio(_metric_float(r50_m, rec_keys, r50_acc))
    ens_rec = _as_ratio(_metric_float(ens_m, rec_keys, ens_acc))

    mv2_lat = _metric_float(mv2_m, lat_keys, 18.0)
    r50_lat = _metric_float(r50_m, lat_keys, 41.0)
    ens_lat = _metric_float(ens_m, lat_keys, mv2_lat + r50_lat)

    mv2_size = _metric_float(mv2_m, size_keys, 4.9)
    r50_size = _metric_float(r50_m, size_keys, 47.6)
    ens_size = _metric_float(ens_m, size_keys, mv2_size + r50_size)

    r50_file = meta.get("models", {}).get("resnet50", {}).get("weights_file", "")
    r50_fp16_mb = get_file_size_mb(MODELS_DIR / r50_file) if r50_file else None

    _page_header(
        "Laporan Evaluasi & Akurasi",
        f"Evaluasi menyeluruh performa model tunggal dan Soft Voting Ensemble pada "
        f"{format_id_int(test_count)} citra uji ({num_classes} huruf statis).",
    )

    render_html(
        f"""
        <div class="ik-kpi-strip">
            <div class="ik-kpi-cell">
                <div class="ik-kpi-lbl">Akurasi Ensemble</div>
                <div class="ik-kpi-val" style="color:var(--accent);">{format_id_percent(ens_acc, 2)}</div>
                <div class="ik-kpi-sub">Tertinggi dibanding model tunggal</div>
            </div>
            <div class="ik-kpi-cell">
                <div class="ik-kpi-lbl">Macro F1</div>
                <div class="ik-kpi-val">{format_id_decimal(ens_f1, 4)}</div>
                <div class="ik-kpi-sub">Seimbang di {num_classes} kelas</div>
            </div>
            <div class="ik-kpi-cell">
                <div class="ik-kpi-lbl">Latensi Rata-rata</div>
                <div class="ik-kpi-val">{format_id_int(ens_lat)} ms</div>
                <div class="ik-kpi-sub">Inferensi CPU gabungan</div>
            </div>
            <div class="ik-kpi-cell">
                <div class="ik-kpi-lbl">Citra Uji</div>
                <div class="ik-kpi-val">{format_id_int(test_count)}</div>
                <div class="ik-kpi-sub">15% split dari {format_id_int(total_img)} citra</div>
            </div>
        </div>
        """
    )

    st.markdown("### Perbandingan Model Tunggal & Ensemble")
    render_html(
        f"""
        <div class="ik-table-wrap">
            <table class="ik-table">
                <thead>
                    <tr>
                        <th>Model</th>
                        <th class="num">Akurasi</th>
                        <th class="num">Precision</th>
                        <th class="num">Recall</th>
                        <th class="num">Macro F1</th>
                        <th class="num">Latensi</th>
                        <th class="num">Ukuran</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>MobileNetV2</td>
                        <td class="num">{format_id_percent(mv2_acc, 2)}</td>
                        <td class="num">{format_id_decimal(mv2_prec, 4)}</td>
                        <td class="num">{format_id_decimal(mv2_rec, 4)}</td>
                        <td class="num">{format_id_decimal(mv2_f1, 4)}</td>
                        <td class="num">{format_id_int(mv2_lat)} ms</td>
                        <td class="num">{format_id_decimal(mv2_size, 2)} MB</td>
                    </tr>
                    <tr>
                        <td>ResNet50</td>
                        <td class="num">{format_id_percent(r50_acc, 2)}</td>
                        <td class="num">{format_id_decimal(r50_prec, 4)}</td>
                        <td class="num">{format_id_decimal(r50_rec, 4)}</td>
                        <td class="num">{format_id_decimal(r50_f1, 4)}</td>
                        <td class="num">{format_id_int(r50_lat)} ms</td>
                        <td class="num">{format_id_decimal(r50_size, 2)} MB</td>
                    </tr>
                    <tr class="ik-row-best">
                        <td>Soft Voting Ensemble (Default)</td>
                        <td class="num">{format_id_percent(ens_acc, 2)}</td>
                        <td class="num">{format_id_decimal(ens_prec, 4)}</td>
                        <td class="num">{format_id_decimal(ens_rec, 4)}</td>
                        <td class="num">{format_id_decimal(ens_f1, 4)}</td>
                        <td class="num">{format_id_int(ens_lat)} ms</td>
                        <td class="num">{format_id_decimal(ens_size, 2)} MB</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """
    )

    render_html(
        f"""
        <div class="ik-card" style="margin-bottom:24px;">
            <div style="font-size:14px;font-weight:700;color:var(--ink);margin-bottom:14px;">
                Visualisasi Selisih Akurasi (Skala 94%–100%)
            </div>
            {_bar_row_html("MobileNetV2", mv2_acc, "#2C6E91", low=94.0)}
            {_bar_row_html("ResNet50", r50_acc, "#9A5B25", low=94.0)}
            {_bar_row_html("Soft Voting Ensemble", ens_acc, "#0F5C52", low=94.0)}
        </div>
        """
    )

    tab_perf, tab_data, tab_limits = st.tabs(
        ["Grafik Pelatihan & Konfusi", "Data & Sumber", "Batasan Sistem"]
    )

    with tab_perf:
        if comp_df is not None:
            st.markdown("#### Tabel CSV Evaluasi (`model_comparison.csv`)")
            st.dataframe(comp_df, use_container_width=True, hide_index=True)

        if r50_fp16_mb is not None and r50_file:
            st.caption(
                f"Ukuran ResNet50 di aplikasi web memakai file `{r50_file}` "
                f"({format_id_decimal(r50_fp16_mb, 2)} MB terkompresi) yang dikonversi otomatis ke FP32 saat inferensi CPU."
            )

        _show_report_image(
            "gradcam_comparison.png",
            "Perbandingan peta fokus MobileNetV2 dan ResNet50 pada sampel uji.",
        )
        _show_report_image(
            "training_curves_comparison.png",
            "Kurva akurasi dan loss pelatihan dua tahap (transfer learning dilanjutkan fine-tuning).",
        )
        g1, g2 = st.columns(2, gap="medium")
        with g1:
            _show_report_image(
                "confusion_matrices.png",
                f"Matriks konfusi pada {format_id_int(test_count)} citra uji.",
            )
        with g2:
            _show_report_image(
                "f1_per_class.png",
                f"Skor F1 pada seluruh {num_classes} huruf alfabet statis.",
            )

    with tab_data:
        per_class = total_img // num_classes if num_classes else 0
        st.markdown(
            f"""
            * **Dataset:** {d_info.get('name', 'Sistem Isyarat Bahasa Indonesia (SIBI)')}
            * **Sumber resmi:** [{source_url}]({source_url})
            * **Total citra bersih:** {format_id_int(total_img)} citra ({per_class} per kelas)
            * **Pembagian 70/15/15:** {format_id_int(train_count)} latih, {format_id_int(val_count)} validasi, {format_id_int(test_count)} uji
            * **Ukuran input:** {meta.get('img_size', 224)}×{meta.get('img_size', 224)} piksel (normalisasi ImageNet)
            """
        )
        _show_report_image("eda_distribution.png", "Distribusi jumlah citra di 24 kelas.")
        _show_report_image("eda_samples.png", "Contoh visual dari seluruh 24 kelas.")

    with tab_limits:
        c_l1, c_l2 = st.columns(2, gap="medium")
        with c_l1:
            render_html(
                """
                <div class="ik-card">
                    <h3 class="ik-card-title">Pengaruh pencahayaan &amp; latar</h3>
                    <p class="ik-card-text">
                        Bayangan tebal, backlight, atau latar berwarna mirip kulit dapat menurunkan keyakinan
                        pada huruf yang siluetnya berdekatan seperti A/S, M/N, atau C/O.
                    </p>
                </div>
                """
            )
        with c_l2:
            render_html(
                """
                <div class="ik-card">
                    <h3 class="ik-card-title">Khusus 24 alfabet statis</h3>
                    <p class="ik-card-text">
                        Pengenalan berbasis citra diam belum mencakup huruf dinamis J dan Z maupun kalimat isyarat
                        berkelanjutan yang memerlukan pemodelan video.
                    </p>
                </div>
                """
            )
        st.write("")
        render_html(
            """
            <div class="ik-warn-box">
                IsyaratKu dikembangkan untuk kebutuhan edukasi dan pengenalan awal alfabet SIBI,
                bukan pengganti juru bahasa isyarat profesional pada komunikasi penting.
            </div>
            """
        )


# ==============================================================================
# HALAMAN 5: ARSITEKTUR & KODE
# ==============================================================================
def render_architecture(meta: dict) -> None:
    d_info = meta.get("dataset_info", {})
    split_c = d_info.get("split_counts", {})
    total_img = int(d_info.get("total_clean_images", 5280))
    train_count = int(split_c.get("train", 3696))
    val_count = int(split_c.get("val", 792))
    test_count = int(split_c.get("test", 792))
    num_classes = int(meta.get("num_classes", 24))
    per_class = total_img // num_classes if num_classes else 0
    img_size = int(meta.get("img_size", 224))

    _page_header(
        "Arsitektur Sistem",
        "Ringkasan alur pengenalan isyarat dari dataset hingga inferensi ringan pada CPU, "
        "lengkap dengan rumus Soft Voting Ensemble dan pembagian dataset.",
    )

    render_html(
        f"""
        <div class="ik-pipeline-card">
            <h2 class="ik-pipeline-title">Alur Pipeline Machine Learning</h2>
            <div class="ik-pipeline-grid">
                <div class="ik-pipeline-step">
                    <div class="ik-pipeline-step-header">
                        <span class="ik-pipeline-step-num">Tahap 01</span>
                        <span class="ik-pipeline-arrow" aria-hidden="true">→</span>
                    </div>
                    <h3 class="ik-pipeline-step-title">Akuisisi &amp; Pembersihan</h3>
                    <p class="ik-pipeline-step-desc">
                        {format_id_int(total_img)} citra bersih dari {html.escape(DEFAULT_DATASET_LABEL)} dibagi merata ke {num_classes} huruf ({per_class} citra/kelas).
                    </p>
                </div>
                <div class="ik-pipeline-step">
                    <div class="ik-pipeline-step-header">
                        <span class="ik-pipeline-step-num">Tahap 02</span>
                        <span class="ik-pipeline-arrow" aria-hidden="true">→</span>
                    </div>
                    <h3 class="ik-pipeline-step-title">Prapemrosesan Citra</h3>
                    <p class="ik-pipeline-step-desc">
                        Resize ke {img_size}×{img_size} px, normalisasi ImageNet, dan augmentasi ringan saat pelatihan.
                    </p>
                </div>
                <div class="ik-pipeline-step">
                    <div class="ik-pipeline-step-header">
                        <span class="ik-pipeline-step-num">Tahap 03</span>
                        <span class="ik-pipeline-arrow" aria-hidden="true">→</span>
                    </div>
                    <h3 class="ik-pipeline-step-title">Transfer Learning 2 Tahap</h3>
                    <p class="ik-pipeline-step-desc">
                        Melatih MobileNetV2 &amp; ResNet50: pembekuan backbone di tahap awal lalu fine-tuning seluruh bobot akhir.
                    </p>
                </div>
                <div class="ik-pipeline-step">
                    <div class="ik-pipeline-step-header">
                        <span class="ik-pipeline-step-num">Tahap 04</span>
                    </div>
                    <h3 class="ik-pipeline-step-title">Soft Voting &amp; FP16</h3>
                    <p class="ik-pipeline-step-desc">
                        Probabilitas softmax kedua model digabung terbobot dengan bobot terkompresi agar ringan dijalankan di CPU.
                    </p>
                </div>
            </div>
        </div>
        """
    )

    c_left, c_right = st.columns(2, gap="large")
    with c_left:
        st.markdown("### Skema Soft Voting Ensemble")
        render_html(
            """
            <div class="ik-card">
                <p class="ik-card-text" style="margin-top:0;">
                    Berbeda dari hard voting yang hanya memilih suara terbanyak label, soft voting
                    merata-ratakan distribusi probabilitas softmax kedua arsitektur agar hasil lebih
                    stabil pada pose jari yang ambigu.
                </p>
                <div class="ik-formula-box" style="margin-top:16px;">
                    <div style="font-size:12px;color:var(--ink-muted);margin-bottom:6px;">Persamaan prediksi gabungan</div>
                    <div>P_ens(c | x) = α · P_MobileNetV2(c | x) + (1 − α) · P_ResNet50(c | x)</div>
                    <div style="color:var(--accent);margin-top:8px;">ŷ = argmax<sub>c ∈ 24 huruf</sub> P_ens(c | x)</div>
                </div>
                <p class="ik-card-text" style="font-size:13px;margin-top:14px;">
                    Nilai default <strong>α = 0,45</strong> memberi sedikit porsi lebih tinggi kepada ResNet50
                    yang akurasinya lebih tinggi, namun dapat diubah langsung di halaman Deteksi dan Grad-CAM.
                </p>
            </div>
            """
        )

    with c_right:
        st.markdown("### Pembagian Dataset (70 / 15 / 15)")
        render_html(
            f"""
            <div class="ik-table-wrap">
                <table class="ik-table">
                    <thead>
                        <tr>
                            <th>Subset</th>
                            <th class="num">Rasio</th>
                            <th class="num">Jumlah Citra</th>
                            <th class="num">Per Kelas</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>Data Latih (Train)</td>
                            <td class="num">70%</td>
                            <td class="num">{format_id_int(train_count)}</td>
                            <td class="num">{train_count // num_classes if num_classes else 0}</td>
                        </tr>
                        <tr>
                            <td>Data Validasi (Val)</td>
                            <td class="num">15%</td>
                            <td class="num">{format_id_int(val_count)}</td>
                            <td class="num">{val_count // num_classes if num_classes else 0}</td>
                        </tr>
                        <tr class="ik-row-best">
                            <td>Data Uji (Test)</td>
                            <td class="num">15%</td>
                            <td class="num">{format_id_int(test_count)}</td>
                            <td class="num">{test_count // num_classes if num_classes else 0}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            <p class="ik-card-text" style="font-size:13.5px;">
                Referensi dataset:
                <a class="ik-inline-link" style="margin-top:0;" href="{html.escape(DEFAULT_DATASET_URL)}" target="_blank" rel="noopener noreferrer">
                    {html.escape(DEFAULT_DATASET_LABEL)}
                </a>
            </p>
            """
        )