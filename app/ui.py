"""Shared look and feel: CSS, hero banner, cards, chips, Plotly helpers."""
import plotly.graph_objects as go
import streamlit as st

PALETTE = {"Jasmine": "#2e7d32", "Gonen": "#1565c0", "Needs Inspection": "#ef6c00", "Unknown": "#c62828"}
ICON = {"Jasmine": "🌾", "Gonen": "🌿", "Needs Inspection": "🔍", "Unknown": "❓"}
GREEN, DARK, SOFT = "#2e7d32", "#1b3a24", "#e8f0e3"

CSS = """
<style>
html, body, [class*="css"] { font-family: 'Segoe UI', system-ui, -apple-system, Roboto, sans-serif; }
.block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1250px; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#1b3a24 0%,#2e7d32 100%); }
[data-testid="stSidebar"] * { color: #f2f7ee !important; }
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a { border-radius: 10px; margin: 2px 6px; }
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,.14); }
[data-testid="stSidebar"] .stButton button { background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.35); color: #fff; text-align: left; border-radius: 10px; }
[data-testid="stSidebar"] .stButton button:hover { background: rgba(255,255,255,.25); }
.hero { position: relative; overflow: hidden; border-radius: 22px; padding: 38px 42px; color: #fff;
  background: radial-gradient(circle at 85% 20%, #66bb6a 0%, transparent 45%), linear-gradient(120deg,#14301c 0%,#2e7d32 60%,#7cb342 100%);
  box-shadow: 0 14px 40px rgba(30,80,40,.25); margin-bottom: 22px; }
.hero h1 { max-width: 640px; font-size: 2.25rem; margin: 0 0 6px 0; font-weight: 800; letter-spacing: -.5px; color:#fff; }
.hero p { font-size: 1.12rem; opacity: .93; max-width: 640px; margin: 0; line-height: 1.55; }
.hero .tag { display:inline-block; background: rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.35); padding: 4px 12px; border-radius: 999px; font-size:.8rem; margin: 0 8px 14px 0; }
.hero svg { position:absolute; right: 30px; top: 18px; opacity:.95; }
.pagehead { display:flex; align-items:center; gap:14px; margin-bottom: 14px; }
.pagehead .ic { width:52px; height:52px; border-radius:15px; background: linear-gradient(135deg,#2e7d32,#7cb342); display:flex; align-items:center; justify-content:center; font-size:26px; box-shadow:0 6px 16px rgba(46,125,50,.3); }
.pagehead h1 { margin:0; font-size:1.9rem; font-weight:800; color:#1b3a24; }
.pagehead span { color:#5b6b5e; font-size:.97rem; }
.card { background:#fff; border-radius:18px; padding:20px 22px; box-shadow: 0 4px 18px rgba(30,60,35,.08); border:1px solid #e6ede2; height:100%; }
.card { min-height: 118px; }
.card h4 { margin:0 0 6px 0; color:#1b3a24; font-size:1.05rem; }
.card p, .card li { color:#4a5a4d; font-size:.95rem; line-height:1.5; }
.stat { background:#fff; border-radius:18px; padding:18px 20px; border:1px solid #e6ede2; box-shadow:0 4px 16px rgba(30,60,35,.07); position:relative; overflow:hidden; }
.stat:before { content:""; position:absolute; left:0; top:0; bottom:0; width:6px; background: var(--c,#2e7d32); }
.stat .v { font-size:2rem; font-weight:800; color:#1b3a24; line-height:1.1; }
.stat .l { color:#5b6b5e; font-size:.88rem; margin-top:4px; }
.flow { display:flex; flex-wrap:wrap; gap:10px; align-items:stretch; margin: 6px 0 4px 0; }
.step { flex:1 1 150px; background:#fff; border:1px solid #e1eadb; border-radius:16px; padding:14px 14px; position:relative; box-shadow:0 3px 12px rgba(30,60,35,.06); }
.step .n { width:28px; height:28px; border-radius:50%; background:#2e7d32; color:#fff; font-weight:700; display:flex; align-items:center; justify-content:center; margin-bottom:8px; }
.step b { color:#1b3a24; } .step div { color:#5b6b5e; font-size:.86rem; margin-top:2px; }
.step:not(:last-child):after { content:"➜"; position:absolute; right:-14px; top:38%; color:#7cb342; font-size:1.2rem; z-index:2; }
.verdict { border-radius:20px; padding:22px 26px; color:#fff; box-shadow:0 10px 28px rgba(0,0,0,.18); }
.verdict .big { font-size:2.3rem; font-weight:800; letter-spacing:-.5px; }
.verdict .sub { opacity:.92; font-size:.98rem; }
.chip { display:inline-block; padding:4px 12px; border-radius:999px; font-size:.82rem; font-weight:600; margin:2px 6px 2px 0; border:1px solid transparent; }
.chip.ok { background:#e3f3e1; color:#1b6b24; border-color:#bfe0bb; }
.chip.warn { background:#fff1de; color:#a85400; border-color:#f4d3a8; }
.chip.bad { background:#fde6e4; color:#a52019; border-color:#f3bbb6; }
.chip.info { background:#e4eefb; color:#164f9c; border-color:#bcd2f0; }
.notice { border-left:5px solid #ef6c00; background:#fff7ec; padding:12px 16px; border-radius:10px; color:#5a3a10; }
.notice.blue { border-color:#1565c0; background:#eef5ff; color:#16355f; }
.notice.red { border-color:#c62828; background:#fff0ef; color:#5a1612; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; background:#e8f0e3; padding:5px; border-radius:14px; }
.stTabs [data-baseweb="tab"] { border-radius:10px; padding: 8px 14px; font-weight:600; }
.stTabs [aria-selected="true"] { background:#fff !important; box-shadow:0 2px 8px rgba(0,0,0,.08); }
div[data-testid="stMetric"] { background:#fff; border:1px solid #e6ede2; border-radius:16px; padding:12px 16px; box-shadow:0 3px 12px rgba(30,60,35,.06); }
.stButton button, .stDownloadButton button { border-radius:12px; font-weight:600; }
.footer { text-align:center; color:#7a887c; font-size:.82rem; margin-top:34px; }
</style>
"""

