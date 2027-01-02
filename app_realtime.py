import streamlit as st
import pandas as pd
import datetime as dt
from sqlalchemy import create_engine, text
import io
import base64
import os
import re
import html
import hashlib
import hmac
import pickle
import threading
import time
import secrets
from collections import Counter
import streamlit.components.v1 as components
from PIL import Image

# =========================================================
# DATA ENTRY (DCSB) | Receiving Forecast Dashboard
# =========================================================
# ไอคอนแท็บเว็บ (โลโก้รุ่นย่อ PNG 128x128)
FAVICON_B64 = (
    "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"
)

st.set_page_config(
    page_title="รายงานประมาณการรับสินค้า | DATA ENTRY (DCSB)",
    page_icon=Image.open(io.BytesIO(base64.b64decode(FAVICON_B64))),
    layout="wide",
    initial_sidebar_state="expanded",
)

RP01_PATH = "latest_uploaded_rp01.xlsx"
DB_PATH = os.environ.get("DCSB_DB_PATH", "receiving_dashboard.db")  # local fallback only
# ซ่อนแถบด้านข้างเฉพาะตอนพิมพ์หรือบันทึก PDF
st.html("""<style>
@media print {
  [data-testid="stSidebar"],
  [data-testid="stSidebarCollapsedControl"],
  [data-testid="stSidebarCollapseButton"],
  [data-testid="collapsedControl"],
  [data-testid="stHeader"],
  [data-testid="stToolbar"],
  button, .stDownloadButton {
    display:none !important;
  }
  [data-testid="stAppViewContainer"],
  [data-testid="stMain"],
  .stApp {
    width:100% !important;
    min-width:0 !important;
    height:auto !important;
    overflow:visible !important;
    margin:0 !important;
    background:#fff !important;
  }
  [data-testid="stMain"] { flex:1 1 100% !important; }
  [data-testid="stMainBlockContainer"], .block-container {
    width:100% !important;
    max-width:none !important;
    padding:0 !important;
    margin:0 !important;
  }
}
</style>""")

# Column skeleton used for a day that has never been imported (every number = 0)
DEFAULT_COLS = ["Delivery Date", "Vendor", "Vendor Name", "Item Name", "P/O", "UOM Qty",
                "Pallets Qty", "ASRS_ITEM", "Ti", "Hi", "Window Time", "PMA"]

# PMA TYP lookup from the supplied "TYP PMA" workbook
PMA_TYPE_MAP = {1: 'Fresh RTE Food', 2: 'Fresh RTE Food', 3: 'Fresh RTE Food', 5: 'Counter Drink', 6: 'Fresh RTE Food', 7: 'Fresh RTE Food', 8: 'Fresh RTE Food', 10: 'Package Bev.', 11: 'Package Bev.', 12: 'Non Food', 14: 'Non Food', 16: 'Fresh RTE Food', 18: 'Non Food', 19: 'Fresh RTE Food', 20: 'Fresh RTE Food', 21: 'Fresh RTE Food', 22: 'Fresh RTE Food', 23: 'Fresh RTE Food', 24: 'Fresh RTE Food', 25: 'Fresh RTE Food', 27: 'Non Food', 28: 'Non Food', 29: 'Package Bev.', 32: 'Process Food', 33: 'Process Food', 34: 'Process Food', 35: 'Non Food', 36: 'Fresh RTE Food', 38: 'Package Bev.', 39: 'Non Food', 40: 'Process Food', 41: 'Process Food', 42: 'Package Bev.', 43: 'Non Food', 44: 'Package Bev.', 45: 'Package Bev.', 46: 'Non Food', 49: 'Package Bev.', 50: 'Non Food', 51: 'Non Food', 52: 'Non Food', 53: 'Non Food', 54: 'Non Food', 55: 'Non Food', 56: 'Non Food', 58: 'Non Food', 59: 'Non Food', 60: 'Fresh RTE Food', 61: 'Fresh RTE Food', 63: 'Process Food', 64: 'Non Food', 66: 'Non Food', 68: 'Non Food', 69: 'Non Food', 70: 'Non Food', 71: 'Non Food', 72: 'Non Food', 74: 'Non Food', 78: 'Fresh RTE Food', 80: 'Fresh RTE Food', 82: 'Fresh RTE Food', 83: 'Fresh RTE Food', 85: 'Fresh RTE Food', 86: 'Non Food', 30: 'Counter Drink', 31: 'Counter Drink', 75: 'Counter Drink', 76: 'Counter Drink', 62: 'Counter Drink', 79: 'Counter Drink', 87: 'Counter Drink', 95: 'Counter Drink', 73: 'Counter Drink'}

# ------------------------- Logo ---------------------------
# โลโก้โปรแกรม: แท่งกราฟประมาณการ + ลูกศรแนวโน้ม บนพาเลท (พื้นขาว)
def app_logo(size, uid):
    """คืนค่า SVG โลโก้ · uid ต้องไม่ซ้ำกันในหน้าเดียวกัน (ใช้ตั้งชื่อไล่สี)"""
    def grad(key, c1, c2):
        return (f'<linearGradient id="lg-{uid}-{key}" x1="0" y1="0" x2="0.6" y2="1">'
                f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
    bars = "".join(
        f'<rect x="{x}" y="{y}" width="11" height="{47 - y}" rx="2" fill="url(#lg-{uid}-{k})"/>'
        f'<path d="M{x + 8} {y}h1q2 0 2 2v{43 - y}q0 2-2 2h-1z" fill="#000" opacity=".14"/>'
        for x, y, k in ((11, 36, "b1"), (26.5, 31, "b2"), (42, 25, "b3")))
    trend = "M11 28l12-9 8 5 18-13M41.5 10.5l8.5-.5.5 8.5"
    line = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#fff" stroke="#ea580c" stroke-width="1.4"/>'
                   for x, y in ((11, 28), (23, 19), (31, 24)))
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 64 64" role="img" aria-label="โลโก้ประมาณการรับสินค้า" '
            'style="display:block;flex:none;border-radius:23%;box-shadow:0 6px 18px rgba(11,31,102,.26)">'
            f'<defs>{grad("bg", "#ffffff", "#e6ecff")}{grad("b1", "#7dd3fc", "#0ea5e9")}{grad("b2", "#3b82f6", "#1d4ed8")}'
            f'{grad("b3", "#1e40af", "#0b1f66")}{grad("ar", "#fbbf24", "#ea580c")}</defs>'
            f'<rect width="64" height="64" rx="15" fill="url(#lg-{uid}-bg)"/>{bars}'
            f'<path d="{trend}" stroke="#fff" stroke-width="7" {line}/>'
            f'<path d="{trend}" stroke="url(#lg-{uid}-ar)" stroke-width="3.8" {line}/>{dots}'
            '<path d="M9 49h46v4H9zM9 53h8v3.5H9zM28 53h8v3.5h-8zM47 53h8v3.5h-8zM8 56.5h48V59H8z" fill="#0b1f66"/></svg>')

# ------------------------- Icons --------------------------
# Line icons from Lucide (https://lucide.dev), ISC License
ICON_PATHS = {
    'folder': '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z" /> <path d="M12 10v6" /> <path d="m9 13 3-3 3 3" />',
    'cal': '<path d="M8 2v3" /> <path d="M16 2v3" /> <rect x="3" y="3" width="18" height="18" rx="2" /> <path d="M3 9h18" /> <path d="M8 13h.01" /> <path d="M12 13h.01" /> <path d="M16 13h.01" /> <path d="M8 17h.01" /> <path d="M12 17h.01" /> <path d="M16 17h.01" />',
    'filter': '<path d="M10 5H3" /> <path d="M12 19H3" /> <path d="M14 3v4" /> <path d="M16 17v4" /> <path d="M21 12h-9" /> <path d="M21 19h-5" /> <path d="M21 5h-7" /> <path d="M8 10v4" /> <path d="M8 12H3" />',
    'truck': '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2" /> <path d="M15 18H9" /> <path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14" /> <circle cx="17" cy="18" r="2" /> <circle cx="7" cy="18" r="2" />',
    'check': '<rect width="8" height="4" x="8" y="2" rx="1" ry="1" /> <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /> <path d="m9 14 2 2 4-4" />',
    'clock': '<circle cx="12" cy="12" r="10" /> <path d="M12 6v6l4 2" />',
    'shield': '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z" /> <path d="m9 12 2 2 4-4" />',
    'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /> <path d="M16 3.128a4 4 0 0 1 0 7.744" /> <path d="M22 21v-2a4 4 0 0 0-3-3.87" /> <circle cx="9" cy="7" r="4" />',
    'box': '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z" /> <path d="M12 22V12" /> <polyline points="3.29 7 12 12 20.71 7" /> <path d="m7.5 4.27 9 5.15" />',
    'layers': '<path d="M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z" /> <path d="M2 12a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 12" /> <path d="M2 17a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 17" />',
    'pallet': '<path d="M2.97 12.92A2 2 0 0 0 2 14.63v3.24a2 2 0 0 0 .97 1.71l3 1.8a2 2 0 0 0 2.06 0L12 19v-5.5l-5-3z" /> <path d="m7 16.5-4.74-2.85" /> <path d="m7 16.5 5-3" /> <path d="M7 16.5v5.17" /> <path d="M12 13.5V19l3.97 2.38a2 2 0 0 0 2.06 0l3-1.8a2 2 0 0 0 .97-1.71v-3.24a2 2 0 0 0-.97-1.71L17 10.5z" /> <path d="m17 16.5-5-3" /> <path d="m17 16.5 4.74-2.85" /> <path d="M17 16.5v5.17" /> <path d="M7.97 4.42A2 2 0 0 0 7 6.13v4.37l5 3 5-3V6.13a2 2 0 0 0-.97-1.71l-3-1.8a2 2 0 0 0-2.06 0z" /> <path d="M12 8 7.26 5.15" /> <path d="m12 8 4.74-2.85" /> <path d="M12 13.5V8" />',
    'list': '<rect width="8" height="4" x="8" y="2" rx="1" ry="1" /> <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /> <path d="M12 11h4" /> <path d="M12 16h4" /> <path d="M8 11h.01" /> <path d="M8 16h.01" />',
    'moon': '<path d="M18 5h4" /> <path d="M20 3v4" /> <path d="M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401" />',
    'sun': '<circle cx="12" cy="12" r="4" /> <path d="M12 2v2" /> <path d="M12 20v2" /> <path d="m4.93 4.93 1.41 1.41" /> <path d="m17.66 17.66 1.41 1.41" /> <path d="M2 12h2" /> <path d="M20 12h2" /> <path d="m6.34 17.66-1.41 1.41" /> <path d="m19.07 4.93-1.41 1.41" />',
    'report': '<rect width="8" height="4" x="8" y="2" rx="1" ry="1" /> <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /> <path d="M12 11h4" /> <path d="M12 16h4" /> <path d="M8 11h.01" /> <path d="M8 16h.01" />',
    'chart': '<path d="M3 3v16a2 2 0 0 0 2 2h16" /> <path d="M18 17V9" /> <path d="M13 17V5" /> <path d="M8 17v-3" />',
    'tag': '<path d="M13.172 2a2 2 0 0 1 1.414.586l6.71 6.71a2.4 2.4 0 0 1 0 3.408l-4.592 4.592a2.4 2.4 0 0 1-3.408 0l-6.71-6.71A2 2 0 0 1 6 9.172V3a1 1 0 0 1 1-1z" /> <path d="M2 7v6.172a2 2 0 0 0 .586 1.414l6.71 6.71a2.4 2.4 0 0 0 3.191.193" /> <circle cx="10.5" cy="6.5" r=".5" fill="currentColor" />',
    'alert': '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3" /> <path d="M12 9v4" /> <path d="M12 17h.01" />',
    'out': '<path d="m18 9-6-6-6 6" /> <path d="M12 3v14" /> <path d="M5 21h14" />',
    'in': '<path d="M12 17V3" /> <path d="m6 11 6 6 6-6" /> <path d="M19 21H5" />',
    'star': '<path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 2.12 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z" />',
}

def svg_icon(name, size=18):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="vertical-align:-0.18em;flex:none">{ICON_PATHS[name]}</svg>')

def bare_icon(name, c1, c2, size=32):
    """ไอคอนเส้นไล่สี ไม่มีกรอบวงกลม (ใช้กับการ์ด KPI) · userSpaceOnUse เพื่อให้เส้นตรงแนวนอน/แนวตั้งยังมีสี"""
    gid = f"kg-{name}"
    return (f'<span style="display:block;width:{size}px;height:{size}px;margin:0 auto 4px">'
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="url(#{gid})" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="2" y1="2" x2="22" y2="22">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'{ICON_PATHS[name]}</svg></span>')

def grad_icon(name, c1, c2, size=18):
    """ไอคอนเส้นไล่สีแบบ inline (ไม่มีวงกลม)"""
    gid = f"kg-{name}"
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="url(#{gid})" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none">'
            f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="2" y1="2" x2="22" y2="22">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'{ICON_PATHS[name]}</svg>')

