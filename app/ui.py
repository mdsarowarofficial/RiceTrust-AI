"""Design system: dark 'instrument' theme (default) and a light theme, inline SVG icons, hero illustration, Plotly helpers. No emoji."""
import plotly.graph_objects as go
import streamlit as st
from streamlit import config as st_config

# --- colour tokens -------------------------------------------------------------
PALETTE = {"Jasmine": "#34d399", "Gonen": "#60a5fa", "Needs Inspection": "#fbbf24", "Unknown": "#f87171"}
GREEN = "#34d399"
LIME = "#a3e635"

# --- icons (24x24, stroke based, Lucide-style paths) ------------------------------
_ICONS = {
    "home": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "scan": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><path d="M7 12h10"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "flask": '<path d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>',
    "camera": '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "help": '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "ruler": '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/><path d="m17.5 15.5 2-2"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2M15 20v2M2 15h2M2 9h2M20 15h2M20 9h2M9 2v2M9 20v2"/>',
}


def icon(name, size=20, color="currentColor", stroke=1.8):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" '
            f'style="vertical-align:-4px">{_ICONS[name]}</svg>')


STATUS_ICON = {"Jasmine": "check", "Gonen": "check", "Needs Inspection": "search", "Unknown": "help"}

LOGO = """<svg width="34" height="34" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg"><defs>
<linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#a3e635"/></linearGradient></defs>
<rect width="40" height="40" rx="11" fill="url(#lg)"/>
<g fill="#0a100d"><ellipse cx="15" cy="21" rx="9" ry="3.6" transform="rotate(-38 15 21)"/><ellipse cx="25" cy="19" rx="9" ry="3.6" transform="rotate(38 25 19)" opacity=".7"/>
<circle cx="20" cy="30" r="1.8"/></g></svg>"""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&display=swap');
:root { --g:#34d399; --lime:#a3e635; --ink:#e6efe9; --muted:#8aa093; --line:#1f2e25; --surf:#111a15; --bg:#0a100d; --mono:'JetBrains Mono',ui-monospace,Consolas,monospace; }
.stApp { background:
  radial-gradient(900px 500px at 88% -8%, rgba(52,211,153,.14), transparent 60%),
  radial-gradient(700px 420px at -5% 35%, rgba(163,230,53,.07), transparent 60%), var(--bg); }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1240px; animation: fadeUp .5s ease both; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility:hidden; height:0; }
