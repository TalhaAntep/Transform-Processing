import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from modules import analyzer, preprocessor, database

st.set_page_config(
    page_title="DataPrep Studio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

database.init_db()

# ─── Session state (must come before CSS so T can be resolved) ────────────────
for k, v in [("df_original", None), ("df_processed", None), ("upload_id", None), ("filename", ""), ("theme", "dark")]:
    if k not in st.session_state:
        st.session_state[k] = v

# ─── CSS ──────────────────────────────────────────────────────────────────────
_DARK = {
    "app_bg":       "#0d0d14",
    "sidebar_bg":   "#0a0a10",
    "card_bg":      "#13131f",
    "border":       "#1c1c2e",
    "border_hover": "#2d2d44",
    "text_primary": "#f1f5f9",
    "text_sec":     "#94a3b8",
    "text_muted":   "#475569",
    "text_faint":   "#64748b",
    "text_label":   "#334155",
    "tab_active":   "#1c1c2e",
    "nav_hover":    "#ffffff08",
    "input_bg":     "#13131f",
    "tag_bg":       "#1c1c2e",
    "scrollbar":    "#1c1c2e",
    "btn_sec_bg":   "#13131f",
    "btn_sec_txt":  "#64748b",
    "btn_sec_hbg":  "#1c1c2e",
    "btn_sec_htxt": "#94a3b8",
    "plot_paper":   "#13131f",
    "plot_bg":      "#0d0d18",
    "plot_grid":    "#1c1c2e",
    "heatmap_zero": "#0d0d18",
    "miss_heatmap": "#0d0d18",
}

_LIGHT = {
    "app_bg":       "#f1f5f9",
    "sidebar_bg":   "#e2e8f0",
    "card_bg":      "#ffffff",
    "border":       "#cbd5e1",
    "border_hover": "#94a3b8",
    "text_primary": "#0f172a",
    "text_sec":     "#1e293b",
    "text_muted":   "#475569",
    "text_faint":   "#475569",
    "text_label":   "#334155",
    "tab_active":   "#ede9fe",
    "nav_hover":    "#00000012",
    "input_bg":     "#ffffff",
    "tag_bg":       "#ede9fe",
    "scrollbar":    "#cbd5e1",
    "btn_sec_bg":   "#ffffff",
    "btn_sec_txt":  "#334155",
    "btn_sec_hbg":  "#f1f5f9",
    "btn_sec_htxt": "#0f172a",
    "plot_paper":   "#ffffff",
    "plot_bg":      "#f8fafc",
    "plot_grid":    "#e2e8f0",
    "heatmap_zero": "#f8fafc",
    "miss_heatmap": "#f8fafc",
}

T = _DARK if st.session_state.theme == "dark" else _LIGHT

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* ── Reset & base ─────────────────────────────────────────────────────────── */
*, html, body {{ font-family: 'Inter', sans-serif !important; }}

.stApp,
.stApp > div,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"] {{
    background-color: {T['app_bg']} !important;
    color: {T['text_primary']} !important;
}}

.main .block-container {{ padding: 2rem 2.5rem 3rem; max-width: 1400px; }}

/* ── Global text cascade (light theme needs these) ───────────────────────── */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {{ color: {T['text_primary']} !important; }}
.stApp p, .stApp span, .stApp label, .stApp div {{ color: {T['text_primary']}; }}

h1 {{ font-size: 1.75rem !important; font-weight: 700 !important; color: {T['text_primary']} !important; letter-spacing: -0.02em !important; margin-bottom: 0.25rem !important; }}
h2 {{ font-size: 1rem !important; font-weight: 600 !important; color: {T['text_sec']} !important; margin: 1.5rem 0 0.75rem !important; }}
h3 {{ font-size: 0.875rem !important; font-weight: 600 !important; color: {T['text_sec']} !important; }}

/* ── Markdown text ───────────────────────────────────────────────────────── */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span {{
    color: {T['text_faint']} !important;
    font-size: 0.875rem;
    line-height: 1.6;
}}
[data-testid="stMarkdownContainer"] strong {{
    color: {T['text_sec']} !important;
}}

/* ── Caption / small text ────────────────────────────────────────────────── */
[data-testid="stCaptionContainer"] p,
.stCaption, small {{
    color: {T['text_muted']} !important;
    font-size: 0.78rem !important;
}}