def pct_ring(pct, key, c1, c2, size=58):
    """วงกลมแสดงเปอร์เซ็นต์ (ไล่สี)"""
    dash = round(max(0.0, min(100.0, pct)) * 1.382, 1)
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 58 58" role="img" aria-label="{pct:.1f}%" style="flex:none">'
            f'<defs><linearGradient id="kr-{key}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<circle cx="29" cy="29" r="22" fill="none" stroke="#1b2757" stroke-opacity=".12" stroke-width="6"/>'
            f'<circle cx="29" cy="29" r="22" fill="none" stroke="url(#kr-{key})" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{dash} 138.2" transform="rotate(-90 29 29)"/>'
            f'<text x="29" y="33" text-anchor="middle" font-size="12" font-weight="700" fill="#071d4a">{pct:.1f}%</text></svg>')

def shift_card(key, name, time_range, pallets, po, pct, c1, c2, icon):
    return (f'<div class="kpi shift {key}"><div class="shift-tx">'
            f'<div class="shift-lbl">{grad_icon(icon, c1, c2, 20)} {name}</div>'
            f'<div class="kpi-value">{pallets:,.0f}</div>'
            f'<div class="shift-sub">{po:,} PO · {time_range}</div></div>'
            f'{pct_ring(pct, key, c1, c2)}</div>')

SHIFT_CSS = ("<style>.kpi.shift{flex-direction:row;align-items:center;justify-content:space-between;gap:6px;text-align:left;"
             "padding:8px 12px;position:relative;overflow:hidden}"
             ".kpi.shift::before{content:'';position:absolute;left:0;right:0;top:0;height:5px}"
             ".kpi.shift.shift-night::before{background:linear-gradient(90deg,#6366f1,#a855f7)}"
             ".kpi.shift.shift-morning::before{background:linear-gradient(90deg,#f59e0b,#ea580c)}"
             ".kpi.shift .shift-tx{flex:1;min-width:0;padding-top:4px}"
             ".kpi.shift .shift-lbl{display:flex;align-items:center;gap:6px;font-size:15px;font-weight:700;color:#23416c}"
             ".kpi:not(.shift) .kpi-value{font-size:clamp(20px,1.7vw,27px)}.kpi:not(.shift) .kpi-label{font-size:13px}.kpi:not(.shift) .kpi-note{font-size:11px}.kpi.shift .kpi-value{font-size:clamp(28px,2.4vw,38px);line-height:1.2}"
             ".kpi.shift.net::before{background:linear-gradient(90deg,#10b981,#84cc16)}"
             ".kpi.shift.net{text-align:center}.kpi.shift.net .shift-lbl{justify-content:center}.kpi.shift.net .kpi-value{text-align:center}"
             ".kpi.shift.net .kpi-value{font-size:clamp(34px,3vw,46px)}"
             ".net-bar{display:flex;height:10px;border-radius:5px;overflow:hidden;background:#e2e8f0;margin:6px 0 4px}.net-bar span{display:block;height:100%}"
             ".net-leg{display:flex;justify-content:space-between;font-size:12px !important}"
             ".kpi.shift:not(.net) .kpi-value{font-size:clamp(24px,2vw,32px)}"
             ".kpi.shift .shift-sub{font-size:13px;font-weight:600;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}</style>")

