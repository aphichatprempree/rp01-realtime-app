import streamlit as st
import pandas as pd
import datetime as dt
from sqlalchemy import create_engine, text
import io
import os
import re
import html
import hashlib
import hmac
import numbers
import pickle
import threading
import time
import secrets
import streamlit.components.v1 as components

# =========================================================
# DATA ENTRY (DCSB) | Receiving Forecast Dashboard
# =========================================================
st.set_page_config(
    page_title="รายงานประมาณการรับสินค้า | DATA ENTRY (DCSB)",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

RP01_PATH = "latest_uploaded_rp01.xlsx"
DB_PATH = os.environ.get("DCSB_DB_PATH", "receiving_dashboard.db")  # local fallback only
# Column skeleton used for a day that has never been imported (every number = 0)
DEFAULT_COLS = ["Delivery Date", "Vendor", "Vendor Name", "Item Name", "P/O", "UOM Qty",
                "Pallets Qty", "ASRS_ITEM", "Ti", "Hi", "Window Time", "PMA"]

# PMA TYP lookup from the supplied "TYP PMA" workbook
PMA_TYPE_MAP = {1: 'Fresh RTE Food', 2: 'Fresh RTE Food', 3: 'Fresh RTE Food', 5: 'Counter Drink', 6: 'Fresh RTE Food', 7: 'Fresh RTE Food', 8: 'Fresh RTE Food', 10: 'Package Bev.', 11: 'Package Bev.', 12: 'Non Food', 14: 'Non Food', 16: 'Fresh RTE Food', 18: 'Non Food', 19: 'Fresh RTE Food', 20: 'Fresh RTE Food', 21: 'Fresh RTE Food', 22: 'Fresh RTE Food', 23: 'Fresh RTE Food', 24: 'Fresh RTE Food', 25: 'Fresh RTE Food', 27: 'Non Food', 28: 'Non Food', 29: 'Package Bev.', 32: 'Process Food', 33: 'Process Food', 34: 'Process Food', 35: 'Non Food', 36: 'Fresh RTE Food', 38: 'Package Bev.', 39: 'Non Food', 40: 'Process Food', 41: 'Process Food', 42: 'Package Bev.', 43: 'Non Food', 44: 'Package Bev.', 45: 'Package Bev.', 46: 'Non Food', 49: 'Package Bev.', 50: 'Non Food', 51: 'Non Food', 52: 'Non Food', 53: 'Non Food', 54: 'Non Food', 55: 'Non Food', 56: 'Non Food', 58: 'Non Food', 59: 'Non Food', 60: 'Fresh RTE Food', 61: 'Fresh RTE Food', 63: 'Process Food', 64: 'Non Food', 66: 'Non Food', 68: 'Non Food', 69: 'Non Food', 70: 'Non Food', 71: 'Non Food', 72: 'Non Food', 74: 'Non Food', 78: 'Fresh RTE Food', 80: 'Fresh RTE Food', 82: 'Fresh RTE Food', 83: 'Fresh RTE Food', 85: 'Fresh RTE Food', 86: 'Non Food', 30: 'Counter Drink', 31: 'Counter Drink', 75: 'Counter Drink', 76: 'Counter Drink', 62: 'Counter Drink', 79: 'Counter Drink', 87: 'Counter Drink', 95: 'Counter Drink', 73: 'Counter Drink'}

# ------------------------- CSS --------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@300;400;500;600;700;800&display=swap');
:root { --navy:#082d62; --blue:#0759c7; --cyan:#08a7e5; --ink:#10234b; }
html, body, [class*="css"], .stApp { font-family:'Noto Sans Thai',sans-serif !important; }
.stApp { background:linear-gradient(135deg,#e6ecfc 0%,#f6f8ff 55%,#e1e8fb 100%); color:#1b2757; }
.block-container { padding-top:1rem !important; padding-bottom:1.5rem !important; max-width:1800px; }
header[data-testid="stHeader"] { background:transparent; }
footer { visibility:hidden; }
/* Sidebar: soft lavender theme — rounded pills, indigo accent, soft shadows (expanders stay collapsible) */
section[data-testid="stSidebar"] {
  background:
    radial-gradient(ellipse at 12% 0%, rgba(255,255,255,.9) 0%, transparent 42%),
    radial-gradient(ellipse at 100% 100%, rgba(140,160,245,.38) 0%, transparent 52%),
    linear-gradient(180deg,#eef2fd 0%,#dce4f7 100%);
  border-right:1px solid #b4c1e6;
  box-shadow:6px 0 22px rgba(52,70,150,.16);
  color:#1f2b5c;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stCheckbox"] *,
section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
  color:#1f2b5c !important; -webkit-text-fill-color:#1f2b5c !important; font-weight:500;
}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] * {
  color:#40508a !important; -webkit-text-fill-color:#40508a !important; font-weight:500 !important; font-size:13px !important; letter-spacing:.01em;
}
section[data-testid="stSidebar"] [data-testid="stCheckbox"] label * { color:#1f2b5c !important; -webkit-text-fill-color:#1f2b5c !important; font-size:14px !important; }
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * { color:#44558a !important; -webkit-text-fill-color:#44558a !important; opacity:1 !important; }
section[data-testid="stSidebar"] hr { border-color:#b9c6e8; }
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button,
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg { color:#3a4a80 !important; fill:#3a4a80 !important; }
/* Expanders: rounded pill cards; the open one lights up in indigo */
section[data-testid="stSidebar"] [data-testid="stExpander"] {
  margin:.5rem 0; background:linear-gradient(180deg,#fbfcff 0%,#eef2fc 100%) !important; border:1px solid #b2c0e6 !important;
  border-radius:16px !important; overflow:hidden;
  box-shadow:0 6px 16px rgba(52,70,150,.20), inset 0 1px 0 #fff; transition:box-shadow .15s ease, border-color .15s ease;
}
section[data-testid="stSidebar"] [data-testid="stExpander"]:hover { border-color:#6f82e8 !important; box-shadow:0 8px 20px rgba(79,91,255,.28), inset 0 1px 0 #fff; }
section[data-testid="stSidebar"] [data-testid="stExpander"] details,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary { background:transparent !important; }
section[data-testid="stSidebar"] [data-testid="stExpander"] summary { padding:.72rem .9rem !important; }
section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary * { color:#25346a !important; -webkit-text-fill-color:#25346a !important; font-weight:600 !important; }
section[data-testid="stSidebar"] [data-testid="stExpander"] summary svg { fill:#25346a !important; color:#25346a !important; }
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {
  background:linear-gradient(135deg,#5766ff 0%,#3a3de0 100%) !important; box-shadow:0 4px 12px rgba(58,61,224,.40);
}
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary * { color:#fff !important; -webkit-text-fill-color:#fff !important; }
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary svg { fill:#fff !important; color:#fff !important; }
section[data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stExpanderDetails"] { padding:.7rem .85rem .95rem !important; background:transparent; }
/* Inputs: soft rounded fields */
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea {
  color:#1f2b5c !important; -webkit-text-fill-color:#1f2b5c !important; font-weight:600 !important; background:transparent !important;
}
section[data-testid="stSidebar"] input::placeholder,
section[data-testid="stSidebar"] textarea::placeholder { color:#6b7aa6 !important; -webkit-text-fill-color:#6b7aa6 !important; }
section[data-testid="stSidebar"] [data-baseweb="input"],
section[data-testid="stSidebar"] [data-baseweb="base-input"],
section[data-testid="stSidebar"] [data-baseweb="textarea"],
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background:#f6f8fe !important; border:1px solid #aebde3 !important; border-radius:14px !important;
  box-shadow:0 4px 12px rgba(52,70,150,.16), inset 0 1px 0 #fff !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] span,
section[data-testid="stSidebar"] [data-baseweb="select"] div { color:#1f2b5c !important; -webkit-text-fill-color:#1f2b5c !important; font-weight:600 !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] svg,
section[data-testid="stSidebar"] [data-testid="stDateInput"] svg,
section[data-testid="stSidebar"] [data-testid="stTimeInput"] svg { fill:#3a4a80 !important; color:#3a4a80 !important; }
section[data-testid="stSidebar"] [data-testid="stNumberInput"] button { background:#e2e8fb !important; color:#1f2b5c !important; }
section[data-testid="stSidebar"] [data-testid="stNumberInput"] button svg { fill:#1f2b5c !important; }
/* Forms */
section[data-testid="stSidebar"] [data-testid="stForm"] {
  padding:.8rem; border:1px solid #bfcbea; border-radius:16px; background:rgba(255,255,255,.55);
  box-shadow:0 4px 14px rgba(52,70,150,.14), inset 0 1px 0 #fff;
}
/* Postpone: separate framed boxes for เลื่อนเข้า (green) and เลื่อนออก (orange) with depth */
section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-pp_in),
section[data-testid="stSidebar"] .st-key-pp_in {
  background:linear-gradient(145deg,#ffffff 0%,#e9f8ef 100%) !important; border:1.5px solid #3fb878 !important; border-left:6px solid #13a35f !important;
  border-radius:15px !important; padding:.55rem .65rem .35rem !important; margin:.5rem 0 .75rem !important;
  box-shadow:0 6px 14px rgba(19,163,95,.28), 0 2px 4px rgba(16,35,75,.14), inset 0 1px 0 rgba(255,255,255,.95) !important;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-pp_out),
section[data-testid="stSidebar"] .st-key-pp_out {
  background:linear-gradient(145deg,#ffffff 0%,#fff0e6 100%) !important; border:1.5px solid #f08a4b !important; border-left:6px solid #e8590c !important;
  border-radius:15px !important; padding:.55rem .65rem .35rem !important; margin:.5rem 0 .75rem !important;
  box-shadow:0 6px 14px rgba(232,89,12,.28), 0 2px 4px rgba(16,35,75,.14), inset 0 1px 0 rgba(255,255,255,.95) !important;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-pp_in) .st-key-pp_in,
section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-pp_out) .st-key-pp_out {
  background:transparent !important; border:none !important; box-shadow:none !important; padding:0 !important; margin:0 !important;
}
/* Buttons: indigo pill with glow, white text */
section[data-testid="stSidebar"] .stButton button,
section[data-testid="stSidebar"] .stDownloadButton button,
section[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
  background:linear-gradient(135deg,#5766ff 0%,#3a3de0 100%) !important; border:1px solid #3037c4 !important; border-radius:14px !important;
  box-shadow:0 6px 16px rgba(58,61,224,.40), inset 0 1px 0 rgba(255,255,255,.35) !important;
}
section[data-testid="stSidebar"] .stButton button *,
section[data-testid="stSidebar"] .stDownloadButton button *,
section[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button *,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button *,
section[data-testid="stSidebar"] .stButton button,
section[data-testid="stSidebar"] .stDownloadButton button,
section[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button { color:#fff !important; -webkit-text-fill-color:#fff !important; font-weight:700 !important; }
/* File uploader */
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"],
section[data-testid="stSidebar"] [data-testid="stFileUploader"] section { background:#f5f8ff !important; border:2px dashed #8a9cdd !important; border-radius:16px; }
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] *:not(button):not(button *),
section[data-testid="stSidebar"] [data-testid="stFileUploader"] small,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] section *:not(button):not(button *) { color:#34457d !important; -webkit-text-fill-color:#34457d !important; }
section[data-testid="stSidebar"] [data-testid="stFileUploaderFile"] * { color:#1f2b5c !important; -webkit-text-fill-color:#1f2b5c !important; }
/* Alerts / metrics / tables */
section[data-testid="stSidebar"] [data-testid="stAlert"] { background:#fff !important; border:1px solid #bfcbea; border-radius:14px; box-shadow:0 4px 12px rgba(52,70,150,.12); }
section[data-testid="stSidebar"] [data-testid="stAlert"] * { color:#1f2b5c !important; -webkit-text-fill-color:#1f2b5c !important; }
section[data-testid="stSidebar"] [data-testid="stMetric"] { background:#fff!important; }
section[data-testid="stSidebar"] [data-testid="stMetric"] *,
section[data-testid="stSidebar"] [data-testid="stMetricLabel"],
section[data-testid="stSidebar"] [data-testid="stMetricValue"],
section[data-testid="stSidebar"] [data-testid="stMetricDelta"] { color:#1f2b5c!important; -webkit-text-fill-color:#1f2b5c!important; }
section[data-testid="stSidebar"] [data-testid="stDataFrame"] { background:#fff!important; }
.hero {
  background:linear-gradient(105deg,#1d2a8c 0%,#3d4fe0 58%,#9db0ff 100%);
  border:1px solid #b9c6f5; border-radius:18px; padding:19px 25px;
  color:white; box-shadow:0 10px 24px rgba(52,70,170,.32); margin-bottom:15px;
  display:flex; align-items:center; justify-content:space-between; gap:16px;
}
.hero-title {font-size:clamp(20px,2.2vw,32px);font-weight:800;line-height:1.35;}
.hero-sub {font-size:13px;opacity:.9;margin-top:4px;}
.hero-logo {font-size:27px;font-weight:800;background:#ffffffeb;color:#2b36b8;border-radius:13px;padding:10px 17px;}
.kpi { background:linear-gradient(145deg,#fff,#eef2ff); border:1px solid #c6d0f1; border-radius:16px; padding:13px 14px; min-height:112px; box-shadow:0 6px 16px rgba(52,70,150,.18); text-align:center; }
.kpi-label {font-size:14px;font-weight:700;color:#23416c;}
.kpi-value {font-size:clamp(23px,2vw,32px);font-weight:800;color:#071d4a;line-height:1.35;}
.kpi-note {font-size:12px;font-weight:700;color:#07843d;}
.kpi.night { background:radial-gradient(circle at 15% 20%, rgba(129,140,248,.35), transparent 40%),radial-gradient(circle at 85% 80%, rgba(168,85,247,.35), transparent 45%),linear-gradient(135deg,#172554 0%,#312e81 50%,#581c87 100%); border:2px solid #818cf8; box-shadow:0 0 15px rgba(124,58,237,.45); }
.kpi.night .kpi-label {color:#e0e7ff;}.kpi.night .kpi-value {color:#fff;text-shadow:0 0 12px #a78bfa;}.kpi.night .kpi-note {color:#c4b5fd;}
.kpi.morning { background:radial-gradient(circle at 15% 15%,rgba(255,255,255,.95),transparent 38%),radial-gradient(circle at 85% 85%,rgba(251,146,60,.25),transparent 45%),linear-gradient(135deg,#fff7ed 0%,#ffedd5 40%,#fed7aa 75%,#fef3c7 100%); border:2px solid #f59e0b; box-shadow:0 5px 15px rgba(245,158,11,.22),inset 0 1px 5px rgba(255,255,255,.9); }
.kpi.morning .kpi-label,.kpi.morning .kpi-value {color:#9a3412;font-weight:900;}.kpi.morning .kpi-note {color:#c2410c;font-weight:800;}
.panel { background:#fff;border:1px solid #c6d0f1;border-radius:16px;box-shadow:0 6px 16px rgba(52,70,150,.16);overflow:hidden;margin:7px 0 14px; }
.panel-head {padding:9px 15px;color:#fff;font-size:19px;font-weight:800;background:linear-gradient(90deg,#2d36c4,#5b6cff);}
.panel-head.cyan {background:linear-gradient(90deg,#078acb,#08b5e9);}.panel-head.green {background:linear-gradient(90deg,#087b4c,#13b76e);}.panel-head.purple {background:linear-gradient(90deg,#6840bb,#a46de9);}
.panel-body {padding:12px;}
.notice {border-radius:12px;padding:15px;text-align:center;font-weight:700;border:2px solid #ff7777;background:linear-gradient(145deg,#fff1f1,#ffdede);color:#a51f29;}
.notice.ok {border-color:#27b76a;background:linear-gradient(145deg,#effff4,#d7ffe4);color:#12663a;}
.small-muted {color:#64748b;font-size:12px;}
div[data-testid="stMetric"] {background:#fff;border:1px solid #c8dcf4;border-radius:12px;padding:10px 13px;box-shadow:0 3px 9px #174b8515;}
div[data-testid="stMetric"] label {font-weight:700;color:#28456e!important;}div[data-testid="stMetricValue"] {font-weight:800;color:#08275b;}
.stButton button,.stDownloadButton button {border-radius:10px!important;font-weight:700!important;min-height:42px;}
div[data-testid="stDataFrame"] {border:1px solid #c4d9f1;border-radius:9px;overflow:hidden;}
hr {border-color:#c7ddf5;}
/* Big-font HTML tables (DCSBx / DCSB / Special Suppliers / PMA TYP) */
/* Same size as the original st.dataframe (rows 35px, full width) — only the font is bigger */
.big-tbl-wrap { overflow:auto; border:1px solid #c4d9f1; border-radius:9px; background:#fff; }
.big-tbl { width:100%; table-layout:fixed; border-collapse:collapse; font-size:18px; }
.big-tbl th, .big-tbl td { height:35px; padding:0 8px; line-height:35px; box-sizing:border-box;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; text-align:center; }
.big-tbl th { position:sticky; top:0; z-index:1; background:#f0f3fa; color:#10234b; font-weight:800; font-size:17px;
  border-bottom:1px solid #c4d9f1; }
.big-tbl td { color:#071d4a; font-weight:600; border-bottom:1px solid #e9eef7; }
.big-tbl tbody tr:hover { background:#eef2ff; }
@media print { section[data-testid="stSidebar"],button,.stDownloadButton {display:none!important;} .stApp {background:#fff!important;} }
</style>
""", unsafe_allow_html=True)

# ---------------------- Utilities ----------------------
def norm_name(value):
    return re.sub(r"[^a-z0-9]", "", str(value).lower())

def find_col(df, candidates=(), contains=()):
    if df is None:
        return None
    lookup = {norm_name(c): c for c in df.columns}
    for candidate in candidates:
        key = norm_name(candidate)
        if key in lookup:
            return lookup[key]
    for c in df.columns:
        key = norm_name(c)
        if any(norm_name(term) in key for term in contains):
            return c
    return None

def clean_po(series):
    # Normalize numeric-looking PO values without converting alphanumeric IDs.
    def one(v):
        if pd.isna(v):
            return ""
        s = str(v).strip()
        if s.lower() in {"nan", "none", "nat"}:
            return ""
        if re.fullmatch(r"\d+\.0+", s):
            s = s.split(".")[0]
        return s.upper()
    return series.map(one)

def to_num(series):
    return pd.to_numeric(series.astype(str).str.replace(",", "", regex=False), errors="coerce").fillna(0)

def parse_rp01_time(value):
    """Convert RP01 Excel/text time values to minutes after midnight."""
    if pd.isna(value):
        return float("nan")
    if isinstance(value, dt.datetime):
        value = value.time()
    if isinstance(value, dt.time):
        return value.hour * 60 + value.minute + value.second / 60
    if isinstance(value, (int, float)) and 0 <= float(value) < 1:
        return float(value) * 24 * 60
    parsed = pd.to_datetime(str(value).strip(), errors="coerce")
    if pd.isna(parsed):
        return float("nan")
    return parsed.hour * 60 + parsed.minute + parsed.second / 60

def shift_label(minutes):
    """Night 00:00-05:00; morning = everything else (05:00 onward)."""
    if pd.isna(minutes):
        return "ไม่ระบุเวลา"
    if minutes < 5 * 60:
        return "🌙 กะดึก"
    return "☀️ กะเช้า"

def minutes_to_hms(minutes):
    if pd.isna(minutes):
        return "N/A"
    total = int(round(minutes * 60))
    return f"{total // 3600 % 24:02d}:{total % 3600 // 60:02d}:{total % 60:02d}"

def night_first_order(minutes):
    """Sort key: plain time of day, so night 00:00-05:00 comes first."""
    return minutes

@st.cache_data(show_spinner=False)
def read_rp01(file_bytes):
    xls = pd.ExcelFile(io.BytesIO(file_bytes))
    sheet = xls.sheet_names[0]
    # RP01 template typically has its column headers on Excel row 4.
    data = pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet, header=3)
    data = data.dropna(how="all")
    item = find_col(data, ["Item Name"], contains=["itemname"])
    if item:
        data = data[data[item].notna()].copy()
    return data

@st.cache_resource(show_spinner=False)
def get_engine():
    """Persistent external Postgres (Supabase / Neon ...) when secrets [database] url is set;
    otherwise a local SQLite file (lost when Streamlit Cloud restarts)."""
    url = ""
    try:
        url = str(st.secrets["database"]["url"]).strip()
    except Exception:
        url = ""
    if url:
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        if url.startswith("postgresql://"):
            url = "postgresql+psycopg2://" + url[len("postgresql://"):]
        return create_engine(url, pool_pre_ping=True, pool_recycle=300)
    return create_engine(f"sqlite:///{DB_PATH}")

ENGINE = get_engine()
IS_PERSISTENT = ENGINE.dialect.name != "sqlite"

def init_db():
    blob = "BYTEA" if ENGINE.dialect.name == "postgresql" else "BLOB"
    with ENGINE.begin() as con:
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS postpone (
            report_date TEXT PRIMARY KEY,
            in_pallets DOUBLE PRECISION NOT NULL DEFAULT 0,
            out_pallets DOUBLE PRECISION NOT NULL DEFAULT 0,
            note TEXT DEFAULT '',
            updated_at TEXT NOT NULL
        )
        """))
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS vendor_window_time (
            vendor_id TEXT PRIMARY KEY,
            vendor_name TEXT NOT NULL DEFAULT '',
            window_time TEXT NOT NULL DEFAULT '00:00:00',
            updated_at TEXT NOT NULL
        )
        """))
        # One stored snapshot of the RP01 rows per delivery date (keeps each day's numbers)
        con.execute(text(f"""
        CREATE TABLE IF NOT EXISTS daily_snapshot (
            report_date TEXT PRIMARY KEY,
            payload {blob} NOT NULL,
            row_count INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        )
        """))

def migrate_db():
    """Add the source/target date columns to an existing postpone table (safe to run every time)."""
    for col in ("in_from_date", "out_to_date"):
        try:
            with ENGINE.begin() as con:
                con.execute(text(f"ALTER TABLE postpone ADD COLUMN {col} TEXT DEFAULT ''"))
        except Exception:
            pass  # column already exists

def now_iso():
    return dt.datetime.now().isoformat(timespec="seconds")

def get_window_time(vendor_id):
    """Return the stored supplier window or a manual setup prompt."""
    v_id = str(vendor_id).strip()
    with ENGINE.connect() as con:
        row = con.execute(
            text("SELECT vendor_name, window_time FROM vendor_window_time WHERE vendor_id = :v"),
            {"v": v_id},
        ).fetchone()
    if row:
        return {"vendor_name": row[0], "window_time": row[1]}
    return {"vendor_name": "New Supplier (กรุณาตั้งค่า Manual ด้านล่าง)", "window_time": "N/A"}

def init_move_db():
    """ตารางงานเลื่อน: 1 รายการ = ย้ายยอดจากวันหนึ่งไปอีกวัน (ย้ายข้อมูลเก่ามาให้ครั้งเดียว)
    pallets = ยอดตั้งต้นที่จดจำไว้ (ไม่เปลี่ยนแม้ verify ไปแล้ว) · po_list = เลข PO ที่เลื่อน (บรรทัดละ 1 PO)"""
    with ENGINE.begin() as con:
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS postpone_move (
            from_date TEXT NOT NULL,
            to_date TEXT NOT NULL,
            pallets DOUBLE PRECISION NOT NULL,
            note TEXT DEFAULT '',
            po_list TEXT DEFAULT '',
            updated_at TEXT NOT NULL,
            PRIMARY KEY (from_date, to_date)
        )
        """))
        con.execute(text("CREATE TABLE IF NOT EXISTS app_meta (meta_key TEXT PRIMARY KEY)"))
        done = con.execute(text("SELECT COUNT(*) FROM app_meta WHERE meta_key='postpone_move_v1'")).scalar()
        if done:
            return
        old = con.execute(text(
            "SELECT report_date,in_pallets,out_pallets,note,in_from_date,out_to_date FROM postpone")).fetchall()
        moves = {}
        for day, qty_in, qty_out, note, in_from, out_to in old:
            for src, dst, qty in ((day, out_to or "", qty_out), (in_from or "", day, qty_in)):
                if qty and qty > 0 and src != dst:
                    # ถ้าเคยบันทึกไว้ทั้งสองฝั่ง ให้นับเป็นรายการเดียว
                    if (src, dst) not in moves or qty > moves[(src, dst)][0]:
                        moves[(src, dst)] = (float(qty), note or "")
        for (src, dst), (qty, note) in moves.items():
            con.execute(text("""
                INSERT INTO postpone_move(from_date,to_date,pallets,note,updated_at)
                VALUES(:f,:t,:p,:n,:u) ON CONFLICT(from_date,to_date) DO NOTHING
            """), {"f": src, "t": dst, "p": qty, "n": note, "u": now_iso()})
        con.execute(text("INSERT INTO app_meta(meta_key) VALUES('postpone_move_v1')"))

def migrate_move_db():
    """เพิ่มคอลัมน์ po_list ให้ตารางงานเลื่อนที่สร้างไว้ตั้งแต่รุ่นเก่า (รันซ้ำได้อย่างปลอดภัย)"""
    try:
        with ENGINE.begin() as con:
            con.execute(text("ALTER TABLE postpone_move ADD COLUMN po_list TEXT DEFAULT ''"))
    except Exception:
        pass  # มีคอลัมน์อยู่แล้ว

def save_move(from_date, to_date, pallets, note, po_list=None):
    """บันทึกซ้ำคู่วันเดิม = แก้ไขยอด (ไม่บวกซ้ำ) · po_list=None = คงรายการ PO เดิมไว้"""
    with ENGINE.begin() as con:
        con.execute(text("""
        INSERT INTO postpone_move(from_date,to_date,pallets,note,po_list,updated_at)
        VALUES(:f,:t,:p,:n,:l,:u)
        ON CONFLICT(from_date,to_date) DO UPDATE SET
          pallets=excluded.pallets, note=excluded.note,
          po_list=COALESCE(excluded.po_list, postpone_move.po_list), updated_at=excluded.updated_at
        """), {"f": from_date, "t": to_date, "p": float(pallets), "n": note, "l": po_list, "u": now_iso()})

def delete_move(from_date, to_date):
    with ENGINE.begin() as con:
        con.execute(text("DELETE FROM postpone_move WHERE from_date=:f AND to_date=:t"),
                    {"f": from_date, "t": to_date})

def list_moves():
    with ENGINE.connect() as con:
        rows = con.execute(text(
            "SELECT from_date,to_date,pallets,note,po_list FROM postpone_move ORDER BY to_date,from_date")).fetchall()
    return [{"from": r[0], "to": r[1], "pallets": float(r[2]), "note": r[3] or "", "po_list": r[4] or ""}
            for r in rows]

def net_after_moves(raw, qty_in, qty_out, has_data):
    """ยังไม่ import: แสดงเฉพาะยอดเลื่อนเข้า (ยอดเลื่อนออกจะหักเมื่อมีข้อมูล RP01)"""
    if not has_data:
        return float(qty_in)
    return max(0.0, raw - qty_out + qty_in)

def move_date(value):
    return fmt_date(value) if value else "(ไม่ระบุ)"

def fmt_date(date_value):
    try:
        d = pd.to_datetime(date_value).date()
        months = ["ม.ค.","ก.พ.","มี.ค.","เม.ย.","พ.ค.","มิ.ย.","ก.ค.","ส.ค.","ก.ย.","ต.ค.","พ.ย.","ธ.ค."]
        return f"{d.day:02d} {months[d.month-1]} {str(d.year+543)[-2:]}"
    except Exception:
        return str(date_value)

def fmt_stamp(stamp):
    """เวลา Import ล่าสุด เช่น 09/12 16:10"""
    try:
        return dt.datetime.fromisoformat(str(stamp)).strftime("%d/%m %H:%M")
    except Exception:
        return str(stamp)

def section(title, color=""):
    st.markdown(f'<div class="panel"><div class="panel-head {color}">{title}</div><div class="panel-body">', unsafe_allow_html=True)

def section_end():
    st.markdown("</div></div>", unsafe_allow_html=True)

def _fmt_cell(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    if isinstance(v, numbers.Integral) and not isinstance(v, bool):
        return f"{int(v):,}"
    if isinstance(v, numbers.Real):
        v = float(v)
        if pd.isna(v):
            return ""
        return f"{v:,.0f}" if v.is_integer() else f"{v:,.2f}"
    return str(v)

def big_table(frame, max_height=None):
    """ตาราง HTML ตัวอักษรใหญ่ (ใช้แทน st.dataframe)"""
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in frame.columns)
    if frame.empty:
        body = f'<tr><td colspan="{max(len(frame.columns), 1)}">ไม่มีข้อมูล</td></tr>'
    else:
        body = "".join(
            "<tr>" + "".join(f'<td title="{html.escape(_fmt_cell(v))}">{html.escape(_fmt_cell(v))}</td>' for v in row) + "</tr>"
            for row in frame.itertuples(index=False)
        )
    style = f"max-height:{max_height}px;" if max_height else ""
    st.markdown(
        f'<div class="big-tbl-wrap" style="{style}"><table class="big-tbl">'
        f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def save_rp01_snapshots(raw_df):
    """Split RP01 by Delivery Date and store every day in the database (re-import overwrites that day).
    ทุกวันในการ Import ครั้งเดียวกันใช้เวลา updated_at เดียวกัน (ใช้ระบุ 'RP01 ที่ Import ล่าสุด')"""
    delivery_col = find_col(raw_df, ["Delivery Date"], contains=["deliverydate"])
    if delivery_col:
        parsed = pd.to_datetime(raw_df[delivery_col], errors="coerce", dayfirst=True)
        day_keys = parsed.dt.date
        groups = {d: raw_df.loc[day_keys == d] for d in sorted(parsed.dropna().dt.date.unique())}
    else:
        groups = {dt.date.today(): raw_df}
    now = now_iso()
    with ENGINE.begin() as con:
        for d, g in groups.items():
            con.execute(text("""
                INSERT INTO daily_snapshot(report_date,payload,row_count,updated_at) VALUES(:d,:p,:n,:u)
                ON CONFLICT(report_date) DO UPDATE SET
                  payload=excluded.payload, row_count=excluded.row_count, updated_at=excluded.updated_at
            """), {"d": str(d), "p": pickle.dumps(g.reset_index(drop=True), protocol=4), "n": int(len(g)), "u": now})
    return list(groups)

def list_snapshot_dates():
    with ENGINE.connect() as con:
        rows = con.execute(text("SELECT report_date FROM daily_snapshot ORDER BY report_date")).fetchall()
    return [dt.date.fromisoformat(r[0]) for r in rows]

def load_snapshot(date_value):
    """Return the stored RP01 rows for the day, or None if that day was never imported."""
    with ENGINE.connect() as con:
        row = con.execute(text("SELECT payload FROM daily_snapshot WHERE report_date=:d"), {"d": str(date_value)}).fetchone()
    if not row:
        return None
    try:
        return pickle.loads(bytes(row[0]))
    except Exception:
        return None


# ------------------- เทียบ PO งานเลื่อนส่ง (VLOOKUP กับ RP01 ที่ Import ล่าสุด) -------------------
# หลักการ: PO ที่ยัง "พบ" ใน RP01 ล่าสุด = ยังค้าง (ยอดเลื่อนคงเหลือ)
#          PO ที่ "ไม่พบ" = ถูก Verified ไปแล้ว  ·  ยอดตั้งต้นถูกจดจำไว้ใน postpone_move.pallets
FOUND_LABEL = "⏳ ยังค้าง"
MISSING_LABEL = "✅ Verified"
STALE_LABEL = "❓ ยืนยันไม่ได้ (ข้อมูลเก่า)"
UNKNOWN_LABEL = "❓ ยืนยันไม่ได้ (ไม่พบเลย)"
PENDING_LABELS = (FOUND_LABEL, STALE_LABEL, UNKNOWN_LABEL)  # นับเป็นยังค้างไว้ก่อน
UNCERTAIN_LABELS = (STALE_LABEL, UNKNOWN_LABEL)

def latest_batch():
    """(เวลา Import ล่าสุด, [วันที่ที่ถูกบันทึกในการ Import ครั้งนั้น]) · ไม่มีข้อมูล = (None, [])"""
    with ENGINE.connect() as con:
        stamp = con.execute(text("SELECT MAX(updated_at) FROM daily_snapshot")).scalar()
        if not stamp:
            return None, []
        rows = con.execute(text("SELECT report_date FROM daily_snapshot WHERE updated_at=:u ORDER BY report_date"),
                           {"u": stamp}).fetchall()
    return stamp, [r[0] for r in rows]

@st.cache_data(show_spinner=False)
def po_map_for_batch(stamp):
    """{PO: (พาเลทรวม, [วันที่ใน RP01])} ของ RP01 ที่ Import ล่าสุด (cache ตามเวลา Import)"""
    with ENGINE.connect() as con:
        dates = [r[0] for r in con.execute(
            text("SELECT report_date FROM daily_snapshot WHERE updated_at=:u ORDER BY report_date"),
            {"u": stamp}).fetchall()]
    result = {}
    for d in dates:
        snap = load_snapshot(d)
        if snap is None or snap.empty:
            continue
        pc = find_col(snap, ["P/O", "PO", "Purchase Order"], contains=["purchaseorder", "pono"])
        gc = find_col(snap, ["Pallets Qty", "Pallet Qty", "Palletes"], contains=["pallet"])
        if pc is None or gc is None:
            continue
        tmp = pd.DataFrame({"po": clean_po(snap[pc]), "p": to_num(snap[gc])})
        tmp = tmp[tmp["po"] != ""]
        for po, qty in tmp.groupby("po")["p"].sum().items():
            cur = result.get(po)
            result[po] = (cur[0] + float(qty), cur[1] + [d]) if cur else (float(qty), [d])
    return result

@st.cache_data(show_spinner=False)
def po_map_old(stamp):
    """{PO: (พาเลท, [วันที่])} จาก RP01 รุ่นเก่า (ไม่ใช่ Import ล่าสุด) ใช้อ้างอิงเมื่อ RP01 ล่าสุดไม่มีวันที่นั้น
    PO ซ้ำหลายวัน ใช้ของวันล่าสุดเท่านั้น (ไม่รวมข้ามวัน)"""
    with ENGINE.connect() as con:
        dates = [r[0] for r in con.execute(
            text("SELECT report_date FROM daily_snapshot WHERE updated_at<>:u ORDER BY report_date"),
            {"u": stamp}).fetchall()]
    result = {}
    for d in dates:
        snap = load_snapshot(d)
        if snap is None or snap.empty:
            continue
        pc = find_col(snap, ["P/O", "PO", "Purchase Order"], contains=["purchaseorder", "pono"])
        gc = find_col(snap, ["Pallets Qty", "Pallet Qty", "Palletes"], contains=["pallet"])
        if pc is None or gc is None:
            continue
        tmp = pd.DataFrame({"po": clean_po(snap[pc]), "p": to_num(snap[gc])})
        tmp = tmp[tmp["po"] != ""]
        for po, qty in tmp.groupby("po")["p"].sum().items():
            result[po] = (float(qty), [d])
    return result

def parse_po_list(value):
    """ข้อความที่วาง (บรรทัดละ 1 PO / คั่นด้วยเว้นวรรค , ;) -> รายการ PO ไม่ซ้ำ เรียงตามที่วาง"""
    tokens = [t for t in re.split(r"[\s,;]+", str(value or "")) if t]
    if not tokens:
        return []
    cleaned = clean_po(pd.Series(tokens, dtype=object))
    return list(dict.fromkeys(p for p in cleaned if p))

def lookup_po_table(pos, from_date="", to_date=""):
    """VLOOKUP รายการ PO กับ RP01 ที่ Import ล่าสุด · คืน None ถ้ายังไม่เคย Import
    'ไม่พบ = Verified' ใช้ได้ก็ต่อเมื่อ RP01 ล่าสุดมีวันที่ต้นทาง/ปลายทางของงานเลื่อนครบ
    ถ้า RP01 ล่าสุดไม่มีวันนั้น จะยืนยันไม่ได้ว่า Verified -> นับเป็นยังค้างไว้ก่อน (ใช้ข้อมูลเก่าอ้างอิงพาเลท)"""
    stamp, batch_dates = latest_batch()
    if not stamp:
        return None
    mp = po_map_for_batch(stamp)
    needed = [d for d in (from_date, to_date) if d]
    covered = bool(needed) and all(d in batch_dates for d in needed)
    old = None
    rows = []
    for po in pos:
        if po in mp:
            qty, days = mp[po]
            rows.append([po, FOUND_LABEL, qty, ", ".join(fmt_date(x) for x in dict.fromkeys(days))])
        elif covered:
            rows.append([po, MISSING_LABEL, 0.0, "-"])
        else:
            if old is None:
                old = po_map_old(stamp)
            if po in old:
                qty, days = old[po]
                rows.append([po, STALE_LABEL, qty, f"{fmt_date(days[0])} (เก่า)"])
            else:
                rows.append([po, UNKNOWN_LABEL, 0.0, "-"])
    return pd.DataFrame(rows, columns=["PO", "สถานะ", "Pallets", "วันที่ใน RP01"])

def move_status(m):
    """สรุปงานเลื่อน 1 รายการ: ยอดตั้งต้น (จำไว้) / Verified แล้ว / คงเหลือ (จากการเทียบ PO)"""
    original = float(m["pallets"])
    pos = parse_po_list(m.get("po_list", ""))
    status = {"original": original, "remaining": original, "verified": 0.0, "uncertain": 0,
              "has_po": bool(pos), "po_total": len(pos), "po_found": 0, "table": None}
    if not pos:
        return status
    table = lookup_po_table(pos, m.get("from", ""), m.get("to", ""))
    if table is None:  # ยังไม่เคย Import RP01 -> ยังเทียบไม่ได้ ใช้ยอดตั้งต้นไปก่อน
        return status
    uncertain = int(table["สถานะ"].isin(UNCERTAIN_LABELS).sum())
    unknown_n = int((table["สถานะ"] == UNKNOWN_LABEL).sum())
    remaining = float(table["Pallets"].sum())
    if unknown_n:  # มี PO ที่ไม่รู้พาเลทเลย -> คำนวณยอดไม่ได้ ใช้ยอดตั้งต้นไปก่อน
        remaining = original
    status.update(remaining=remaining, verified=max(0.0, original - remaining), uncertain=uncertain,
                  po_found=int(table["สถานะ"].isin(PENDING_LABELS).sum()), table=table)
    return status


# ------------------- Login / User management -------------------
# Default account: created only when the user table is empty.
DEFAULT_USER = "DCSB"
DEFAULT_PASSWORD = "w501"
MIN_PASSWORD_LEN = 4
MAX_FAILED_LOGINS = 5
LOCK_SECONDS = 60
PBKDF2_ROUNDS = 200_000
ROLE_LABELS = {"admin": "ผู้ดูแลระบบ", "user": "ผู้ใช้งานทั่วไป"}

def hash_password(password, salt=None):
    """Return (salt_hex, hash_hex). Plain-text passwords are never stored."""
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ROUNDS)
    return salt, digest.hex()

def user_key(username):
    """Usernames are not case-sensitive (DCSB = dcsb)."""
    return str(username).strip().casefold()

def init_auth_db():
    with ENGINE.begin() as con:
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS app_users (
            user_key TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            updated_at TEXT NOT NULL
        )
        """))
        if con.execute(text("SELECT COUNT(*) FROM app_users")).scalar() == 0:
            salt, pw_hash = hash_password(DEFAULT_PASSWORD)
            con.execute(text("""
                INSERT INTO app_users(user_key,username,salt,password_hash,role,updated_at)
                VALUES(:k,:n,:s,:h,'admin',:u)
                ON CONFLICT(user_key) DO NOTHING
            """), {"k": user_key(DEFAULT_USER), "n": DEFAULT_USER, "s": salt, "h": pw_hash, "u": now_iso()})

def get_user(key):
    with ENGINE.connect() as con:
        row = con.execute(
            text("SELECT user_key,username,salt,password_hash,role FROM app_users WHERE user_key=:k"),
            {"k": key},
        ).mappings().fetchone()
    return dict(row) if row else None

def list_users():
    with ENGINE.connect() as con:
        rows = con.execute(
            text("SELECT user_key,username,role,updated_at FROM app_users ORDER BY user_key")
        ).mappings().fetchall()
    return [dict(r) for r in rows]

@st.cache_resource(show_spinner=False)
def login_guard():
    """Failed-login counter shared by every browser session of this app process."""
    return {"lock": threading.Lock(), "fails": {}}

def authenticate(username, password):
    """Return (user, None) on success, otherwise (None, error message)."""
    key = user_key(username)
    guard = login_guard()
    with guard["lock"]:
        count, locked_until = guard["fails"].get(key, (0, 0.0))
        wait = locked_until - time.time()
        if wait > 0:
            return None, f"ใส่รหัสผิดหลายครั้ง กรุณารอ {int(wait) + 1} วินาที"
        user = get_user(key)
        # Hash even for an unknown user, so response time does not reveal which names exist.
        _, attempt = hash_password(password, user["salt"] if user else "00" * 16)
        if user and hmac.compare_digest(attempt, user["password_hash"]):
            guard["fails"].pop(key, None)
            return user, None
        count += 1
        if count >= MAX_FAILED_LOGINS:
            guard["fails"][key] = (0, time.time() + LOCK_SECONDS)
        else:
            guard["fails"][key] = (count, 0.0)
    return None, "User หรือ Password ไม่ถูกต้อง"

def check_credentials(username, password, confirm, password_required):
    """Validate form input; return an error message or None."""
    if not username.strip():
        return "กรุณากรอก User"
    if password_required and not password:
        return "กรุณากรอก Password"
    if password or confirm:
        if len(password) < MIN_PASSWORD_LEN:
            return f"Password ต้องมีอย่างน้อย {MIN_PASSWORD_LEN} ตัวอักษร"
        if password != confirm:
            return "Password และยืนยัน Password ไม่ตรงกัน"
    return None

def create_user(username, password, confirm, role):
    error = check_credentials(username, password, confirm, password_required=True)
    if error:
        return error
    key = user_key(username)
    if get_user(key):
        return "มี User นี้อยู่แล้ว"
    salt, pw_hash = hash_password(password)
    with ENGINE.begin() as con:
        con.execute(text("""
            INSERT INTO app_users(user_key,username,salt,password_hash,role,updated_at)
            VALUES(:k,:n,:s,:h,:r,:u)
        """), {"k": key, "n": username.strip(), "s": salt, "h": pw_hash, "r": role, "u": now_iso()})
    return None

def admin_count():
    return sum(1 for u in list_users() if u["role"] == "admin")

def update_user(old_key, username, password, confirm, role):
    """Change name / password / role. A blank password keeps the current one."""
    error = check_credentials(username, password, confirm, password_required=False)
    if error:
        return error
    user = get_user(old_key)
    if not user:
        return "ไม่พบ User นี้ (อาจถูกลบไปแล้ว)"
    new_key = user_key(username)
    if new_key != old_key and get_user(new_key):
        return "มี User ชื่อนี้อยู่แล้ว"
    if user["role"] == "admin" and role != "admin" and admin_count() <= 1:
        return "ต้องมีผู้ดูแลระบบอย่างน้อย 1 คน"
    salt, pw_hash = hash_password(password) if password else (user["salt"], user["password_hash"])
    with ENGINE.begin() as con:
        con.execute(text("""
            UPDATE app_users SET user_key=:k, username=:n, salt=:s, password_hash=:h, role=:r, updated_at=:u
            WHERE user_key=:old
        """), {"k": new_key, "n": username.strip(), "s": salt, "h": pw_hash, "r": role,
               "u": now_iso(), "old": old_key})
    return None

def delete_user(key, current_key):
    if key == current_key:
        return "ไม่สามารถลบ User ที่กำลังใช้งานอยู่"
    user = get_user(key)
    if not user:
        return "ไม่พบ User นี้ (อาจถูกลบไปแล้ว)"
    if user["role"] == "admin" and admin_count() <= 1:
        return "ต้องมีผู้ดูแลระบบอย่างน้อย 1 คน"
    with ENGINE.begin() as con:
        con.execute(text("DELETE FROM app_users WHERE user_key=:k"), {"k": key})
    return None


# ---------- ออกจากระบบอัตโนมัติเมื่อไม่ได้ใช้งาน ----------
IDLE_TIMEOUT_SECONDS = 60 * 60  # 1 ชั่วโมง (แก้ตัวเลขนี้เพื่อเปลี่ยนเวลา)
_IDLE_KEY = "_auth_last_activity"
_IDLE_NOTICE_KEY = "_auth_idle_notice"


def idle_expired():
    """True ถ้าไม่ได้ใช้งานเกินกำหนด ถ้ายังไม่เกินจะต่อเวลาให้ใหม่ (เรียกทุกครั้งที่มีการใช้งาน)"""
    now = time.time()
    last = st.session_state.get(_IDLE_KEY)
    if last is not None and now - last > IDLE_TIMEOUT_SECONDS:
        return True
    st.session_state[_IDLE_KEY] = now
    return False


def show_idle_notice():
    if st.session_state.pop(_IDLE_NOTICE_KEY, False):
        st.info("ออกจากระบบอัตโนมัติแล้ว เพราะไม่ได้ใช้งานเกิน 1 ชั่วโมง · กรุณาเข้าสู่ระบบใหม่")


def _idle_countdown():
    left = IDLE_TIMEOUT_SECONDS - (time.time() - st.session_state.get(_IDLE_KEY, time.time()))
    if left <= 0:
        try:
            st.rerun(scope="app")
        except TypeError:
            st.rerun()
    st.caption(f"⏱️ ออกจากระบบอัตโนมัติถ้าไม่ใช้งานอีก {int(left // 60) + 1} นาที")


# ตรวจทุก 1 นาทีแม้ไม่มีใครแตะหน้าจอ (ต้องใช้ Streamlit 1.37 ขึ้นไป · รุ่นเก่าจะตรวจตอนกดครั้งถัดไปแทน)
idle_watch = st.fragment(run_every=60)(_idle_countdown) if hasattr(st, "fragment") else _idle_countdown


# ---------- จดจำบัญชีที่เคยเข้าใช้ในเครื่องนี้ (Remember me) ----------
# เบราว์เซอร์เก็บแค่ "กุญแจสุ่ม" ไว้ใน cookie ไม่ได้เก็บรหัสผ่านจริง
# กุญแจจะใช้ไม่ได้ทันทีเมื่อเปลี่ยนรหัสผ่าน / ลบหรือเปลี่ยนชื่อ User / ครบ REMEMBER_DAYS วัน
# ต้องใช้ Streamlit 1.42 ขึ้นไป (รุ่นเก่าจะซ่อนฟีเจอร์นี้เอง ส่วนอื่นใช้ได้ปกติ)
REMEMBER_DAYS = 30
REMEMBER_COOKIE = "dcsb_receiving_remember"
_RM_LIST = "_remember_tokens"
_RM_PENDING = "_remember_cookie_pending"
_RM_MAX = 5  # จำได้สูงสุดกี่บัญชีต่อเครื่อง


def remember_supported():
    try:
        return st.context.cookies is not None
    except Exception:
        return False


def _token_hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def browser_tokens():
    if _RM_LIST not in st.session_state:
        raw = (st.context.cookies.get(REMEMBER_COOKIE) or "") if remember_supported() else ""
        st.session_state[_RM_LIST] = [t for t in raw.split(".") if re.fullmatch(r"[0-9a-f]{64}", t)][:_RM_MAX]
    return list(st.session_state[_RM_LIST])


def _set_browser_tokens(tokens):
    st.session_state[_RM_LIST] = tokens[:_RM_MAX]
    st.session_state[_RM_PENDING] = True


def write_remember_cookie():
    """เขียน cookie ลงเบราว์เซอร์เมื่อรายการบัญชีที่จำไว้เปลี่ยน"""
    if not st.session_state.pop(_RM_PENDING, False):
        return
    value = ".".join(st.session_state.get(_RM_LIST, []))
    age = REMEMBER_DAYS * 86400 if value else 0
    components.html(
        "<script>window.parent.document.cookie = "
        f"'{REMEMBER_COOKIE}={value}; path=/; max-age={age}; SameSite=Lax';</script>",
        height=0,
    )


def remembered_accounts():
    """[(token, user)] เฉพาะที่ยังใช้ได้ และล้างตัวที่หมดอายุออก"""
    tokens = browser_tokens()
    found = []
    for token in tokens:
        user = _rm_lookup(_token_hash(token))
        if user is None:
            _rm_delete(_token_hash(token))
        else:
            found.append((token, user))
    if len(found) != len(tokens):
        _set_browser_tokens([t for t, _ in found])
    return found


def remember_login(user):
    keep = []
    for token in browser_tokens():
        other = _rm_lookup(_token_hash(token))
        if other is not None and _rm_ident(other) == _rm_ident(user):
            _rm_delete(_token_hash(token))  # แทนที่กุญแจเก่าของคนเดิม
        elif other is not None:
            keep.append(token)
    token = secrets.token_hex(32)
    _rm_save(_token_hash(token), user)
    _set_browser_tokens([token] + keep)


def forget_token(token):
    _rm_delete(_token_hash(token))
    _set_browser_tokens([t for t in browser_tokens() if t != token])


def render_quick_login(do_sign_in):
    """ปุ่มเข้าสู่ระบบคลิกเดียว สำหรับบัญชีที่เคยเข้าใช้ในเครื่องนี้"""
    accounts = remembered_accounts()
    if not accounts:
        return
    st.caption("บัญชีที่เคยเข้าใช้ในเครื่องนี้ · กดเพื่อเข้าสู่ระบบ")
    for i, (token, user) in enumerate(accounts):
        if st.button(f"▶ เข้าสู่ระบบเป็น {_rm_name(user)}", key=f"rm_go_{i}", use_container_width=True):
            _rm_delete(_token_hash(token))
            _rm_save(_token_hash(token), user)  # ต่ออายุอีก REMEMBER_DAYS วัน
            do_sign_in(user)
            st.rerun()
    with st.expander("ลืมบัญชีในเครื่องนี้ (สำหรับเครื่องที่ใช้ร่วมกัน)"):
        for i, (token, user) in enumerate(accounts):
            if st.button(f"🗑️ ลืม {_rm_name(user)}", key=f"rm_forget_{i}", use_container_width=True):
                forget_token(token)
                st.rerun()
    st.caption("หรือเข้าสู่ระบบด้วยบัญชีอื่น")


def init_remember_db():
    with ENGINE.begin() as con:
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS app_remember (
            token_hash TEXT PRIMARY KEY,
            user_key TEXT NOT NULL,
            stamp TEXT NOT NULL,
            expires_at BIGINT NOT NULL
        )
        """))


def _rm_save(token_hash, user):
    with ENGINE.begin() as con:
        con.execute(text("DELETE FROM app_remember WHERE expires_at < :now"), {"now": int(time.time())})
        con.execute(text("""
            INSERT INTO app_remember(token_hash,user_key,stamp,expires_at) VALUES(:t,:k,:s,:e)
        """), {"t": token_hash, "k": user["user_key"], "s": user["password_hash"],
               "e": int(time.time()) + REMEMBER_DAYS * 86400})


def _rm_lookup(token_hash):
    with ENGINE.connect() as con:
        row = con.execute(text("SELECT user_key,stamp,expires_at FROM app_remember WHERE token_hash=:t"),
                          {"t": token_hash}).mappings().fetchone()
    if not row or row["expires_at"] < time.time():
        return None
    user = get_user(row["user_key"])
    if user and hmac.compare_digest(user["password_hash"], row["stamp"]):
        return user
    return None


def _rm_delete(token_hash):
    with ENGINE.begin() as con:
        con.execute(text("DELETE FROM app_remember WHERE token_hash=:t"), {"t": token_hash})


def _rm_ident(user):
    return user["user_key"]


def _rm_name(user):
    return user["username"]


def clear_session():
    """ล้างการเข้าสู่ระบบ แต่ยังจำรายการบัญชีของเครื่องนี้ไว้"""
    keep = {k: st.session_state[k] for k in (_RM_LIST, _RM_PENDING) if k in st.session_state}
    st.session_state.clear()
    st.session_state.update(keep)

def sign_in(user):
    st.session_state["auth_key"] = user["user_key"]
    st.session_state[_IDLE_KEY] = time.time()
    st.session_state["auth_stamp"] = user["password_hash"]

def require_login():
    """Return the signed-in user, or show the login page and stop the app."""
    key = st.session_state.get("auth_key")
    if key:
        user = get_user(key)
        # Re-checked on every rerun: a deleted user or changed password is signed out.
        if user and hmac.compare_digest(user["password_hash"], st.session_state.get("auth_stamp", "")):
            if not idle_expired():
                return user
            clear_session()
            st.session_state[_IDLE_NOTICE_KEY] = True
        else:
            clear_session()

    st.markdown("""
    <style>
    [data-testid="stForm"] { background:#fff; border:1px solid #c6d0f1; border-radius:18px; padding:22px 24px;
      box-shadow:0 10px 24px rgba(52,70,170,.22); }
    [data-testid="stFormSubmitButton"] button { background:linear-gradient(135deg,#5766ff,#3a3de0) !important;
      border:1px solid #3037c4 !important; border-radius:12px !important; }
    [data-testid="stFormSubmitButton"] button * { color:#fff !important; font-weight:700 !important; }
    </style>
    """, unsafe_allow_html=True)
    _, middle, _ = st.columns([1, 1.7, 1])
    with middle:
        st.markdown("""
        <style>
        .login-hero { margin-top:7vh; padding:22px 26px; align-items:center; }
        .login-hero .lh-text { min-width:0; }
        .login-hero .lh-title { font-size:clamp(20px,1.9vw,28px); font-weight:800; line-height:1.3;
          white-space:nowrap; letter-spacing:.01em; }
        .login-hero .lh-sub { font-size:14px; opacity:.92; margin-top:6px; line-height:1.55; }
        .login-hero .lh-badge { display:inline-block; margin-top:10px; padding:4px 12px; border-radius:999px;
          background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.35); font-size:13px; }
        .login-hero .hero-logo { flex:none; white-space:nowrap; font-size:22px; padding:8px 14px; }
        @media (max-width: 900px) { .login-hero .lh-title { white-space:normal; } }
        </style>
        <div class="hero login-hero">
         <div class="lh-text">
          <div class="lh-title">📦 รายงานประมาณการรับสินค้า</div>
          <div class="lh-sub">โปรแกรมบันทึกข้อมูลการรับสินค้า (Data Entry)<br>ศูนย์กระจายสินค้า DCSB</div>
          <div class="lh-badge">🔒 กรุณาเข้าสู่ระบบเพื่อใช้งาน</div>
         </div>
         <div class="hero-logo">CP ALL</div>
        </div>
        """, unsafe_allow_html=True)
        show_idle_notice()
        render_quick_login(sign_in)
        with st.form("login_form"):
            username = st.text_input("User", key="login_user")
            password = st.text_input("Password", type="password", key="login_password")
            remember_me = remember_supported() and st.checkbox(
                f"จดจำฉันในเครื่องนี้ ({REMEMBER_DAYS} วัน)", value=True, key="login_remember")
            submitted = st.form_submit_button("เข้าสู่ระบบ", use_container_width=True)
        if submitted:
            user, error = authenticate(username, password)
            if user:
                sign_in(user)
                if remember_me:
                    remember_login(user)
                del st.session_state["login_password"]
                st.rerun()
            st.error(error)
    write_remember_cookie()
    st.stop()

def finish_user_change(message):
    """Show a message after rerun and reset the account forms."""
    st.session_state["auth_flash"] = message
    st.session_state["auth_ver"] = st.session_state.get("auth_ver", 0) + 1
    st.rerun()

# มิติของธีม: การ์ดนูน ช่องกรอกเว้า (เปลี่ยนเฉพาะแสงเงา ไม่เปลี่ยนสีหลัก)
DEPTH_CSS = """<style>
:root {
  --d-raise: 0 2px 3px rgba(30,45,110,.14), 0 10px 22px rgba(52,70,150,.22), 0 22px 36px rgba(52,70,150,.10),
             inset 0 2px 0 rgba(255,255,255,.90), inset 0 -3px 6px rgba(52,70,150,.14);
  --d-press: inset 0 3px 7px rgba(40,55,120,.22), inset 0 -2px 3px rgba(255,255,255,.95);
  --d-head: inset 0 2px 0 rgba(255,255,255,.35), inset 0 -4px 8px rgba(10,20,80,.25);
}
/* นูน: การ์ดและแผง */
.kpi, .sc, .panel, .pp-card, div[data-testid="stMetric"],
section[data-testid="stSidebar"] [data-testid="stForm"],
section[data-testid="stSidebar"] [role="tablist"] [role="tab"] { box-shadow:var(--d-raise) !important; }
.kpi, section[data-testid="stSidebar"] [role="tablist"] [role="tab"] { transition:transform .15s ease; }
.kpi:hover, section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:hover { transform:translateY(-3px); }
.kpi.night { box-shadow:0 12px 24px rgba(60,30,140,.45), inset 0 2px 0 rgba(255,255,255,.30), inset 0 -4px 8px rgba(0,0,0,.35) !important; }
.sc-head, .panel-head, .hero, .pp-head { box-shadow:var(--d-head), 0 4px 10px rgba(30,45,110,.18); }
.sc-badge { box-shadow:0 3px 6px rgba(10,20,80,.28), inset 0 -2px 3px rgba(52,70,150,.18); }
/* เว้า: หัวตาราง แถวรวม ช่องกรอก เมนูที่เลือก */
.sc th, .sc tr.sum td, .pp-card .pp-well { box-shadow:inset 0 2px 5px rgba(40,55,120,.14); }
section[data-testid="stSidebar"] [data-baseweb="input"],
section[data-testid="stSidebar"] [data-baseweb="textarea"],
section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-testid="stDateInputField"],
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] { box-shadow:var(--d-press) !important; }
section[data-testid="stSidebar"] [role="tablist"] [role="tab"][aria-selected="true"] {
  box-shadow:inset 0 4px 9px rgba(10,10,80,.45), inset 0 -2px 3px rgba(255,255,255,.25) !important; transform:none; }
/* ปุ่มนูน กดแล้วยุบ */
.stButton button, .stFormSubmitButton button, [data-testid="stFormSubmitButton"] button {
  box-shadow:0 4px 0 rgba(30,35,140,.55), 0 9px 16px rgba(52,70,150,.28), inset 0 2px 0 rgba(255,255,255,.35) !important; }
.stButton button:active, [data-testid="stFormSubmitButton"] button:active { transform:translateY(3px); box-shadow:var(--d-press) !important; }
@media (prefers-reduced-motion:reduce) { .kpi, section[data-testid="stSidebar"] [role="tab"] { transition:none; } }
</style>"""

SIDEBAR_MENU_CSS = """<style>
section[data-testid="stSidebar"] [data-testid="stTabs"] div:has(> [role="tablist"]) { overflow:visible !important; height:auto !important; }
section[data-testid="stSidebar"] [role="tablist"] {
  display:grid !important; grid-template-columns:repeat(2,minmax(0,1fr)); gap:7px !important;
  height:auto !important; overflow:visible !important; border:0 !important; box-shadow:none !important; }
section[data-testid="stSidebar"] [role="tab"] {
  height:auto !important; min-height:66px; width:100%; margin:0 !important; padding:6px 2px !important;
  justify-content:center; text-align:center; background:#fff !important; border:1px solid #c6d0f1 !important;
  border-radius:11px !important; box-shadow:0 3px 8px rgba(52,70,150,.14); }
section[data-testid="stSidebar"] [role="tab"] p {
  font-size:12px !important; font-weight:700 !important; line-height:1.35; white-space:normal;
  color:#1f2b5c !important; -webkit-text-fill-color:#1f2b5c !important; }
section[data-testid="stSidebar"] [role="tab"] p::first-line { font-size:22px; }
section[data-testid="stSidebar"] [role="tab"][aria-selected="true"] { background:#4338ca !important; border-color:#4338ca !important; }
section[data-testid="stSidebar"] [role="tab"][aria-selected="true"] p { color:#fff !important; -webkit-text-fill-color:#fff !important; }
section[data-testid="stSidebar"] [data-baseweb="tab-highlight"],
section[data-testid="stSidebar"] [data-baseweb="tab-border"],
section[data-testid="stSidebar"] [role="tablist"] .react-aria-SelectionIndicator { display:none !important; }
/* จัดกลุ่ม: ข้อมูล (1-4) / ตรวจสอบ (5-6) / ระบบ (7) */
section[data-testid="stSidebar"] [role="tablist"] [role="tab"] { position:relative; overflow:visible !important; }
section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(1), section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(2),
section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(5), section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(6), section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(7) { margin-top:22px !important; }
section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(7) { grid-column:1 / -1; }
section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(1)::before, section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(5)::before, section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(7)::before {
  position:absolute; left:2px; top:-21px; font-size:12px; font-weight:800; color:#5a6a9c; white-space:nowrap; }
section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(1)::before { content:"ข้อมูล"; }
section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(5)::before { content:"ตรวจสอบ"; }
section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:nth-of-type(7)::before { content:"ระบบ"; }
</style>"""

def render_account_panel(me):
    """Sidebar: current user, logout, icon menu, and account management. Returns the menu tabs."""
    who, out = st.columns([3, 2])
    who.caption(f"👤 {me['username']} · {ROLE_LABELS.get(me['role'], me['role'])}")
    if out.button("🚪 ออก", key="auth_logout", use_container_width=True):
        clear_session()
        st.rerun()
    idle_watch()
    write_remember_cookie()

    is_admin = me["role"] == "admin"
    ver = st.session_state.get("auth_ver", 0)
    # เมนูปุ่มไอคอน: ทุกแท็บยังรันทุกครั้ง ค่าที่เลือกไว้จึงไม่หาย
    st.markdown(SIDEBAR_MENU_CSS, unsafe_allow_html=True)
    menu = st.tabs(["📂  \nImport RP01", "📅  \nDate", "🏷️  \nFilter Time", "⏳  \nงานเลื่อนส่ง",
                    "✅  \nTi & Hi", "⚙️  \nWindow Time", "🔐  \nUser"])
    with menu[6]:
        st.markdown("**จัดการ User & Password**" if is_admin else "**เปลี่ยน User & Password**")
        flash = st.session_state.pop("auth_flash", None)
        if flash:
            st.success(flash)
        if is_admin:
            users = list_users()
            st.dataframe(
                pd.DataFrame([{"User": u["username"], "สิทธิ์": ROLE_LABELS.get(u["role"], u["role"])} for u in users]),
                use_container_width=True, hide_index=True,
            )
            action = st.selectbox("เลือกรายการ", ["✏️ แก้ไข", "➕ เพิ่ม", "🗑️ ลบ"], key="auth_action")
        else:
            users = [me]
            action = "✏️ แก้ไข"
        names = {u["user_key"]: u["username"] for u in users}

        if action == "➕ เพิ่ม":
            with st.form(f"auth_add_form_{ver}"):
                name = st.text_input("User ใหม่", key=f"auth_add_name_{ver}")
                pw = st.text_input("Password", type="password", key=f"auth_add_pw_{ver}")
                pw2 = st.text_input("ยืนยัน Password", type="password", key=f"auth_add_pw2_{ver}")
                role = st.selectbox("สิทธิ์", ["user", "admin"], format_func=ROLE_LABELS.get, key=f"auth_add_role_{ver}")
                ok = st.form_submit_button("➕ เพิ่ม User", use_container_width=True)
            if ok:
                error = create_user(name, pw, pw2, role)
                if error:
                    st.error(error)
                else:
                    finish_user_change(f"เพิ่ม User {name.strip()} แล้ว")

        elif action == "✏️ แก้ไข":
            keys = list(names)
            target = st.selectbox(
                "User ที่ต้องการแก้ไข", keys, index=keys.index(me["user_key"]),
                format_func=names.get, key=f"auth_edit_pick_{ver}",
            ) if is_admin else me["user_key"]
            current = get_user(target)
            with st.form(f"auth_edit_form_{target}_{ver}"):
                name = st.text_input("User", value=current["username"], key=f"auth_edit_name_{target}_{ver}")
                pw = st.text_input("Password ใหม่", type="password", key=f"auth_edit_pw_{target}_{ver}",
                                   help="เว้นว่างไว้ถ้าไม่ต้องการเปลี่ยน")
                pw2 = st.text_input("ยืนยัน Password ใหม่", type="password", key=f"auth_edit_pw2_{target}_{ver}")
                role = current["role"]
                if is_admin:
                    roles = ["user", "admin"]
                    role = st.selectbox("สิทธิ์", roles, index=roles.index(role), format_func=ROLE_LABELS.get,
                                        key=f"auth_edit_role_{target}_{ver}")
                # A normal user must confirm the current password before changing the account.
                old_pw = "" if is_admin else st.text_input(
                    "Password ปัจจุบัน", type="password", key=f"auth_edit_old_{ver}")
                ok = st.form_submit_button("💾 บันทึกการแก้ไข", use_container_width=True)
            if ok:
                error = None
                if not is_admin and not hmac.compare_digest(
                        hash_password(old_pw, current["salt"])[1], current["password_hash"]):
                    error = "Password ปัจจุบันไม่ถูกต้อง"
                error = error or update_user(target, name, pw, pw2, role)
                if error:
                    st.error(error)
                else:
                    if target == me["user_key"]:
                        sign_in(get_user(user_key(name)))  # stay signed in after editing yourself
                    finish_user_change("บันทึกการแก้ไขแล้ว")

        else:
            others = [k for k in names if k != me["user_key"]]
            if not others:
                st.info("ไม่มี User อื่นให้ลบ")
            else:
                with st.form(f"auth_delete_form_{ver}"):
                    target = st.selectbox("User ที่ต้องการลบ", others, format_func=names.get,
                                          key=f"auth_del_pick_{ver}")
                    sure = st.checkbox("ยืนยันการลบ", key=f"auth_del_sure_{ver}")
                    ok = st.form_submit_button("🗑️ ลบ User", use_container_width=True)
                if ok:
                    if not sure:
                        st.warning("กรุณาติ๊ก 'ยืนยันการลบ' ก่อน")
                    else:
                        error = delete_user(target, me["user_key"])
                        if error:
                            st.error(error)
                        else:
                            finish_user_change(f"ลบ User {names[target]} แล้ว")
    return menu


try:
    init_db()
    migrate_db()
    init_move_db()
    migrate_move_db()
    init_auth_db()
    init_remember_db()
except Exception as e:
    st.error(f"เชื่อมต่อฐานข้อมูลไม่สำเร็จ: {e}")
    st.stop()

current_user = require_login()
st.markdown(DEPTH_CSS, unsafe_allow_html=True)

# One-time migration: if an RP01 file exists from the old version but nothing is stored yet.
if not list_snapshot_dates() and os.path.exists(RP01_PATH):
    try:
        with open(RP01_PATH, "rb") as f:
            save_rp01_snapshots(read_rp01(f.read()))
    except Exception:
        pass

# ------------------------- Sidebar ----------------------
with st.sidebar:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:12px;padding:6px 2px 12px">
      <div style="flex:none;width:52px;height:52px;border-radius:15px;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#6b7bff,#3a3de0);border:2px solid #4338ca;box-shadow:0 6px 16px rgba(67,56,202,.45),inset 0 1px 0 rgba(255,255,255,.45)">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/></svg>
      </div>
      <div>
        <div style="font-size:18px;font-weight:800;color:#1f2b5c;line-height:1.25">DATA ENTRY <span style="color:#4338ca">(DCSB)</span></div>
        <div style="font-size:11.5px;font-weight:600;letter-spacing:.14em;color:#5a6a9c;margin-top:3px">RECEIVING FORECAST</div>
      </div>
    </div>
    <div style="height:3px;border-radius:3px;background:linear-gradient(90deg,#4f5bff,#9fb2ff,rgba(159,178,255,0));margin:2px 0 12px"></div>
    """, unsafe_allow_html=True)
    if IS_PERSISTENT:
        st.caption("💾 ฐานข้อมูลถาวร เชื่อมต่อแล้ว — ข้อมูลไม่หายเมื่อรีสตาร์ท")
    else:
        st.caption("")
    menu = render_account_panel(current_user)

    with menu[0]:
        rp01_upload = st.file_uploader(
            "ไฟล์ประมาณการหลัก · RP01", type=["xlsx", "xls"], key="rp01_side",
            help="รองรับไฟล์ Excel .xlsx และ .xls"
        )
        if rp01_upload is not None:
            up_bytes = rp01_upload.getvalue()
            up_sig = hashlib.md5(up_bytes).hexdigest()
            # Process each uploaded file once, so later reruns don't reset the chosen date.
            if st.session_state.get("rp01_sig") != up_sig:
                try:
                    with open(RP01_PATH, "wb") as f:
                        f.write(up_bytes)
                    saved_days = save_rp01_snapshots(read_rp01(up_bytes))
                    st.session_state["rp01_sig"] = up_sig
                    if saved_days:
                        st.session_state["sel_date"] = saved_days[-1]
                    st.success(f"นำเข้า RP01 สำเร็จ · บันทึก {len(saved_days)} วัน")
                except Exception as e:
                    st.error(f"นำเข้าไฟล์ไม่สำเร็จ: {e}")
            else:
                st.caption("✅ ไฟล์นี้นำเข้าและบันทึกแล้ว")

    # Expander contents run on every Streamlit rerun; data preparation stays available when collapsed.
    with menu[1]:
        saved_dates = list_snapshot_dates()
        if "sel_date" not in st.session_state:
            st.session_state["sel_date"] = saved_dates[-1] if saved_dates else dt.date.today()
        selected_date = st.date_input("เลือกวันที่", key="sel_date", format="DD/MM/YYYY")
        if selected_date is None:
            selected_date = saved_dates[-1] if saved_dates else dt.date.today()

        # Each day is read back from the database; a day never imported has no data (all zeros).
        snapshot = load_snapshot(selected_date)
        has_data = snapshot is not None
        df = snapshot.copy() if has_data else pd.DataFrame(columns=DEFAULT_COLS)
        if has_data:
            st.caption(f"✅ มีข้อมูลที่บันทึกไว้ · {len(df):,} แถว")
        else:
            st.caption("⚪ วันนี้ยังไม่เคย Import · ทุกตัวเลข = 0")
        st.caption(f"วันที่ที่บันทึกไว้แล้ว: {len(saved_dates):,} วัน")

    with menu[2]:
        status_filter = st.selectbox(
            "ประเภท Supplier", ["ทั้งหมด", "STAMP", "CARD", "COINS"],
            help="เลือกดู Supplier ตามประเภท"
        )
        use_time = st.checkbox("⏰ กรองตามช่วงเวลา", value=False)
        start_time, end_time = dt.time(2, 0), dt.time(5, 0)
        if use_time:
            tc1, tc2 = st.columns(2)
            with tc1:
                start_time = st.time_input("ตั้งแต่", value=dt.time(2, 0))
            with tc2:
                end_time = st.time_input("ถึง", value=dt.time(5, 0))
            time_col = find_col(df, ["Window Time"], contains=["windowtime", "slot"])
            if df.empty:
                st.caption("ไม่มีข้อมูลในวันที่เลือก")
            elif time_col:
                parsed_time = pd.to_datetime(df[time_col].astype(str), errors="coerce").dt.time
                if start_time <= end_time:
                    df = df.loc[parsed_time.between(start_time, end_time)].copy()
                else:
                    df = df.loc[(parsed_time >= start_time) | (parsed_time <= end_time)].copy()
            else:
                st.warning("ไม่พบคอลัมน์เวลา/Slot ใน RP01")

    with menu[3]:
        pp_mode = st.radio("วิธีบันทึกงานเลื่อน", ["📋 วาง PO", "✍️ กรอกยอดเอง"], horizontal=True, key="pp_mode",
                           label_visibility="collapsed")

        if pp_mode == "📋 วาง PO":
            # ---- วางเลข PO เลื่อนส่ง -> VLOOKUP กับ RP01 ล่าสุด -> ได้ยอดคงเหลือ / Verified ----
            batch_stamp, batch_dates = latest_batch()
            if batch_stamp:
                st.info(f"ระบบเทียบ PO กับ RP01 ที่ Import ล่าสุด · {fmt_stamp(batch_stamp)} · "
                        f"มีข้อมูลวันที่: {', '.join(fmt_date(d) for d in batch_dates)}")
            else:
                st.info("กรุณา Import RP01 ก่อน ระบบจึงจะเทียบ PO ได้")
            with st.form("postpone_po_form", clear_on_submit=False):
                po_from = st.date_input("เลื่อนจากวันที่", value=selected_date - dt.timedelta(days=1),
                                        format="DD/MM/YYYY")
                po_to = st.date_input("เลื่อนไปวันที่", value=selected_date, format="DD/MM/YYYY")
                po_text = st.text_area("PO เลื่อนส่ง (หนึ่ง PO ต่อบรรทัด)", height=150, key="po_text",
                                       placeholder="ตัวอย่าง:\n5011110177\n5011110673")
                po_net = st.number_input(
                    "ยอดสุทธิตั้งต้น (พาเลท)", min_value=0.0, step=1.0, value=0.0, key="po_net",
                    help="ใส่ 0 = ให้ระบบดึงยอดจาก RP01 อัตโนมัติ · ใส่ตัวเลข = ใช้ตัวเลขนี้เป็นยอดตั้งต้นที่จดจำไว้")
                po_note = st.text_input("หมายเหตุ", key="po_note")
                b1, b2 = st.columns(2)
                po_check = b1.form_submit_button("🔍 ตรวจ PO", use_container_width=True)
                po_save = b2.form_submit_button("💾 บันทึก", use_container_width=True)
            st.caption("พบใน RP01 = ยังค้าง · ไม่พบ = Verified แล้ว · ยอดตั้งต้นถูกจดจำไว้ แม้ Verified ไปบางส่วน")

            if po_check or po_save:
                pos = parse_po_list(po_text)
                table = lookup_po_table(pos, str(po_from), str(po_to)) if (pos and batch_stamp) else None
                if not pos:
                    st.warning("กรุณาวาง PO อย่างน้อย 1 รายการ")
                elif table is None:
                    st.warning("กรุณา Import RP01 ก่อน ระบบจึงจะเทียบ PO ได้")
                else:
                    found_n = int((table["สถานะ"] == FOUND_LABEL).sum())
                    verified_n = int((table["สถานะ"] == MISSING_LABEL).sum())
                    uncertain_n = int(table["สถานะ"].isin(UNCERTAIN_LABELS).sum())
                    found_pallets = float(table["Pallets"].sum())
                    st.caption(f"PO ทั้งหมด {len(pos):,} · ยังค้าง {found_n:,} · Verified {verified_n:,} · "
                               f"ยืนยันไม่ได้ {uncertain_n:,} · พาเลทที่ยังค้าง {found_pallets:,.0f}")
                    if uncertain_n:
                        missing_days = [d for d in (str(po_from), str(po_to)) if d not in batch_dates]
                        st.warning("RP01 ที่ Import ล่าสุดไม่มีข้อมูลวันที่ "
                                   + ", ".join(fmt_date(d) for d in missing_days)
                                   + " จึงยืนยันไม่ได้ว่า PO เหล่านี้ Verified แล้ว · ระบบนับเป็น 'ยังค้าง' ไว้ก่อน "
                                   "(พาเลทอ้างอิงจากข้อมูลเก่า) · Import RP01 ที่มีวันที่นั้นเพื่อยืนยัน")
                    st.dataframe(table, use_container_width=True, hide_index=True)
                    if po_save:
                        existing = next((m for m in list_moves()
                                         if m["from"] == str(po_from) and m["to"] == str(po_to)), None)
                        if po_net > 0:
                            original = float(po_net)
                        else:
                            original = found_pallets
                            # บันทึกซ้ำหลัง verify ไปแล้ว: คงยอดตั้งต้นเดิมที่จดไว้
                            if existing and existing["pallets"] > original:
                                original = existing["pallets"]
                        if po_from == po_to:
                            st.warning("วันต้นทางและปลายทางต้องไม่ใช่วันเดียวกัน")
                        elif original <= 0:
                            st.warning("ไม่พบพาเลทของ PO เหล่านี้ใน RP01 ล่าสุด · กรุณากรอก 'ยอดสุทธิตั้งต้น'")
                        else:
                            save_move(str(po_from), str(po_to), original, po_note, "\n".join(pos))
                            st.success(f"บันทึกแล้ว · ตั้งต้น {original:,.0f} · Verified "
                                       f"{max(0.0, original - found_pallets):,.0f} · คงเหลือ {found_pallets:,.0f} พาเลท")

        else:
            # ---- กรอกยอดเอง (แบบเดิม) ----
            with st.form("postpone_form", clear_on_submit=False):
                postpone_date = st.date_input("วันที่บันทึก", value=selected_date, format="DD/MM/YYYY")
                with st.container(border=True, key="pp_in"):
                    p_in = st.number_input("📥 เลื่อนเข้า (+)", min_value=0.0, step=1.0, value=0.0)
                    p_from = st.date_input("เลื่อนเข้ามาจากวันที่", value=None, format="DD/MM/YYYY",
                                           help="วันต้นทางจะถูกหักยอดให้อัตโนมัติ")
                with st.container(border=True, key="pp_out"):
                    p_out = st.number_input("📤 เลื่อนออก (-)", min_value=0.0, step=1.0, value=0.0)
                    p_to = st.date_input("เลื่อนออกไปวันที่", value=None, format="DD/MM/YYYY",
                                         help="วันปลายทางจะถูกบวกยอดให้อัตโนมัติ")
                p_note = st.text_input("หมายเหตุ", placeholder="เช่น เลื่อนเข้า/เลื่อนออก")
                save_btn = st.form_submit_button("💾 บันทึกเก็บไว้", use_container_width=True)
            st.caption("กรอกฝั่งเดียวพอ อีกวันระบบบวก/หักให้เอง · บันทึกคู่วันเดิมซ้ำ = แก้ไขยอด")
            if save_btn:
                if postpone_date is None:
                    st.warning("กรุณาระบุวันที่บันทึก")
                elif p_in == 0 and p_out == 0:
                    st.warning("กรุณาระบุยอดเลื่อนเข้า หรือเลื่อนออก")
                elif (p_in > 0 and p_from == postpone_date) or (p_out > 0 and p_to == postpone_date):
                    st.warning("วันต้นทาง/ปลายทางต้องไม่ใช่วันเดียวกับวันที่บันทึก")
                else:
                    day = str(postpone_date)
                    if p_in > 0:
                        if p_from is None:
                            st.warning("ยังไม่ได้ระบุ 'เลื่อนเข้ามาจากวันที่' จึงไม่มีวันที่ถูกหักยอด")
                        save_move(str(p_from) if p_from else "", day, p_in, p_note)
                    if p_out > 0:
                        if p_to is None:
                            st.warning("ยังไม่ได้ระบุ 'เลื่อนออกไปวันที่' จึงไม่มีวันที่ถูกบวกยอด")
                        save_move(day, str(p_to) if p_to else "", p_out, p_note)
                    st.success("บันทึกข้อมูลแล้ว")

        all_moves = list_moves()
        if all_moves:
            labels = [f"{move_date(m['from'])} → {move_date(m['to'])} · {m['pallets']:,.0f}"
                      + (f" · PO {len(parse_po_list(m['po_list']))}" if m["po_list"] else "")
                      for m in all_moves]
            pick = st.selectbox("รายการที่บันทึกไว้", range(len(all_moves)), format_func=lambda i: labels[i])
            if st.button("🗑️ ลบรายการนี้", key="move_delete", use_container_width=True):
                delete_move(all_moves[pick]["from"], all_moves[pick]["to"])
                st.rerun()

day_key = str(selected_date)
# สถานะงานเลื่อนของวันที่เลือก: ยอดตั้งต้น (จำไว้) / Verified แล้ว / คงเหลือ (ใช้คำนวณยอดสุทธิ)
_all_moves_now = list_moves()
moves_in = [dict(m, **move_status(m)) for m in _all_moves_now if m["to"] == day_key]
moves_out = [dict(m, **move_status(m)) for m in _all_moves_now if m["from"] == day_key]
postpone_in = sum(m["remaining"] for m in moves_in)
postpone_out = sum(m["remaining"] for m in moves_out)
postpone_verified = sum(m["verified"] for m in moves_in + moves_out)

# ---------------------- Main Dashboard -------------------
st.markdown(f"""
<div class="hero">
 <div><div class="hero-title">📋 รายงานประมาณการรับสินค้า ประจำวันที่ {fmt_date(selected_date)}</div>
 <div class="hero-sub">DATA ENTRY (DCSB) • RECEIVING FORECAST DASHBOARD</div></div>
 <div class="hero-logo">CP ALL</div>
</div>
""", unsafe_allow_html=True)

if not has_data and not postpone_in:
    st.info("📂 วันที่นี้ยังไม่เคย Import ข้อมูล RP01 — ทุกตัวเลขแสดงเป็น 0 (Import ไฟล์ RP01 ที่แถบด้านซ้ายเพื่อบันทึกข้อมูลวันนี้)")

# Identify core columns safely
vendor_name_col = find_col(df, ["Vendor Name"], contains=["vendorname","suppliername"])
vendor_id_col = find_col(df, ["Vendor","Vendor ID","Supplier","Supplier ID"], contains=["vendor","supplier"])
item_col = find_col(df, ["Item Name","Item"], contains=["itemname"])
po_col = find_col(df, ["P/O","PO","Purchase Order"], contains=["purchaseorder","pono"])
uom_col = find_col(df, ["UOM Qty"], contains=["uomqty"])
pallet_col = find_col(df, ["Pallets Qty","Pallet Qty","Palletes"], contains=["pallet"])
asrs_col = find_col(df, ["ASRS_ITEM"], contains=["asrs"])
ti_col = find_col(df, ["Ti"], contains=["ti"])
hi_col = find_col(df, ["Hi"], contains=["hi"])

if po_col is None:
    st.error("ไม่พบคอลัมน์ PO / P/O ในไฟล์ RP01")
    st.stop()
if pallet_col is None:
    st.error("ไม่พบคอลัมน์ Pallets Qty ในไฟล์ RP01")
    st.stop()

df["_PO"] = clean_po(df[po_col])
df["_PALLETS"] = to_num(df[pallet_col])
df["_UOM"] = to_num(df[uom_col]) if uom_col else 0

total_sup = df[vendor_id_col].nunique() if vendor_id_col else (df[vendor_name_col].nunique() if vendor_name_col else 0)
total_item = df[item_col].nunique() if item_col else 0
total_uom = float(df["_UOM"].sum())
raw_pallets = float(df["_PALLETS"].sum())
net_pallets = net_after_moves(raw_pallets, postpone_in, postpone_out, has_data)
total_pallets = raw_pallets  # ยอดเต็ม ยังไม่หักงานเลื่อน (สรุปยอดคงเหลือในแถบแจ้งเตือน)

# Assign actual RP01 records to shifts using the time/slot column.
# Night: 00:00-05:00; morning: everything else (including unreadable times).
shift_time_col = find_col(df, ["Window Time"], contains=["windowtime", "slot"])
valid_po = df["_PO"].replace("", pd.NA)
total_po = int(valid_po.nunique())
if shift_time_col:
    df["_TIME_MINUTES"] = df[shift_time_col].map(parse_rp01_time).astype(float)
    shift_minutes = df["_TIME_MINUTES"]
    night_mask = shift_minutes < 5 * 60
    morning_mask = ~night_mask
    night_pallets = round(float(df.loc[night_mask, "_PALLETS"].sum()), 2)
    morning_pallets = round(float(df.loc[morning_mask, "_PALLETS"].sum()), 2)
    night_po = int(df.loc[night_mask, "_PO"].replace("", pd.NA).nunique())
    morning_po = int(df.loc[morning_mask, "_PO"].replace("", pd.NA).nunique())
else:
    night_pallets = morning_pallets = 0.0
    night_po = morning_po = 0
    st.warning("ไม่พบคอลัมน์เวลา/Slot ใน RP01 จึงคำนวณยอดแยกกะไม่ได้")
night_pct = night_pallets / total_pallets * 100 if total_pallets else 0
morning_pct = morning_pallets / total_pallets * 100 if total_pallets else 0

if asrs_col:
    asrs_flag = df[asrs_col].astype(str).str.strip().str.upper()
    dcsbx_df = df.loc[asrs_flag.eq("ASRS_ITEM")].copy()
    dcsb_df = df.loc[~asrs_flag.eq("ASRS_ITEM")].copy()
else:
    dcsbx_df, dcsb_df = df.iloc[0:0].copy(), df.copy()
    st.warning("ไม่พบคอลัมน์ ASRS_ITEM ระบบจึงจัดรายการทั้งหมดเป็น DCSB (Normal)")

def unique_item_count(frame):
    return frame[item_col].nunique() if item_col and item_col in frame else 0

def unique_po_count(frame):
    return frame["_PO"].replace("", pd.NA).nunique()

def pallet_sum(frame):
    return float(frame["_PALLETS"].sum())

def share(frame):
    return pallet_sum(frame) / total_pallets * 100 if total_pallets else 0

# KPI cards
kpis = [
    ("👥","Total Sup.",f"{total_sup:,}",""),
    ("📦","Item",f"{total_item:,}",""),
    ("🛢️","UOM Qty",f"{total_uom:,.0f}",""),
    ("🪵","Net Pallets",f"{total_pallets:,.0f}","ยอดเต็ม (ยังไม่หักงานเลื่อน)"),
    ("📋","PO รวมทั้งหมด",f"{total_po:,}",f"กะดึก {night_po:,} + กะเช้า {morning_po:,} PO"),
    ("🌙","กะดึก (17:00-05:00)",f"{night_pallets:,.0f}",f"{night_po:,} PO ({night_pct:.1f}%)"),
    ("☀️","กะเช้า (05:00-17:00)",f"{morning_pallets:,.0f}",f"{morning_po:,} PO ({morning_pct:.1f}%)"),
]
cols = st.columns(7)
for i,(icon,label,value,note) in enumerate(kpis):
    cls = "night" if i == 5 else ("morning" if i == 6 else "")
    cols[i].markdown(
        f'<div class="kpi {cls}"><div class="kpi-label">{icon} {label}</div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-note">{html.escape(note)}</div></div>',
        unsafe_allow_html=True
    )

# แจ้งเตือนงานเลื่อน: การ์ดเดียว ตัวใหญ่ อ่านเร็ว
def pp_date(value, main):
    style = ("background:#ffe066;border:1px solid #e8a800;color:#4a2c00;font-weight:800" if main
             else "background:#f1f3f9;border:1px solid #cbd2e6;color:#334155;font-weight:700")
    return f'<span style="{style};font-size:20px;border-radius:6px;padding:0 8px;white-space:nowrap">{move_date(value)}</span>'

def pp_row(icon, label, m, date_key, color):
    # วันปลายทาง/ต้นทางอีกฝั่ง (date_key) ไฮไลต์สีเหลืองให้เห็นชัด
    # ตัวเลขใหญ่ = ยอดคงเหลือ · ถ้าเทียบ PO แล้วจะแสดงยอดตั้งต้นที่จำไว้ + Verified แล้วต่อท้าย
    note = f'<span style="font-size:15px;color:#64748b">({html.escape(m["note"])})</span>' if m["note"] else ""
    detail = ""
    if m["has_po"]:
        if m["table"] is not None:
            detail = ('<span style="font-size:15px;font-weight:700;color:#475569">'
                      f'· ตั้งต้น {m["original"]:,.0f} · Verified แล้ว {m["verified"]:,.0f} '
                      f'· PO ค้าง {m["po_found"]:,}/{m["po_total"]:,}</span>')
            if m["uncertain"]:
                detail += ('<span style="font-size:14px;font-weight:700;color:#8a5300">'
                           f'⚠️ {m["uncertain"]:,} PO ยืนยันไม่ได้ (RP01 ล่าสุดไม่มีวันที่ต้นทาง)</span>')
        else:
            detail = ('<span style="font-size:15px;font-weight:700;color:#8a5300">'
                      f'· ตั้งต้น {m["original"]:,.0f} · รอ Import RP01 เพื่อเทียบ PO</span>')
    return ('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;padding:6px 12px;'
            'border-top:1px solid #eef0f6;font-size:19px;font-weight:700;color:#1f2b5c">'
            f'<span>{icon} {label}</span>{pp_date(m["from"], date_key == "from")}<span>➜</span>'
            f'{pp_date(m["to"], date_key == "to")}'
            f'<span style="font-size:25px;font-weight:800;color:{color}">{m["remaining"]:,.0f}</span>'
            f'<span>พาเลท</span>{detail}{note}</div>')

def pp_num(label, value, color, bg="#f5f7fc"):
    return (f'<div class="pp-well" style="flex:1;min-width:110px;background:{bg};border-radius:10px;padding:3px 8px;text-align:center">'
            f'<div style="font-size:12px;font-weight:700;color:#475569">{label}</div>'
            f'<div style="font-size:22px;font-weight:800;line-height:1.3;color:{color}">{value}</div></div>')

pp_body = [pp_row("📤", "เลื่อนออก", m, "to", "#c92a2a") for m in moves_out]
pp_body += [pp_row("📥", "เลื่อนเข้า", m, "from", "#15803d") for m in moves_in]
if pp_body:
    if has_data:
        nums = [pp_num("ยอด RP01", f"{raw_pallets:,.0f}", "#1f2b5c")]
        if postpone_out:
            nums.append(pp_num("เลื่อนออก", f"−{postpone_out:,.0f}", "#c92a2a", "#fff1f1"))
        if postpone_in:
            nums.append(pp_num("เลื่อนเข้า", f"+{postpone_in:,.0f}", "#15803d", "#effaf3"))
        if postpone_verified:
            nums.append(pp_num("Verified แล้ว", f"{postpone_verified:,.0f}", "#6d28d9", "#f5f0ff"))
        nums.append('<div style="flex:1;min-width:110px;background:#ffe066;border:3px solid #e8a800;border-radius:10px;'
                    'padding:1px 8px;text-align:center;box-shadow:0 0 12px rgba(232,168,0,.55)">'
                    '<div style="font-size:15px;font-weight:800;color:#4a2c00">⭐ คงเหลือ (พาเลท)</div>'
                    f'<div style="font-size:30px;font-weight:900;line-height:1.2;color:#0b1f66">{net_pallets:,.0f}</div></div>')
        pp_body.append('<div style="display:flex;flex-wrap:wrap;gap:8px;padding:8px 10px;border-top:1px solid #eef0f6">'
                       + "".join(nums) + "</div>")
        if postpone_out > raw_pallets + postpone_in:
            pp_body.append('<div style="padding:0 12px 8px;font-size:13px;font-weight:700;color:#c92a2a">'
                           '⚠️ ยอดเลื่อนออกเกินยอดที่มี</div>')
    else:
        pp_body.append('<div style="padding:5px 12px;border-top:1px solid #eef0f6;background:#fff8e1;'
                       'font-size:13px;font-weight:700;color:#8a5300">⏳ รอ Import RP01</div>')

if pp_body:
    st.markdown(
        '<div class="pp-card" role="alert" style="background:#fff;border:2px solid #c92a2a;border-radius:12px;overflow:hidden;'
        'margin:7px 0 14px">'
        '<div class="pp-head" style="background:#c92a2a;color:#fff;padding:5px 12px;font-size:15px;font-weight:800">'
        '⚠️ งานเลื่อนส่ง</div>' + "".join(pp_body) + "</div>", unsafe_allow_html=True)

# รายละเอียด PO ของงานเลื่อน (VLOOKUP กับ RP01 ที่ Import ล่าสุด)
_pp_stamp, _ = latest_batch()
for m in moves_in + moves_out:
    if m["table"] is None:
        continue
    with st.expander(f"📋 รายละเอียด PO เลื่อนส่ง · {move_date(m['from'])} ➜ {move_date(m['to'])} · "
                     f"ค้าง {m['po_found']:,}/{m['po_total']:,} PO"):
        c1, c2, c3 = st.columns(3)
        c1.metric("ยอดตั้งต้น (จำไว้)", f"{m['original']:,.0f}")
        c2.metric("Verified แล้ว", f"{m['verified']:,.0f}")
        c3.metric("คงเหลือ", f"{m['remaining']:,.0f}")
        st.dataframe(m["table"], use_container_width=True, hide_index=True)
        st.caption(f"เทียบกับ RP01 ที่ Import ล่าสุด {fmt_stamp(_pp_stamp)} · "
                   "ไม่พบใน RP01 = Verified เฉพาะเมื่อ RP01 ล่าสุดมีวันต้นทาง/ปลายทางนั้นอยู่ · "
                   "ถ้าไม่มี ระบบนับเป็นยังค้างและขึ้น 'ยืนยันไม่ได้'")

# ------------- สรุปแบบกระชับ: พื้นที่จัดเก็บ / PMA TYP / Supplier พิเศษ -------------
# Supplier special categories
stamp_vendors = {"70979","21189","2055418"}
card_vendors = {"592","3751","3924","12457","12790","12810","12922","12990","13725","17157",
"21265","21541","21653","21738","70082","70335","70341","70585","70605","70609","70757","71007","71316","71338","71573","71758",
"72204","72215","73204","73208","1101530","FS","73005","1102038","2052496","2053616",}
coins_vendors = {"21265","21541","21653","21738","40334","40352","40678","41068",}

def num(value):
    return f"{value:,.0f}"

def sum_card(title, badge, heads, widths, rows, color="blue", empty="ไม่มีข้อมูล", total=None):
    th = "".join(f'<th style="width:{w}">{h}</th>' for h, w in zip(heads, widths))
    def tr(cells, cls=""):
        return f'<tr class="{cls}">' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
    body = "".join(tr(r) for r in rows) or f'<tr><td colspan="{len(heads)}">{empty}</td></tr>'
    if total and rows:
        body += tr(total, "sum")
    badge_html = f'<span class="sc-badge">{badge}</span>' if badge else ""
    return (f'<div class="sc"><div class="sc-head {color}"><span>{title}</span>{badge_html}</div>'
            f'<div class="sc-body"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div></div>')

area_card = sum_card(
    f"📊 DCSBx / DCSB · {fmt_date(selected_date)}", f"รวม {num(total_pallets)} พาเลท",
    ["ประเภท", "Item", "Pallets", "PO", "%"], ["32%", "17%", "17%", "17%", "17%"],
    [[name, num(unique_item_count(f)), num(pallet_sum(f)), num(unique_po_count(f)), f"{share(f):.1f}%"]
     for name, f in (("DCSBx (ASRS_ITEM)", dcsbx_df), ("DCSB (Normal)", dcsb_df))])

# PMA TYP
pma_col = find_col(df, ["PMA"], contains=["pma"])
pma_rows, pma_total, pma_badge = [], None, ""
pma_empty = "ไม่พบคอลัมน์ PMA ในไฟล์ RP01" if pma_col is None else "ไม่มีข้อมูล"
if pma_col is not None:
    pma_view = df[[pma_col, "_PALLETS"]].copy()
    pma_view["PMA"] = pd.to_numeric(pma_view[pma_col], errors="coerce")
    pma_view = pma_view.dropna(subset=["PMA"])
    pma_view["PMA"] = pma_view["PMA"].astype(int)
    pma_view["PMA TYP"] = pma_view["PMA"].map(PMA_TYPE_MAP).fillna("ไม่พบประเภท")
    pma_summary = (pma_view.groupby("PMA TYP", as_index=False)
                   .agg(count=("PMA", "nunique"), pallets=("_PALLETS", "sum"))
                   .sort_values("pallets", ascending=False))
    pma_sum = float(pma_view["_PALLETS"].sum())
    pma_count = int(pma_view["PMA"].nunique())
    pma_rows = [[html.escape(str(name)), num(count), num(qty), f"{qty / pma_sum * 100 if pma_sum else 0:.1f}%"]
                for name, count, qty in pma_summary[["PMA TYP", "count", "pallets"]].itertuples(index=False)]
    pma_total = ["รวม", num(pma_count), num(pma_sum), "100%" if pma_sum else "0%"]
    pma_badge = f"{num(pma_count)} PMA · {num(len(pma_summary))} ประเภท"
pma_card = sum_card("📦 Pallets ตาม PMA TYP", pma_badge, ["PMA TYP", "PMA", "Pallets", "%"],
                    ["40%", "16%", "24%", "20%"], pma_rows, "cyan", pma_empty, pma_total)

# STAMP / CARD / COINS
def supplier_type(v):
    if v in stamp_vendors: return "STAMP"
    if v in card_vendors: return "CARD"
    if v in coins_vendors: return "COINS"
    return ""

sp_rows, sp_badge = [], ""
sp_empty = "ไม่พบคอลัมน์ Vendor ID ใน RP01"
if vendor_id_col:
    sp_empty = "ไม่พบ Supplier พิเศษตามตัวกรองหรือวันที่ที่เลือก"
    special = df.copy()
    special["_VENDOR_ID"] = clean_po(special[vendor_id_col])
    special["Status"] = special["_VENDOR_ID"].map(supplier_type)
    special = special[special["Status"] != ""]
    if status_filter != "ทั้งหมด":
        special = special[special["Status"] == status_filter]
    special = special.drop_duplicates(subset=["_PO"])
    name_col = vendor_name_col or vendor_id_col
    for _, r in special.iterrows():
        sp_rows.append([
            f'<b>{html.escape(str(r["_VENDOR_ID"]))}</b><small>{html.escape(str(r[name_col]))}</small>',
            html.escape(str(r["_PO"])), num(r["_PALLETS"]), num(r["_UOM"]), r["Status"]])
    if sp_rows:
        sp_badge = f'{num(len(sp_rows))} รายการ · {num(special["_PALLETS"].sum())} พาเลท'
sp_card = sum_card("🏷️ STAMP · CARD · COINS", sp_badge, ["Vendor", "P/O", "Pallets", "UOM", "Status"],
                   ["42%", "21%", "12%", "11%", "14%"], sp_rows, "blue", sp_empty)

st.markdown(
    "<style>"
    ".sc{background:#fff;border:1px solid #c6d0f1;border-radius:12px;overflow:hidden;box-shadow:0 4px 12px rgba(52,70,150,.12)}"
    ".sc-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px;padding:7px 12px;"
    "color:#fff;font-weight:800;font-size:16px;background:linear-gradient(90deg,#2d36c4,#5b6cff)}"
    ".sc-head.cyan{background:linear-gradient(90deg,#078acb,#08b5e9)}"
    ".sc-badge{background:#fff;color:#1f2b5c;border-radius:20px;padding:1px 12px;font-size:14px}"
    ".sc-body{max-height:388px;overflow:auto}"
    ".sc table{width:100%;margin:0;border-collapse:collapse;table-layout:fixed;font-size:17px;color:#10234b}"
    ".sc th,.sc td{border:0;border-top:1px solid #e8ecf7;padding:4px 6px;text-align:center;overflow:hidden;text-overflow:ellipsis}"
    ".sc th{position:sticky;top:0;background:#f0f3fa;font-weight:800}"
    ".sc th:first-child,.sc td:first-child{text-align:left;padding-left:12px}"
    ".sc small{display:block;font-size:14px;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
    ".sc tr.sum td{font-weight:800;background:#eef2ff}"
    ".sc-two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(480px,100%),1fr));gap:12px;margin:12px 0;align-items:start}"
    "</style>"
    f'{area_card}<div class="sc-two">{pma_card}{sp_card}</div>',
    unsafe_allow_html=True)

# Ti / Hi validation
with menu[4]:
    if ti_col and hi_col:
        ti_num, hi_num = to_num(df[ti_col]), to_num(df[hi_col])
        alert = df.loc[(ti_num == 1) & (hi_num == 1)].copy()
        display_cols = [c for c in [vendor_id_col, po_col, item_col, ti_col, hi_col] if c]
        if alert.empty:
            st.success("ไม่พบรายการที่ Ti = 1 และ Hi = 1 พร้อมกัน")
        else:
            st.warning(f"พบ {len(alert):,} รายการที่ Ti = 1 และ Hi = 1")
            st.dataframe(alert[display_cols], use_container_width=True, hide_index=True)
    else:
        st.info("ไม่พบคอลัมน์ Ti และ/หรือ Hi ใน RP01")
with menu[5]:
    # Window time comes from the RP01 time/slot column (per vendor), split by shift.
    # Night 00:00-05:00 | Morning = the rest
    if vendor_id_col and shift_time_col:
        wt = df[[vendor_id_col, "_TIME_MINUTES"]].copy()
        wt["Vendor ID"] = clean_po(wt[vendor_id_col])
        wt = wt[(wt["Vendor ID"] != "") & wt["_TIME_MINUTES"].notna()]
        if wt.empty:
            st.info("ไม่พบเวลา Window ใน RP01 ของวันที่เลือก")
        else:
            wt["_ORDER"] = wt["_TIME_MINUTES"].map(night_first_order)
            first = wt.sort_values("_ORDER").groupby("Vendor ID", as_index=False).first()
            last = wt.sort_values("_ORDER").groupby("Vendor ID", as_index=False).last()
            win = first[["Vendor ID", "_TIME_MINUTES", "_ORDER"]].rename(columns={"_TIME_MINUTES": "_FIRST"})
            win["_LAST"] = last["_TIME_MINUTES"].values
            if vendor_name_col:
                names = (df.assign(**{"Vendor ID": clean_po(df[vendor_id_col])})
                         .drop_duplicates("Vendor ID").set_index("Vendor ID")[vendor_name_col].astype(str))
                win["Vendor Name"] = win["Vendor ID"].map(names).fillna("")
            else:
                win["Vendor Name"] = ""
            win["Window Time (RP01)"] = win["_FIRST"].map(minutes_to_hms)
            win["ถึงเวลา"] = win["_LAST"].map(minutes_to_hms)
            win["กะ"] = win["_FIRST"].map(shift_label)
            win = win.sort_values("_ORDER")
            shift_pick = st.selectbox("แสดงกะ", ["ทั้งหมด", "🌙 กะดึก", "☀️ กะเช้า"], key="wt_shift")
            if shift_pick != "ทั้งหมด":
                win = win[win["กะ"] == shift_pick]
            st.dataframe(
                win[["Vendor ID", "Vendor Name", "Window Time (RP01)", "ถึงเวลา", "กะ"]],
                use_container_width=True, hide_index=True
            )
            st.caption("กะดึก 17:00-05:00 | กะเช้า 05:00-17:00 · เวลาอ้างอิงจากคอลัมน์ Time/Slot ใน RP01")
    else:
        st.info("ไม่พบคอลัมน์ Vendor หรือเวลา/Slot ใน RP01")
    st.markdown("**ตั้งค่า Manual (สำรองกรณี RP01 ไม่มีเวลา)**")
    with st.form("manual_window_form", clear_on_submit=False):
        new_v_id = st.text_input("รหัส Supplier ID")
        new_v_name = st.text_input("ชื่อ Supplier")
        new_w_time = st.text_input("กำหนด Window Time (เช่น 09:00:00)", value="00:00:00")
        submitted = st.form_submit_button("บันทึก / อัปเดตข้อมูล", use_container_width=True)
    if submitted:
        if not new_v_id.strip():
            st.warning("กรุณากรอกรหัส Supplier ID")
        else:
            with ENGINE.begin() as con:
                con.execute(
                    text("""
                    INSERT INTO vendor_window_time (vendor_id, vendor_name, window_time, updated_at)
                    VALUES (:v, :n, :w, :u)
                    ON CONFLICT(vendor_id) DO UPDATE SET
                        vendor_name = excluded.vendor_name,
                        window_time = excluded.window_time,
                        updated_at = excluded.updated_at
                    """),
                    {"v": new_v_id.strip(), "n": new_v_name.strip(), "w": new_w_time.strip(), "u": now_iso()},
                )
            st.success(f"บันทึก Window Time สำหรับรหัส {new_v_id} เรียบร้อยแล้ว")
            st.rerun()
