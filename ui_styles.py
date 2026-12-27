from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path
from typing import Optional

import streamlit as st
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent

STATIC_LETTERS: tuple[str, ...] = (
    "A", "B", "C", "D", "E", "F", "G", "H",
    "I", "K", "L", "M", "N", "O", "P", "Q",
    "R", "S", "T", "U", "V", "W", "X", "Y",
)
DEMO_LETTERS: tuple[str, ...] = ("A", "B", "C", "V")
PREVIEW_LETTERS: tuple[str, ...] = ("A", "B", "C", "D", "E", "F", "G", "H")

DEFAULT_DATASET_URL = "https://www.kaggle.com/datasets/alvinbintang/sibi-dataset"
DEFAULT_DATASET_LABEL = "alvinbintang/sibi-dataset"

# ===== IKON SVG KONSISTEN =====
ICON_SEARCH = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
)
ICON_CAMERA = (
    '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/>'
    '<circle cx="12" cy="13" r="3"/></svg>'
)
ICON_CAMERA_SM = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/>'
    '<circle cx="12" cy="13" r="3"/></svg>'
)
ICON_LAYERS = (
    '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/>'
    '<path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/>'
    '<circle cx="12" cy="12" r="3"/><path d="m16 16-1.9-1.9"/></svg>'
)
ICON_BOOK = (
    '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>'
    '<path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>'
)
ICON_ARROW_RIGHT = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>'
)
ICON_CHEVRON_DOWN = (
    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="m6 9 6 6 6-6"/></svg>'
)
ICON_MENU = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
    '<line x1="4" x2="20" y1="7" y2="7"/><line x1="4" x2="20" y1="12" y2="12"/>'
    '<line x1="4" x2="20" y1="17" y2="17"/></svg>'
)


