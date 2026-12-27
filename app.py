from __future__ import annotations

from pathlib import Path

import streamlit as st

from model_utils import (
    META_PATH,
    load_comparison_csv,
    load_metadata,
)
from ui_styles import (
    inject_global_styles,
    render_footer,
    render_header,
    render_home_fullbleed,
)
from views import (
    render_architecture,
    render_detect,
    render_dictionary,
    render_evaluation,
    render_gradcam,
)

LOGO_PATH = Path(__file__).resolve().parent / "assets" / "logo.png"

VALID_PAGES = {
    "home",
    "detect",
    "gradcam",
    "dictionary",
    "evaluation",
    "architecture",
}


def _resolve_active_page() -> str:
    raw = st.query_params.get("page", "home")
    if isinstance(raw, list):
        raw = raw[0] if raw else "home"
    page = str(raw).strip().lower()
    if page == "accuracy":
        page = "evaluation"
    if page not in VALID_PAGES:
        return "home"
    return page


st.set_page_config(
    page_title="IsyaratKu | Pengenal Alfabet SIBI",
    page_icon=str(LOGO_PATH) if LOGO_PATH.is_file() else "🤟",
    layout="wide",
    initial_sidebar_state="collapsed",
)

active_page = _resolve_active_page()
is_home = active_page == "home"

inject_global_styles(is_home=is_home)
render_header(active_page)

if not META_PATH.is_file():
    if is_home:
        render_home_fullbleed(None)
    else:
        st.error(
            f"File metadata tidak ditemukan di `{META_PATH}`. "
            "Pastikan folder `models/` berisi `sibi_meta.json` dan file bobot `.pth`."
        )
        render_footer(is_home=False)
    st.stop()

meta = load_metadata()
comp_df = load_comparison_csv()

if active_page == "home":
    render_home_fullbleed(meta)
elif active_page == "detect":
    render_detect(meta)
elif active_page == "gradcam":
    render_gradcam(meta)
elif active_page == "dictionary":
    render_dictionary(meta)
elif active_page == "evaluation":
    render_evaluation(meta, comp_df)
elif active_page == "architecture":
    render_architecture(meta)

render_footer(is_home=is_home)