def net_card(total, night_pct, morning_pct):
    return (f'<div class="kpi shift net" title="ยอดเต็ม (ยังไม่หักงานเลื่อน)"><div class="shift-tx" style="width:100%">'
            f'<div class="shift-lbl">{grad_icon("pallet", "#10b981", "#84cc16", 24)} Net Pallets</div>'
            f'<div class="kpi-value">{total:,.0f}</div>'
            f'<div class="net-bar"><span style="width:{night_pct:.1f}%;background:linear-gradient(90deg,#6366f1,#a855f7)"></span>'
            f'<span style="width:{morning_pct:.1f}%;background:linear-gradient(90deg,#f59e0b,#ea580c)"></span></div>'
            f'<div class="shift-sub net-leg"><span>Night {night_pct:.1f}%</span><span>Morning {morning_pct:.1f}%</span></div>'
            f'</div></div>')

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
section[data-testid="stSidebar"] input::placeholder { color:#6b7aa6 !important; -webkit-text-fill-color:#6b7aa6 !important; }
section[data-testid="stSidebar"] [data-baseweb="input"],
section[data-testid="stSidebar"] [data-baseweb="base-input"],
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
.small-muted {color:#64748b;font-size:12px;}
div[data-testid="stMetric"] {background:#fff;border:1px solid #c8dcf4;border-radius:12px;padding:10px 13px;box-shadow:0 3px 9px #174b8515;}
div[data-testid="stMetric"] label {font-weight:700;color:#28456e!important;}div[data-testid="stMetricValue"] {font-weight:800;color:#08275b;}
.stButton button,.stDownloadButton button {border-radius:10px!important;font-weight:700!important;min-height:42px;}
div[data-testid="stDataFrame"] {border:1px solid #c4d9f1;border-radius:9px;overflow:hidden;}
hr {border-color:#c7ddf5;}
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; text-align:center; }
  border-bottom:1px solid #c4d9f1; }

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
        return "กะดึก"
    return "กะเช้า"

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
    # RP01 files can have different title rows. Detect the row containing the
    # actual table headings instead of assuming a fixed Excel row.
    probe = pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet, header=None, nrows=20)
    header_row = 3
    for idx, row in probe.iterrows():
        labels = {re.sub(r"[^a-z0-9ก-๙]+", "", str(v).strip().casefold())
                  for v in row.tolist() if pd.notna(v)}
        has_vendor = any("vendor" in label or "supplier" in label for label in labels)
        has_item = any("item" in label for label in labels)
        has_po = any(label in {"po", "p/o"} or "purchaseorder" in label for label in labels)
        if has_vendor and has_item and has_po:
            header_row = int(idx)
            break
    data = pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet, header=header_row,
                         keep_default_na=False, na_values=[""])
    data = data.dropna(how="all")
    item = find_col(data, ["Item Code", "Item", "Item Name", "ASRS_ITEM"],
                    contains=["itemcode", "itemname", "asrsitem", "item"])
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

def init_move_db():
    """ตารางงานเลื่อน: 1 รายการ = ย้ายยอดจากวันหนึ่งไปอีกวัน (ย้ายข้อมูลเก่ามาให้ครั้งเดียว)"""
    with ENGINE.begin() as con:
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS postpone_move (
            from_date TEXT NOT NULL,
            to_date TEXT NOT NULL,
            pallets DOUBLE PRECISION NOT NULL,
            note TEXT DEFAULT '',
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

def init_postpone_po_db():
    """เก็บยอดงานเลื่อนราย PO แยกจากยอดรายวัน เพื่อไม่ให้ยอดเดิมถูกลบเมื่อเปลี่ยนวัน"""
    with ENGINE.begin() as con:
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS postpone_po (
            from_date TEXT NOT NULL,
            to_date TEXT NOT NULL,
            po TEXT NOT NULL,
            pallets DOUBLE PRECISION NOT NULL DEFAULT 0,
            note TEXT DEFAULT '',
            updated_at TEXT NOT NULL,
            PRIMARY KEY (from_date, to_date, po)
        )
        """))
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS postpone_forecast (
            from_date TEXT NOT NULL,
            to_date TEXT NOT NULL,
            original_pallets DOUBLE PRECISION NOT NULL,
            remaining_pallets DOUBLE PRECISION NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (from_date, to_date)
        )
        """))

def save_forecast_adjustment(from_date, to_date, original, remaining):
    with ENGINE.begin() as con:
        con.execute(text("""
        INSERT INTO postpone_forecast(from_date,to_date,original_pallets,remaining_pallets,updated_at)
        VALUES(:f,:t,:o,:r,:u)
        ON CONFLICT(from_date,to_date) DO UPDATE SET
          original_pallets=excluded.original_pallets,
          remaining_pallets=excluded.remaining_pallets,
          updated_at=excluded.updated_at
        """), {"f": str(from_date), "t": str(to_date), "o": float(original),
                "r": float(remaining), "u": now_iso()})

def get_forecast_remaining(to_date):
    with ENGINE.connect() as con:
        row = con.execute(text(
            "SELECT remaining_pallets FROM postpone_forecast WHERE to_date=:t ORDER BY updated_at DESC"
        ), {"t": str(to_date)}).fetchone()
    return float(row[0]) if row else None

def save_postpone_po(from_date, to_date, po, pallets, note=""):
    with ENGINE.begin() as con:
        con.execute(text("""
        INSERT INTO postpone_po(from_date,to_date,po,pallets,note,updated_at)
        VALUES(:f,:t,:po,:p,:n,:u)
        ON CONFLICT(from_date,to_date,po) DO UPDATE SET
          pallets=excluded.pallets, note=excluded.note, updated_at=excluded.updated_at
        """), {"f": str(from_date), "t": str(to_date), "po": po,
                "p": float(pallets), "n": note, "u": now_iso()})

def list_postpone_po(from_date=None, to_date=None):
    sql = "SELECT from_date,to_date,po,pallets,note FROM postpone_po WHERE 1=1"
    params = {}
    if from_date:
        sql += " AND from_date=:f"; params["f"] = str(from_date)
    if to_date:
        sql += " AND to_date=:t"; params["t"] = str(to_date)
    with ENGINE.connect() as con:
        rows = con.execute(text(sql + " ORDER BY po"), params).fetchall()
    return [{"from_date": r[0], "to_date": r[1], "po": r[2],
             "pallets": float(r[3]), "note": r[4] or ""} for r in rows]

def save_move(from_date, to_date, pallets, note):
    """บันทึกซ้ำคู่วันเดิม = แก้ไขยอด (ไม่บวกซ้ำ)"""
    with ENGINE.begin() as con:
        con.execute(text("""
        INSERT INTO postpone_move(from_date,to_date,pallets,note,updated_at)
        VALUES(:f,:t,:p,:n,:u)
        ON CONFLICT(from_date,to_date) DO UPDATE SET
          pallets=excluded.pallets, note=excluded.note, updated_at=excluded.updated_at
        """), {"f": from_date, "t": to_date, "p": float(pallets), "n": note, "u": now_iso()})

def delete_move(from_date, to_date):
    with ENGINE.begin() as con:
        con.execute(text("DELETE FROM postpone_move WHERE from_date=:f AND to_date=:t"),
                    {"f": from_date, "t": to_date})

def list_moves():
    with ENGINE.connect() as con:
        rows = con.execute(text(
            "SELECT from_date,to_date,pallets,note FROM postpone_move ORDER BY to_date,from_date")).fetchall()
    return [{"from": r[0], "to": r[1], "pallets": float(r[2]), "note": r[3] or ""} for r in rows]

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

# ---------- การ์ดตารางสรุป (สไตล์เดียวกับ "Pallets ตาม PMA TYP") ใช้ร่วมกันทั้งหน้าประมาณการรับและ STK ----------
SC_CSS = (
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
    "</style>"
)

def num(value):
    return f"{value:,.0f}"

def sum_card(title, badge, heads, widths, rows, color="blue", empty="ไม่มีข้อมูล", total=None):
    th = "".join(f'<th style="width:{w}">{h}</th>' for h, w in zip(heads, widths))
    def tr(cells, cls=""):
        return f'<tr class="{cls}">' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
    body = "".join(tr(*r) if isinstance(r, tuple) else tr(r) for r in rows) or f'<tr><td colspan="{len(heads)}">{empty}</td></tr>'
    if total and rows:
        body += tr(total, "sum")
    badge_html = f'<span class="sc-badge">{badge}</span>' if badge else ""
    return (f'<div class="sc"><div class="sc-head {color}"><span>{title}</span>{badge_html}</div>'
            f'<div class="sc-body"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div></div>')


def save_rp01_snapshots(raw_df):
    """Split RP01 by Delivery Date and store every day in the database (re-import overwrites that day)."""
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


# ------------------- STK: จำข้อมูลรายวัน + ไฮไลต์ข้อมูลใหม่ -------------------
def init_stk_db():
    with ENGINE.begin() as con:
        # รายการ Item Code ที่ผู้ใช้วางไว้ ของแต่ละวัน/แต่ละหน้า (Break.1 / Break.2)
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS stk_saved (
            report_date TEXT NOT NULL,
            mode_key TEXT NOT NULL,
            input_text TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL,
            PRIMARY KEY (report_date, mode_key)
        )
        """))
        # แถวผลลัพธ์ที่เคยเห็นแล้ว: acked = 0 คือ "ข้อมูลใหม่" ที่ยังไม่กดรับทราบ
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS stk_rows (
            report_date TEXT NOT NULL,
            mode_key TEXT NOT NULL,
            row_key TEXT NOT NULL,
            item_key TEXT NOT NULL,
            acked INTEGER NOT NULL DEFAULT 1,
            first_seen TEXT NOT NULL,
            PRIMARY KEY (report_date, mode_key, row_key)
        )
        """))
        # เวอร์ชัน RP01 (เวลา Import) ที่ประมวลผลไฮไลต์ล่าสุด ของแต่ละวัน/แต่ละ Break
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS stk_state (
            report_date TEXT NOT NULL,
            mode_key TEXT NOT NULL,
            snap_version TEXT NOT NULL DEFAULT '',
            PRIMARY KEY (report_date, mode_key)
        )
        """))

def stk_items_from_excel(file_bytes, multi, file_name=""):
    """อ่านรายการ Item จากไฟล์ Excel ที่นำเข้าในหน้า STK (ไม่ใช้หัวตาราง อ่านตามตำแหน่งคอลัมน์/บรรทัด)
    Break.1 : Item = คอลัมน์ B ตั้งแต่บรรทัดที่ 3          -> จำนวน STK = 1 ต่อ Item
    Break.2 : Item = คอลัมน์ C, จำนวน = คอลัมน์ J ตั้งแต่บรรทัดที่ 6
    คืนค่า [(item, qty)] (Item ที่เป็นตัวเลขไม่ครบ 7 หลักจะเติม 0 ด้านหน้าตามเดิมตอนค้นหา)"""
    # .xlsb (Excel Binary) ต้องอ่านด้วย pyxlsb · ไฟล์อื่นให้ pandas เลือกเอง
    engine = "pyxlsb" if str(file_name).lower().endswith(".xlsb") else None
    raw = pd.read_excel(io.BytesIO(file_bytes), sheet_name=0, header=None, dtype=object, engine=engine)
    item_idx, first_row = (2, 5) if multi else (1, 2)   # C / B (นับจาก 0), บรรทัดที่ 6 / 3
    qty_idx = 9                                          # J
    if raw.shape[1] <= item_idx:
        return []
    out = []
    for i in range(first_row, len(raw)):
        item = raw.iat[i, item_idx]
        if pd.isna(item):
            continue
        item = str(item).strip()
        if re.fullmatch(r"\d+\.0+", item):
            item = item.split(".")[0]
        item = re.sub(r"\s+", "", item)  # 1 ช่อง = 1 Item
        if not item:
            continue
        qty = 1
        if multi and raw.shape[1] > qty_idx:
            q = pd.to_numeric(str(raw.iat[i, qty_idx]).replace(",", ""), errors="coerce")
            if pd.notna(q):
                qty = int(round(float(q)))
        out.append((item, qty))
    return out

def stk_load_input(report_date, mode_key):
    with ENGINE.connect() as con:
        row = con.execute(text("SELECT input_text FROM stk_saved WHERE report_date=:d AND mode_key=:m"),
                          {"d": str(report_date), "m": mode_key}).fetchone()
    return row[0] if row else ""

def stk_save_input(report_date, mode_key, value):
    with ENGINE.begin() as con:
        con.execute(text("""
            INSERT INTO stk_saved(report_date,mode_key,input_text,updated_at) VALUES(:d,:m,:t,:u)
            ON CONFLICT(report_date,mode_key) DO UPDATE SET
              input_text=excluded.input_text, updated_at=excluded.updated_at
        """), {"d": str(report_date), "m": mode_key, "t": value, "u": now_iso()})

def snapshot_version(report_date):
    """เวลาที่ Import RP01 ของวันนั้นล่าสุด (เปลี่ยนทุกครั้งที่ Import ใหม่)"""
    with ENGINE.connect() as con:
        row = con.execute(text("SELECT updated_at FROM daily_snapshot WHERE report_date=:d"),
                          {"d": str(report_date)}).fetchone()
    return row[0] if row else ""

def stk_sync_rows(report_date, mode_key, rows, version=""):
    """rows = [(row_key, item_key)]. คืนค่าชุด row_key ที่ต้องไฮไลต์ (ข้อมูลใหม่จากการ Import RP01 ครั้งล่าสุด)
    - Import RP01 ใหม่: ล้างไฮไลต์เก่า แล้วไฮไลต์แถวใหม่ของ Item ที่ติดตามไว้แล้ว
      (Import ใหม่อีกครั้งแล้วไม่มีแถวใหม่เพิ่ม ไฮไลต์ก็หายไป)
    - ยังเป็น RP01 ชุดเดิม: ไฮไลต์ค้างไว้เหมือนเดิม ไม่หายเมื่อรีเฟรช/สลับหน้า
    - Item ที่เพิ่งนำเข้าครั้งแรก = ข้อมูลตั้งต้น (ไม่ไฮไลต์)"""
    d = str(report_date)
    with ENGINE.begin() as con:
        existing = con.execute(text("SELECT row_key,item_key,acked FROM stk_rows WHERE report_date=:d AND mode_key=:m"),
                               {"d": d, "m": mode_key}).fetchall()
        known_rows = {r[0] for r in existing}
        known_items = {r[1] for r in existing}
        st_row = con.execute(text("SELECT snap_version FROM stk_state WHERE report_date=:d AND mode_key=:m"),
                             {"d": d, "m": mode_key}).fetchone()
        new_import = st_row is not None and st_row[0] != version
        if new_import:
            con.execute(text("UPDATE stk_rows SET acked=1 WHERE report_date=:d AND mode_key=:m AND acked=0"),
                        {"d": d, "m": mode_key})
        for row_key, item_key in rows:
            if row_key in known_rows:
                continue
            acked = 0 if (new_import and item_key in known_items) else 1
            con.execute(text("""
                INSERT INTO stk_rows(report_date,mode_key,row_key,item_key,acked,first_seen) VALUES(:d,:m,:r,:i,:a,:u)
                ON CONFLICT(report_date,mode_key,row_key) DO NOTHING
            """), {"d": d, "m": mode_key, "r": row_key, "i": item_key, "a": acked, "u": now_iso()})
        con.execute(text("""
            INSERT INTO stk_state(report_date,mode_key,snap_version) VALUES(:d,:m,:v)
            ON CONFLICT(report_date,mode_key) DO UPDATE SET snap_version=excluded.snap_version
        """), {"d": d, "m": mode_key, "v": version})
        pending = con.execute(text("SELECT row_key FROM stk_rows WHERE report_date=:d AND mode_key=:m AND acked=0"),
                              {"d": d, "m": mode_key}).fetchall()
    return {r[0] for r in pending}

# ------------------- จำสถานะหน้าจอของแต่ละ User (โหมด / วันที่ที่เลือก) -------------------
def init_ui_state_db():
    with ENGINE.begin() as con:
        con.execute(text("""
        CREATE TABLE IF NOT EXISTS app_ui_state (
            user_key TEXT NOT NULL,
            state_key TEXT NOT NULL,
            value TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL,
            PRIMARY KEY (user_key, state_key)
        )
        """))

def ui_load(user_key_value):
    try:
        with ENGINE.connect() as con:
            rows = con.execute(text("SELECT state_key,value FROM app_ui_state WHERE user_key=:u"),
                               {"u": user_key_value}).fetchall()
        return {r[0]: r[1] for r in rows}
    except Exception:
        return {}

def ui_save(user_key_value, state_key, value):
    try:
        with ENGINE.begin() as con:
            con.execute(text("""
                INSERT INTO app_ui_state(user_key,state_key,value,updated_at) VALUES(:u,:k,:v,:t)
                ON CONFLICT(user_key,state_key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
            """), {"u": user_key_value, "k": state_key, "v": value, "t": now_iso()})
    except Exception:
        pass

# ------------------- Login / User management -------------------
# Default account: created only when the user table is empty.
DEFAULT_USER = (os.getenv("DEFAULT_USER") or st.secrets.get("DEFAULT_USER", "DCSB")).strip()
DEFAULT_PASSWORD = (os.getenv("DEFAULT_PASSWORD") or st.secrets.get("DEFAULT_PASSWORD", "")).strip()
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
    st.caption(f":material/timer: ออกจากระบบอัตโนมัติถ้าไม่ใช้งานอีก {int(left // 60) + 1} นาที")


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
            if st.button(f"⌫ ลืม {_rm_name(user)}", key=f"rm_forget_{i}", use_container_width=True):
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

    st.markdown("""<style>
.stApp { background-color:#f7f9ff; background-image:radial-gradient(#c9d4f5 1.5px, transparent 1.5px); background-size:28px 28px; }
.block-container { padding-top:9vh !important; max-width:1280px !important; }
.lk-brand { display:flex; flex-direction:column; align-items:center; gap:18px; text-align:center; padding-top:40px; }
.lk-title { font-size:clamp(24px,2.5vw,34px); font-weight:800; line-height:1.35; color:#10234b; margin-top:12px; }
.lk-sub { font-size:13px; font-weight:600; letter-spacing:.16em; color:#4b5a85; }
.lk-desc { font-size:14px; color:#4b5a85; line-height:1.6; }
.lk-org { background:#fff; border:1px solid #c6d0f1; border-radius:999px; padding:4px 16px; font-weight:800; color:#2b36b8; }
.lk-line { width:4px; height:480px; margin:0 auto; border-radius:2px; background:linear-gradient(#1c3fa8,#fbbf24); }
.lk-head { font-size:30px; font-weight:800; color:#10234b; }
[data-testid="stForm"] { background:transparent; border:0; padding:0; box-shadow:none; }
[data-testid="stTextInput"] [data-baseweb="input"] { background:#fff !important; border:1px solid #aebde3 !important; border-radius:12px !important; }
[data-testid="stTextInput"] [data-baseweb="base-input"], [data-testid="stTextInput"] input { background:#fff !important; color:#10234b !important; }
[data-testid="stFormSubmitButton"] button { background:#0b1a52 !important; border:1px solid #0b1a52 !important; border-radius:12px !important; min-height:52px; }
[data-testid="stFormSubmitButton"] button * { color:#fff !important; font-weight:800 !important; font-size:17px !important; }
@media (max-width:640px) { .lk-line { display:none; } .block-container { padding-top:3rem !important; } .lk-brand { padding-top:0; } }
</style>""", unsafe_allow_html=True)
    _, brand, line, middle, _ = st.columns([0.15, 1.25, 0.2, 1, 0.15])
    with brand:
        st.markdown(
            '<div class="lk-brand">' + app_logo(260, "login") +
            '<div class="lk-title">รายงานประมาณการรับสินค้า</div>'
            '<div class="lk-sub">DATA ENTRY (DCSB)</div>'
            '<div class="lk-desc">โปรแกรมบันทึกข้อมูลการรับสินค้า (Data Entry)<br>ศูนย์กระจายสินค้า DCSB</div>'
            '<div class="lk-org">CP ALL</div></div>', unsafe_allow_html=True)
    line.markdown('<div class="lk-line"></div>', unsafe_allow_html=True)
    with middle:
        st.markdown('<div class="lk-head">เข้าสู่ระบบ</div>', unsafe_allow_html=True)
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
.kpi, .sc, .pp-card, div[data-testid="stMetric"],
section[data-testid="stSidebar"] [data-testid="stForm"],
section[data-testid="stSidebar"] [role="tablist"] [role="tab"] { box-shadow:var(--d-raise) !important; }
.kpi, section[data-testid="stSidebar"] [role="tablist"] [role="tab"] { transition:transform .15s ease; }
.kpi:hover, section[data-testid="stSidebar"] [role="tablist"] [role="tab"]:hover { transform:translateY(-3px); }
.sc-head, .hero, .pp-head { box-shadow:var(--d-head), 0 4px 10px rgba(30,45,110,.18); }
.sc-badge { box-shadow:0 3px 6px rgba(10,20,80,.28), inset 0 -2px 3px rgba(52,70,150,.18); }
/* เว้า: หัวตาราง แถวรวม ช่องกรอก เมนูที่เลือก */
.sc th, .sc tr.sum td, .pp-card .pp-well { box-shadow:inset 0 2px 5px rgba(40,55,120,.14); }
section[data-testid="stSidebar"] [data-baseweb="input"],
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

def tab_icon_css():
    """Draw a line icon above each sidebar menu label (follows the text colour)."""
    rules = ['section[data-testid="stSidebar"] [role="tab"] p::before { content:""; display:block; width:24px; height:24px; '
             'margin:2px auto 5px; background:currentColor; -webkit-mask:var(--ic) center/contain no-repeat; mask:var(--ic) center/contain no-repeat; }',
             'section[data-testid="stSidebar"] [role="tab"][aria-selected="true"] p::before { background:#fff; }']
    for i, name in enumerate(["folder", "cal", "filter", "truck", "check", "clock", "shield"], 1):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="2" '
               f'stroke-linecap="round" stroke-linejoin="round">{ICON_PATHS[name]}</svg>')
        data = base64.b64encode(svg.encode()).decode()
        rules.append(f'section[data-testid="stSidebar"] [role="tab"]:nth-of-type({i}) p {{ --ic:url("data:image/svg+xml;base64,{data}"); }}')
    return "<style>" + "".join(rules) + "</style>"

# ปุ่มสลับ "โหมดการทำงาน" แบบแคปซูล ไอคอนในวงกลม แถบสีฟ้าเลื่อนตามโหมดที่เลือก
APP_MODE_CARD_CSS = """<style>
section[data-testid="stSidebar"] .st-key-app_mode_cards [data-testid="stElementContainer"],
section[data-testid="stSidebar"] .st-key-app_mode_cards [data-testid="stRadio"] { width:100% !important; }
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] {
  position:relative; isolation:isolate; display:grid !important; grid-template-columns:minmax(0,67fr) minmax(0,33fr);
  gap:0 !important; width:100%; padding:6px; box-sizing:border-box; border-radius:28px;
  background:linear-gradient(180deg,#ffffff,#e8f4fd); border:1px solid #a9d8f2;
  box-shadow:0 8px 18px rgba(7,89,199,.18), inset 0 2px 0 #fff;
}
/* แถบสีที่เลื่อนไปมา */
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"]::before {
  content:""; position:absolute; z-index:-1; top:6px; bottom:6px; left:6px; width:calc((100% - 12px) * .67); border-radius:22px;
  background:linear-gradient(135deg,#0759c7,#08a7e5 60%,#35d6f0);
  box-shadow:0 7px 16px rgba(8,167,229,.50), inset 0 2px 0 rgba(255,255,255,.45), inset 0 -3px 6px rgba(3,50,120,.30);
  transition:left .35s cubic-bezier(.3,1.3,.6,1), width .35s ease;
}
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"]:has(> *:nth-child(2) input:checked)::before {
  left:calc(6px + (100% - 12px) * .67); width:calc((100% - 12px) * .33);
}
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] > * { min-width:0; margin:0 !important; }
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label {
  width:100%; height:64px; margin:0 !important; padding:0 !important; box-sizing:border-box; cursor:pointer;
  display:flex !important; flex-direction:row; align-items:center; justify-content:center; gap:6px;
  background:transparent !important; border:0 !important;
}
/* ซ่อนวงกลม radio เดิม (รองรับ Streamlit ทั้งรุ่นเก่าและใหม่) */
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label > div:first-child:not(:has(p)),
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label > div > div:first-child:not(:has(p)):not(p) {
  display:none !important;
}
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label > div { margin:0 !important; padding:0 !important; }
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label p {
  margin:0 !important; font-size:15px !important; font-weight:700 !important; white-space:nowrap;
  color:#23416c !important; -webkit-text-fill-color:#23416c !important;
}
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label:has(input:checked) p {
  color:#fff !important; -webkit-text-fill-color:#fff !important; text-shadow:0 1px 2px rgba(3,40,100,.45);
}
/* วงกลมไอคอน */
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label::before {
  content:""; flex:none; width:32px; height:32px; border-radius:50%;
  background:#d6eefb var(--ic) center/21px 21px no-repeat;
}
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label:has(input:checked)::before {
  background-color:#fff; box-shadow:0 2px 6px rgba(3,50,120,.30);
}
section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"] label:has(input:focus-visible) {
  outline:2px solid #0759c7; border-radius:22px;
}
@media (prefers-reduced-motion:reduce) {
  section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"]::before { transition:none; } }
</style>"""

def app_mode_icon_css(names=("truck", "box"), base='section[data-testid="stSidebar"] .st-key-app_mode_cards [role="radiogroup"]'):
    """กำหนดไอคอนในวงกลมของตัวเลือกแต่ละรายการ"""
    rules = []
    for i, name in enumerate(names, 1):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0759c7" stroke-width="2" '
               f'stroke-linecap="round" stroke-linejoin="round">{ICON_PATHS[name]}</svg>')
        data = base64.b64encode(svg.encode()).decode()
        rules.append(f'{base} > *:nth-child({i}) {{ --ic:url("data:image/svg+xml;base64,{data}"); }}')
    return "<style>" + "".join(rules) + "</style>"

def stk_break_card_css():
    """ใช้รูปแบบแคปซูลของโหมดการทำงานกับตัวเลือก Break สองรายการ"""
    return (APP_MODE_CARD_CSS
            .replace('section[data-testid="stSidebar"] .st-key-app_mode_cards',
                     '[data-testid="stMain"] .st-key-stk_pick_box')
            .replace('minmax(0,67fr) minmax(0,33fr)', 'minmax(0,1fr) minmax(0,1fr)')
            .replace('.67', '.5')
            .replace('.33', '.5')
            .replace('</style>', """
/* ปรับข้อความให้พอดีกับปุ่ม */
[data-testid="stMain"] .st-key-stk_pick_box [role="radiogroup"] label { padding:0 6px !important; }
[data-testid="stMain"] .st-key-stk_pick_box [role="radiogroup"] label p {
  white-space:normal !important; text-align:center; line-height:1.25;
}
</style>"""))

def render_account_panel(me):
    """Sidebar: current user, logout, icon menu, and account management. Returns the menu tabs."""
    who, out = st.columns([3, 2])
    who.caption(f":material/person: {me['username']} · {ROLE_LABELS.get(me['role'], me['role'])}")
    if out.button("ออก", icon=":material/logout:", key="auth_logout", use_container_width=True):
        clear_session()
        st.rerun()
    idle_watch()
    write_remember_cookie()

    is_admin = me["role"] == "admin"
    ver = st.session_state.get("auth_ver", 0)
    # เมนูปุ่มไอคอน: ทุกแท็บยังรันทุกครั้ง ค่าที่เลือกไว้จึงไม่หาย
    st.markdown(SIDEBAR_MENU_CSS, unsafe_allow_html=True)
    menu = st.tabs(["Import RP01", "Date", "Filter Time", "งานเลื่อนส่ง",
                    "Ti & Hi", "Window Time", "User"])
    st.markdown(tab_icon_css(), unsafe_allow_html=True)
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
            action = st.selectbox("เลือกรายการ", ["✎ แก้ไข", "+ เพิ่ม", "⌫ ลบ"], key="auth_action")
        else:
            users = [me]
            action = "✎ แก้ไข"
        names = {u["user_key"]: u["username"] for u in users}

        if action == "+ เพิ่ม":
            with st.form(f"auth_add_form_{ver}"):
                name = st.text_input("User ใหม่", key=f"auth_add_name_{ver}")
                pw = st.text_input("Password", type="password", key=f"auth_add_pw_{ver}")
                pw2 = st.text_input("ยืนยัน Password", type="password", key=f"auth_add_pw2_{ver}")
                role = st.selectbox("สิทธิ์", ["user", "admin"], format_func=ROLE_LABELS.get, key=f"auth_add_role_{ver}")
                ok = st.form_submit_button("+ เพิ่ม User", use_container_width=True)
            if ok:
                error = create_user(name, pw, pw2, role)
                if error:
                    st.error(error)
                else:
                    finish_user_change(f"เพิ่ม User {name.strip()} แล้ว")

        elif action == "✎ แก้ไข":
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
                ok = st.form_submit_button("▣ บันทึกการแก้ไข", use_container_width=True)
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
                    ok = st.form_submit_button("⌫ ลบ User", use_container_width=True)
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
    init_postpone_po_db()
    init_auth_db()
    init_remember_db()
    init_stk_db()
    init_ui_state_db()
except Exception as e:
    st.error(f"เชื่อมต่อฐานข้อมูลไม่สำเร็จ: {e}")
    st.stop()

current_user = require_login()
st.markdown(DEPTH_CSS, unsafe_allow_html=True)

# ค้างสถานะหน้าจอไว้เสมอ: โหมด, วันที่ที่เลือก ฯลฯ จะถูกจำใน DB แล้วโหลดกลับมาเมื่อรีเฟรช/เข้าใหม่
_UI_USER = current_user["user_key"]
if "_ui_loaded" not in st.session_state:
    st.session_state["_ui_loaded"] = ui_load(_UI_USER)

def ui_restore(key, convert=str, valid=None):
    """ใส่ค่าที่จำไว้กลับเข้า widget (เฉพาะตอนเปิด session ใหม่ ก่อนสร้าง widget)"""
    if key in st.session_state:
        return
    raw = st.session_state["_ui_loaded"].get(key)
    if raw is None:
        return
    try:
        value = convert(raw)
        if valid is None or valid(value):
            st.session_state[key] = value
    except Exception:
        pass

# Streamlit ลบค่า widget ที่ไม่ได้ถูกวาดในรอบนั้น (เช่น ตอนอยู่โหมด STK) -> สำรองไว้แล้วใส่กลับตอนกลับมา
KEEP_KEYS = ["status_filter", "use_time_filter", "time_start", "time_end",
             "pp_in_qty", "pp_from_date", "pp_out_qty", "pp_to_date", "pp_note_text",
             "lookup_postpone_po", "forecast_from_date_main", "forecast_to_date_main",
             "forecast_original_main", "forecast_remaining_main", "postpone_po_check_text", "wt_shift"]

def keep_widgets():
    store = st.session_state.setdefault("_keep_store", {})
    for k in KEEP_KEYS:
        if k in st.session_state:
            store[k] = st.session_state[k]
        elif k in store and store[k] is not None:
            st.session_state[k] = store[k]

keep_widgets()

def ui_persist(key):
    """บันทึกค่าปัจจุบันของ widget ลง DB เมื่อมีการเปลี่ยน"""
    value = st.session_state.get(key)
    if value is None:
        return
    value = str(value)
    if st.session_state["_ui_loaded"].get(key) != value:
        st.session_state["_ui_loaded"][key] = value
        ui_save(_UI_USER, key, value)

# ------------------------- Main modes ----------------------
# โหมด STK แยกจากหน้าประมาณการรับโดยสมบูรณ์ เพื่อไม่กระทบสูตรและตัวแปรของ RP01 เดิม
with st.sidebar:
    st.markdown(APP_MODE_CARD_CSS, unsafe_allow_html=True)
    st.markdown(app_mode_icon_css(), unsafe_allow_html=True)
    ui_restore("app_mode", valid=lambda v: v in ("ประมาณการรับ", "STK"))
    with st.container(key="app_mode_cards"):
        app_mode = st.radio(
            "โหมดการทำงาน",
            ["ประมาณการรับ", "STK"],
            format_func={"ประมาณการรับ": "ประมาณการรับ", "STK": "STK"}.get,
            horizontal=True,
            key="app_mode",
        )
    ui_persist("app_mode")

if app_mode == "STK":
    # ธีมเฉพาะหน้า STK (ไม่กระทบหน้าประมาณการรับ)
    st.markdown("""
<style>
.stk-hero { background:linear-gradient(110deg,#05071c 0%,#161b63 38%,#3037c4 72%,#7b8cff 100%);
  border:1px solid #1c2170; border-radius:20px; padding:22px 28px; color:#fff; margin-bottom:18px;
  display:flex; align-items:center; justify-content:space-between; gap:18px; flex-wrap:wrap;
  box-shadow:0 14px 30px rgba(30,35,140,.42), inset 0 2px 0 rgba(255,255,255,.22), inset 0 -5px 10px rgba(0,0,0,.30); }
.stk-hero-title { font-size:clamp(22px,2.3vw,34px); font-weight:800; line-height:1.3; display:flex; align-items:center; gap:12px; }
.stk-hero-title .ico { display:inline-flex; width:52px; height:52px; border-radius:15px; align-items:center; justify-content:center;
  background:linear-gradient(145deg,#8b97ff,#4b55e8); box-shadow:0 6px 14px rgba(0,0,40,.40), inset 0 1px 2px rgba(255,255,255,.5); }
.stk-hero-sub { font-size:14px; opacity:.88; margin-top:6px; }
.stk-pills { display:flex; gap:10px; flex-wrap:wrap; }
.stk-pill { background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.34); border-radius:999px; padding:6px 16px;
  font-size:14px; font-weight:700; white-space:nowrap; }
/* แท็บ Break.1 / Break.2 เป็นปุ่มการ์ด */
[data-testid="stMain"] [data-testid="stTabs"] [role="tablist"] { gap:10px; border:0 !important; padding:2px 2px 12px; }
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"] { height:auto !important; padding:12px 26px !important; border-radius:14px !important;
  background:linear-gradient(160deg,#fff 0%,#e4eafa 100%) !important; border:2px solid #9aa9d8 !important;
  box-shadow:0 4px 0 #8697c6, 0 8px 14px rgba(52,70,150,.20), inset 0 2px 0 #fff; }
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"] p { font-size:16px !important; font-weight:800 !important; color:#1f2b5c !important; }
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  background:linear-gradient(160deg,#05071c 0%,#161b63 45%,#3037c4 100%) !important; border-color:#04061a !important;
  box-shadow:0 4px 0 #0a0d3d, 0 10px 18px rgba(30,35,140,.45), inset 0 2px 0 rgba(255,255,255,.28); }
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color:#fff !important; }
[data-testid="stMain"] [data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stMain"] [data-testid="stTabs"] [data-baseweb="tab-border"] { display:none !important; }
/* การ์ดฝั่งกรอกข้อมูล: สไตล์เดียวกับการ์ด "Pallets ตาม PMA TYP" (.sc) */
[data-testid="stMain"] [class*="st-key-stk_break"][class*="_panel"] { background:#fff !important;
  border:1px solid #c6d0f1 !important; border-radius:12px !important; padding:0 14px 12px !important; overflow:hidden;
  box-shadow:0 4px 12px rgba(52,70,150,.12) !important; }
.stk-form-head { margin:0 -14px 10px !important; border-radius:0 !important; }
.stk-form-head svg { margin-right:6px; }
.stk-note { background:#eef2ff; border:1px dashed #8a9cdd; border-radius:12px; padding:8px 12px; font-size:14px; font-weight:600; color:#34457d; margin:6px 0 10px; }
[data-testid="stMain"] [class*="st-key-stk_break"] [data-baseweb="input"],
[data-testid="stMain"] [class*="st-key-stk_break"] [data-baseweb="base-input"],
[data-testid="stMain"] [class*="st-key-stk_break"] [data-baseweb="select"] > div,
[data-testid="stMain"] [class*="st-key-stk_break"] [data-baseweb="textarea"] { background:#f6f8fe !important; border:1px solid #aebde3 !important; border-radius:13px !important; }
[data-testid="stMain"] [class*="st-key-stk_break"] textarea, [data-testid="stMain"] [class*="st-key-stk_break"] input { font-weight:600 !important; font-size:17px !important; color:#1f2b5c !important; }
[data-testid="stMain"] [class*="st-key-stk_break"] button[kind="primary"] { background:linear-gradient(135deg,#078acb,#08b5e9) !important;
  border:1px solid #067aa8 !important; border-radius:12px !important; min-height:46px; font-size:16px !important; }
[data-testid="stMain"] [class*="st-key-stk_break"] button[kind="primary"] * { color:#fff !important; font-weight:800 !important; }
[data-testid="stMain"] [class*="st-key-stk_break"] [data-testid="stFileUploaderDropzone"] { background:#f5f8ff !important; border:2px dashed #8a9cdd !important; border-radius:14px; }
[data-testid="stMain"] [class*="st-key-stk_break"] [data-testid="stFileUploaderDropzone"] button { background:linear-gradient(135deg,#5766ff,#3a3de0) !important; border:1px solid #3037c4 !important; border-radius:12px !important; }
[data-testid="stMain"] [class*="st-key-stk_break"] [data-testid="stFileUploaderDropzone"] button * { color:#fff !important; font-weight:700 !important; }
.stk-imp-title { display:flex; align-items:center; gap:8px; font-size:17px; font-weight:800; color:#1f2b5c; margin:4px 0 2px; }
.stk-imp-where { display:inline-block; background:#eef2ff; border:1px solid #c6d0f1; color:#34457d; border-radius:999px; padding:3px 12px; font-size:13px; font-weight:700; margin:2px 0 8px; }
[data-testid="stMain"] [class*="st-key-stk_break"] [data-testid="stFileUploaderDropzone"] { padding:26px 16px; min-height:130px; justify-content:center; text-align:center;
  background:linear-gradient(160deg,#fbfcff 0%,#eef2ff 100%) !important; box-shadow:inset 0 2px 6px rgba(52,70,150,.10); }
[data-testid="stMain"] [class*="st-key-stk_break"] [data-testid="stFileUploaderDropzone"]:hover { border-color:#4f5bff !important; background:#f0f3ff !important; }
.stk-miss { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
.stk-miss span { background:#fff1f1; border:1px solid #f08a8a; color:#a51f29; border-radius:999px; padding:3px 12px; font-size:14px; font-weight:700; }
.stk-empty { border:2px dashed #9aa9d8; border-radius:18px; padding:34px 18px; text-align:center; background:rgba(255,255,255,.65); color:#40508a; font-weight:700; font-size:17px; }
.stk-empty .big { font-size:44px; line-height:1.2; color:#3037c4; }
</style>
""", unsafe_allow_html=True)
    st.markdown(SC_CSS, unsafe_allow_html=True)
    st.html(stk_break_card_css())
    st.html(app_mode_icon_css(
        ("box", "pallet"),
        '[data-testid="stMain"] .st-key-stk_pick_box [role="radiogroup"]',
    ))

    saved_dates = list_snapshot_dates()
    if not saved_dates:
        st.info("ยังไม่มีข้อมูล RP01 16.00 สำหรับค้นหา กรุณาเข้าโหมดประมาณการรับเพื่อนำเข้าไฟล์ก่อน")
        st.stop()
    stk_pills = (f'<span class="stk-pill">{svg_icon("cal", 16)} มีข้อมูล {len(saved_dates):,} วัน</span>'
                 f'<span class="stk-pill">ล่าสุด {fmt_date(saved_dates[-1])}</span>') if saved_dates else ""
    st.markdown(f"""
<div class="stk-hero">
  <div>
    <div class="stk-hero-title"><span class="ico">{svg_icon("box", 28)}</span>STK</div>
    <div class="stk-hero-sub">ค้นหากับ RP01 16.00 ชุดเดียวกับหน้าประมาณการรับ · นำเข้าไฟล์ Excel เพื่อค้นหารายการ</div>
  </div>
  <div class="stk-pills">{stk_pills}</div>
</div>
""", unsafe_allow_html=True)

    def stk_text_code(value):
        if pd.isna(value):
            return ""
        value = str(value).strip()
        if re.fullmatch(r"\d+\.0", value):
            return value[:-2]
        return value

    def stk_pad_item(value):
        """Item ที่เป็นตัวเลขล้วนแต่ไม่ครบ 7 หลัก (เช่น Excel ตัด 0 ด้านหน้าทิ้ง) ให้เติม 0 ด้านหน้าจนครบ 7 หลัก"""
        code = stk_text_code(value)
        if code.isascii() and code.isdigit() and len(code) < 7:
            return code.zfill(7)
        return code

    def stk_match_code(value):
        return stk_pad_item(value).casefold()

    def stk_po_sort_key(po):
        """เรียงเลข PO จากน้อยไปมากเสมอ (PO ที่เป็นตัวเลขล้วนเทียบเป็นตัวเลข, PO ที่มีตัวอักษรอยู่ท้าย)"""
        po = str(po).strip()
        if po.isascii() and po.isdigit():
            return (0, int(po), po)
        return (1, 0, po)

    def render_stk_results(entries, stk_df, cols, stk_date, key_prefix):
        item_code_col, vendor_code_col, vendor_name_col_stk, po_col_stk = cols
        # RP01 versions use different names for the item identifier. Search all
        # available identifier columns so a valid Item is never missed because
        # one RP01 export calls it Item Name and another calls it Item Code.
        lookup_cols = []
        for candidate in ["Item", "Item Code", "Item Name", "Item Bar Code", "Item Code Date", "ASRS_ITEM"]:
            column = find_col(stk_df, [candidate])
            if column and column not in lookup_cols:
                lookup_cols.append(column)
        if item_code_col and item_code_col not in lookup_cols:
            lookup_cols.insert(0, item_code_col)
        lookup_keys = {column: stk_df[column].map(stk_match_code) for column in lookup_cols}
        rows, found_items, missing = [], set(), []
        # Item ซ้ำ = Item เดียวกันอยู่ในรายการที่นำเข้ามากกว่า 1 ครั้ง (เทียบหลังเติม 0 ครบ 7 หลัก ไม่สนตัวพิมพ์เล็ก/ใหญ่)
        item_counts = Counter(stk_match_code(code) for code, _ in entries)
        dup_keys = {key for key, count in item_counts.items() if count > 1}
        for item_code, line_qty in entries:
            item_key = stk_match_code(item_code)
            match_mask = pd.Series(False, index=stk_df.index)
            for column in lookup_cols:
                match_mask = match_mask | lookup_keys[column].eq(item_key)
            matched = stk_df.loc[match_mask]
            if matched.empty:
                missing.append(item_code)
                continue
            found_items.add(item_key)
            for _, r in matched.iterrows():
                vc = stk_text_code(r[vendor_code_col]) if vendor_code_col else ""
                vn = stk_text_code(r[vendor_name_col_stk]) if vendor_name_col_stk else ""
                po = stk_text_code(r[po_col_stk]) if po_col_stk else ""
                item = item_code
                rows.append({"item": item, "vc": vc, "vn": vn, "po": po, "qty": line_qty,
                             "key": f"{item_key}|{vc}|{po}", "item_key": item_key})
        # เรียงเลข PO จากน้อยไปมากเสมอ (ลำดับเดิมของแถวที่ PO เท่ากันจะคงไว้)
        rows.sort(key=lambda r: stk_po_sort_key(r["po"]))
        # ข้อมูลใหม่ = แถวที่เพิ่งเข้ามาใน RP01 ของ Item ที่ติดตามไว้ และยังไม่กดรับทราบ
        # จำ Item ทุกตัวในรายการ STK ไว้ด้วย แม้รอบนี้ยังไม่พบใน RP01 (เข้ามารอบหลังจะได้ติดป้าย "ใหม่")
        listed = [(f"__listed__|{k}", k) for k in item_counts]
        new_keys = stk_sync_rows(stk_date, key_prefix,
                                 [(r["key"], r["item_key"]) for r in rows] + listed,
                                 snapshot_version(stk_date))
        for r in rows:
            r["new"] = r["key"] in new_keys
            r["dup"] = r["item_key"] in dup_keys
        total_qty = sum(r["qty"] for r in rows)
        table_rows = [([html.escape(r["vc"]) + (' <span class="stk-new">ใหม่</span>' if r["new"] else ""),
                        html.escape(r["vn"]), html.escape(r["po"]),
                        html.escape(str(r["item"])) + (
                            f' <span class="stk-dup">ซ้ำ ×{item_counts[r["item_key"]]}</span>' if r["dup"] else ""),
                        num(r["qty"])],
                       " ".join(c for c in ("new", "dup") if r[c])) for r in rows]
        new_count = sum(1 for r in rows if r["new"])
        badge = (f"{num(len(rows))} รายการ · STK {num(total_qty)}" if rows else "") + (
            f" · ใหม่ {num(new_count)}" if new_count else "") + (
            f" · ซ้ำ {num(len(dup_keys))} Item" if dup_keys else "")
        # กล่องเตือนสรุปว่า Item ไหนซ้ำ (รวม Item ที่ไม่พบใน RP01 ด้วย)
        if dup_keys:
            chips = []
            for key in item_counts:
                if key not in dup_keys:
                    continue
                same = [(code, qty) for code, qty in entries if stk_match_code(code) == key]
                qty_text = " + ".join(num(qty) for _, qty in same)
                not_found = "" if key in found_items else " · ไม่พบใน RP01"
                chips.append(f'<span><b>{html.escape(str(same[0][0]))}</b> ซ้ำ {num(len(same))} ครั้ง '
                             f'(STK {qty_text}){not_found}</span>')
            st.markdown(
                '<style>.stk-dup-box{background:#ffe3e3;border:2px solid #c92a2a;border-radius:12px;padding:10px 14px;color:#8b1a1a;font-weight:800}'
                '.stk-dup-box .list{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}'
                '.stk-dup-box .list span{background:#fff;border:1px solid #f08a8a;border-radius:999px;padding:3px 12px;font-size:15px;font-weight:600}</style>'
                f'<div class="stk-dup-box" role="alert">{svg_icon("alert")} พบ Item ซ้ำ {num(len(dup_keys))} รายการ '
                '· ยอด STK รวมยังนับทุกครั้งที่ซ้ำ กรุณาตรวจสอบ'
                f'<div class="list">{"".join(chips)}</div></div>',
                unsafe_allow_html=True)
        st.markdown(
            '<style>.stk-res .sc th:nth-child(2),.stk-res .sc td:nth-child(2){text-align:left !important}'
            '.stk-res .sc-body{max-height:max(260px,calc(100vh - 330px))}'
            '.stk-res .sc tr.new td{background:#fff1a8 !important;font-weight:800;color:#4a2c00}'
            '.stk-res .sc tr.dup td{background:#ffd6d6 !important;font-weight:800;color:#8b1a1a}'
            '.stk-dup{display:inline-block;background:#c92a2a;color:#fff;border-radius:999px;padding:0 8px;font-size:12px;font-weight:800;margin-left:4px}'
            '.stk-new{display:inline-block;background:#e8590c;color:#fff;border-radius:999px;padding:0 8px;font-size:12px;font-weight:800;margin-left:4px}</style>'
            '<div class="stk-res">' + sum_card(f"{svg_icon('tag')} ผลการค้นหา STK · {fmt_date(stk_date)}", badge,
                     ["Vendor", "Vendor Name", "P/O", "Item", "STK"],
                     ["13%", "33%", "20%", "20%", "14%"], table_rows, "cyan",
                     "ไม่พบ Item ที่ค้นหาใน RP01 ของวันที่เลือก",
                     ["รวม", "", "", "", num(total_qty)]) + '</div>',
            unsafe_allow_html=True)

    def stk_controls(title, key_prefix, multi=False):
        """ช่องนำเข้าไฟล์ของแต่ละ Break อยู่ที่แถบด้านข้าง · คืนค่า (วันที่, รายการที่นำเข้าไว้)"""
        with st.expander(title, expanded=True):
            ui_restore(f"{key_prefix}_date", dt.date.fromisoformat, lambda v: v in saved_dates)
            stk_date = st.selectbox("วันที่ RP01 16.00", saved_dates, index=len(saved_dates) - 1,
                                    format_func=fmt_date, key=f"{key_prefix}_date")
            ui_persist(f"{key_prefix}_date")
            where = ("Item = คอลัมน์ C · จำนวน = คอลัมน์ J · เริ่มบรรทัดที่ 6" if multi
                     else "Item = คอลัมน์ B · เริ่มบรรทัดที่ 3 · STK = 1")
            st.caption(where)
            stk_upload = st.file_uploader(
                f"นำเข้าไฟล์ Excel · {title}", type=["xlsx", "xls", "xlsb"], key=f"{key_prefix}_upload",
                label_visibility="collapsed")
            if stk_upload is not None:
                up_bytes = stk_upload.getvalue()
                up_sig = f"{hashlib.md5(up_bytes).hexdigest()}|{stk_date}"
                if st.session_state.get(f"{key_prefix}_sig") != up_sig:
                    try:
                        imported = stk_items_from_excel(up_bytes, multi, stk_upload.name)
                        st.session_state[f"{key_prefix}_sig"] = up_sig
                        if imported:
                            stk_save_input(stk_date, key_prefix, "\n".join(
                                f"{it}    {q}" if multi else it for it, q in imported))
                            st.session_state[f"{key_prefix}_import_msg"] = (
                                "ok", f"นำเข้าจากไฟล์ {len(imported):,} รายการ")
                        else:
                            st.session_state[f"{key_prefix}_import_msg"] = (
                                "warn", "ไม่พบ Item ในไฟล์ตามตำแหน่งที่กำหนด")
                    except ImportError as e:
                        need = "pyxlsb" if "pyxlsb" in str(e) else "xlrd" if "xlrd" in str(e) else "openpyxl"
                        st.session_state[f"{key_prefix}_import_msg"] = (
                            "err", f"เซิร์ฟเวอร์ยังไม่ได้ติดตั้งไลบรารี {need} สำหรับอ่านไฟล์นี้ · "
                                   f"เพิ่ม {need} ใน requirements.txt แล้ว Reboot แอป (หรือบันทึกไฟล์เป็น .xlsx ก่อนนำเข้า)")
                    except Exception as e:
                        st.session_state[f"{key_prefix}_import_msg"] = ("err", f"นำเข้าไฟล์ไม่สำเร็จ: {e}")
            else:
                # เอาไฟล์ออกจากช่อง = รายการที่นำเข้าแล้วยังอยู่ (เก็บในฐานข้อมูล) · ล้างสถานะเพื่อให้นำเข้าไฟล์เดิมซ้ำได้
                st.session_state.pop(f"{key_prefix}_sig", None)
                st.session_state.pop(f"{key_prefix}_import_msg", None)
            kind, msg = st.session_state.get(f"{key_prefix}_import_msg", (None, ""))
            if kind:
                {"ok": st.success, "warn": st.warning, "err": st.error}[kind](msg)
            stk_item_code = stk_load_input(stk_date, key_prefix)
            stk_count = sum(1 for ln in stk_item_code.splitlines() if ln.strip())
            if stk_count:
                st.caption(f"มีรายการของวันที่ {fmt_date(stk_date)} · {stk_count:,} รายการ")
                if st.button("ล้างรายการของวันนี้", key=f"{key_prefix}_clear", use_container_width=True):
                    stk_save_input(stk_date, key_prefix, "")
                    st.rerun()
            else:
                st.caption(f"ยังไม่มีรายการของวันที่ {fmt_date(stk_date)}")
        return stk_date, stk_item_code

    def render_stk_break(stk_date, stk_item_code, key_prefix):
        """พื้นที่หลักแสดงเฉพาะตารางผลการค้นหา"""
        if not stk_item_code.strip():
            st.markdown(f'<div class="stk-empty"><div class="big">{svg_icon("list", 48)}</div>'
                        'ผลการค้นหาจะแสดงที่นี่<br><span style="font-weight:500;font-size:14px">นำเข้าไฟล์ Excel ที่แถบด้านข้าง ระบบจะค้นหาให้อัตโนมัติ</span></div>',
                        unsafe_allow_html=True)
            return
        stk_df = load_snapshot(stk_date)
        if stk_df is None:
            st.error("ไม่พบข้อมูล RP01 ของวันที่เลือก")
            return
        item_code_col = find_col(stk_df, ["Item Code", "Item", "ASRS_ITEM", "Item Name"], contains=["itemcode", "itemname", "item"])
        vendor_code_col = find_col(stk_df, ["Vendor", "Vendor ID", "Supplier", "Supplier ID"], contains=["vendor", "supplier"])
        vendor_name_col_stk = find_col(stk_df, ["Vendor Name", "Supplier Name"], contains=["vendorname", "suppliername"])
        po_col_stk = find_col(stk_df, ["P/O", "PO", "Purchase Order"], contains=["purchaseorder", "pono", "po"])
        if not item_code_col:
            st.error("ไม่พบคอลัมน์ Item Code / Item ในข้อมูล RP01")
            return
        entries = []
        for raw_line in stk_item_code.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            # แต่ละบรรทัดรับได้ 2 แบบ:
            #   "Item จำนวน"  (2 ช่อง และช่องหลังเป็นตัวเลขไม่เกิน 4 หลัก) -> STK = จำนวนนั้น
            #   "Item Item Item ..." (ไม่มีจำนวน) -> ทุก Item ใช้ STK = 1
            # Item ที่เป็นตัวเลขไม่ครบ 7 หลักจะเติม 0 ด้านหน้าให้ครบ 7 หลัก
            parts = re.split(r"\s+", line)
            line_qty = 1
            if len(parts) == 2 and re.fullmatch(r"\d{1,6}(?:\.0+)?", parts[-1]):
                line_qty = int(float(parts[-1]))
                parts = parts[:-1]
            for item_token in parts:
                if item_token:
                    entries.append((stk_pad_item(item_token), line_qty))
        if not entries:
            st.warning("ยังไม่มี Item Code ให้ค้นหา")
            return
        render_stk_results(entries, stk_df, (item_code_col, vendor_code_col, vendor_name_col_stk, po_col_stk),
                           stk_date, key_prefix)

    # เลือก Break ที่ใช้งาน: แถบด้านข้างแสดงช่อง import ของ Break นั้นเท่านั้น และหน้าหลักแสดงตารางของ Break นั้น
    stk_options = ["STK Break Case.1", "STK Break Case.2 (ASRS)"]
    ui_restore("stk_break_pick", valid=lambda v: v in stk_options)
    with st.container(key="stk_pick_box"):
        stk_pick = st.radio("เลือก Break", stk_options, horizontal=True, key="stk_break_pick",
                            label_visibility="collapsed")
    ui_persist("stk_break_pick")
    with st.sidebar:
        if stk_pick == stk_options[0]:
            stk_date_sel, stk_text_sel = stk_controls(stk_options[0], "stk_break1")
        else:
            stk_date_sel, stk_text_sel = stk_controls(stk_options[1], "stk_break2", multi=True)
    render_stk_break(stk_date_sel, stk_text_sel, "stk_break1" if stk_pick == stk_options[0] else "stk_break2")
    st.stop()

# One-time migration: if an RP01 file exists from the old version but nothing is stored yet.
if not list_snapshot_dates() and os.path.exists(RP01_PATH):
    try:
        with open(RP01_PATH, "rb") as f:
            save_rp01_snapshots(read_rp01(f.read()))
    except Exception:
        pass

# ------------------------- Sidebar ----------------------
with st.sidebar:
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:12px;padding:6px 2px 12px">
      {app_logo(56, "side")}
      <div>
        <div style="font-size:18px;font-weight:800;color:#1f2b5c;line-height:1.25">DATA ENTRY <span style="color:#4338ca">(DCSB)</span></div>
        <div style="font-size:11.5px;font-weight:600;letter-spacing:.14em;color:#5a6a9c;margin-top:3px">RECEIVING FORECAST</div>
      </div>
    </div>
    <div style="height:3px;border-radius:3px;background:linear-gradient(90deg,#4f5bff,#9fb2ff,rgba(159,178,255,0));margin:2px 0 12px"></div>
    """, unsafe_allow_html=True)
    if IS_PERSISTENT:
        st.caption("▣ ฐานข้อมูลถาวร เชื่อมต่อแล้ว — ข้อมูลไม่หายเมื่อรีสตาร์ท")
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
        ui_restore("sel_date", dt.date.fromisoformat)
        if "sel_date" not in st.session_state:
            st.session_state["sel_date"] = saved_dates[-1] if saved_dates else dt.date.today()
        selected_date = st.date_input("เลือกวันที่", key="sel_date", format="DD/MM/YYYY")
        ui_persist("sel_date")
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
            help="เลือกดู Supplier ตามประเภท", key="status_filter"
        )
        use_time = st.checkbox("⏰ กรองตามช่วงเวลา", key="use_time_filter")
        start_time, end_time = dt.time(2, 0), dt.time(5, 0)
        if use_time:
            st.session_state.setdefault("time_start", dt.time(2, 0))
            st.session_state.setdefault("time_end", dt.time(5, 0))
            tc1, tc2 = st.columns(2)
            with tc1:
                start_time = st.time_input("ตั้งแต่", key="time_start")
            with tc2:
                end_time = st.time_input("ถึง", key="time_end")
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
        with st.form("postpone_form", clear_on_submit=False):
            postpone_date = st.date_input("วันที่บันทึก", value=selected_date, format="DD/MM/YYYY")
            with st.container(border=True, key="pp_in"):
                p_in = st.number_input("↓ เลื่อนเข้า (+)", min_value=0.0, step=1.0, key="pp_in_qty")
                p_from = st.date_input("เลื่อนเข้ามาจากวันที่", value=None, format="DD/MM/YYYY", key="pp_from_date",
                                       help="วันต้นทางจะถูกหักยอดให้อัตโนมัติ")
            with st.container(border=True, key="pp_out"):
                p_out = st.number_input("↑ เลื่อนออก (-)", min_value=0.0, step=1.0, key="pp_out_qty")
                p_to = st.date_input("เลื่อนออกไปวันที่", value=None, format="DD/MM/YYYY", key="pp_to_date",
                                     help="วันปลายทางจะถูกบวกยอดให้อัตโนมัติ")
            p_note = st.text_input("หมายเหตุ", placeholder="เช่น เลื่อนเข้า/เลื่อนออก", key="pp_note_text")
            save_btn = st.form_submit_button("▣ บันทึกเก็บไว้", use_container_width=True)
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
            labels = [f"{move_date(m['from'])} → {move_date(m['to'])} · {m['pallets']:,.0f}" for m in all_moves]
            pick = st.selectbox("รายการที่บันทึกไว้", range(len(all_moves)), format_func=lambda i: labels[i])
            if st.button("⌫ ลบรายการนี้", key="move_delete", use_container_width=True):
                delete_move(all_moves[pick]["from"], all_moves[pick]["to"])
                st.rerun()

with st.sidebar.expander("VLOOKUP PO งานเลื่อนส่งกับ RP01", icon=":material/search:", expanded=True):
    st.caption("วางเลข PO อย่างเดียว บรรทัดละ 1 PO ระบบจะค้นหา Pallets Qty จาก RP01 ที่ Import แล้ว")
    lookup_text = st.text_area("PO เลื่อนส่ง", placeholder="50111110177\n50111110673", height=100, key="lookup_postpone_po")
    lookup_clicked = st.button("VLOOKUP กับ RP01", icon=":material/search:", key="lookup_postpone_po_btn")
    if lookup_clicked:
        st.session_state["lookup_postpone_po_pending"] = lookup_text

with menu[3]:
    st.markdown("### ↑ เลื่อนส่ง · ปรับยอดประมาณการปลายทาง")
    st.caption("บันทึกยอดงานเลื่อนและปรับยอดประมาณการรับของวันที่ปลายทาง")
    f_date = st.date_input("วันที่เลื่อนออก", key="forecast_from_date_main")
    t_date = st.date_input("วันที่รับปลายทาง", key="forecast_to_date_main")
    original = st.number_input("ยอดเลื่อนเดิม (Pallets)", min_value=0.0, step=1.0, key="forecast_original_main")
    remaining = st.number_input("ยอดประมาณการรับคงเหลือปลายทาง (Pallets)", min_value=0.0, step=1.0, key="forecast_remaining_main")
    if st.button("▣ บันทึกยอดเลื่อน", key="save_forecast_adjustment_main"):
        if f_date == t_date:
            st.warning("วันที่ต้นทางและปลายทางต้องไม่เป็นวันเดียวกัน")
        elif remaining > original:
            st.warning("ยอดปลายทางต้องไม่มากกว่ายอดเลื่อนเดิม")
        else:
            save_forecast_adjustment(f_date, t_date, original, remaining)
            st.success("บันทึกแล้ว โดยยอดต้นทางยังคงเดิม")
    st.divider()
    st.caption("วางรูปแบบ PO,ยอดงานเลื่อนเดิม ต่อบรรทัด เช่น 50111110177,300")
    po_check_text = st.text_area(
        "PO เลื่อนส่งและยอดเดิม",
        placeholder="50111110177,300\n50111110673,120",
        height=110,
        key="postpone_po_check_text",
    )
    po_source_date = st.date_input("วันที่ต้นทางของงานเลื่อน", value=selected_date,
                                   format="DD/MM/YYYY", key="postpone_po_source_date")
    po_target_date = st.date_input("วันที่ปลายทาง", value=selected_date,
                                   format="DD/MM/YYYY", key="postpone_po_target_date")
    if st.button("▣ บันทึก PO งานเลื่อน / ตรวจสอบยอดสุทธิ", key="save_and_check_postpone_po"):
        entries = []
        invalid = []
        for line in po_check_text.splitlines():
            line = line.strip()
            if not line:
                continue
            parts = [x.strip() for x in re.split(r"[,\t;|]", line)]
            if len(parts) < 2:
                invalid.append(line)
                continue
            po_value = clean_po(pd.Series([parts[0]])).iloc[0]
            original = pd.to_numeric(parts[1].replace(",", ""), errors="coerce")
            if po_value and pd.notna(original) and float(original) >= 0:
                entries.append((po_value, float(original)))
            else:
                invalid.append(line)
        if invalid:
            st.warning("รูปแบบที่อ่านไม่ได้: " + ", ".join(invalid))
        if entries:
            for po_value, original in entries:
                save_postpone_po(po_source_date, po_target_date, po_value, original)
            check = df.copy() if has_data else pd.DataFrame(columns=["_PO_CHECK", "_PALLET_CHECK"])
            # ปุ่มนี้ทำงานก่อนส่วน Main Dashboard จึงต้องหาคอลัมน์ RP01 ตรงนี้เอง
            po_col = find_col(df, ["P/O","PO","Purchase Order"], contains=["purchaseorder","pono"])
            pallet_col = find_col(df, ["Pallets Qty","Pallet Qty","Palletes"], contains=["pallet"])
            if has_data and po_col and pallet_col:
                check["_PO_CHECK"] = clean_po(check[po_col])
                check["_PALLET_CHECK"] = to_num(check[pallet_col])
                current = (check[check["_PO_CHECK"].isin([x[0] for x in entries])]
                           .groupby("_PO_CHECK", as_index=False)["_PALLET_CHECK"].sum()
                           .rename(columns={"_PO_CHECK": "PO", "_PALLET_CHECK": "ยอดสุทธิที่ตรวจพบ"}))
            else:
                current = pd.DataFrame(columns=["PO", "ยอดสุทธิที่ตรวจพบ"])
            result = pd.DataFrame(entries, columns=["PO", "ยอดงานเลื่อนเดิม"]).merge(current, on="PO", how="left")
            result["ยอดสุทธิที่ตรวจพบ"] = result["ยอดสุทธิที่ตรวจพบ"].fillna(0.0)
            result["ยอดที่ Verify แล้ว"] = (result["ยอดงานเลื่อนเดิม"] - result["ยอดสุทธิที่ตรวจพบ"]).clip(lower=0)
            result["ยอดคงเหลือ"] = result["ยอดสุทธิที่ตรวจพบ"]
            result["สถานะ"] = result.apply(lambda r: "✅ ตรวจครบ" if r["ยอดคงเหลือ"] <= 0 else "⏳ เหลือค้าง", axis=1)
            st.dataframe(result, use_container_width=True, hide_index=True)
            st.success(f"บันทึก {len(entries):,} PO แล้ว · ยอดคงเหลือรวม {result['ยอดคงเหลือ'].sum():,.0f} pallets · Verify แล้ว {result['ยอดที่ Verify แล้ว'].sum():,.0f} pallets")

day_key = str(selected_date)
moves_in = [m for m in list_moves() if m["to"] == day_key]
moves_out = [m for m in list_moves() if m["from"] == day_key]
saved_target_remaining = get_forecast_remaining(day_key)
postpone_in = (saved_target_remaining if saved_target_remaining is not None
               else sum(m["pallets"] for m in moves_in))
postpone_out = sum(m["pallets"] for m in moves_out)

# ------------------------- Spacing --------------------------
SPACING_CSS = """<style>
.block-container { padding:3rem 1.5rem 2rem !important; }
[data-testid="stMain"] [data-testid="stVerticalBlock"] { gap:.75rem; }
[data-testid="stMain"] [data-testid="stHorizontalBlock"] { gap:12px; }
[data-testid="stMain"] [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] style:only-child) { display:none; }
.hero { padding:20px 24px; margin-bottom:18px; }
.kpi { box-sizing:border-box; height:142px; min-height:0; padding:8px 5px; display:flex; flex-direction:column; justify-content:center; gap:2px; margin-bottom:8px; }
.kpi-label, .kpi-note { line-height:1.4; }
.pp-card { margin:4px 0 18px !important; }
.pp-head { padding:8px 16px !important; }
.pp-card > div:not(.pp-head) { padding-left:16px !important; padding-right:16px !important; }
.sc-head { padding:10px 16px !important; }
.sc th, .sc td { padding:8px !important; }
.sc th:first-child, .sc td:first-child { padding-left:16px !important; }
.sc th:last-child, .sc td:last-child { padding-right:16px !important; }
</style>"""

# ---------------------- Main Dashboard -------------------
st.markdown(f"""
<div class="hero">
 <div style="display:flex;align-items:center;gap:18px;min-width:0">{app_logo(68, "hero")}
 <div><div class="hero-title">รายงานประมาณการรับสินค้า ประจำวันที่ {fmt_date(selected_date)}</div>
 <div class="hero-sub">DATA ENTRY (DCSB) • RECEIVING FORECAST DASHBOARD</div></div></div>
 <div class="hero-logo">CP ALL</div>
</div>
""", unsafe_allow_html=True)

if not has_data and not postpone_in:
    st.info("▣ วันที่นี้ยังไม่เคย Import ข้อมูล RP01 — ทุกตัวเลขแสดงเป็น 0 (Import ไฟล์ RP01 ที่แถบด้านซ้ายเพื่อบันทึกข้อมูลวันนี้)")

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

# ประมวลผลคำขอ VLOOKUP หลังจาก df/คอลัมน์ RP01 ถูกสร้างแล้ว
pending_lookup = st.session_state.pop("lookup_postpone_po_pending", None)
if pending_lookup is not None:
    lookup_pos = [clean_po(pd.Series([x.strip()])).iloc[0] for x in pending_lookup.splitlines() if x.strip()]
    source = df.copy()
    source["PO"] = clean_po(source[po_col])
    source["ยอดสุทธิ RP01"] = to_num(source[pallet_col])
    found = source.groupby("PO", as_index=False)["ยอดสุทธิ RP01"].sum()
    result_lookup = pd.DataFrame({"PO": lookup_pos}).merge(found, on="PO", how="left")
    result_lookup["ยอดสุทธิ RP01"] = result_lookup["ยอดสุทธิ RP01"].fillna(0.0)
    stored_lookup = list_postpone_po(to_date=str(selected_date))
    original_lookup = {}
    for row in stored_lookup:
        original_lookup[row["po"]] = original_lookup.get(row["po"], 0) + row["pallets"]
    result_lookup["ยอดงานเลื่อนเดิม"] = result_lookup["PO"].map(original_lookup).fillna(0.0)
    result_lookup["ยอดที่ Verify แล้ว"] = (result_lookup["ยอดงานเลื่อนเดิม"] - result_lookup["ยอดสุทธิ RP01"]).clip(lower=0)
    result_lookup["ยอดคงเหลือ"] = result_lookup["ยอดสุทธิ RP01"]
    with st.sidebar:
        st.markdown("#### ผล VLOOKUP ล่าสุด")
        st.metric("ยอดสุทธิจาก RP01", f"{result_lookup['ยอดสุทธิ RP01'].sum():,.0f} pallets")
        st.metric("ยอดที่ Verify แล้ว", f"{result_lookup['ยอดที่ Verify แล้ว'].sum():,.0f} pallets")
        st.metric("ยอดคงเหลือ", f"{result_lookup['ยอดคงเหลือ'].sum():,.0f} pallets")

df["_PO"] = clean_po(df[po_col])
df["_PALLETS"] = to_num(df[pallet_col])
df["_UOM"] = to_num(df[uom_col]) if uom_col else 0

total_sup = df[vendor_id_col].nunique() if vendor_id_col else (df[vendor_name_col].nunique() if vendor_name_col else 0)
total_item = df[item_col].nunique() if item_col else 0
# New Product = จำนวน Item Name ที่ไม่ซ้ำ ซึ่ง Active Location เป็น N/A
# นับเฉพาะข้อความ "N/A" เท่านั้น (ช่องว่างไม่นับ)
active_loc_col = find_col(df, ["Active Location"], contains=["activelocation"])
if active_loc_col and item_col:
    _loc = df[active_loc_col].astype(str).str.strip().str.upper()
    _na_mask = _loc.eq("N/A")
    new_mask = _na_mask
    new_product = int(df.loc[_na_mask, item_col].dropna().astype(str).str.strip().replace("", pd.NA).dropna().nunique())
else:
    new_mask = pd.Series(False, index=df.index)
    new_product = 0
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
    (bare_icon("users","#6366f1","#22d3ee"),"Total Sup.",f"{total_sup:,}",""),
    (bare_icon("list","#f43f5e","#fb923c"),"PO รวมทั้งหมด",f"{total_po:,}",""),
    (bare_icon("box","#06b6d4","#3b82f6"),"Item",f"{total_item:,}",""),
    (bare_icon("layers","#8b5cf6","#ec4899"),"UOM Qty",f"{total_uom:,.0f}",""),
]
cols = st.columns([1,1,1,1,1.7,1.25,1.25])
for i,(icon,label,value,note) in enumerate(kpis):
    cols[i].markdown(
        f'<div class="kpi"><div class="kpi-label">{icon} {label}</div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-note">{html.escape(note)}</div></div>',
        unsafe_allow_html=True
    )
cols[4].markdown(SHIFT_CSS + net_card(total_pallets, night_pct, morning_pct), unsafe_allow_html=True)
# กะดึก / กะเช้า: การ์ดขาว มีแถบสีด้านบนและวงกลมเปอร์เซ็นต์
cols[5].markdown(shift_card("shift-night", "Night shift", "17:00-05:00", night_pallets, night_po, night_pct,
                                        "#6366f1", "#a855f7", "moon"), unsafe_allow_html=True)
cols[6].markdown(shift_card("shift-morning", "Morning shift", "05:00-17:00", morning_pallets, morning_po, morning_pct,
                            "#f59e0b", "#ea580c", "sun"), unsafe_allow_html=True)

# แจ้งเตือนงานเลื่อน: การ์ดเดียว ตัวใหญ่ อ่านเร็ว
def pp_date(value, main):
    style = ("background:#ffe066;border:1px solid #e8a800;color:#4a2c00;font-weight:800" if main
             else "background:#f1f3f9;border:1px solid #cbd2e6;color:#334155;font-weight:700")
    return f'<span style="{style};font-size:20px;border-radius:6px;padding:0 8px;white-space:nowrap">{move_date(value)}</span>'

def pp_row(icon, label, m, date_key, color):
    # วันปลายทาง/ต้นทางอีกฝั่ง (date_key) ไฮไลต์สีเหลืองให้เห็นชัด
    note = f'<span style="font-size:15px;color:#64748b">({html.escape(m["note"])})</span>' if m["note"] else ""
    return ('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;padding:6px 12px;'
            'border-top:1px solid #eef0f6;font-size:19px;font-weight:700;color:#1f2b5c">'
            f'<span>{icon} {label}</span>{pp_date(m["from"], date_key == "from")}<span>➜</span>'
            f'{pp_date(m["to"], date_key == "to")}'
            f'<span style="font-size:25px;font-weight:800;color:{color}">{m["pallets"]:,.0f}</span>'
            f'<span>พาเลท</span>{note}</div>')

def pp_num(label, value, color, bg="#f5f7fc"):
    return (f'<div class="pp-well" style="flex:1;min-width:110px;background:{bg};border-radius:10px;padding:3px 8px;text-align:center">'
            f'<div style="font-size:12px;font-weight:700;color:#475569">{label}</div>'
            f'<div style="font-size:22px;font-weight:800;line-height:1.3;color:{color}">{value}</div></div>')

pp_body = [pp_row(svg_icon("out"), "เลื่อนออก", m, "to", "#c92a2a") for m in moves_out]
pp_body += [pp_row(svg_icon("in"), "เลื่อนเข้า", m, "from", "#15803d") for m in moves_in]
if pp_body:
    if has_data:
        nums = [pp_num("ยอด RP01", f"{raw_pallets:,.0f}", "#1f2b5c")]
        if postpone_out:
            nums.append(pp_num("เลื่อนออก", f"−{postpone_out:,.0f}", "#c92a2a", "#fff1f1"))
        if postpone_in:
            nums.append(pp_num("เลื่อนเข้า", f"+{postpone_in:,.0f}", "#15803d", "#effaf3"))
        nums.append('<div style="flex:1;min-width:110px;background:#ffe066;border:3px solid #e8a800;border-radius:10px;'
                    'padding:1px 8px;text-align:center;box-shadow:0 0 12px rgba(232,168,0,.55)">'
                    '<div style="font-size:15px;font-weight:800;color:#4a2c00">' + svg_icon("star") + ' คงเหลือ (พาเลท)</div>'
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
        f'{svg_icon("alert")} งานเลื่อนส่ง</div>' + "".join(pp_body) + "</div>", unsafe_allow_html=True)

# ------------- สรุปแบบกระชับ: พื้นที่จัดเก็บ / PMA TYP / Supplier พิเศษ -------------
# Supplier special categories
stamp_vendors = {"70979","21189","2055418"}
card_vendors = {"592","3751","3924","12457","12790","12810","12922","12990","13725","17157",
"21265","21541","21653","21738","70082","70335","70341","70585","70605","70609","70757","71007","71316","71338","71573","71758",
"72204","72215","73204","73208","1101530","FS","73005","1102038","2052496","2053616",}
coins_vendors = {"21265","21541","21653","21738","40334","40352","40678","41068",}

area_card = sum_card(
    f"{svg_icon('chart')} DCSBx / DCSB · {fmt_date(selected_date)}", f"รวม {num(total_pallets)} พาเลท",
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
pma_card = sum_card(f"{svg_icon('box')} Pallets ตาม PMA TYP", pma_badge, ["PMA TYP", "PMA", "Pallets", "%"],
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
sp_card = sum_card(f"{svg_icon('tag')} STAMP · CARD · COINS", sp_badge, ["Vendor", "P/O", "Pallets", "UOM", "Status"],
                   ["42%", "21%", "12%", "11%", "14%"], sp_rows, "blue", sp_empty)

# Vendor Type (คอลัมน์ "Vendor Type" ใน RP01: Direct / XDock) · ตารางสรุปต่อท้ายตาราง DCSBx / DCSB
def vendor_type_card():
    vt_col = find_col(df, ["Vendor Type"], contains=["vendortype"])
    if vt_col is None:
        return '<div class="small-muted" style="margin:8px 0">ไม่พบคอลัมน์ Vendor Type ในไฟล์ RP01</div>'
    kind = df[vt_col].map(lambda v: "" if pd.isna(v) else norm_name(v))
    # แถวที่ Active Location เป็น N/A ย้ายไปนับเป็น New Product แทน (หักออกจาก Direct/XDock)
    kind = kind.where(~new_mask, "")
    groups = [("Direct", kind.eq("direct")), ("XDock", kind.isin({"xdock", "xdoc"}))]
    other = ~(groups[0][1] | groups[1][1]) & kind.ne("")
    if other.any():
        groups.append(("อื่นๆ", other))
    rows = []
    for label, mask in groups:
        part = df.loc[mask]
        rows.append([label, num(part[vendor_id_col].nunique() if vendor_id_col else 0),
                     num(pallet_sum(part) if len(part) else 0.0), num(unique_po_count(part)), f"{share(part):.1f}%"])
    new_part = df.loc[new_mask]
    rows.append([f'New Product <span style="display:inline-block;margin-left:6px;padding:2px 10px;border-radius:999px;background:linear-gradient(90deg,#f59e0b,#ec4899);color:#fff;font-size:18px;font-weight:800;line-height:1.3;box-shadow:0 2px 6px rgba(236,72,153,.35)">{new_product:,} Item</span>',
                 num(new_part[vendor_id_col].nunique() if vendor_id_col else 0),
                 num(pallet_sum(new_part) if len(new_part) else 0.0), num(unique_po_count(new_part)), f"{share(new_part):.1f}%"])
    card = sum_card(f"{svg_icon('truck')} Vendor Type · {fmt_date(selected_date)}", "",
                    ["ประเภท", "Vendor", "Pallets", "PO", "%"], ["32%", "17%", "17%", "17%", "17%"], rows, "cyan")
    return '<div style="margin-top:12px">' + card + "</div>"

vt_cards = vendor_type_card()

# จัดการ์ดสรุปเป็น 3 คอลัมน์ในแถวเดียว: [DCSBx/DCSB + Vendor Type ซ้อนกัน] [PMA TYP] [STAMP·CARD·COINS]
# จอแคบจะตัดลงเป็น 2 / 1 คอลัมน์เอง · ตารางยาวเลื่อนเฉพาะในการ์ด
SC3_CSS = ("<style>.sc-three{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(440px,100%),1fr));gap:16px;margin:16px 0;align-items:start}"
           ".sc-col{display:flex;flex-direction:column;gap:16px;min-width:0}.sc-col>div{margin-top:0 !important}"
           ".sc-three .sc-body{max-height:max(220px,min(388px,calc(100vh - 520px)))}"
           ".sc-three .sp-full .sc-body{max-height:none !important;overflow:visible}"
           ".sc-three .sc th,.sc-three .sc td{font-size:16px}</style>")
st.markdown(SC_CSS + SC3_CSS + f'<div class="sc-three"><div class="sc-col">{area_card}{vt_cards}</div>{pma_card}<div class="sp-full">{sp_card}</div></div>',
            unsafe_allow_html=True)
st.markdown(SPACING_CSS, unsafe_allow_html=True)

# กราฟ Net Pallets ย้อนหลัง 10 วัน (รวมวันปัจจุบัน)
# ยอดสุทธิรายวันใช้ RP01 และงานเลื่อนเข้า/ออกตามสูตรเดิมของ dashboard
NET_10D_CSS = """<style>
.net10-card{background:linear-gradient(145deg,#f3fffb 0%,#edf9f6 100%);border:1px solid #cfe7df;border-radius:16px;padding:12px 16px 10px;margin:8px 0 14px;box-shadow:0 5px 16px rgba(16,110,91,.08)}
.net10-head{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:10px;flex-wrap:wrap}
.net10-heading{display:flex;align-items:flex-start;gap:10px;color:#075c4d}
.net10-icon{display:flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:12px;background:linear-gradient(145deg,#d5faeb,#b8f1df);color:#07866a;flex:none}
.net10-title{font-size:17px;font-weight:850;line-height:1.35;color:#075c4d}
.net10-sub{font-size:11px;font-weight:600;color:#5d8179;margin-top:2px}
.net10-now{display:flex;align-items:center;gap:7px;padding:4px 9px;border:1px solid #c6e5d9;border-radius:10px;background:rgba(255,255,255,.8);color:#14745f}
.net10-now-label{font-size:12px;font-weight:700}
.net10-now-value{font-size:20px;font-weight:900;line-height:1;color:#096b58}
.net10-chart-wrap{overflow-x:auto;padding:8px 2px 2px}
.net10-chart{position:relative;z-index:1;display:grid;grid-template-columns:repeat(10,minmax(42px,1fr));gap:0;align-items:end;min-width:520px}
.net10-col{display:flex;flex-direction:column;align-items:center;min-width:0}
.net10-value{height:26px;display:flex;align-items:flex-end;justify-content:center;font-size:18px;font-weight:850;color:#126c5a;white-space:nowrap}
.net10-track{position:relative;width:min(100%,36px);height:104px;margin:3px 0 6px;border-radius:24px;background:linear-gradient(180deg,#d4f8e9 0%,#c5f1e1 100%);overflow:hidden;box-shadow:inset 0 1px 3px rgba(10,105,79,.08)}
.net10-plot{position:relative;min-width:520px}.net10-trend-line{position:absolute;z-index:3;left:0;right:0;top:29px;width:100%;height:104px;overflow:visible;pointer-events:none}.net10-trend-line polyline{fill:none;stroke:#5145cd;stroke-width:3;stroke-linecap:round;stroke-linejoin:round;vector-effect:non-scaling-stroke}.net10-trend-line circle{fill:#5145cd;stroke:#fff;stroke-width:2;vector-effect:non-scaling-stroke}.net10-fill{position:absolute;left:0;right:0;bottom:0;border-radius:24px;background:linear-gradient(180deg,#36c99d 0%,#16ae91 48%,#087e91 100%);box-shadow:inset 0 1px 2px rgba(255,255,255,.3)}
.net10-fill.next-day{background:linear-gradient(180deg,#ffbf37 0%,#f59e0b 100%);box-shadow:inset 0 1px 2px rgba(255,255,255,.38)}
.net10-day{font-size:10px;line-height:1.25;font-weight:700;color:#18816b;text-align:center;white-space:nowrap}
.net10-day.next-day{color:#b86b00;font-weight:850}
@media(max-width:640px){.net10-card{padding:10px 11px}.net10-title{font-size:16px}.net10-chart{min-width:520px}.net10-value{height:23px;font-size:15px}.net10-track{height:96px}.net10-trend-line{top:26px;height:96px}}
</style>"""

net10_today = dt.date.today()
net10_tomorrow = net10_today + dt.timedelta(days=1)
net10_days = [net10_today + dt.timedelta(days=offset) for offset in range(-8, 2)]
net10_moves = list_moves()
net10_rows = []
for net10_day in net10_days:
    net10_key = str(net10_day)
    net10_snapshot = load_snapshot(net10_day)
    net10_has_data = net10_snapshot is not None
    net10_pallet_col = find_col(
        net10_snapshot,
        ["Pallets Qty", "Pallet Qty", "Palletes"],
        contains=["pallet"],
    ) if net10_has_data else None
    net10_raw = (float(to_num(net10_snapshot[net10_pallet_col]).sum())
                 if net10_pallet_col else 0.0)
    net10_in = sum(m["pallets"] for m in net10_moves if m["to"] == net10_key)
    net10_out = sum(m["pallets"] for m in net10_moves if m["from"] == net10_key)
    net10_saved_remaining = get_forecast_remaining(net10_key)
    if net10_saved_remaining is not None:
        net10_in = net10_saved_remaining
    net10_value = net_after_moves(net10_raw, net10_in, net10_out, net10_has_data)
    net10_rows.append((net10_day, net10_value))

net10_max = max((value for _, value in net10_rows), default=0.0)
net10_months = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.",
                "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
net10_bars = []
for net10_day, net10_value in net10_rows:
    net10_is_tomorrow = net10_day == net10_tomorrow
    net10_height = (net10_value / net10_max * 100) if net10_max > 0 else 0
    net10_bar_class = "net10-fill next-day" if net10_is_tomorrow else "net10-fill"
    net10_day_label = ("พรุ่งนี้" if net10_is_tomorrow else "วันนี้" if net10_day == net10_today else f"{net10_day.day:02d} {net10_months[net10_day.month - 1]}")
    net10_day_class = "net10-day next-day" if net10_is_tomorrow else "net10-day"
    net10_bars.append(
        '<div class="net10-col">'
        f'<div class="net10-value">{num(net10_value)}</div>'
        f'<div class="net10-track"><div class="{net10_bar_class}" style="height:{net10_height:.1f}%"></div></div>'
        f'<div class="{net10_day_class}">{net10_day_label}</div>'
        '</div>'
    )

net10_trend_values = []
for net10_index in range(len(net10_rows)):
    net10_window = [value for _, value in net10_rows[max(0, net10_index - 2):net10_index + 1]]
    net10_trend_values.append(sum(net10_window) / len(net10_window))
net10_trend_points = []
net10_trend_dots = []
for net10_index, net10_trend_value in enumerate(net10_trend_values):
    net10_x = (net10_index + 0.5) * 1000 / len(net10_trend_values)
    net10_y = 98 - (net10_trend_value / net10_max * 88) if net10_max > 0 else 98
    net10_trend_points.append(f"{net10_x:.1f},{net10_y:.1f}")
    net10_trend_dots.append(f'<circle cx="{net10_x:.1f}" cy="{net10_y:.1f}" r="4.2"/>')
net10_trend_svg = (
    '<svg class="net10-trend-line" viewBox="0 0 1000 104" preserveAspectRatio="none" '
    'role="img" aria-label="เส้นแนวโน้มเฉลี่ยเคลื่อนที่ 3 วัน">'
    f'<polyline points="{" ".join(net10_trend_points)}"/>'
    + ''.join(net10_trend_dots)
    + '</svg>'
)
net10_html = (
    '<div class="net10-card">'
    '<div class="net10-head">'
    '<div class="net10-heading">'
    f'<span class="net10-icon">{svg_icon("chart", 21)}</span>'
    '<div><div class="net10-title">Net Pallets · 10 วันรวมพรุ่งนี้</div>'
    '<div class="net10-sub">แท่ง = ยอดรายวัน · เส้น = แนวโน้มเฉลี่ยเคลื่อนที่ 3 วัน · ถึงพรุ่งนี้</div></div>'
    '</div>'
    f'<div class="net10-now"><span class="net10-now-label">Net Pallet พรุ่งนี้</span>'
    f'<span class="net10-now-value">{num(net10_rows[-1][1])}</span></div>'
    '</div>'
    '<div class="net10-chart-wrap"><div class="net10-plot">' + net10_trend_svg + '<div class="net10-chart">'
    + ''.join(net10_bars)
    + '</div></div></div></div>'
)
st.markdown(NET_10D_CSS + net10_html, unsafe_allow_html=True)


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
            shift_pick = st.selectbox("แสดงกะ", ["ทั้งหมด", "กะดึก", "กะเช้า"], key="wt_shift")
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