@keyframes fadeUp { from {opacity:0; transform:translateY(10px);} to {opacity:1; transform:none;} }
@keyframes scan { 0% {transform:translateY(0);} 50% {transform:translateY(190px);} 100% {transform:translateY(0);} }
@keyframes pulse { 0%,100% {opacity:.35;} 50% {opacity:1;} }
@keyframes drift { 0%,100% {transform:translateY(0);} 50% {transform:translateY(-6px);} }
h1,h2,h3 { letter-spacing:-.02em; font-weight:700; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#0c1510 0%,#08100b 100%); border-right:1px solid var(--line); }
[data-testid="stSidebarNav"] a { border-radius:10px; margin:2px 8px; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(52,211,153,.12); box-shadow: inset 2px 0 0 var(--g); }
.brand { display:flex; align-items:center; gap:11px; padding:6px 6px 14px 6px; }
.brand b { font-size:1.12rem; letter-spacing:-.02em; color:#f1f7f3; display:block; line-height:1.1; }
.brand span { font-size:.72rem; color:var(--muted); letter-spacing:.12em; text-transform:uppercase; }
.hero { position:relative; overflow:hidden; border-radius:26px; padding:46px 48px; min-height:330px; border:1px solid rgba(52,211,153,.22);
  background: radial-gradient(520px 300px at 82% 40%, rgba(52,211,153,.20), transparent 65%), linear-gradient(135deg,#0f1c15 0%,#0b140f 100%);
  box-shadow: 0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05); margin-bottom:26px; }
.hero:before { content:""; position:absolute; inset:0; background-image: linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px); background-size:44px 44px; -webkit-mask-image: radial-gradient(circle at 70% 45%, #000 0%, transparent 70%); mask-image: radial-gradient(circle at 70% 45%, #000 0%, transparent 70%); }
.hero .txt { position:relative; max-width:560px; z-index:2; }
.hero h1 { font-size:2.75rem; line-height:1.06; margin:10px 0 16px 0; color:#f4faf6; font-weight:800; }
.hero h1 em { font-style:normal; background:linear-gradient(90deg,#34d399,#a3e635); -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero p { color:#a9bcae; font-size:1.05rem; line-height:1.62; margin:0 0 18px 0; }
.eyebrow { font-family:var(--mono); font-size:.72rem; letter-spacing:.16em; text-transform:uppercase; color:var(--g); }
.pill { display:inline-block; padding:5px 12px; border-radius:999px; font-size:.76rem; margin:0 6px 6px 0; color:#bfe9d3; background:rgba(52,211,153,.08); border:1px solid rgba(52,211,153,.25); }
.hero svg.art { position:absolute; right:26px; top:22px; z-index:1; }
.pagehead { display:flex; align-items:center; gap:16px; margin:0 0 20px 0; padding-bottom:18px; border-bottom:1px solid var(--line); }
.pagehead .ic { width:46px; height:46px; border-radius:13px; display:flex; align-items:center; justify-content:center; color:#0a100d; background:linear-gradient(135deg,#34d399,#a3e635); box-shadow:0 8px 24px rgba(52,211,153,.3); }
.pagehead h1 { margin:0 !important; padding:0 !important; font-size:1.7rem !important; color:#f4faf6 !important; line-height:1.2 !important; }
.pagehead .ttl { font-size:1.75rem; font-weight:800; letter-spacing:-.02em; color:#f4faf6; line-height:1.2; }
.pagehead span { color:var(--muted); font-size:.95rem; }
.card { background:linear-gradient(180deg,rgba(255,255,255,.035),rgba(255,255,255,.015)); border:1px solid var(--line); border-radius:18px; padding:20px 22px; min-height:128px; height:100%;
  transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease; }
.card:hover { transform:translateY(-3px); border-color:rgba(52,211,153,.45); box-shadow:0 14px 36px rgba(0,0,0,.4); }
.card h4 { margin:10px 0 6px 0; color:#f1f7f3; font-size:1.02rem; font-weight:650; }
.card p, .card li { color:#9db3a3; font-size:.9rem; line-height:1.55; margin:0; }
.card ul { padding-left:18px; margin:6px 0 0 0; }
.ico { width:40px; height:40px; border-radius:11px; display:flex; align-items:center; justify-content:center; background:rgba(52,211,153,.1); border:1px solid rgba(52,211,153,.25); color:var(--g); }
.stat { position:relative; background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.015)); border:1px solid var(--line); border-radius:18px; padding:20px 22px; overflow:hidden; }
.stat:after { content:""; position:absolute; right:-30px; top:-30px; width:110px; height:110px; border-radius:50%; background:radial-gradient(circle, var(--c,#34d399) 0%, transparent 70%); opacity:.22; }
.stat .v { font-family:var(--mono); font-size:2.05rem; font-weight:700; color:#f4faf6; line-height:1.1; }
.stat .l { color:var(--muted); font-size:.85rem; margin-top:6px; }
.stat .bar { height:3px; border-radius:3px; background:var(--c,#34d399); width:42px; margin-bottom:12px; }
.flow { display:grid; grid-template-columns:repeat(6,1fr); gap:12px; margin:8px 0 6px 0; position:relative; }
.step { position:relative; background:var(--surf); border:1px solid var(--line); border-radius:16px; padding:16px; }
.step .n { font-family:var(--mono); font-size:.72rem; color:var(--g); letter-spacing:.1em; }
.step b { display:block; color:#f1f7f3; margin:8px 0 3px 0; font-size:.98rem; }
.step div { color:var(--muted); font-size:.82rem; line-height:1.45; }
.step:not(:last-child):after { content:""; position:absolute; right:-13px; top:50%; width:14px; height:2px; background:linear-gradient(90deg,var(--g),transparent); }
.outcome { border-radius:18px; padding:20px 22px; background:var(--surf); border:1px solid var(--line); position:relative; overflow:hidden; min-height:128px; }
.outcome:before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:var(--c); box-shadow:0 0 24px var(--c); }
.outcome h4 { margin:10px 0 6px 0; color:#f1f7f3; font-size:1.05rem; } .outcome p { margin:0; color:#9db3a3; font-size:.88rem; line-height:1.5; }
.dot { display:inline-block; width:9px; height:9px; border-radius:50%; background:var(--c); box-shadow:0 0 12px var(--c); margin-right:8px; }
.verdict { position:relative; overflow:hidden; border-radius:22px; padding:26px 30px; border:1px solid var(--c); background:radial-gradient(420px 200px at 0% 0%, color-mix(in srgb, var(--c) 22%, transparent), transparent 70%), var(--surf); box-shadow:0 20px 50px rgba(0,0,0,.4), 0 0 0 1px color-mix(in srgb, var(--c) 18%, transparent); }
.verdict .eyebrow { color:var(--c); }
.verdict .big { font-size:2.5rem; font-weight:800; letter-spacing:-.03em; color:#fff; margin:6px 0 6px 0; display:flex; align-items:center; gap:14px; }
.verdict .big .ring { width:46px; height:46px; border-radius:50%; display:flex; align-items:center; justify-content:center; background:var(--c); color:#0a100d; }
.verdict .sub { color:#b4c7ba; font-size:.96rem; line-height:1.5; }
.chip { display:inline-flex; align-items:center; gap:7px; padding:6px 13px; border-radius:999px; font-size:.8rem; font-weight:600; margin:10px 8px 0 0; border:1px solid; }
.chip.ok { color:#6ee7b7; background:rgba(52,211,153,.09); border-color:rgba(52,211,153,.35); }
.chip.warn { color:#fcd34d; background:rgba(251,191,36,.09); border-color:rgba(251,191,36,.35); }
.chip.bad { color:#fca5a5; background:rgba(248,113,113,.09); border-color:rgba(248,113,113,.35); }
.chip.info { color:#93c5fd; background:rgba(96,165,250,.09); border-color:rgba(96,165,250,.35); }
.notice { display:flex; gap:12px; align-items:flex-start; border-radius:14px; padding:14px 18px; margin:12px 0; border:1px solid; font-size:.93rem; line-height:1.55; }
.notice svg { flex:none; margin-top:2px; }
.notice.amber { color:#fde7b0; background:rgba(251,191,36,.07); border-color:rgba(251,191,36,.3); }
.notice.blue { color:#cfe3fb; background:rgba(96,165,250,.07); border-color:rgba(96,165,250,.3); }
.notice.red { color:#fcd0d0; background:rgba(248,113,113,.08); border-color:rgba(248,113,113,.35); }
.stTabs [data-baseweb="tab-list"] { gap:4px; border-bottom:1px solid var(--line); }
.stTabs [data-baseweb="tab"] { padding:10px 16px; font-weight:600; color:var(--muted); }
.stTabs [aria-selected="true"] { color:var(--g) !important; }
div[data-testid="stMetric"] { background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.015)); border:1px solid var(--line); border-radius:16px; padding:14px 18px; }
div[data-testid="stMetricValue"] { font-family:var(--mono); }
.stButton button, .stDownloadButton button { border-radius:12px; font-weight:600; border:1px solid var(--line); background:var(--surf); transition:all .2s ease; }
.stButton button:hover, .stDownloadButton button:hover { border-color:var(--g); color:var(--g); transform:translateY(-1px); }
[data-testid="stExpander"] { border:1px solid var(--line); border-radius:16px; background:rgba(255,255,255,.02); }
[data-testid="stImage"] img { border-radius:12px; background:#fff; padding:6px; }
[data-testid="stFileUploaderDropzone"] { border:1.5px dashed rgba(52,211,153,.4); border-radius:16px; background:rgba(52,211,153,.04); }
.footer { text-align:center; color:#5f7566; font-size:.78rem; margin-top:40px; padding-top:18px; border-top:1px solid var(--line); letter-spacing:.02em; }
@media (max-width: 900px) { .flow { grid-template-columns:repeat(2,1fr);} .step:not(:last-child):after { display:none; } .hero svg.art { display:none; } .hero h1 { font-size:2rem; } }
</style>
"""

HERO_ART = """
<svg class="art" width="430" height="290" viewBox="0 0 430 290" xmlns="http://www.w3.org/2000/svg" fill="none">
 <defs>
  <linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7efc9"/><stop offset="1" stop-color="#d8c27a"/></linearGradient>
  <filter id="glow"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <linearGradient id="sc" x1="0" x2="1"><stop offset="0" stop-color="#34d399" stop-opacity="0"/><stop offset=".5" stop-color="#34d399"/><stop offset="1" stop-color="#34d399" stop-opacity="0"/></linearGradient>
 </defs>
 <g opacity=".9">
  <ellipse cx="215" cy="150" rx="150" ry="108" stroke="#34d399" stroke-opacity=".18" stroke-dasharray="3 7"/>
  <ellipse cx="215" cy="150" rx="112" ry="78" stroke="#34d399" stroke-opacity=".25" stroke-dasharray="3 7"/>
 </g>
 <g transform="rotate(-24 215 150)">
  <ellipse cx="215" cy="150" rx="122" ry="40" fill="url(#gr)" filter="url(#glow)" opacity=".96"/>
  <ellipse cx="215" cy="140" rx="104" ry="14" fill="#fff" opacity=".28"/>
  <path d="M93 150h244" stroke="#0a100d" stroke-opacity=".55" stroke-dasharray="5 5"/>
  <path d="M215 110v80" stroke="#0a100d" stroke-opacity=".55" stroke-dasharray="5 5"/>
  <circle cx="215" cy="150" r="4" fill="#0a100d"/>
  <g stroke="#34d399" stroke-width="1.5"><path d="M93 104v-14M337 104v-14"/><path d="M93 96h244" stroke-dasharray="2 4"/></g>
 </g>
 <g style="animation:drift 5s ease-in-out infinite">
  <rect x="268" y="18" width="150" height="58" rx="14" fill="#0b140f" stroke="#34d399" stroke-opacity=".45"/>
  <text x="284" y="40" fill="#8aa093" font-size="11" font-family="Inter,sans-serif">P(Jasmine)</text>
  <text x="284" y="64" fill="#34d399" font-size="22" font-weight="700" font-family="JetBrains Mono,monospace">96.9%</text>
  <rect x="372" y="48" width="34" height="6" rx="3" fill="#34d399" opacity=".25"/><rect x="372" y="48" width="31" height="6" rx="3" fill="#34d399"/>
 </g>
 <g style="animation:drift 6s ease-in-out infinite .8s">
  <rect x="6" y="196" width="168" height="64" rx="14" fill="#0b140f" stroke="#60a5fa" stroke-opacity=".4"/>
  <text x="22" y="218" fill="#8aa093" font-size="11" font-family="Inter,sans-serif">Conformal set</text>
  <rect x="22" y="228" width="62" height="20" rx="10" fill="#34d399" fill-opacity=".15" stroke="#34d399" stroke-opacity=".5"/>
  <text x="34" y="242" fill="#6ee7b7" font-size="11" font-weight="600" font-family="Inter,sans-serif">Jasmine</text>
 </g>
 <g style="animation:drift 7s ease-in-out infinite 1.6s">
  <rect x="300" y="226" width="118" height="46" rx="12" fill="#0b140f" stroke="#fbbf24" stroke-opacity=".4"/>
  <circle cx="319" cy="249" r="5" fill="#34d399" style="animation:pulse 2s infinite"/>
  <text x="332" y="253" fill="#d7e6dc" font-size="11" font-family="Inter,sans-serif">In-distribution</text>
 </g>
 <rect x="70" y="60" width="290" height="2" fill="url(#sc)" style="animation:scan 4.5s ease-in-out infinite"/>
</svg>
"""


# --- light theme: overrides on top of the dark CSS above ---------------------------
LIGHT_CSS = """
<style>
:root { --g:#047857; --lime:#4d7c0f; --ink:#14231a; --muted:#56695d; --line:#dbd8cb; --surf:#f8f6ef; --bg:#eeece4; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#f8f6ef 0%,#e9e7de 100%); }
.brand b, .card h4, .step b, .outcome h4, .stat .v, .hero h1, .pagehead .ttl, .verdict .big { color:#0f1f16; }
.pagehead h1 { color:#0f1f16 !important; }
.hero { border-color:rgba(4,120,87,.22); background: radial-gradient(520px 300px at 82% 40%, rgba(52,211,153,.22), transparent 65%), linear-gradient(135deg,#f8f6ef 0%,#ecefe4 100%);
  box-shadow: 0 24px 60px rgba(20,60,40,.10); }
.hero:before { background-image: linear-gradient(rgba(4,80,55,.07) 1px, transparent 1px), linear-gradient(90deg, rgba(4,80,55,.07) 1px, transparent 1px); }
.hero h1 em { background:linear-gradient(90deg,#047857,#4d7c0f); -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero p, .verdict .sub { color:#3f5347; }
.hero svg.art rect[fill="#0b140f"] { fill:#f8f6ef; }
.hero svg.art text[fill="#8aa093"] { fill:#56695d; }
.hero svg.art text[fill="#34d399"], .hero svg.art text[fill="#6ee7b7"] { fill:#047857; }
.hero svg.art text[fill="#d7e6dc"] { fill:#14231a; }
.pill { color:#065f46; }
.card, .stat, div[data-testid="stMetric"] { background:#f8f6ef; }
.card, .stat, .step, .outcome, div[data-testid="stMetric"] { box-shadow:0 4px 16px rgba(20,60,40,.06); }
.card p, .card li, .outcome p { color:#4a5d51; }
.card:hover { box-shadow:0 14px 32px rgba(20,60,40,.12); }
.verdict { box-shadow:0 16px 40px rgba(20,60,40,.10); }
.chip.ok { color:#047857; } .chip.warn { color:#92400e; } .chip.bad { color:#b91c1c; } .chip.info { color:#1d4ed8; }
.notice.amber { color:#78350f; background:rgba(251,191,36,.14); border-color:rgba(180,83,9,.3); }
.notice.blue { color:#1e3a8a; background:rgba(96,165,250,.12); border-color:rgba(37,99,235,.25); }
.notice.red { color:#7f1d1d; background:rgba(248,113,113,.12); border-color:rgba(185,28,28,.28); }
[data-testid="stExpander"] { background:#f8f6ef; }
[data-testid="stImage"] img { border:1px solid var(--line); }
.footer { color:#6b7f72; }
</style>
"""

THEMES = {
    "dark": {"primaryColor": "#34d399", "backgroundColor": "#0a100d", "secondaryBackgroundColor": "#111a15",
             "textColor": "#e6efe9", "borderColor": "#1f2e25"},
    "light": {"primaryColor": "#047857", "backgroundColor": "#eeece4", "secondaryBackgroundColor": "#e6e4da",
              "textColor": "#14231a", "borderColor": "#dbd8cb"},
}

# chart colours per theme
_CHART = {
    "dark": {"text": "#cfe0d4", "strong": "#f4faf6", "muted": "#8aa093", "legend": "#9db3a3", "surf": "#111a15", "bg": "#0a100d",
             "tick": "#3a4d41", "ticktext": "#6d8274", "grid": "rgba(255,255,255,.06)", "axis": "rgba(255,255,255,.1)", "fill": "rgba(255,255,255,.07)"},
    "light": {"text": "#27392e", "strong": "#0f1f16", "muted": "#56695d", "legend": "#4a5d51", "surf": "#f8f6ef", "bg": "#eeece4",
              "tick": "#9fb3a6", "ticktext": "#56695d", "grid": "rgba(15,31,22,.08)", "axis": "rgba(15,31,22,.18)", "fill": "rgba(15,31,22,.06)"},
}


def mode():
    return "light" if st.get_option("theme.base") == "light" else "dark"


def col(key):
    return _CHART[mode()][key]


def theme_switch():
    """Sidebar toggle. Streamlit's theme is a server-wide setting, so the choice applies to every open tab."""
    light = st.sidebar.toggle("Light theme", value=mode() == "light")
    want = "light" if light else "dark"
    if want != mode():
        st_config.set_option("theme.base", want)
        for k, v in THEMES[want].items():
            st_config.set_option(f"theme.{k}", v)
        st.rerun()


# --- page scaffolding --------------------------------------------------------------
def setup(title, icon_name, subtitle=""):
    st.set_page_config(page_title=title if title == "RiceTrust AI" else f"{title} - RiceTrust AI", page_icon=":material/grain:", layout="wide")
    theme_switch()
    st.markdown(CSS + (LIGHT_CSS if mode() == "light" else ""), unsafe_allow_html=True)
    if title != "RiceTrust AI":
        st.markdown(f"<div class='pagehead'><div class='ic'>{icon(icon_name, 22, '#0a100d', 2)}</div>"
                    f"<div><div class='ttl'>{title}</div><span>{subtitle}</span></div></div>", unsafe_allow_html=True)


def hero(eyebrow, title_html, text, tags=()):
    t = "".join(f"<span class='pill'>{x}</span>" for x in tags)
    st.markdown(f"<div class='hero'>{HERO_ART}<div class='txt'><div class='eyebrow'>{eyebrow}</div><h1>{title_html}</h1>"
                f"<p>{text}</p>{t}</div></div>", unsafe_allow_html=True)


def stat(value, label, color=GREEN):
    return f"<div class='stat' style='--c:{color}'><div class='bar'></div><div class='v'>{value}</div><div class='l'>{label}</div></div>"


def card(title, body, icon_name="layers"):
    return f"<div class='card'><div class='ico'>{icon(icon_name, 20)}</div><h4>{title}</h4><p>{body}</p></div>"


def outcome(name, text):
    c = PALETTE[name]
    return f"<div class='outcome' style='--c:{c}'><h4><span class='dot'></span>{name}</h4><p>{text}</p></div>"


def chip(text, kind="info"):
    return f"<span class='chip {kind}'>{text}</span>"


def notice(text, kind="blue"):
    kind = kind if kind in ("blue", "amber", "red") else "blue"
    ic = {"blue": "activity", "amber": "alert", "red": "alert"}[kind]
    col = {"blue": "#60a5fa", "amber": "#fbbf24", "red": "#f87171"}[kind]
    st.markdown(f"<div class='notice {kind}'>{icon(ic, 20, col)}<div>{text}</div></div>", unsafe_allow_html=True)


def footer():
    st.markdown("<div class='footer'>RiceTrust AI &nbsp;|&nbsp; AI Lab Project &nbsp;|&nbsp; Not an adulteration detector &nbsp;|&nbsp; "
                "Unknown means unlike the training data</div>", unsafe_allow_html=True)


# --- charts ------------------------------------------------------------------------
def style_fig(fig, h=340):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=44, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, Segoe UI, sans-serif", color=col("text"), size=13),
                      title=dict(font=dict(size=15, color=col("strong")), x=0.0),
                      legend=dict(orientation="h", y=-0.18, font=dict(color=col("legend"))),
                      hoverlabel=dict(bgcolor=col("surf"), bordercolor="#34d399", font_color=col("strong")))
    fig.update_xaxes(gridcolor=col("grid"), zerolinecolor=col("axis"), linecolor=col("axis"))
    fig.update_yaxes(gridcolor=col("grid"), zerolinecolor=col("axis"), linecolor=col("axis"))
    return fig


def donut(labels, values, h=320, center=""):
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=.68, sort=False, textinfo="percent",
                           marker=dict(colors=[PALETTE.get(k, "#64748b") for k in labels], line=dict(color=col("bg"), width=3))))
    fig.update_layout(annotations=[dict(text=center, x=.5, y=.5, showarrow=False, font=dict(size=15, color=col("muted")))])
    return style_fig(fig, h)


def gauge(p_jasmine):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=p_jasmine * 100, number={"suffix": "%", "font": {"size": 44, "family": "JetBrains Mono", "color": col("strong")}},
        title={"text": "Calibrated P(Jasmine)", "font": {"size": 14, "color": col("muted")}},
        gauge={"axis": {"range": [0, 100], "tickcolor": col("tick"), "tickfont": {"color": col("ticktext")}}, "bar": {"color": "#34d399", "thickness": 0.3},
               "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
               "steps": [{"range": [0, 50], "color": "rgba(96,165,250,.22)"}, {"range": [50, 100], "color": "rgba(52,211,153,.16)"}],
               "threshold": {"line": {"color": "#fbbf24", "width": 3}, "thickness": 0.85, "value": 50}}))
    return style_fig(fig, 260)


def shap_bars(names, values, data, h=420):
    """Horizontal contribution bars (replaces the matplotlib waterfall): green pushes toward Jasmine, blue toward Gonen."""
    order = sorted(range(len(values)), key=lambda i: abs(values[i]))
    fig = go.Figure(go.Bar(
        y=[f"{names[i]} = {data[i]:.4g}" for i in order], x=[values[i] for i in order], orientation="h",
        marker_color=[PALETTE["Jasmine"] if values[i] >= 0 else PALETTE["Gonen"] for i in order],
        text=[f"{values[i]:+.2f}" for i in order], textposition="outside", cliponaxis=False))
    fig.update_layout(title="Feature contributions to this decision (log-odds)", xaxis_title="pushes toward Gonen  <  0  >  pushes toward Jasmine")
    return style_fig(fig, h)