/* ── Sidebar ─────────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {{
    background-color: {T['sidebar_bg']} !important;
    border-right: 1px solid {T['border']} !important;
}}
[data-testid="stSidebar"] > div {{ padding-top: 1.5rem; }}
[data-testid="stSidebar"] * {{ color: {T['text_sec']} !important; }}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {{ color: {T['text_primary']} !important; }}

[data-testid="stSidebar"] .stRadio > div {{ gap: 4px; }}
[data-testid="stSidebar"] .stRadio label {{
    color: {T['text_muted']} !important;
    font-size: 0.875rem !important;
    font-weight: 500 !important;
    padding: 8px 12px !important;
    border-radius: 8px !important;
    width: 100%;
    cursor: pointer;
    transition: all 0.15s;
    background: transparent !important;
}}
[data-testid="stSidebar"] .stRadio label:hover {{
    color: {T['text_sec']} !important;
    background: {T['nav_hover']} !important;
}}

/* ── Metrics ─────────────────────────────────────────────────────────────── */
[data-testid="stMetric"] {{
    background: {T['card_bg']} !important;
    border: 1px solid {T['border']} !important;
    border-radius: 12px;
    padding: 1.25rem 1.5rem !important;
}}
[data-testid="stMetric"]:hover {{ border-color: {T['border_hover']} !important; }}
[data-testid="stMetricLabel"] p  {{ color: {T['text_muted']} !important; font-size: 0.7rem !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing: 0.08em; margin: 0 !important; }}
[data-testid="stMetricValue"]    {{ color: {T['text_primary']} !important; font-size: 1.75rem !important; font-weight: 700 !important; }}
[data-testid="stMetricDelta"]    {{ font-size: 0.75rem !important; }}