def render_html(html: str) -> None:
    """Render HTML bersih tanpa indentasi spasi agar tidak berubah jadi blok kode."""
    cleaned = "\n".join(line.lstrip() for line in html.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def _fmt_pct(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}%".replace(".", ",")


def _clamp_bar_width(val: float, low: float = 94.0, high: float = 100.0) -> float:
    return max(0.0, min(100.0, ((val - low) / (high - low)) * 100.0))


def _get_brand_svg() -> str:
    logo = BASE_DIR / "assets" / "logo.png"
    if logo.is_file():
        data = base64.b64encode(logo.read_bytes()).decode("ascii")
        return (
            f'<img src="data:image/png;base64,{data}" width="48" height="48" '
            'style="display:block;border-radius:50%;" alt="" />'
        )
    return (
        '<svg width="36" height="36" viewBox="0 0 36 36" fill="none" '
        'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<rect x="1.5" y="1.5" width="33" height="33" rx="9" fill="#E6F2F0" '
        'stroke="#0F5C52" stroke-width="1.8"/>'
        '<path d="M12.5 18.5V12.5C12.5 11.4 13.4 10.5 14.5 10.5C15.6 10.5 16.5 11.4 16.5 12.5V17" '
        'stroke="#0F5C52" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M16.5 16.5V9.5C16.5 8.4 17.4 7.5 18.5 7.5C19.6 7.5 20.5 8.4 20.5 9.5V17" '
        'stroke="#0F5C52" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M20.5 17V11C20.5 9.9 21.4 9 22.5 9C23.6 9 24.5 9.9 24.5 11V19.5'
        'C24.5 23.6 21.4 26.8 17.5 26.8C13.7 26.8 10.8 24.1 10.4 20.4L10 17.2'
        'C9.9 16.1 10.7 15.2 11.8 15.1" '
        'stroke="#0F5C52" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    )


def _get_letter_svg(letter: str, size: int = 120) -> str:
    return (
        f'<div style="width:{size}px;height:{size}px;border-radius:16px;'
        "background:#E6F2F0;display:flex;align-items:center;justify-content:center;"
        f'font-family:Manrope,sans-serif;font-size:{int(size * 0.42)}px;'
        f'font-weight:800;color:#0F5C52;">{letter}</div>'
    )


@st.cache_data(show_spinner=False)
def _cached_image_uri(
    path_str: str,
    mtime: float,
    max_side: int = 1400,
    quality: int = 82,
) -> Optional[str]:
    _ = mtime
    try:
        with Image.open(path_str) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", img.size, (244, 247, 248))
                rgba = img.convert("RGBA")
                bg.paste(rgba, mask=rgba.split()[-1])
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality, optimize=True)
            encoded = base64.b64encode(buf.getvalue()).decode("ascii")
            return f"data:image/jpeg;base64,{encoded}"
    except Exception:
        return None


def _find_first_image_uri(
    candidates: list[Path],
    max_side: int = 720,
    quality: int = 82,
) -> Optional[str]:
    for path in candidates:
        if path.is_file():
            try:
                mtime = path.stat().st_mtime
            except OSError:
                continue
            uri = _cached_image_uri(str(path), mtime, max_side=max_side, quality=quality)
            if uri:
                return uri
    return None


def _sample_uri(letter: str, max_side: int = 640) -> Optional[str]:
    exts = ("jpg", "jpeg", "png", "webp")
    candidates = [BASE_DIR / "assets" / "ui" / f"sample_{letter}.{e}" for e in exts]
    candidates += [BASE_DIR / "assets" / "samples" / f"{letter}.{e}" for e in exts]
    candidates += [BASE_DIR / "assets" / "alphabet" / f"{letter}.{e}" for e in exts]
    return _find_first_image_uri(candidates, max_side=max_side, quality=84)


def _hero_bg_uri() -> Optional[str]:
    exts = ("jpg", "jpeg", "png", "webp")
    candidates = [BASE_DIR / "assets" / "ui" / f"hero_bg.{e}" for e in exts]
    candidates += [BASE_DIR / "assets" / f"hero_bg.{e}" for e in exts]
    return _find_first_image_uri(candidates, max_side=1600, quality=82)


def _to_percent(raw_val: object, default: float = 0.0) -> float:
    try:
        val = float(raw_val)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default
    return val * 100.0 if 0.0 < val <= 1.0 else val


def _extract_metric_value(metrics: dict, keys: tuple[str, ...], default: float = 0.0) -> float:
    if not isinstance(metrics, dict):
        return default
    lower_map = {str(k).strip().lower(): v for k, v in metrics.items()}
    for key in keys:
        val = lower_map.get(key.lower())
        if val is not None:
            try:
                return float(val)
            except (TypeError, ValueError):
                continue
    return default


def _read_metrics_safe(meta: Optional[dict] = None) -> dict:
    """Membaca metrik performa dari sibi_meta.json dengan fallback aman."""
    data = meta
    if not isinstance(data, dict):
        meta_path = BASE_DIR / "models" / "sibi_meta.json"
        if meta_path.is_file():
            try:
                with meta_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        else:
            data = {}

    models_dict = data.get("models", {}) if isinstance(data.get("models"), dict) else {}
    models_lower = {str(k).strip().lower(): v for k, v in models_dict.items() if isinstance(v, dict)}
    mnet_metrics = models_lower.get("mobilenetv2", {}).get("metrics", {})
    res_metrics = models_lower.get("resnet50", {}).get("metrics", {})
    ens_metrics = data.get("ensemble_metrics", {}) if isinstance(data.get("ensemble_metrics"), dict) else {}
    dataset_info = data.get("dataset_info", {}) if isinstance(data.get("dataset_info"), dict) else {}
    split_counts = dataset_info.get("split_counts", {}) if isinstance(dataset_info.get("split_counts"), dict) else {}

    acc_keys = ("Test Accuracy", "test_accuracy", "Accuracy", "accuracy")
    lat_keys = (
        "Inference (ms/img)",
        "Inference Time (ms)",
        "Avg Latency (ms)",
        "Latency (ms)",
        "CPU Latency (ms)",
        "latency_ms",
        "inference_ms",
    )

    mnet_acc = _to_percent(_extract_metric_value(mnet_metrics, acc_keys, 0.0), 0.0)
    res_acc = _to_percent(_extract_metric_value(res_metrics, acc_keys, 0.0), 0.0)
    ens_acc = _to_percent(_extract_metric_value(ens_metrics, acc_keys, 98.61), 98.61)

    ens_lat = _extract_metric_value(ens_metrics, lat_keys, 0.0)
    if ens_lat <= 0.0:
        mnet_lat = _extract_metric_value(mnet_metrics, lat_keys, 0.0)
        res_lat = _extract_metric_value(res_metrics, lat_keys, 0.0)
        ens_lat = (mnet_lat + res_lat) if (mnet_lat > 0 and res_lat > 0) else 65.0

    try:
        test_count = int(split_counts.get("test", 792))
    except (TypeError, ValueError):
        test_count = 792

    return {
        "mnet_acc": mnet_acc,
        "res_acc": res_acc,
        "ens_acc": ens_acc,
        "ens_lat": ens_lat,
        "test_count": test_count,
    }


def inject_global_styles(is_home: bool = False) -> None:
    """CSS global berskala lebih lebar dan lega untuk Beranda maupun seluruh halaman internal."""
    if is_home:
        layout_block_css = """
        [data-testid="stMainBlockContainer"],
        .main .block-container,
        .block-container {
            width: 100% !important;
            max-width: 100% !important;
            padding-top: var(--header-h) !important;
            padding-left: 0 !important;
            padding-right: 0 !important;
            padding-bottom: 0 !important;
            margin: 0 !important;
            box-sizing: border-box !important;
        }
        [data-testid="stMain"] [data-testid="stVerticalBlock"],
        [data-testid="stVerticalBlockBorderWrapper"] > div {
            gap: 0 !important;
        }
        """
    else:
        layout_block_css = """
        [data-testid="stMainBlockContainer"],
        .main .block-container,
        .block-container {
            width: 100% !important;
            max-width: var(--container-max) !important;
            padding-top: calc(var(--header-h) + 32px) !important;
            padding-left: var(--side-pad) !important;
            padding-right: var(--side-pad) !important;
            padding-bottom: 0 !important;
            margin: 0 auto !important;
            background: transparent !important;
            box-sizing: border-box !important;
        }
        /* Blok CSS dan header tidak boleh memakan jarak di atas judul */
        [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > style),
        [data-testid="stElementContainer"]:has(.ik-header-fixed) {
            position: absolute !important;
        }
        .ik-page-title {
            padding-top: 0 !important;
        }
        @media (min-width: 641px) {
            [data-testid="stColumn"],
            [data-testid="column"] {
                min-width: 0 !important;
            }
        }
        /* Seragamkan padding & tampilan kartu st.container(border=True) */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface) !important;
            border: 1px solid var(--line) !important;
            border-radius: 14px !important;
            padding: 20px 22px !important;
            box-sizing: border-box !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] > div {
            background: transparent !important;
        }
        /* Cegah margin-bottom negatif bawaan st.markdown (-1rem) memotong tepi bawah kartu */
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child [data-testid="stMarkdown"],
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"],
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-child [data-testid="stMarkdown"],
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-child [data-testid="stMarkdownContainer"],
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-of-type [data-testid="stMarkdown"],
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-of-type [data-testid="stMarkdownContainer"],
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-of-type [data-testid="stMarkdown"],
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-of-type [data-testid="stMarkdownContainer"] {
            margin-bottom: 0 !important;
        }
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"] > p:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"] > ul:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"] > ol:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"] > pre:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"] > blockquote:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-child [data-testid="stMarkdownContainer"] > p:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-child [data-testid="stMarkdownContainer"] > ul:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-child [data-testid="stMarkdownContainer"] > ol:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-child [data-testid="stMarkdownContainer"] > pre:last-child,
        [data-testid="stVerticalBlock"] > [data-testid="element-container"]:last-child [data-testid="stMarkdownContainer"] > blockquote:last-child {
            margin-bottom: 0 !important;
        }
        """

    render_html(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Manrope:wght@600;700;800&display=swap');

        :root {{
            --canvas: #F3F6F6;
            --surface: #FFFFFF;
            --surface-muted: #EEF3F2;
            --slate-mist: #F1F5F6;
            --ink: #10181C;
            --ink-secondary: #3C4D54;
            --ink-muted: #5F6E78;
            --accent: #0F5C52;
            --accent-hover: #0B473F;
            --accent-soft: #E6F2F0;
            --line: #D8E0E3;
            --band-line: #D8E0E3;
            --warn-bg: #FEF6E7;
            --warn-border: #F2D29B;
            --warn-ink: #7A4B0E;
            --font-display: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
            --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
            --header-h: 72px;
            --container-max: 1524px;
            --side-pad: clamp(20px, 3vw, 32px);
        }}

        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
            margin: 0 !important;
            padding: 0 !important;
            background: var(--canvas) !important;
            color: var(--ink) !important;
            font-family: var(--font-sans) !important;
            overflow-x: hidden;
            overflow-x: clip;
        }}

        /* Sembunyikan chrome bawaan Streamlit */
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        #MainMenu,
        [data-testid="stAppViewContainer"] > footer,
        footer.stFooter {{
            display: none !important;
            height: 0 !important;
            min-height: 0 !important;
            visibility: hidden !important;
        }}

        {layout_block_css}

        /* Kolaps wrapper header fixed agar tidak menimbulkan jarak kosong */
        [data-testid="stElementContainer"]:has(.ik-header-fixed),
        [data-testid="element-container"]:has(.ik-header-fixed),
        [data-testid="stElementContainer"]:has(.ik-header-fixed) > div,
        [data-testid="element-container"]:has(.ik-header-fixed) > div {{
            height: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
        }}

        /* ===== HEADER FIXED FULL-WIDTH ===== */
        .ik-header-fixed {{
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            height: var(--header-h);
            background: rgba(255, 255, 255, 0.96);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border-bottom: 1px solid var(--line);
            z-index: 999999;
            box-sizing: border-box;
        }}
        .ik-header-inner {{
            width: 100%;
            height: 100%;
            padding: 0 clamp(20px, 3vw, 48px);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 20px;
            box-sizing: border-box;
        }}
        .ik-brand-link {{
            display: inline-flex;
            align-items: center;
            gap: 12px;
            text-decoration: none !important;
            flex-shrink: 0;
        }}
        .ik-brand-wordmark {{
            font-family: var(--font-display);
            font-size: clamp(24px, 2vw, 30px);
            font-weight: 800;
            letter-spacing: -0.03em;
            line-height: 1;
        }}
        .ik-brand-dark {{ color: var(--ink); }}
        .ik-brand-accent {{ color: var(--accent); }}

        .ik-header-right {{
            display: flex;
            align-items: center;
            gap: clamp(14px, 1.8vw, 24px);
        }}
        .ik-nav-links {{
            display: flex;
            align-items: center;
            gap: clamp(18px, 2vw, 30px);
        }}
        .ik-nav-link {{
            position: relative;
            display: inline-flex;
            align-items: center;
            gap: 5px;
            height: var(--header-h);
            font-family: var(--font-sans);
            font-size: 15px;
            font-weight: 600;
            color: var(--ink) !important;
            text-decoration: none !important;
            white-space: nowrap;
            transition: color 160ms ease;
        }}
        .ik-nav-link:hover {{ color: var(--accent) !important; }}
        .ik-nav-link.active {{
            color: var(--accent) !important;
            font-weight: 700;
        }}
        .ik-nav-link.active::after {{
            content: "";
            position: absolute;
            left: 0;
            right: 0;
            bottom: 18px;
            height: 2.5px;
            border-radius: 9999px;
            background: var(--accent);
        }}

        /* Dropdown Performa */
        .ik-dd {{ position: relative; display: inline-flex; align-items: center; }}
        .ik-dd summary {{ list-style: none; cursor: pointer; }}
        .ik-dd summary::-webkit-details-marker {{ display: none; }}
        .ik-dd-menu {{
            position: absolute;
            top: calc(100% - 8px);
            right: 0;
            min-width: 268px;
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 12px;
            padding: 8px;
            box-shadow: 0 16px 38px rgba(16, 24, 28, 0.12);
            z-index: 1000000;
        }}
        .ik-dd-item {{
            display: block;
            padding: 11px 14px;
            border-radius: 8px;
            text-decoration: none !important;
            transition: background 140ms ease;
        }}
        .ik-dd-item:hover {{ background: var(--surface-muted); }}
        .ik-dd-item.active {{ background: var(--accent-soft); }}
        .ik-dd-item-title {{ display: block; font-size: 14px; font-weight: 700; color: var(--ink); }}
        .ik-dd-item.active .ik-dd-item-title {{ color: var(--accent); }}
        .ik-dd-item-desc {{ display: block; font-size: 12px; color: var(--ink-muted); margin-top: 2px; }}

        /* Popover Pencarian Cepat */
        .ik-search-dd {{ position: relative; display: inline-flex; flex-shrink: 0; }}
        .ik-search-btn {{
            list-style: none;
            cursor: pointer;
            width: 42px;
            height: 42px;
            border-radius: 8px;
            border: 1.4px solid var(--accent);
            background: var(--surface);
            color: var(--accent);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            transition: background 150ms ease;
        }}
        .ik-search-btn::-webkit-details-marker {{ display: none; }}
        .ik-search-btn:hover,
        .ik-search-dd[open] .ik-search-btn {{ background: var(--accent-soft); }}
        .ik-search-popover {{
            position: absolute;
            top: calc(100% + 12px);
            right: 0;
            width: 316px;
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 16px;
            box-shadow: 0 18px 42px rgba(16, 24, 28, 0.14);
            z-index: 1000000;
        }}
        .ik-pop-label {{
            font-size: 11.5px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--ink-muted);
            margin: 0 0 10px 0;
        }}
        .ik-pop-letters {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; margin-bottom: 16px; }}
        .ik-pop-letter {{
            display: flex;
            align-items: center;
            justify-content: center;
            height: 36px;
            border-radius: 7px;
            border: 1px solid var(--line);
            background: var(--canvas);
            font-family: var(--font-display);
            font-size: 13.5px;
            font-weight: 800;
            color: var(--ink) !important;
            text-decoration: none !important;
            transition: all 140ms ease;
        }}
        .ik-pop-letter:hover {{
            border-color: var(--accent);
            background: var(--accent-soft);
            color: var(--accent) !important;
        }}
        .ik-pop-page {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 9px 10px;
            border-radius: 8px;
            font-size: 13.5px;
            font-weight: 600;
            color: var(--ink) !important;
            text-decoration: none !important;
        }}
        .ik-pop-page:hover {{ background: var(--surface-muted); color: var(--accent) !important; }}

        /* Tombol CTA Header */
        .ik-cta-box {{
            display: inline-flex;
            align-items: center;
            gap: 9px;
            height: 42px;
            padding: 0 18px;
            border-radius: 8px;
            border: 1.4px solid var(--accent);
            background: var(--surface);
            color: var(--accent) !important;
            font-family: var(--font-sans);
            font-size: 14.5px;
            font-weight: 700;
            text-decoration: none !important;
            white-space: nowrap;
            transition: all 160ms ease;
        }}
        .ik-cta-box:hover {{ background: var(--accent); color: #FFFFFF !important; }}

        /* Drawer Mobile */
        .ik-mobile-dd {{ display: none; position: relative; flex-shrink: 0; }}
        .ik-mobile-btn {{
            list-style: none;
            cursor: pointer;
            width: 42px;
            height: 42px;
            border-radius: 8px;
            border: 1px solid var(--line);
            background: var(--surface);
            color: var(--ink);
            display: inline-flex;
            align-items: center;
            justify-content: center;
        }}
        .ik-mobile-btn::-webkit-details-marker {{ display: none; }}
        .ik-mobile-drawer {{
            position: absolute;
            top: calc(100% + 12px);
            right: 0;
            width: min(86vw, 320px);
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 12px;
            display: flex;
            flex-direction: column;
            gap: 4px;
            box-shadow: 0 18px 42px rgba(16, 24, 28, 0.14);
            z-index: 1000000;
        }}
        .ik-mobile-link {{
            padding: 11px 14px;
            border-radius: 8px;
            font-size: 15px;
            font-weight: 600;
            color: var(--ink-secondary) !important;
            text-decoration: none !important;
        }}
        .ik-mobile-link.active {{
            background: var(--accent-soft);
            color: var(--accent) !important;
            font-weight: 700;
        }}

        /* ===== WADAH BAND LEBAR KONSISTEN DI SELURUH HALAMAN ===== */
        .ik-band-inner {{
            width: 100%;
            max-width: var(--container-max);
            margin: 0 auto;
            padding-left: var(--side-pad);
            padding-right: var(--side-pad);
            box-sizing: border-box;
        }}

        /* ===== BERANDA BAND 1: HERO FULL-HEIGHT & FULL-BLEED ===== */
        .ik-hero-band {{
            width: 100%;
            background-color: #F4F7F6;
            background-size: cover;
            background-position: center 22%;
            background-repeat: no-repeat;
            position: relative;
        }}
        .ik-hero-overlay {{
            width: 100%;
            background: linear-gradient(
                96deg,
                rgba(255, 255, 255, 0.90) 0%,
                rgba(255, 255, 255, 0.80) 44%,
                rgba(255, 255, 255, 0.72) 100%
            );
            padding: clamp(36px, 5vh, 64px) 0;
            box-sizing: border-box;
        }}
        .ik-hero-grid {{
            display: grid;
            grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr);
            gap: clamp(36px, 4.5vw, 76px);
            align-items: center;
        }}
        .ik-hero-kicker {{
            font-family: var(--font-sans);
            font-size: clamp(14px, 1vw, 15.5px);
            font-weight: 700;
            color: var(--accent) !important;
            margin: 0 0 18px 0;
            letter-spacing: 0.01em;
        }}
        .ik-hero-title {{
            font-family: var(--font-display);
            font-size: clamp(38px, 3.85vw, 62px);
            font-weight: 800;
            line-height: 1.07;
            letter-spacing: -0.032em;
            color: var(--ink);
            margin: 0;
        }}
        .ik-desk-br {{ display: inline; }}
        .ik-hero-desc {{
            font-size: clamp(16.5px, 1.15vw, 19px);
            font-weight: 500;
            color: rgba(16, 24, 28, 0.86);
            line-height: 1.66;
            margin: 26px 0 0 0;
            max-width: 38rem;
        }}
        .ik-hero-actions {{
            margin-top: 36px;
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            align-items: center;
        }}
        .ik-btn-primary {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 15px 28px;
            border-radius: 10px;
            background: var(--accent);
            color: #FFFFFF !important;
            font-family: var(--font-sans);
            font-size: 15.5px;
            font-weight: 600;
            text-decoration: none !important;
            box-shadow: 0 6px 18px rgba(15, 92, 82, 0.22);
            transition: background 160ms ease, transform 160ms ease;
        }}
        .ik-btn-primary:hover {{
            background: var(--accent-hover);
            transform: translateY(-1px);
        }}
        .ik-btn-outline {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 15px 28px;
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.90);
            border: 1.2px solid rgba(16, 24, 28, 0.16);
            color: var(--ink) !important;
            font-family: var(--font-sans);
            font-size: 15.5px;
            font-weight: 600;
            text-decoration: none !important;
            box-shadow: 0 4px 14px rgba(16, 24, 28, 0.06);
            transition: background 160ms ease, border-color 160ms ease, transform 160ms ease;
        }}
        .ik-btn-outline:hover {{
            background: #FFFFFF;
            border-color: rgba(15, 92, 82, 0.55);
            transform: translateY(-1px);
        }}

        .ik-hero-gallery {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 20px;
            width: 100%;
            max-width: 740px;
            justify-self: end;
        }}
        .ik-hero-tile {{
            position: relative;
            display: block;
            aspect-ratio: 1.06 / 1;
            border-radius: 18px;
            overflow: hidden;
            background: #E2E7E8;
            border: 1px solid rgba(255, 255, 255, 0.72);
            box-shadow: 0 12px 30px rgba(16, 24, 28, 0.12);
            text-decoration: none !important;
        }}
        .ik-hero-tile img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
            transition: transform 280ms ease;
        }}
        .ik-hero-tile:hover img {{ transform: scale(1.05); }}
        .ik-hero-tile-fallback {{
            width: 100%;
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 18px;
            background: #E6ECEC;
            box-sizing: border-box;
        }}
        .ik-hero-tile-cap {{
            position: absolute;
            left: 0;
            right: 0;
            bottom: 0;
            padding: 20px 20px 16px 20px;
            background: linear-gradient(180deg, rgba(16, 24, 28, 0) 0%, rgba(16, 24, 28, 0.68) 100%);
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            color: #FFFFFF;
        }}
        .ik-hero-tile-label {{
            font-family: var(--font-display);
            font-size: 19px;
            font-weight: 700;
            line-height: 1;
        }}
        .ik-hero-tile-cta {{ font-size: 13.5px; font-weight: 600; opacity: 0.95; }}

        /* ===== BERANDA BAND 2: TEAL STATS (MUNCUL SAAT DISCROLL) ===== */
        .ik-teal-band {{
            width: 100%;
            background: var(--accent);
            color: #FFFFFF;
            padding: clamp(46px, 4.8vw, 72px) 0;
        }}
        .ik-teal-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 28px 36px;
        }}
        .ik-teal-item {{
            border-right: 1px solid rgba(255, 255, 255, 0.18);
            padding-right: 28px;
        }}
        .ik-teal-item:last-child {{ border-right: none; padding-right: 0; }}
        .ik-teal-val {{
            font-family: var(--font-display);
            font-size: clamp(34px, 3.2vw, 48px);
            font-weight: 800;
            letter-spacing: -0.025em;
            line-height: 1.08;
            color: #FFFFFF;
        }}
        .ik-teal-lbl {{
            font-size: 15px;
            font-weight: 500;
            color: #CFE3DF;
            margin-top: 10px;
            line-height: 1.45;
        }}

        /* ===== BERANDA BAND 3, 4, 5: FITUR, KAMUS, SHOWCASE ===== */
        .ik-canvas-band {{
            width: 100%;
            background: var(--canvas);
            padding: clamp(64px, 6.5vw, 100px) 0;
        }}
        .ik-sec-title {{
            font-family: var(--font-display);
            font-size: clamp(28px, 2.85vw, 42px);
            font-weight: 800;
            letter-spacing: -0.028em;
            line-height: 1.15;
            color: var(--ink);
            margin: 0;
        }}
        .ik-sec-sub {{
            font-size: clamp(15.5px, 1.12vw, 18px);
            color: var(--ink-secondary);
            margin: 12px 0 0 0;
            line-height: 1.62;
            max-width: 46rem;
        }}
        .ik-feat-grid {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 28px;
            margin-top: 40px;
        }}
        .ik-feat-card {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 36px 38px;
            min-height: 276px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-sizing: border-box;
            box-shadow: 0 2px 10px rgba(16, 24, 28, 0.03);
            transition: border-color 160ms ease, transform 160ms ease, box-shadow 160ms ease;
        }}
        .ik-feat-card:hover {{
            border-color: rgba(15, 92, 82, 0.45);
            transform: translateY(-2px);
            box-shadow: 0 12px 28px rgba(16, 24, 28, 0.06);
        }}
        .ik-card-icon {{
            width: 48px;
            height: 48px;
            border-radius: 10px;
            background: var(--accent-soft);
            color: var(--accent);
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 22px;
        }}
        .ik-card-title {{
            font-family: var(--font-display);
            font-size: 21px;
            font-weight: 700;
            color: var(--ink);
            margin: 0 0 10px 0;
        }}
        .ik-card-text {{
            font-size: 15.5px;
            color: var(--ink-secondary);
            line-height: 1.65;
            margin: 0;
        }}
        .ik-inline-link {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-top: 26px;
            font-size: 15px;
            font-weight: 700;
            color: var(--accent) !important;
            text-decoration: none !important;
        }}
        .ik-inline-link:hover {{ color: var(--accent-hover) !important; }}
        .ik-inline-link-muted {{
            font-size: 15px;
            font-weight: 600;
            color: var(--ink-secondary) !important;
            text-decoration: none !important;
        }}
        .ik-inline-link-muted:hover {{ color: var(--ink) !important; }}

        .ik-mist-band {{
            width: 100%;
            background: var(--slate-mist);
            border-top: 1px solid var(--band-line);
            border-bottom: 1px solid var(--band-line);
            padding: clamp(64px, 6.5vw, 96px) 0;
        }}
        .ik-mist-head {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: flex-end;
            gap: 16px;
        }}
        .ik-preview-grid-8 {{
            display: grid;
            grid-template-columns: repeat(8, minmax(0, 1fr));
            gap: 16px;
            margin-top: 34px;
        }}
        .ik-mini-dict-tile {{
            display: block;
            background: var(--surface);
            border: 1px solid var(--band-line);
            border-radius: 14px;
            padding: 16px 14px;
            text-decoration: none !important;
            transition: border-color 150ms ease, transform 150ms ease;
        }}
        .ik-mini-dict-tile:hover {{
            border-color: var(--accent);
            transform: translateY(-2px);
        }}
        .ik-mini-dict-letter {{
            display: block;
            font-family: var(--font-display);
            font-size: 18px;
            font-weight: 800;
            color: var(--ink);
            margin-bottom: 10px;
            text-align: center;
        }}
        .ik-mini-dict-box {{
            background: #F4F7F8;
            border-radius: 10px;
            aspect-ratio: 1 / 1;
            padding: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }}
        .ik-mini-dict-box img,
        .ik-mini-dict-box svg {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            border-radius: 7px;
        }}

        .ik-showcase-card {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: clamp(36px, 4vw, 56px);
            display: grid;
            grid-template-columns: minmax(0, 1.12fr) minmax(0, 0.88fr);
            gap: clamp(32px, 4vw, 64px);
            align-items: center;
            box-shadow: 0 2px 12px rgba(16, 24, 28, 0.03);
        }}
        .ik-showcase-links {{
            display: flex;
            flex-wrap: wrap;
            gap: 28px;
            align-items: center;
            margin-top: 28px;
        }}
        .ik-bar-row {{ margin-bottom: 22px; }}
        .ik-bar-row:last-child {{ margin-bottom: 0; }}
        .ik-bar-top {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            font-size: 15.5px;
            margin-bottom: 8px;
        }}
        .ik-bar-name {{ font-weight: 600; color: var(--ink); }}
        .ik-bar-val {{ font-family: var(--font-display); font-weight: 800; color: var(--ink); }}
        .ik-bar-track {{
            width: 100%;
            height: 12px;
            border-radius: 9999px;
            background: var(--surface-muted);
            overflow: hidden;
        }}
        .ik-bar-fill {{ height: 100%; border-radius: 9999px; }}

        /* ===== FULL-BLEED FOOTER (BERANDA & HALAMAN INTERNAL) ===== */
        .ik-footer-full {{
            width: 100%;
            background: var(--surface);
            border-top: 1px solid var(--line);
        }}
        .ik-footer-bleed {{
            position: relative;
            width: 100%;
            margin-top: 64px;
            background: var(--surface);
            box-shadow: 0 0 0 100vmax var(--surface);
            clip-path: inset(0 -100vmax);
        }}
        .ik-footer-bleed::before {{
            content: "";
            position: absolute;
            top: 0;
            left: -100vmax;
            right: -100vmax;
            height: 1px;
            background: var(--line);
        }}
        .ik-footer-top {{
            padding: 52px 0 44px 0;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 24px;
        }}
        .ik-footer-brand {{
            font-family: var(--font-display);
            font-size: 21px;
            font-weight: 800;
            color: var(--ink) !important;
            text-decoration: none !important;
        }}
        .ik-footer-desc {{
            font-size: 14.5px;
            color: var(--ink-muted);
            margin: 8px 0 0 0;
            line-height: 1.5;
        }}
        .ik-footer-nav {{
            display: flex;
            flex-wrap: wrap;
            gap: 32px;
            font-size: 14.5px;
            font-weight: 500;
        }}
        .ik-footer-nav a {{ color: var(--ink-secondary) !important; text-decoration: none !important; }}
        .ik-footer-nav a:hover {{ color: var(--accent) !important; }}
        .ik-footer-divider {{ position: relative; border-top: 1px solid var(--line); }}
        .ik-footer-bleed .ik-footer-divider::before {{
            content: "";
            position: absolute;
            top: -1px;
            left: -100vmax;
            right: -100vmax;
            height: 1px;
            background: var(--line);
        }}
        .ik-footer-bottom {{
            padding: 22px 0;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            gap: 12px;
            font-size: 13.5px;
            color: var(--ink-muted);
        }}
        .ik-footer-bottom a {{
            color: var(--ink-secondary) !important;
            font-family: var(--font-mono);
            text-decoration: none !important;
        }}
        .ik-footer-bottom a:hover {{
            color: var(--accent) !important;
            text-decoration: underline !important;
        }}

        /* ===== HALAMAN INTERNAL: DETEKSI, GRAD-CAM, KAMUS, EVALUASI, ARSITEKTUR ===== */
        .ik-page-head {{
            margin: 4px 0 32px 0;
            padding-bottom: 22px;
            border-bottom: 1px solid var(--line);
        }}
        .ik-page-title {{
            font-family: var(--font-display);
            font-size: clamp(30px, 2.9vw, 42px);
            font-weight: 800;
            letter-spacing: -0.028em;
            line-height: 1.14;
            color: var(--ink);
            margin: 0;
        }}
        .ik-page-sub {{
            font-size: clamp(15.5px, 1.12vw, 18px);
            color: var(--ink-secondary);
            margin: 10px 0 0 0;
            line-height: 1.62;
            max-width: 60rem;
        }}
        .ik-card {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 30px 34px;
            height: 100%;
            box-sizing: border-box;
            box-shadow: 0 2px 10px rgba(16, 24, 28, 0.025);
        }}
        .ik-roi-viewport {{
            position: relative;
            background: #10181C;
            border-radius: 14px;
            overflow: hidden;
            min-height: 440px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .ik-roi-viewport img {{ height: 100%; width: 100%; object-fit: contain; display: block; }}
        .ik-roi-box {{
            position: absolute;
            width: 260px;
            height: 260px;
            pointer-events: none;
            display: flex;
            align-items: flex-end;
            justify-content: center;
        }}
        .ik-roi-corner {{
            position: absolute;
            width: 26px;
            height: 26px;
            border-color: var(--accent);
            border-style: solid;
            border-width: 0;
        }}
        .ik-roi-tl {{ top: 0; left: 0; border-top-width: 3px; border-left-width: 3px; border-top-left-radius: 5px; }}
        .ik-roi-tr {{ top: 0; right: 0; border-top-width: 3px; border-right-width: 3px; border-top-right-radius: 5px; }}
        .ik-roi-bl {{ bottom: 0; left: 0; border-bottom-width: 3px; border-left-width: 3px; border-bottom-left-radius: 5px; }}
        .ik-roi-br {{ bottom: 0; right: 0; border-bottom-width: 3px; border-right-width: 3px; border-bottom-right-radius: 5px; }}
        .ik-roi-pill {{
            background: rgba(16, 24, 28, 0.86);
            color: #FFFFFF;
            font-family: var(--font-mono);
            font-size: 12.5px;
            padding: 4px 12px;
            border-radius: 9999px;
            margin-bottom: -13px;
        }}
        .ik-word-box {{
            background: var(--canvas);
            border: 1px solid var(--line);
            border-radius: 12px;
            padding: 22px 28px;
            font-family: var(--font-display);
            font-size: clamp(22px, 2vw, 30px);
            font-weight: 800;
            letter-spacing: 0.08em;
            color: var(--ink);
            min-height: 80px;
            width: 100%;
            box-sizing: border-box;
            display: flex;
            align-items: center;
        }}
        .ik-colorbar-wrap {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 12px;
            padding: 18px 22px;
            margin-top: 16px;
        }}
        .ik-colorbar {{
            height: 12px;
            width: 100%;
            border-radius: 9999px;
            margin: 8px 0;
        }}
        .ik-colorbar-labels {{
            display: flex;
            justify-content: space-between;
            font-size: 12.5px;
            color: var(--ink-muted);
            font-family: var(--font-mono);
        }}
        .ik-stat-pills {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }}
        .ik-stat-pill {{
            background: var(--canvas);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 6px 14px;
            font-size: 13px;
            font-weight: 500;
            color: var(--ink-secondary);
        }}
        .ik-dict-tile {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 14px;
            margin-bottom: 10px;
            width: 100%;
            min-width: 0;
            box-sizing: border-box;
        }}
        .ik-dict-tile > div:last-child {{
            gap: 6px;
            min-width: 0;
        }}
        .ik-dict-tile > div:last-child strong {{
            flex-shrink: 0;
        }}
        .ik-dict-tile > div:last-child span {{
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            min-width: 0;
        }}
        .ik-dict-tile-active {{
            background: var(--accent-soft);
            border: 1.8px solid var(--accent);
        }}
        .ik-dict-thumb {{
            background: #F3F6F6;
            border-radius: 10px;
            width: 100%;
            aspect-ratio: 1 / 1;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }}
        .ik-dict-thumb img,
        .ik-dict-thumb svg {{
            width: 100%;
            height: 100%;
            object-fit: contain;
            display: block;
            border-radius: 8px;
        }}
        .ik-detail-panel {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 30px 34px;
        }}
        .ik-detail-media {{
            background: #F3F6F6;
            border: 1px solid var(--line);
            border-radius: 14px;
            width: 100%;
            aspect-ratio: 1 / 1;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }}
        .ik-detail-media img,
        .ik-detail-media svg {{
            width: 100%;
            height: 100%;
            object-fit: contain;
            display: block;
            border-radius: 10px;
        }}
        .ik-step-list {{ margin: 14px 0 0 0; padding-left: 22px; }}
        .ik-step-list li {{
            font-size: 15px;
            color: var(--ink-secondary);
            line-height: 1.65;
            margin-bottom: 10px;
        }}
        .ik-chip-soft {{
            display: inline-block;
            background: var(--accent-soft);
            color: var(--accent);
            font-weight: 700;
            font-size: 13px;
            border-radius: 9999px;
            padding: 5px 12px;
        }}
        .ik-kpi-strip {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 16px;
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            overflow: hidden;
            margin-bottom: 26px;
        }}
        .ik-kpi-cell {{
            padding: 30px 32px;
            border-right: 1px solid var(--line);
        }}
        .ik-kpi-cell:last-child {{ border-right: none; }}
        .ik-kpi-lbl {{ font-size: 13.5px; font-weight: 600; color: var(--ink-muted); }}
        .ik-kpi-val {{
            font-family: var(--font-display);
            font-size: clamp(34px, 3vw, 44px);
            font-weight: 800;
            line-height: 1.1;
            color: var(--ink);
            margin-top: 8px;
        }}
        .ik-kpi-sub {{ font-size: 13.5px; color: var(--ink-secondary); margin-top: 8px; line-height: 1.45; }}
        .ik-table-wrap {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 14px;
            overflow-x: auto;
            margin-bottom: 26px;
        }}
        .ik-table {{ width: 100%; border-collapse: collapse; font-size: 14.5px; }}
        .ik-table th {{
            text-align: left;
            font-size: 13px;
            font-weight: 700;
            color: var(--ink-muted);
            padding: 16px 22px;
            border-bottom: 1px solid var(--line);
            background: var(--canvas);
            white-space: nowrap;
        }}
        .ik-table th.num,
        .ik-table td.num {{ text-align: right; }}
        .ik-table td {{
            padding: 16px 22px;
            border-bottom: 1px solid var(--line);
            color: var(--ink-secondary);
        }}
        .ik-table tr:last-child td {{ border-bottom: none; }}
        .ik-table tr.ik-row-best td {{
            background: var(--accent-soft);
            color: var(--ink);
            font-weight: 600;
        }}
        .ik-formula-box {{
            background: var(--canvas);
            border: 1px solid var(--line);
            border-radius: 12px;
            padding: 20px 24px;
            font-family: var(--font-mono);
            font-size: 14.5px;
            line-height: 1.7;
            color: var(--ink);
        }}
        .ik-warn-box {{
            background: var(--warn-bg);
            border: 1px solid var(--warn-border);
            border-radius: 12px;
            padding: 18px 22px;
            font-size: 14.5px;
            line-height: 1.6;
            color: var(--warn-ink);
        }}

        /* Penyelarasan skala widget bawaan Streamlit di seluruh halaman internal */
        .stMarkdown p,
        .stMarkdown li {{
            font-size: 15.5px;
            line-height: 1.65;
        }}
        .stMarkdown h2 {{
            font-family: var(--font-display) !important;
            font-size: clamp(24px, 2.2vw, 31px) !important;
            font-weight: 800 !important;
            letter-spacing: -0.025em !important;
            margin-top: 1.5rem !important;
        }}
        .stMarkdown h3 {{
            font-family: var(--font-display) !important;
            font-size: clamp(19px, 1.6vw, 23px) !important;
            font-weight: 700 !important;
        }}
        .stButton > button,
        .stDownloadButton > button,
        .stLinkButton > a {{
            padding: 0.48rem 1.05rem !important;
            min-height: 40px !important;
            margin: 0 !important;
            font-size: 0.92rem !important;
            font-weight: 600 !important;
            border-radius: 9px !important;
        }}
        [data-testid="stTabs"] button[role="tab"] {{
            padding: 0.72rem 1.25rem !important;
            font-size: 0.98rem !important;
            font-weight: 600 !important;
        }}
        [data-testid="stExpander"] summary {{
            padding: 0.85rem 1.1rem !important;
            font-size: 0.98rem !important;
            font-weight: 600 !important;
        }}
        [data-testid="stMetricValue"] {{
            font-family: var(--font-display) !important;
            font-size: 2rem !important;
            font-weight: 800 !important;
        }}
        [data-testid="stMetricLabel"] {{
            font-size: 0.95rem !important;
        }}
        [data-testid="stCameraInput"] > div,
        [data-testid="stCameraInput"] video {{
            width: 100% !important;
        }}


        /* ===== REDESIGN HALAMAN DETEKSI HURUF LANGSUNG ===== */
        .ik-det-head {{
            display: flex;
            flex-wrap: wrap;
            align-items: flex-end;
            justify-content: space-between;
            gap: 10px 24px;
            margin: 0 0 22px 0;
            padding-bottom: 16px;
            border-bottom: 1px solid var(--line);
        }}
        .ik-det-meta {{
            font-size: 12px;
            font-weight: 500;
            color: var(--ink-muted);
            white-space: nowrap;
            padding-bottom: 2px;
        }}
        .ik-det-marker {{
            display: none;
        }}
        /* Hilangkan celah flex dari elemen penanda kartu */
        [data-testid="stElementContainer"]:has(.ik-det-marker),
        [data-testid="element-container"]:has(.ik-det-marker) {{
            position: absolute !important;
            width: 0 !important;
            height: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            pointer-events: none !important;
        }}
        /* Kasus A: Streamlit dengan stVerticalBlockBorderWrapper */
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) {{
            position: relative !important;
            background: var(--surface) !important;
            border: 1px solid var(--line) !important;
            border-radius: 14px !important;
            padding: 18px 22px 20px 22px !important;
            overflow: hidden !important;
            box-sizing: border-box !important;
            box-shadow: 0 1px 3px rgba(16, 24, 28, 0.03) !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) > div,
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) > div[data-testid="stVerticalBlock"],
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) > div > div[data-testid="stVerticalBlock"] {{
            background: transparent !important;
            border: none !important;
            border-radius: 0 !important;
            padding: 0 !important;
            box-shadow: none !important;
            overflow: visible !important;
            gap: 0.72rem !important;
        }}
        /* Kasus B: Streamlit versi baru tanpa stVerticalBlockBorderWrapper (tanpa double border) */
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker):not([data-testid="stVerticalBlockBorderWrapper"] *),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-marker):not([data-testid="stVerticalBlockBorderWrapper"] *) {{
            position: relative !important;
            background: var(--surface) !important;
            border: 1px solid var(--line) !important;
            border-radius: 14px !important;
            padding: 18px 22px 20px 22px !important;
            overflow: hidden !important;
            box-sizing: border-box !important;
            box-shadow: 0 1px 3px rgba(16, 24, 28, 0.03) !important;
            gap: 0.72rem !important;
        }}
        /* Garis pemisah penuh dari tepi kiri ke tepi kanan kartu */
        .ik-det-divider {{
            border: none;
            border-top: 1px solid var(--line);
            margin: 4px -22px;
            width: calc(100% + 44px);
            display: block;
        }}
        /* Tombol primer teal & sekunder putih bersih khusus di dalam kartu Deteksi */
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[kind="primary"],
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="stBaseButton-primary"],
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="baseButton-primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[kind="primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="stBaseButton-primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="baseButton-primary"] {{
            background: var(--accent) !important;
            border: 1px solid var(--accent) !important;
            color: #FFFFFF !important;
            min-height: 38px !important;
            padding: 0.4rem 0.9rem !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
            white-space: nowrap !important;
            box-shadow: none !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[kind="primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="baseButton-primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[kind="primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="baseButton-primary"]:hover:not(:disabled) {{
            background: var(--accent-hover) !important;
            border-color: var(--accent-hover) !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[kind="secondary"],
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="stBaseButton-secondary"],
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="baseButton-secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[kind="secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="stBaseButton-secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="baseButton-secondary"] {{
            background: #FFFFFF !important;
            border: 1px solid var(--line) !important;
            color: var(--ink) !important;
            min-height: 38px !important;
            padding: 0.4rem 0.85rem !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
            white-space: nowrap !important;
            box-shadow: none !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[kind="secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button[data-testid="baseButton-secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[kind="secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button[data-testid="baseButton-secondary"]:hover:not(:disabled) {{
            background: var(--canvas) !important;
            border-color: #C3D0D4 !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) .stButton > button:disabled,
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) .stButton > button:disabled {{
            opacity: 0.45 !important;
        }}
        /* Thumb slider teal */
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) [data-testid="stSlider"] [role="slider"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) [data-testid="stSlider"] [role="slider"] {{
            background-color: var(--accent) !important;
            border-color: var(--accent) !important;
        }}
        /* Kamera & Expander rapi */
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) [data-testid="stCameraInput"] > div,
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) [data-testid="stCameraInput"] > div {{
            border-radius: 10px !important;
            overflow: hidden !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) [data-testid="stExpander"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) [data-testid="stExpander"] {{
            background: var(--canvas) !important;
            border: 1px solid var(--line) !important;
            border-radius: 10px !important;
            overflow: hidden !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.ik-det-marker) [data-testid="stExpander"] summary,
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) [data-testid="stExpander"] summary {{
            padding: 0.55rem 0.9rem !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
            color: var(--ink-secondary) !important;
        }}
        .ik-det-toolbar-status {{
            font-size: 13.5px;
            color: var(--ink-secondary);
            line-height: 1.4;
            padding: 7px 0;
        }}
        .ik-det-toolbar-status strong {{
            color: var(--ink);
            font-weight: 600;
        }}
        .ik-det-toolbar-status .ik-det-live {{
            color: var(--accent);
            font-weight: 600;
        }}
        /* Viewport full-bleed kiri-kanan menyentuh garis kartu */
        .ik-det-viewport {{
            position: relative;
            background: #D4DDDF;
            border-top: 1px solid var(--line);
            border-bottom: 1px solid var(--line);
            border-radius: 0;
            overflow: hidden;
            height: 360px;
            width: calc(100% + 44px);
            margin: 0 -22px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .ik-det-viewport img {{
            width: 100%;
            height: 100%;
            object-fit: contain;
            display: block;
        }}
        .ik-det-viewport-empty {{
            background: #D4DDDF;
            height: 360px;
        }}
        .ik-det-viewport .ik-roi-box {{
            width: min(68%, 260px);
            height: min(76%, 260px);
        }}
        .ik-det-viewport .ik-roi-corner {{
            width: 24px;
            height: 24px;
            border-color: var(--accent);
        }}
        .ik-det-viewport .ik-roi-pill {{
            background: rgba(16, 24, 28, 0.80);
            margin-bottom: 10px;
            font-size: 11px;
            font-weight: 600;
            padding: 3px 10px;
            border-radius: 6px;
        }}
        .ik-det-sample-head {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 4px 12px;
            margin: 2px 0 4px 0;
        }}
        .ik-det-sample-title {{
            font-size: 13.5px;
            font-weight: 700;
            color: var(--ink);
        }}
        .ik-det-sample-hint {{
            font-size: 12px;
            color: var(--ink-muted);
        }}
        /* Kartu sampel menyatu (foto + footer tombol "Huruf X" dalam 1 kotak) */
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) {{
            gap: 0 !important;
        }}
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) [data-testid="stMarkdown"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) [data-testid="stMarkdownContainer"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) [data-testid="stMarkdown"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) [data-testid="stMarkdownContainer"] {{
            margin: 0 !important;
            padding: 0 !important;
            line-height: 0 !important;
        }}
        .ik-det-sample-wrap {{
            width: 100%;
            margin: 0;
            padding: 0;
            line-height: 0;
        }}
        .ik-det-sample-tile {{
            background: #DCE3E6;
            border: 1px solid var(--line);
            border-bottom: none;
            border-radius: 10px 10px 0 0;
            aspect-ratio: 1 / 1;
            width: 100%;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
            box-sizing: border-box;
        }}
        .ik-det-sample-tile-active {{
            border: 1.5px solid var(--accent);
            border-bottom: none;
            background: #DCE8E6;
        }}
        .ik-det-sample-tile img,
        .ik-det-sample-tile svg {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button,
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button {{
            border-radius: 0 0 10px 10px !important;
            min-height: 36px !important;
            padding: 6px 11px !important;
            justify-content: flex-start !important;
            font-size: 13px !important;
            font-weight: 600 !important;
            box-shadow: none !important;
            margin: 0 !important;
        }}
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[kind="secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[kind="secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-secondary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-secondary"] {{
            background: #F3F6F6 !important;
            border: 1px solid var(--line) !important;
            border-top: 1px solid #E2E9EB !important;
            color: var(--ink) !important;
        }}
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[kind="secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[kind="secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-secondary"]:hover:not(:disabled) {{
            background: #E8EFF0 !important;
        }}
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[kind="primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[kind="primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-primary"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-primary"] {{
            background: #E5F1EE !important;
            border: 1.5px solid var(--accent) !important;
            border-top: 1px solid #C8DDD8 !important;
            color: var(--accent) !important;
        }}
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[kind="primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[kind="primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-sample-wrap) .stButton > button[data-testid="baseButton-primary"]:hover:not(:disabled) {{
            background: #D7EAE5 !important;
            color: var(--accent) !important;
        }}
        /* Teks "Huruf X" pada tombol sampel jangan ikut line-height: 0 */
        div[data-testid="stVerticalBlock"]:has(.ik-det-sample-wrap) .stButton > button [data-testid="stMarkdownContainer"],
        div[data-testid="stVerticalBlock"]:has(.ik-det-sample-wrap) .stButton > button [data-testid="stMarkdownContainer"] p {{
            line-height: 1.4 !important;
            height: auto !important;
            visibility: visible !important;
        }}
        /* Hapus margin negatif bawaan Streamlit agar elemen tidak bertumpuk */
        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ik-det-marker) [data-testid="stMarkdownContainer"],
        div[data-testid="stVerticalBlock"]:has(> [data-testid="element-container"] .ik-det-marker) [data-testid="stMarkdownContainer"] {{
            margin-bottom: 0 !important;
        }}
        .ik-det-pred-label {{
            font-size: 12.5px;
            font-weight: 500;
            color: var(--ink-muted);
        }}
        .ik-det-pred-row {{
            display: flex;
            align-items: center;
            gap: 14px;
            margin-top: 6px;
        }}
        .ik-det-pred-letter {{
            font-family: var(--font-display);
            font-size: clamp(48px, 4.2vw, 58px);
            font-weight: 800;
            line-height: 0.95;
            letter-spacing: -0.03em;
            color: var(--ink);
        }}
        .ik-det-pred-conf {{
            font-family: var(--font-display);
            font-size: clamp(22px, 1.9vw, 26px);
            font-weight: 800;
            line-height: 1.15;
            color: var(--accent);
            font-variant-numeric: tabular-nums;
        }}
        .ik-det-pred-sub {{
            font-size: 12px;
            color: var(--ink-muted);
            margin-top: 2px;
            font-variant-numeric: tabular-nums;
        }}
        .ik-det-pred-desc {{
            font-size: 13.2px;
            line-height: 1.55;
            color: var(--ink-secondary);
            margin: 12px 0 0 0;
        }}
        .ik-det-model-compare {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px 18px;
            margin-top: 10px;
            font-size: 13px;
            color: var(--ink-secondary);
        }}
        .ik-det-model-compare strong {{
            font-variant-numeric: tabular-nums;
        }}
        .ik-det-mnet {{ color: #245F80; }}
        .ik-det-rnet {{ color: #8E501E; }}
        .ik-det-sec-head {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            margin-bottom: 6px;
        }}
        .ik-det-sec-title {{
            font-size: 14px;
            font-weight: 700;
            color: var(--ink);
            margin: 0;
        }}
        .ik-det-sec-note {{
            font-size: 12px;
            font-weight: 600;
            color: var(--ink-muted);
            font-variant-numeric: tabular-nums;
        }}
        .ik-det-bar-row {{
            margin-bottom: 11px;
        }}
        .ik-det-bar-row:last-child {{
            margin-bottom: 0;
        }}
        .ik-det-bar-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 13px;
            margin-bottom: 5px;
        }}
        .ik-det-bar-name {{
            font-weight: 600;
            color: var(--ink);
        }}
        .ik-det-bar-tag {{
            font-size: 11.5px;
            font-weight: 600;
            color: var(--accent);
            margin-left: 7px;
        }}
        .ik-det-bar-val {{
            font-weight: 700;
            color: var(--ink);
            font-variant-numeric: tabular-nums;
        }}
        .ik-det-bar-track {{
            width: 100%;
            height: 7px;
            border-radius: 9999px;
            background: var(--surface-muted);
            overflow: hidden;
        }}
        .ik-det-bar-fill {{
            height: 100%;
            border-radius: 9999px;
        }}
        /* Kotak kata cekung #F3F6F6 di dalam kartu putih #FFFFFF */
        .ik-det-word-box {{
            background: #F3F6F6;
            border: 1px solid var(--line);
            border-radius: 10px;
            padding: 15px 20px;
            min-height: 66px;
            width: 100%;
            box-sizing: border-box;
            display: flex;
            align-items: center;
            margin-top: 4px;
            word-break: break-all;
        }}
        .ik-det-word-text {{
            font-family: var(--font-display);
            font-size: clamp(22px, 2vw, 28px);
            font-weight: 800;
            letter-spacing: 0.14em;
            color: var(--ink);
        }}
        .ik-det-word-empty {{
            font-size: 13.5px;
            color: var(--ink-muted);
        }}
        .ik-det-log-item {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 10px 0;
            border-bottom: 1px solid var(--line);
            font-size: 13px;
        }}
        .ik-det-log-item:last-child {{
            border-bottom: none;
            padding-bottom: 2px;
        }}
        .ik-det-log-left {{
            display: flex;
            align-items: baseline;
            gap: 12px;
            min-width: 0;
        }}
        .ik-det-log-letter {{
            font-family: var(--font-display);
            font-size: 15.5px;
            font-weight: 800;
            color: var(--ink);
            width: 18px;
            flex-shrink: 0;
        }}
        .ik-det-log-src {{
            color: var(--ink-secondary);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .ik-det-log-right {{
            display: flex;
            align-items: center;
            gap: 14px;
            flex-shrink: 0;
            font-size: 12.5px;
            font-variant-numeric: tabular-nums;
        }}
        .ik-det-log-conf {{
            color: var(--accent);
            font-weight: 600;
        }}
        .ik-det-log-time {{
            color: var(--ink-muted);
            font-weight: 500;
        }}
        @media (max-width: 760px) {{
            .ik-det-viewport {{ height: 280px; }}
            .ik-det-meta {{ white-space: normal; }}
        }}

        /* ===== KARTU PIPELINE MACHINE LEARNING (ARSITEKTUR) ===== */
        .ik-pipeline-card {{
            background: var(--surface) !important;
            border: 1px solid var(--line) !important;
            border-radius: 14px !important;
            padding: 26px 30px 30px 30px !important;
            margin-bottom: 24px !important;
            box-sizing: border-box !important;
            box-shadow: 0 1px 3px rgba(16, 24, 28, 0.03) !important;
        }}
        .ik-pipeline-title {{
            font-family: var(--font-display) !important;
            font-size: 19px !important;
            font-weight: 700 !important;
            color: var(--ink) !important;
            margin: 0 0 22px 0 !important;
            line-height: 1.3 !important;
        }}
        .ik-pipeline-grid {{
            display: grid !important;
            grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
            gap: 24px !important;
        }}
        .ik-pipeline-step {{
            position: relative !important;
            display: flex !important;
            flex-direction: column !important;
            min-width: 0 !important;
        }}
        .ik-pipeline-step-header {{
            display: flex !important;
            justify-content: space-between !important;
            align-items: center !important;
            margin-bottom: 10px !important;
        }}
        .ik-pipeline-step-num {{
            font-family: var(--font-sans) !important;
            font-size: 13px !important;
            font-weight: 700 !important;
            color: var(--accent) !important;
        }}
        .ik-pipeline-arrow {{
            color: #9BA9AE !important;
            font-size: 15px !important;
            font-weight: 500 !important;
            line-height: 1 !important;
            margin-right: 4px !important;
        }}
        .ik-pipeline-step-title {{
            font-family: var(--font-display) !important;
            font-size: 15.5px !important;
            font-weight: 700 !important;
            color: var(--ink) !important;
            margin: 0 0 8px 0 !important;
            line-height: 1.35 !important;
            letter-spacing: -0.01em !important;
        }}
        .ik-pipeline-step-desc {{
            font-family: var(--font-sans) !important;
            font-size: 13.5px !important;
            color: var(--ink-secondary) !important;
            line-height: 1.58 !important;
            margin: 0 !important;
        }}
        @media (max-width: 960px) {{
            .ik-pipeline-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
                gap: 24px 20px !important;
            }}
            .ik-pipeline-arrow {{
                display: none !important;
            }}
        }}
        @media (max-width: 560px) {{
            .ik-pipeline-card {{
                padding: 20px 20px 22px 20px !important;
            }}
            .ik-pipeline-grid {{
                grid-template-columns: 1fr !important;
                gap: 20px !important;
            }}
            .ik-pipeline-arrow {{
                display: none !important;
            }}
        }}

        /* ===== RESPONSIF DESKTOP: HERO SATU LAYAR PENUH ===== */
        @media (min-width: 961px) {{
            .ik-hero-band,
            .ik-hero-overlay {{
                min-height: calc(100vh - var(--header-h));
                min-height: calc(100dvh - var(--header-h));
            }}
            .ik-hero-overlay {{
                display: flex;
                align-items: center;
                padding: clamp(28px, 4vh, 52px) 0;
            }}
        }}

        /* ===== RESPONSIF TABLET & MOBILE ===== */
        @media (max-width: 980px) {{
            .ik-nav-links {{ display: none; }}
            .ik-mobile-dd {{ display: inline-flex; }}
        }}
        @media (max-width: 960px) {{
            .ik-desk-br {{ display: none; }}
            .ik-hero-grid,
            .ik-showcase-card {{ grid-template-columns: 1fr; }}
            .ik-hero-gallery {{
                max-width: 100%;
                justify-self: stretch;
            }}
            .ik-feat-grid {{ grid-template-columns: 1fr; }}
            .ik-feat-card {{ min-height: 0; }}
            .ik-teal-grid,
            .ik-kpi-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .ik-teal-item:nth-child(2),
            .ik-kpi-cell:nth-child(2) {{ border-right: none; }}
            .ik-preview-grid-8 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
        }}
        @media (max-width: 560px) {{
            :root {{ --header-h: 64px; }}
            .ik-cta-box {{ display: none; }}
            .ik-teal-grid,
            .ik-kpi-strip {{ grid-template-columns: 1fr; }}
            .ik-teal-item,
            .ik-kpi-cell {{
                border-right: none;
                border-bottom: 1px solid rgba(255, 255, 255, 0.16);
                padding-right: 0;
                padding-bottom: 18px;
            }}
            .ik-kpi-cell {{ border-bottom-color: var(--line); }}
            .ik-teal-item:last-child,
            .ik-kpi-cell:last-child {{ border-bottom: none; padding-bottom: 0; }}
            .ik-preview-grid-8 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
        }}
        </style>
        """
    )


def inject_camera_mirror_css() -> None:
    """Balik pratinjau kamera secara horizontal agar terasa natural seperti cermin."""
    render_html(
        """
        <style>
        [data-testid="stCameraInput"] video {
            transform: scaleX(-1) !important;
        }
        </style>
        """
    )


def render_header(active_page: str) -> None:
    letter_links = "".join(
        f'<a class="ik-pop-letter" href="?page=dictionary&letter={ch}" target="_self">{ch}</a>'
        for ch in STATIC_LETTERS
    )
    perf_active = active_page in ("evaluation", "architecture")

    def nav_cls(key: str) -> str:
        return "ik-nav-link active" if active_page == key else "ik-nav-link"

    def mob_cls(key: str) -> str:
        return "ik-mobile-link active" if active_page == key else "ik-mobile-link"

    perf_cls = "ik-nav-link active" if perf_active else "ik-nav-link"
    eval_dd = "ik-dd-item active" if active_page == "evaluation" else "ik-dd-item"
    arch_dd = "ik-dd-item active" if active_page == "architecture" else "ik-dd-item"

    render_html(
        f"""
        <header class="ik-header-fixed">
            <div class="ik-header-inner">
                <a class="ik-brand-link" href="?page=home" target="_self">
                    {_get_brand_svg()}
                    <span class="ik-brand-wordmark"><span class="ik-brand-dark">Isyarat</span><span class="ik-brand-accent">Ku</span></span>
                </a>
                <div class="ik-header-right">
                    <nav class="ik-nav-links" aria-label="Navigasi utama">
                        <a class="{nav_cls('home')}" href="?page=home" target="_self">Beranda</a>
                        <a class="{nav_cls('detect')}" href="?page=detect" target="_self">Deteksi</a>
                        <a class="{nav_cls('gradcam')}" href="?page=gradcam" target="_self">Grad-CAM</a>
                        <a class="{nav_cls('dictionary')}" href="?page=dictionary" target="_self">Kamus</a>
                        <details class="ik-dd">
                            <summary class="{perf_cls}">Performa {ICON_CHEVRON_DOWN}</summary>
                            <div class="ik-dd-menu">
                                <a class="{eval_dd}" href="?page=evaluation" target="_self">
                                    <span class="ik-dd-item-title">Evaluasi &amp; Akurasi</span>
                                    <span class="ik-dd-item-desc">Matriks konfusi dan metrik 24 kelas</span>
                                </a>
                                <a class="{arch_dd}" href="?page=architecture" target="_self">
                                    <span class="ik-dd-item-title">Arsitektur Sistem</span>
                                    <span class="ik-dd-item-desc">Skema Soft Voting dan pembagian dataset</span>
                                </a>
                            </div>
                        </details>
                    </nav>
                    <details class="ik-search-dd">
                        <summary class="ik-search-btn" aria-label="Cari huruf SIBI">{ICON_SEARCH}</summary>
                        <div class="ik-search-popover">
                            <p class="ik-pop-label">Lompat ke Huruf Kamus</p>
                            <div class="ik-pop-letters">{letter_links}</div>
                            <p class="ik-pop-label">Halaman Aplikasi</p>
                            <a class="ik-pop-page" href="?page=detect" target="_self">Deteksi Huruf Langsung <span>→</span></a>
                            <a class="ik-pop-page" href="?page=gradcam" target="_self">Peta Fokus Grad-CAM <span>→</span></a>
                            <a class="ik-pop-page" href="?page=evaluation" target="_self">Evaluasi &amp; Akurasi <span>→</span></a>
                            <a class="ik-pop-page" href="?page=architecture" target="_self">Arsitektur Sistem <span>→</span></a>
                        </div>
                    </details>
                    <a class="ik-cta-box" href="?page=detect" target="_self">
                        Coba Deteksi {ICON_CAMERA_SM}
                    </a>
                    <details class="ik-mobile-dd">
                        <summary class="ik-mobile-btn" aria-label="Menu">{ICON_MENU}</summary>
                        <div class="ik-mobile-drawer">
                            <a class="{mob_cls('home')}" href="?page=home" target="_self">Beranda</a>
                            <a class="{mob_cls('detect')}" href="?page=detect" target="_self">Deteksi</a>
                            <a class="{mob_cls('gradcam')}" href="?page=gradcam" target="_self">Grad-CAM</a>
                            <a class="{mob_cls('dictionary')}" href="?page=dictionary" target="_self">Kamus</a>
                            <a class="{mob_cls('evaluation')}" href="?page=evaluation" target="_self">Evaluasi &amp; Akurasi</a>
                            <a class="{mob_cls('architecture')}" href="?page=architecture" target="_self">Arsitektur Sistem</a>
                        </div>
                    </details>
                </div>
            </div>
        </header>
        """
    )


def _footer_html(is_home: bool = False) -> str:
    cls = "ik-footer-full" if is_home else "ik-footer-bleed"
    return f"""
    <footer class="{cls}">
        <div class="ik-band-inner">
            <div class="ik-footer-top">
                <div>
                    <a class="ik-footer-brand" href="?page=home" target="_self">IsyaratKu</a>
                    <p class="ik-footer-desc">Pengenalan 24 alfabet statis Sistem Isyarat Bahasa Indonesia berbasis Soft Voting Ensemble.</p>
                </div>
                <nav class="ik-footer-nav" aria-label="Footer">
                    <a href="?page=home" target="_self">Beranda</a>
                    <a href="?page=detect" target="_self">Deteksi</a>
                    <a href="?page=gradcam" target="_self">Grad-CAM</a>
                    <a href="?page=dictionary" target="_self">Kamus</a>
                    <a href="?page=evaluation" target="_self">Performa</a>
                    <a href="?page=architecture" target="_self">Arsitektur</a>
                </nav>
            </div>
            <div class="ik-footer-divider">
                <div class="ik-footer-bottom">
                    <span>© 2026 IsyaratKu. Seluruh hak cipta dilindungi.</span>
                    <span>Referensi dataset: <a href="{DEFAULT_DATASET_URL}" target="_blank" rel="noopener noreferrer">{DEFAULT_DATASET_LABEL}</a></span>
                </div>
            </div>
        </div>
    </footer>
    """


def render_footer(is_home: bool = False) -> None:
    if not is_home:
        render_html(_footer_html(is_home=False))


def _bar_row(name: str, val_pct: float, color: str) -> str:
    w = _clamp_bar_width(val_pct, 94.0, 100.0)
    return (
        f'<div class="ik-bar-row">'
        f'<div class="ik-bar-top"><span class="ik-bar-name">{name}</span>'
        f'<span class="ik-bar-val">{_fmt_pct(val_pct, 2)}</span></div>'
        f'<div class="ik-bar-track"><div class="ik-bar-fill" style="width:{w:.1f}%;background:{color};"></div></div>'
        f"</div>"
    )


def render_home_fullbleed(meta: Optional[dict] = None) -> None:
    """Beranda 100% full-bleed dengan hero satu layar penuh dan footer seragam."""
    ms = _read_metrics_safe(meta)
    hero_uri = _hero_bg_uri()
    bg_style = f"background-image:url('{hero_uri}');" if hero_uri else ""

    tiles = []
    for ch in DEMO_LETTERS:
        uri = _sample_uri(ch, max_side=640)
        media = (
            f'<img src="{uri}" alt="Huruf SIBI {ch}" />'
            if uri
            else f'<div class="ik-hero-tile-fallback">{_get_letter_svg(ch, 170)}</div>'
        )
        tiles.append(
            f'<a class="ik-hero-tile" href="?page=gradcam&preset={ch}" target="_self">'
            f"{media}"
            f'<div class="ik-hero-tile-cap">'
            f'<span class="ik-hero-tile-label">Huruf {ch}</span>'
            f'<span class="ik-hero-tile-cta">Uji →</span>'
            f"</div></a>"
        )

    dict_tiles = []
    for ch in PREVIEW_LETTERS:
        uri = _sample_uri(ch, max_side=320)
        media = f'<img src="{uri}" alt="Huruf {ch}" />' if uri else _get_letter_svg(ch, 88)
        dict_tiles.append(
            f'<a class="ik-mini-dict-tile" href="?page=dictionary&letter={ch}" target="_self">'
            f'<span class="ik-mini-dict-letter">{ch}</span>'
            f'<div class="ik-mini-dict-box">{media}</div></a>'
        )

    bars_html = (
        _bar_row("MobileNetV2", ms["mnet_acc"], "#245F80")
        + _bar_row("ResNet50", ms["res_acc"], "#8E501E")
        + _bar_row("Soft Voting Ensemble", ms["ens_acc"], "#0F5C52")
    )

    render_html(
        f"""
        <section class="ik-hero-band" style="{bg_style}">
            <div class="ik-hero-overlay">
                <div class="ik-band-inner">
                    <div class="ik-hero-grid">
                        <div>
                            <p class="ik-hero-kicker">Sistem Isyarat Bahasa Indonesia</p>
                            <h1 class="ik-hero-title">Kenali alfabet SIBI<br class="ik-desk-br"> dengan cepat<br class="ik-desk-br"> dan mudah.</h1>
                            <p class="ik-hero-desc">
                                IsyaratKu membantu siapa saja belajar, mendeteksi, dan memahami 24 huruf statis bahasa isyarat Indonesia langsung melalui kamera atau foto unggahan — dilengkapi peta fokus Grad-CAM dan kamus visual yang mudah diikuti.
                            </p>
                            <div class="ik-hero-actions">
                                <a class="ik-btn-primary" href="?page=detect" target="_self">Mulai Deteksi Langsung {ICON_ARROW_RIGHT}</a>
                                <a class="ik-btn-outline" href="?page=dictionary" target="_self">Jelajahi Kamus 24 Huruf {ICON_ARROW_RIGHT}</a>
                            </div>
                        </div>
                        <div class="ik-hero-gallery">{''.join(tiles)}</div>
                    </div>
                </div>
            </div>
        </section>

        <section class="ik-teal-band">
            <div class="ik-band-inner">
                <div class="ik-teal-grid">
                    <div class="ik-teal-item">
                        <div class="ik-teal-val">{_fmt_pct(ms['ens_acc'], 2)}</div>
                        <div class="ik-teal-lbl">Akurasi ensemble ({ms['test_count']} citra uji)</div>
                    </div>
                    <div class="ik-teal-item">
                        <div class="ik-teal-val">24 Huruf</div>
                        <div class="ik-teal-lbl">Alfabet statis SIBI (A–Y kecuali J &amp; Z)</div>
                    </div>
                    <div class="ik-teal-item">
                        <div class="ik-teal-val">2 Model</div>
                        <div class="ik-teal-lbl">MobileNetV2 + ResNet50</div>
                    </div>
                    <div class="ik-teal-item">
                        <div class="ik-teal-val">~{round(ms['ens_lat'])} ms</div>
                        <div class="ik-teal-lbl">Waktu inferensi per gambar di CPU</div>
                    </div>
                </div>
            </div>
        </section>

        <section class="ik-canvas-band">
            <div class="ik-band-inner">
                <h2 class="ik-sec-title">Fitur utama untuk belajar<br class="ik-desk-br"> dan menguji isyarat</h2>
                <p class="ik-sec-sub">Seluruh alur dirancang ringkas agar dapat langsung digunakan baik oleh pelajar bahasa isyarat maupun pengembang visi komputer.</p>
                <div class="ik-feat-grid">
                    <div class="ik-feat-card">
                        <div>
                            <div class="ik-card-icon">{ICON_CAMERA}</div>
                            <h3 class="ik-card-title">Deteksi Kamera Real-Time</h3>
                            <p class="ik-card-text">Gunakan kamera perangkat untuk mengenali pose tangan secara langsung dan rangkai huruf menjadi kata dengan cepat.</p>
                        </div>
                        <a class="ik-inline-link" href="?page=detect" target="_self">Buka deteksi langsung {ICON_ARROW_RIGHT}</a>
                    </div>
                    <div class="ik-feat-card">
                        <div>
                            <div class="ik-card-icon">{ICON_LAYERS}</div>
                            <h3 class="ik-card-title">Unggah &amp; Peta Grad-CAM</h3>
                            <p class="ik-card-text">Unggah foto tangan dan lihat area jari mana yang paling memengaruhi keputusan prediksi setiap model melalui heatmap.</p>
                        </div>
                        <a class="ik-inline-link" href="?page=gradcam" target="_self">Coba analisis gambar {ICON_ARROW_RIGHT}</a>
                    </div>
                    <div class="ik-feat-card">
                        <div>
                            <div class="ik-card-icon">{ICON_BOOK}</div>
                            <h3 class="ik-card-title">Kamus Alfabet Visual</h3>
                            <p class="ik-card-text">Telusuri ilustrasi posisi jari untuk seluruh 24 huruf statis lengkap dengan langkah pembentukan dan pasangan huruf mirip.</p>
                        </div>
                        <a class="ik-inline-link" href="?page=dictionary" target="_self">Lihat semua huruf {ICON_ARROW_RIGHT}</a>
                    </div>
                </div>
            </div>
        </section>

        <section class="ik-mist-band">
            <div class="ik-band-inner">
                <div class="ik-mist-head">
                    <div>
                        <h2 class="ik-sec-title">Cuplikan Kamus SIBI</h2>
                        <p class="ik-sec-sub">Pilih huruf untuk melihat panduan postur lengkap beserta huruf pembanding yang sering tertukar.</p>
                    </div>
                    <a class="ik-inline-link" style="margin-top:0;" href="?page=dictionary" target="_self">Buka 24 huruf {ICON_ARROW_RIGHT}</a>
                </div>
                <div class="ik-preview-grid-8">{''.join(dict_tiles)}</div>
            </div>
        </section>

        <section class="ik-canvas-band">
            <div class="ik-band-inner">
                <div class="ik-showcase-card">
                    <div>
                        <p class="ik-hero-kicker" style="margin-bottom:10px;">Di balik pengenalan gambar</p>
                        <h2 class="ik-sec-title" style="font-size:clamp(26px,2.7vw,38px);">Dua arsitektur visi komputer yang saling melengkapi</h2>
                        <p class="ik-sec-sub" style="margin-top:16px;">
                            IsyaratKu menggabungkan efisiensi <strong>MobileNetV2</strong> dengan kedalaman fitur <strong>ResNet50</strong> menggunakan metode <em>Soft Voting Ensemble</em>. Hasilnya mencapai akurasi <strong>{_fmt_pct(ms['ens_acc'], 2)}</strong> — melampaui performa masing-masing model tunggal sambil tetap ringan dijalankan pada CPU dengan bobot FP16.
                        </p>
                        <div class="ik-showcase-links">
                            <a class="ik-inline-link" style="margin-top:0;" href="?page=evaluation" target="_self">Lihat laporan performa lengkap {ICON_ARROW_RIGHT}</a>
                            <a class="ik-inline-link-muted" href="?page=architecture" target="_self">Arsitektur sistem</a>
                        </div>
                    </div>
                    <div>
                        {bars_html}
                        <p style="font-size:13px;color:#5F6E78;margin:16px 0 0 0;">Skala perbandingan 94%–100% pada {ms['test_count']} citra uji.</p>
                    </div>
                </div>
            </div>
        </section>

        {_footer_html(is_home=True)}
        """
    )