GRAIN_SVG = """
<svg width="300" height="190" viewBox="0 0 300 190" xmlns="http://www.w3.org/2000/svg">
 <defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#fffbe8"/><stop offset="1" stop-color="#f1e3b0"/></linearGradient></defs>
 <g stroke="#d9c88a" stroke-width="2">
  <ellipse cx="90" cy="95" rx="70" ry="22" transform="rotate(-28 90 95)" fill="url(#g)"/>
  <ellipse cx="170" cy="70" rx="62" ry="20" transform="rotate(14 170 70)" fill="url(#g)"/>
  <ellipse cx="200" cy="130" rx="66" ry="21" transform="rotate(-8 200 130)" fill="url(#g)"/>
  <ellipse cx="110" cy="150" rx="58" ry="19" transform="rotate(22 110 150)" fill="url(#g)"/>
 </g>
 <g fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="4 6" opacity=".8">
  <circle cx="250" cy="40" r="22"/><path d="M238 40 l9 9 l16 -18" stroke-dasharray="0"/>
 </g>
</svg>
"""


def setup(title, icon, subtitle=""):
    """Call first on every page: config, CSS, sidebar brand, page header."""
    st.set_page_config(page_title=title if title == "RiceTrust AI" else f"{title} - RiceTrust AI", page_icon="🌾", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.caption("🌾 RiceTrust AI · Explainable · Calibrated · Honest")
    st.markdown(f"<div class='pagehead'><div class='ic'>{icon}</div><div><h1>{title}</h1>"
                f"<span>{subtitle}</span></div></div>", unsafe_allow_html=True)


def hero(title, text, tags=()):
    t = "".join(f"<span class='tag'>{x}</span>" for x in tags)
    st.markdown(f"<div class='hero'>{GRAIN_SVG}{t}<h1>{title}</h1><p>{text}</p></div>", unsafe_allow_html=True)


def stat(value, label, color=GREEN):
    return f"<div class='stat' style='--c:{color}'><div class='v'>{value}</div><div class='l'>{label}</div></div>"


def card(title, body):
    return f"<div class='card'><h4>{title}</h4><p>{body}</p></div>"


def chip(text, kind="info"):
    return f"<span class='chip {kind}'>{text}</span>"


def notice(text, kind=""):
    st.markdown(f"<div class='notice {kind}'>{text}</div>", unsafe_allow_html=True)


def footer():
    st.markdown("<div class='footer'>RiceTrust AI · AI Lab Project · Not a tool for adulteration detection · "
                "\"Unknown\" means unlike the training data</div>", unsafe_allow_html=True)


def style_fig(fig, h=340):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Segoe UI, sans-serif", color="#1d2b1f"),
                      legend=dict(orientation="h", y=-0.15))
    return fig


def gauge(p_jasmine):
    """Semicircle gauge of calibrated P(Jasmine): blue (Gonen) on the left, green (Jasmine) on the right."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=p_jasmine * 100, number={"suffix": "%", "font": {"size": 40}},
        title={"text": "P(Jasmine), calibrated", "font": {"size": 15}},
        gauge={"axis": {"range": [0, 100], "tickwidth": 1}, "bar": {"color": "#1b3a24", "thickness": 0.28},
               "steps": [{"range": [0, 50], "color": "#bbd6f5"}, {"range": [50, 100], "color": "#c6e6c3"}],
               "threshold": {"line": {"color": "#c62828", "width": 3}, "thickness": 0.8, "value": 50}}))
    return style_fig(fig, 250)