/* ── Tabs ────────────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {{
    background: {T['card_bg']} !important;
    border: 1px solid {T['border']} !important;
    border-radius: 10px; padding: 4px; gap: 2px;
}}
.stTabs [data-baseweb="tab"] {{
    background: transparent !important;
    color: {T['text_muted']} !important;
    border-radius: 7px !important; border: none !important;
    font-size: 0.8rem !important; font-weight: 500 !important;
    padding: 6px 16px !important; transition: all 0.15s;
}}
.stTabs [aria-selected="true"] {{ background: {T['tab_active']} !important; color: #7c3aed !important; }}
.stTabs [data-baseweb="tab-panel"] {{ padding: 1.5rem 0 0; border: none !important; background: transparent !important; }}

/* ── Buttons (main) ──────────────────────────────────────────────────────── */
.stButton > button {{
    background: #7c3aed !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-size: 0.83rem !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.25rem !important;
    transition: background 0.15s, transform 0.1s;
    letter-spacing: 0.01em;
}}
.stButton > button:hover {{ background: #6d28d9 !important; transform: translateY(-1px); }}
.stButton > button:active {{ transform: translateY(0); }}
.stButton > button p, .stButton > button span, .stButton > button div {{ color: #fff !important; }}

.stButton > button[kind="secondary"] {{
    background: {T['btn_sec_bg']} !important;
    border: 1px solid {T['border']} !important;
    color: {T['btn_sec_txt']} !important;
}}
.stButton > button[kind="secondary"]:hover {{
    border-color: {T['border_hover']} !important;
    color: {T['btn_sec_htxt']} !important;
    background: {T['btn_sec_hbg']} !important;
    transform: none;
}}
.stButton > button[kind="secondary"] p,
.stButton > button[kind="secondary"] span {{ color: {T['btn_sec_txt']} !important; }}

/* ── Download button ─────────────────────────────────────────────────────── */
[data-testid="stDownloadButton"] > button {{
    background: #059669 !important; color: #fff !important; font-weight: 600 !important;
}}
[data-testid="stDownloadButton"] > button:hover {{ background: #047857 !important; }}
[data-testid="stDownloadButton"] > button p,
[data-testid="stDownloadButton"] > button span {{ color: #fff !important; }}

/* ── File uploader ───────────────────────────────────────────────────────── */
[data-testid="stFileUploader"] section {{
    background: {T['card_bg']} !important;
    border: 2px dashed {T['border']} !important;
    border-radius: 12px !important;
}}
[data-testid="stFileUploader"] section:hover {{ border-color: #7c3aed88 !important; }}
[data-testid="stFileUploader"] section p,
[data-testid="stFileUploader"] section span {{ color: {T['text_muted']} !important; }}
[data-testid="stFileUploader"] section small {{ color: {T['text_muted']} !important; }}

/* ── DataFrame ───────────────────────────────────────────────────────────── */
[data-testid="stDataFrame"] {{
    border-radius: 10px !important;
    border: 1px solid {T['border']} !important;
    overflow: hidden;
}}
.stDataFrame iframe {{ border-radius: 10px; }}

/* ── Expanders ───────────────────────────────────────────────────────────── */
[data-testid="stExpander"] {{
    background: {T['card_bg']} !important;
    border: 1px solid {T['border']} !important;
    border-radius: 10px !important;
    margin-bottom: 8px;
}}
[data-testid="stExpander"]:hover {{ border-color: {T['border_hover']} !important; }}
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
details summary p {{
    color: {T['text_sec']} !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
}}
[data-testid="stExpander"] summary svg {{ fill: {T['text_sec']} !important; color: {T['text_sec']} !important; }}

/* ── Inputs / selects ────────────────────────────────────────────────────── */
[data-baseweb="select"] > div {{
    background: {T['input_bg']} !important;
    border-color: {T['border']} !important;
    border-radius: 8px !important;
}}
[data-baseweb="select"] span,
[data-baseweb="select"] div {{ color: {T['text_sec']} !important; font-size: 0.85rem !important; }}
[data-baseweb="menu"] {{ background: {T['card_bg']} !important; border: 1px solid {T['border']} !important; }}
[data-baseweb="menu"] li {{ background: {T['card_bg']} !important; color: {T['text_sec']} !important; }}
[data-baseweb="menu"] li:hover {{ background: {T['tab_active']} !important; }}
[data-baseweb="input"] input {{
    background: {T['input_bg']} !important;
    border-color: {T['border']} !important;
    color: {T['text_sec']} !important;
    border-radius: 8px !important;
}}
[data-baseweb="tag"] {{ background: {T['tag_bg']} !important; }}
[data-baseweb="tag"] span {{ color: {T['text_sec']} !important; }}

/* ── Multiselect labels ──────────────────────────────────────────────────── */
[data-testid="stMultiSelect"] label,
[data-testid="stSelectbox"] label,
[data-testid="stSlider"] label {{
    color: {T['text_sec']} !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
}}

/* ── Slider ──────────────────────────────────────────────────────────────── */
[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {{ background: #7c3aed !important; }}
[data-testid="stSlider"] [data-baseweb="slider"] [data-testid="stTickBar"] + div > div {{ background: #7c3aed !important; }}
[data-testid="stSlider"] p {{ color: {T['text_sec']} !important; }}

/* ── Alerts ──────────────────────────────────────────────────────────────── */
[data-testid="stAlert"] {{ border-radius: 10px !important; font-size: 0.85rem !important; }}
[data-testid="stAlert"][data-baseweb="notification"] {{ border: none !important; }}
[data-testid="stAlert"] p, [data-testid="stAlert"] div {{ color: inherit !important; }}

/* ── Divider ─────────────────────────────────────────────────────────────── */
hr {{ border-color: {T['border']} !important; }}

/* ── Scrollbar ───────────────────────────────────────────────────────────── */
::-webkit-scrollbar {{ width: 4px; height: 4px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: {T['scrollbar']}; border-radius: 4px; }}
::-webkit-scrollbar-thumb:hover {{ background: #7c3aed; }}

/* ── Theme toggle button (sidebar) ───────────────────────────────────────── */
[data-testid="stSidebar"] [data-testid="stButton"] button {{
    background: {T['card_bg']} !important;
    border: 1px solid {T['border']} !important;
    color: {T['text_faint']} !important;
    font-size: 1rem !important;
    padding: 0.25rem 0.6rem !important;
    border-radius: 8px !important;
    transform: none !important;
    box-shadow: none !important;
}}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover {{
    background: {T['border']} !important;
    transform: none !important;
}}
[data-testid="stSidebar"] [data-testid="stButton"] button p,
[data-testid="stSidebar"] [data-testid="stButton"] button span,
[data-testid="stSidebar"] [data-testid="stButton"] button div {{
    color: {T['text_faint']} !important;
}}

/* ── Section label ───────────────────────────────────────────────────────── */
.section-label {{
    font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.1em; color: {T['text_label']}; margin-bottom: 0.75rem;
}}

/* ── Generic text contrast safety net ───────────────────────────────────── */
.stApp [data-testid="stVerticalBlock"] p,
.stApp [data-testid="stVerticalBlock"] span,
.stApp [data-testid="stVerticalBlock"] label,
.stApp [data-testid="stHorizontalBlock"] p,
.stApp [data-testid="stHorizontalBlock"] span {{
    color: {T['text_faint']} !important;
}}
.stApp [data-testid="stVerticalBlock"] strong,
.stApp [data-testid="stHorizontalBlock"] strong {{
    color: {T['text_sec']} !important;
}}

/* ── Metric value and label explicit override ─────────────────────────────── */
[data-testid="stMetricValue"] > div {{ color: {T['text_primary']} !important; }}
[data-testid="stMetricLabel"] > div {{ color: {T['text_muted']} !important; }}

/* ── JSON viewer in expanders ────────────────────────────────────────────── */
.stJson {{ background: {T['app_bg']} !important; color: {T['text_sec']} !important; border-radius: 8px; }}
</style>
""", unsafe_allow_html=True)

# ─── Plotly config ────────────────────────────────────────────────────────────
_tick_font   = dict(color=T["text_sec"],   size=11, family="Inter")
_axis_line   = dict(gridcolor=T["plot_grid"], linecolor=T["border"],
                    tickcolor=T["border"],  zerolinecolor=T["plot_grid"],
                    tickfont=_tick_font)

PLOT_LAYOUT = dict(
    paper_bgcolor=T["plot_paper"],
    plot_bgcolor=T["plot_bg"],
    font=dict(family="Inter", color=T["text_sec"], size=11),
    margin=dict(l=16, r=16, t=48, b=16),
    legend=dict(
        bgcolor=T["plot_paper"],
        bordercolor=T["border"],
        borderwidth=1,
        font=dict(color=T["text_sec"], size=11),
    ),
    colorway=["#7c3aed", "#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"],
    xaxis=_axis_line,
    yaxis=_axis_line,
)

def _title(text):
    """Build a Plotly title dict with correct theme color."""
    return dict(text=text, font=dict(color=T["text_primary"], size=13, family="Inter"))

def styled_fig(fig, kind="bar"):
    fig.update_layout(**PLOT_LAYOUT)
    if kind in ("bar", "scatter"):
        fig.update_traces(marker_line_width=0)
    return fig


def make_histogram(df, col):
    series = df[col].dropna()
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=series,
        nbinsx=40,
        marker=dict(
            color="#7c3aed",
            opacity=0.85,
            line=dict(color="#a78bfa", width=0.5),
        ),
        hovertemplate=f"<b>{col}</b><br>Değer: %{{x}}<br>Sayı: %{{y}}<extra></extra>",
    ))
    fig.update_layout(
        **PLOT_LAYOUT,
        title=_title(f"{col} — Dağılım"),
        bargap=0.03,
        showlegend=False,
    )
    return fig


def make_boxplot(df, col):
    series = df[col].dropna()
    fig = go.Figure()
    fig.add_trace(go.Box(
        y=series,
        name=col,
        marker_color="#a78bfa",
        line_color="#7c3aed",
        fillcolor="rgba(124,58,237,0.13)",
        boxpoints="outliers",
        jitter=0.3,
        pointpos=0,
        marker=dict(size=4, opacity=0.5, color="#a78bfa"),
        hovertemplate=f"<b>{col}</b><br>%{{y}}<extra></extra>",
    ))
    fig.update_layout(**PLOT_LAYOUT, title=_title(f"{col} — Box Plot"), showlegend=False)
    return fig

# ─── Helpers ──────────────────────────────────────────────────────────────────
def load_file(f):
    name = f.name.lower()
    try:
        if name.endswith(".csv"):            return pd.read_csv(f)
        if name.endswith((".xlsx", ".xls")): return pd.read_excel(f)
        if name.endswith(".json"):           return pd.read_json(f)
    except Exception as e:
        st.error(f"Dosya okunamadı: {e}")
    return None

def register_upload(df, filename, size_kb=0):
    s = analyzer.get_summary(df)
    uid = database.save_upload(filename, s["rows"], s["columns"], size_kb, s["missing_total"], s["duplicate_rows"])
    st.session_state.df_original  = df.copy()
    st.session_state.df_processed = df.copy()
    st.session_state.filename     = filename
    st.session_state.upload_id    = uid
    return s

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    col_logo, col_theme = st.columns([3, 1])
    with col_logo:
        st.markdown("### ⚡ DataPrep")
    with col_theme:
        st.markdown("<div style='padding-top:0.6rem'>", unsafe_allow_html=True)
        theme_icon = "☀️" if st.session_state.theme == "dark" else "🌙"
        if st.button(theme_icon, key="theme_toggle", help="Açık / Koyu tema"):
            st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.caption("Otomatik Veri Ön İşleme")
    st.divider()

    page = st.radio(
        "Sayfa",
        ["📤  Yükle", "🔍  Analiz", "⚙️  İşleme", "📥  İndir"],
        label_visibility="collapsed",
    )

    if st.session_state.df_processed is not None:
        st.divider()
        orig = st.session_state.df_original
        proc = st.session_state.df_processed
        st.caption("AKTİF DATASET")
        st.markdown(f"**{st.session_state.filename}**")
        c1, c2 = st.columns(2)
        c1.metric("Orijinal", f"{orig.shape[0]:,}")
        c2.metric("İşlenmiş", f"{proc.shape[0]:,}")


# ══════════════════════════════════════════════════════════════════════════════
# 1 — YÜKLE
# ══════════════════════════════════════════════════════════════════════════════
if page == "📤  Yükle":
    st.title("Dosya Yükle")
    st.markdown("CSV, Excel veya JSON formatında bir veri dosyası yükleyin.")
    st.divider()

    col_upload, col_sample = st.columns([3, 1], gap="large")

    with col_upload:
        uploaded = st.file_uploader("Dosya seç", type=["csv", "xlsx", "xls", "json"], label_visibility="collapsed")

        if uploaded:
            df = load_file(uploaded)
            if df is not None:
                s = register_upload(df, uploaded.name, uploaded.size / 1024)
                st.success(f"**{uploaded.name}** yüklendi — {uploaded.size/1024:.1f} KB")

                st.divider()
                c1, c2, c3, c4, c5 = st.columns(5)
                c1.metric("Satır",          f"{s['rows']:,}")
                c2.metric("Sütun",          s["columns"])
                c3.metric("Eksik Değer",    f"{s['missing_total']:,}")
                c4.metric("Duplicate",      s["duplicate_rows"])
                c5.metric("Sayısal Sütun",  len(s["numeric_cols"]))

                st.divider()
                st.markdown("**Önizleme** — ilk 10 satır")
                st.dataframe(df.head(10), use_container_width=True)

    with col_sample:
        st.markdown("**Örnek Veri**")
        st.caption("Titanic veri seti ile hızlıca test edin.")
        if st.button("🚢 Titanic'i Yükle", use_container_width=True):
            try:
                df = pd.read_csv("sample_data/titanic.csv")
                register_upload(df, "titanic.csv")
                st.success("Yüklendi!")
                st.rerun()
            except FileNotFoundError:
                st.error("titanic.csv bulunamadı.")
        st.caption("**Desteklenen formatlar**\nCSV · Excel · JSON")


# ══════════════════════════════════════════════════════════════════════════════
# 2 — ANALİZ
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍  Analiz":
    st.title("Veri Analizi")

    if st.session_state.df_processed is None:
        st.info("Önce bir dosya yükleyin.")
        st.stop()

    df = st.session_state.df_processed
    s  = analyzer.get_summary(df)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Satır",         f"{s['rows']:,}")
    c2.metric("Sütun",         s["columns"])
    c3.metric("Eksik %",       f"{s['missing_pct']}%")
    c4.metric("Duplicate",     s["duplicate_rows"])
    c5.metric("Sayısal Sütun", len(s["numeric_cols"]))

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(["📋 Profil", "📊 Dağılımlar", "🔴 Eksik Değerler", "📦 Outlier'lar"])

    # ── Profil ────────────────────────────────────────────────────────────────
    with tab1:
        st.markdown("**Sütun Profili**")
        profile = analyzer.get_column_profile(df)
        st.dataframe(profile, use_container_width=True, height=400)

        st.markdown("**Sütun Rolleri**")
        roles = analyzer.infer_column_roles(df)
        role_df = pd.DataFrame(list(roles.items()), columns=["Sütun", "Rol"])
        role_df["Rol"] = role_df["Rol"].str.replace("_", " ").str.title()
        st.dataframe(role_df, use_container_width=True, height=260)

    # ── Dağılımlar ────────────────────────────────────────────────────────────
    with tab2:
        num_cols = s["numeric_cols"]
        cat_cols = s["categorical_cols"]

        if num_cols:
            st.markdown("**Sayısal Dağılım**")
            sel = st.selectbox("Sütun seç:", num_cols, key="dn")
            ca, cb = st.columns(2)
            with ca:
                st.plotly_chart(make_histogram(df, sel), use_container_width=True)
            with cb:
                st.plotly_chart(make_boxplot(df, sel), use_container_width=True)

        if cat_cols:
            st.markdown("**Kategorik Dağılım**")
            sel = st.selectbox("Sütun seç:", cat_cols, key="dc")
            vc  = df[sel].value_counts().head(20)
            fig = go.Figure(go.Bar(
                x=vc.index.astype(str), y=vc.values,
                marker=dict(color="#7c3aed", opacity=0.85, line=dict(width=0)),
                hovertemplate="<b>%{x}</b><br>Adet: %{y}<extra></extra>",
            ))
            fig.update_layout(**PLOT_LAYOUT, title=_title(f"{sel} — Değer Dağılımı"), bargap=0.2)
            st.plotly_chart(fig, use_container_width=True)

        if len(num_cols) >= 2:
            st.markdown("**Korelasyon Matrisi**")
            corr = df[num_cols].corr()
            corr_scale = ["#1e3a5f", T["plot_paper"], "#4c1d95"] if st.session_state.theme == "dark" else ["#bfdbfe", "#ffffff", "#ede9fe"]
            fig  = px.imshow(corr, text_auto=".2f",
                             color_continuous_scale=corr_scale,
                             aspect="auto")
            fig.update_layout(**PLOT_LAYOUT, title=_title("Pearson Korelasyon"))
            fig.update_traces(textfont_size=10)
            st.plotly_chart(fig, use_container_width=True)

    # ── Eksik Değerler ────────────────────────────────────────────────────────
    with tab3:
        miss = df.isnull().sum()
        miss = miss[miss > 0].sort_values(ascending=False)

        if miss.empty:
            st.success("Eksik değer yok — veri bu açıdan temiz.")
        else:
            st.warning(f"{len(miss)} sütunda toplam {miss.sum():,} eksik değer var.")

            # Bar chart — eksik sayıları
            colors = ["#ef4444" if v/s['rows'] > 0.3 else "#f59e0b" if v/s['rows'] > 0.1 else "#7c3aed"
                      for v in miss.values]
            fig = go.Figure(go.Bar(
                x=miss.index, y=miss.values,
                marker=dict(color=colors, opacity=0.85, line=dict(width=0)),
                hovertemplate="<b>%{x}</b><br>Eksik: %{y}<extra></extra>",
            ))
            fig.update_layout(**PLOT_LAYOUT, title=_title("Sütun Başına Eksik Değer"), bargap=0.25)
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("**Eksik Değer Isı Haritası** — ilk 500 satır")
            sample = df.head(500).isnull().astype(int)
            fig = px.imshow(
                sample.T,
                color_continuous_scale=[[0, T["miss_heatmap"]], [1, "#ef4444"]],
                aspect="auto",
            )
            fig.update_layout(**PLOT_LAYOUT, title=_title("Kırmızı = Eksik değer"))
            fig.update_coloraxes(showscale=False)
            fig.update_yaxes(tickfont_size=9)
            st.plotly_chart(fig, use_container_width=True)

    # ── Outlier'lar ───────────────────────────────────────────────────────────
    with tab4:
        outliers = analyzer.detect_outliers_iqr(df)

        if not outliers:
            st.success("IQR yöntemine göre outlier tespit edilmedi.")
        else:
            st.warning(f"{len(outliers)} sütunda outlier var.")
            out_rows = [{"Sütun": col, "Outlier Sayısı": v["count"],
                         "Outlier %": v["pct"], "Alt Sınır": v["lower_bound"],
                         "Üst Sınır": v["upper_bound"]} for col, v in outliers.items()]
            st.dataframe(pd.DataFrame(out_rows), use_container_width=True, height=200)

            sel = st.selectbox("Box plot göster:", list(outliers.keys()), key="out_sel")
            st.plotly_chart(make_boxplot(df, sel), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# 3 — İŞLEME
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚙️  İşleme":
    st.title("Ön İşleme")

    if st.session_state.df_processed is None:
        st.info("Önce bir dosya yükleyin.")
        st.stop()

    df        = st.session_state.df_processed
    upload_id = st.session_state.upload_id

    def apply(fn, *args, label=""):
        result, info = fn(*args)
        st.session_state.df_processed = result
        database.save_log(upload_id, label, info)
        return result, info

    tab_a, tab_m = st.tabs(["🤖 Otomatik", "🛠️ Manuel"])

    # ── Otomatik ─────────────────────────────────────────────────────────────
    with tab_a:
        st.markdown("**Tek tıkla tüm temizleme adımlarını uygulayın:**")

        steps = [
            ("1", "Eksik oranı >%60 olan sütunları sil"),
            ("2", "Duplicate satırları kaldır"),
            ("3", "Sayısal eksikleri medyan ile doldur"),
            ("4", "Kategorik eksikleri mod (en sık değer) ile doldur"),
            ("5", "IQR yöntemiyle outlier değerleri sınır noktasına kırp"),
        ]
        for num, desc in steps:
            ca, cb = st.columns([0.04, 0.96])
            ca.markdown(f"**{num}**")
            cb.markdown(desc)

        st.divider()
        if st.button("🚀 Otomatik İşlemeyi Başlat", type="primary", use_container_width=True):
            with st.spinner("İşleniyor..."):
                df_result, logs = preprocessor.auto_preprocess(df.copy())
                st.session_state.df_processed = df_result
                for op, info in logs:
                    database.save_log(upload_id, op, info)

            st.success("Tamamlandı!")
            c1, c2, c3 = st.columns(3)
            c1.metric("Önceki Satır", f"{df.shape[0]:,}")
            c2.metric("Sonraki Satır", f"{df_result.shape[0]:,}")
            c3.metric("Kaldırılan", f"{df.shape[0] - df_result.shape[0]:,}")

            st.markdown("**Uygulanan işlemler:**")
            for op, info in logs:
                with st.expander(f"✓  {op}"):
                    st.json(info)
            st.markdown("**İşlenmiş veri (ilk 10 satır):**")
            st.dataframe(df_result.head(10), use_container_width=True)

    # ── Manuel ───────────────────────────────────────────────────────────────
    with tab_m:
        summary  = analyzer.get_summary(df)
        num_cols = summary["numeric_cols"]
        cat_cols = summary["categorical_cols"]

        with st.expander("🔧 Eksik Değer İşlemleri", expanded=True):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Sütun silme** (yüksek eksik oranı)")
                thresh_col = st.slider("Eşik %", 10, 100, 60, key="tc") / 100
                if st.button("Sütunları Sil", key="btn_dc"):
                    _, info = apply(preprocessor.drop_missing_columns, df.copy(), thresh_col, label="Sütun Silme")
                    st.success(f"Silindi: {info['dropped_columns'] or 'Silinecek sütun yok'}")
                    st.rerun()
            with c2:
                st.markdown("**Satır silme** (yüksek eksik oranı)")
                thresh_row = st.slider("Eşik %", 10, 100, 50, key="tr") / 100
                if st.button("Satırları Sil", key="btn_dr"):
                    _, info = apply(preprocessor.drop_missing_rows, df.copy(), thresh_row, label="Satır Silme")
                    st.success(f"{info['dropped_rows']} satır silindi.")
                    st.rerun()

            st.divider()
            c3, c4 = st.columns(2)
            with c3:
                st.markdown("**Sayısal eksik doldurma**")
                num_strat = st.selectbox("Strateji:", ["median", "mean", "zero"], key="ns")
                if st.button("Sayısalları Doldur", key="btn_fn"):
                    apply(preprocessor.fill_numeric_missing, df.copy(), num_strat, label="Sayısal Eksik Doldurma")
                    st.success("Tamamlandı.")
                    st.rerun()
            with c4:
                st.markdown("**Kategorik eksik doldurma**")
                cat_strat = st.selectbox("Strateji:", ["mode", "unknown"], key="cs")
                if st.button("Kategorikleri Doldur", key="btn_fc"):
                    apply(preprocessor.fill_categorical_missing, df.copy(), cat_strat, label="Kategorik Eksik Doldurma")
                    st.success("Tamamlandı.")
                    st.rerun()

        with st.expander("🔧 Duplicate Satırlar"):
            dup = int(df.duplicated().sum())
            st.metric("Mevcut Duplicate Satır", dup)
            if st.button("Duplicate Satırları Sil", key="btn_rd", disabled=(dup == 0)):
                _, info = apply(preprocessor.remove_duplicates, df.copy(), label="Duplicate Silme")
                st.success(f"{info['removed_rows']} satır silindi.")
                st.rerun()

        with st.expander("🔧 Outlier İşlemleri"):
            if not num_cols:
                st.info("Sayısal sütun yok.")
            else:
                out_sel = st.multiselect("Sütunlar:", num_cols, key="out_cols")
                c5, c6 = st.columns(2)
                with c5:
                    if st.button("Outlier Satırları Sil", key="btn_ro", disabled=not out_sel):
                        _, info = apply(preprocessor.remove_outliers_iqr, df.copy(), out_sel, label="Outlier Silme (IQR)")
                        st.success(f"{info['removed_rows']} satır silindi.")
                        st.rerun()
                with c6:
                    if st.button("Outlier Değerleri Kırp", key="btn_co", disabled=not out_sel):
                        apply(preprocessor.cap_outliers_iqr, df.copy(), out_sel, label="Outlier Kırpma (IQR)")
                        st.success("Kırpma tamamlandı.")
                        st.rerun()

        with st.expander("🔧 Kategorik Encoding"):
            if not cat_cols:
                st.info("Kategorik sütun yok.")
            else:
                enc_sel = st.multiselect("Sütunlar:", cat_cols, key="enc_cols")
                c7, c8 = st.columns(2)
                with c7:
                    if st.button("Label Encode", key="btn_le", disabled=not enc_sel):
                        apply(preprocessor.label_encode, df.copy(), enc_sel, label="Label Encoding")
                        st.success("Tamamlandı.")
                        st.rerun()
                with c8:
                    if st.button("One-Hot Encode", key="btn_ohe", disabled=not enc_sel):
                        _, info = apply(preprocessor.onehot_encode, df.copy(), enc_sel, label="One-Hot Encoding")
                        st.success(f"+{info['new_columns_added']} sütun eklendi.")
                        st.rerun()

        with st.expander("🔧 Sayısal Ölçekleme"):
            curr_num = list(st.session_state.df_processed.select_dtypes(include=np.number).columns)
            if not curr_num:
                st.info("Sayısal sütun yok.")
            else:
                sc_sel = st.multiselect("Sütunlar:", curr_num, key="sc_cols")
                c9, c10 = st.columns(2)
                with c9:
                    if st.button("Min-Max [0, 1]", key="btn_mm", disabled=not sc_sel):
                        apply(preprocessor.minmax_scale, st.session_state.df_processed.copy(), sc_sel, label="Min-Max Ölçekleme")
                        st.success("Tamamlandı.")
                        st.rerun()
                with c10:
                    if st.button("Standard (z-score)", key="btn_ss", disabled=not sc_sel):
                        apply(preprocessor.standard_scale, st.session_state.df_processed.copy(), sc_sel, label="Standart Ölçekleme")
                        st.success("Tamamlandı.")
                        st.rerun()

        st.divider()
        if st.button("↩️ Orijinal Veriye Sıfırla", type="secondary", use_container_width=True):
            st.session_state.df_processed = st.session_state.df_original.copy()
            st.success("Sıfırlandı.")
            st.rerun()

        st.markdown("**Güncel veri — ilk 10 satır**")
        st.dataframe(st.session_state.df_processed.head(10), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# 4 — İNDİR
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📥  İndir":
    st.title("İndir & Geçmiş")

    tab_d, tab_h = st.tabs(["⬇️ İşlenmiş Veriyi İndir", "📋 Yükleme Geçmişi"])

    with tab_d:
        if st.session_state.df_processed is None:
            st.info("Önce bir dosya yükleyin.")
        else:
            proc = st.session_state.df_processed
            orig = st.session_state.df_original

            removed = orig.shape[0] - proc.shape[0]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Orijinal Satır",  f"{orig.shape[0]:,}")
            c2.metric("İşlenmiş Satır", f"{proc.shape[0]:,}")
            c3.metric("Kaldırılan Satır", f"{removed:,}")
            c4.metric("Sütun",          proc.shape[1])

            st.divider()
            st.markdown("**İşlenmiş veri**")
            st.dataframe(proc, use_container_width=True, height=300)

            base = st.session_state.filename.rsplit(".", 1)[0]
            st.download_button(
                "⬇️  CSV Olarak İndir",
                data=proc.to_csv(index=False).encode("utf-8"),
                file_name=f"{base}_processed.csv",
                mime="text/csv",
                use_container_width=True,
                type="primary",
            )

            if st.session_state.upload_id:
                logs = database.get_logs(st.session_state.upload_id)
                if logs:
                    st.divider()
                    st.markdown("**Bu oturumda uygulanan işlemler:**")
                    for op, _, applied_at in logs:
                        st.markdown(f"- **{op}** — {applied_at}")

    with tab_h:
        history = database.get_history()
        if not history:
            st.info("Henüz yükleme yapılmamış.")
        else:
            cols = ["ID", "Dosya", "Zaman", "Satır", "Sütun", "Boyut (KB)", "Eksik", "Duplicate"]
            st.dataframe(pd.DataFrame(history, columns=cols), use_container_width=True)
            st.divider()
            if st.button("🗑️ Geçmişi Temizle", type="secondary"):
                database.clear_history()
                st.success("Temizlendi.")
                st.rerun()
