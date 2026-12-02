"""CIVICSHIELD interactive Nairobi urban resilience command centre."""
from __future__ import annotations
import copy
import json
import pandas as pd
import plotly.express as px
import plotly.io as pio
import streamlit as st
from src.civicshield.analysis import run_analysis
from src.civicshield.hazards import STRATEGIES
from src.civicshield.visuals import city_network_3d_html, city_network_figure
from src.civicshield.routing import route_path
import streamlit.components.v1 as components


# Branded Plotly template used by all analytical charts.
_modern_template = copy.deepcopy(pio.templates["plotly_white"])
_modern_template.layout.update(
    paper_bgcolor="rgba(255,255,255,0)",
    plot_bgcolor="rgba(255,255,255,0)",
    font={"family": "DM Sans, Inter, sans-serif", "size": 12, "color": "#526176"},
    colorway=["#27B69A", "#1E3A5F", "#27A9C0", "#D8AC58", "#9278D6", "#5E9F84"],
    title={
        "font": {"family": "Manrope, DM Sans, sans-serif", "size": 16, "color": "#17243A"},
        "x": 0.025,
        "xanchor": "left",
    },
    xaxis={
        "showgrid": True,
        "gridcolor": "#E8EEF5",
        "zeroline": False,
        "linecolor": "#DCE5EE",
        "ticks": "outside",
        "tickfont": {"color": "#718096", "size": 11},
    },
    yaxis={
        "showgrid": True,
        "gridcolor": "#E8EEF5",
        "zeroline": False,
        "linecolor": "#DCE5EE",
        "ticks": "outside",
        "tickfont": {"color": "#718096", "size": 11},
    },
    legend={"bgcolor": "rgba(255,255,255,0)", "font": {"size": 11, "color": "#526176"}},
    hoverlabel={
        "bgcolor": "#14243A",
        "bordercolor": "#27B69A",
        "font": {"color": "#F8FAFC", "family": "DM Sans, sans-serif", "size": 12},
    },
    margin={"l": 48, "r": 24, "t": 62, "b": 46},
)
pio.templates["portfolio_modern"] = _modern_template
pio.templates.default = "portfolio_modern"

st.set_page_config(page_title="CIVICSHIELD | Nairobi Urban Resilience",page_icon="🛡️",layout="wide")
st.markdown("""
<style>
@import url("https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700&display=swap");

.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:#F3F6F9!important;color:#17243A!important}
.block-container{max-width:1500px;padding-top:1.25rem}
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3,[data-testid="stWidgetLabel"],
[data-testid="stMetricLabel"],[data-testid="stMetricValue"],label{color:#17243A!important}
[data-testid="stMetric"]{background:#fff!important;border:1px solid #E1E8EF;border-radius:14px;padding:13px}
.hero{padding:1.8rem 2rem;border-radius:20px;color:#fff;background:linear-gradient(115deg,#12263A,#176F73);margin-bottom:1rem}
.hero h1{color:#fff!important;font-size:2.55rem}.hero p,.hero div{color:#E1F0F0!important}
.small-note{font-size:.85rem;color:#52657A}

[data-testid="stSidebar"]{background:#fff;border-right:1px solid #dce6e9}
[data-testid="stMetric"],[data-testid="stPlotlyChart"],[data-testid="stDataFrame"]{transition:box-shadow .18s ease,border-color .18s ease}
[data-testid="stMetric"]:hover,[data-testid="stPlotlyChart"]:hover{box-shadow:0 10px 26px rgba(18,38,58,.09);border-color:#b9d2d0}
.stButton>button,.stDownloadButton>button{min-height:2.55rem;border-radius:10px;font-weight:650;transition:all .16s ease}
.stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-1px);box-shadow:0 7px 18px rgba(18,38,58,.13)}
[data-testid="stTabs"] [data-baseweb="tab-list"]{gap:7px;border-bottom:1px solid #dce6e9}
[data-testid="stTabs"] button[role="tab"]{padding:.72rem .9rem;font-weight:650;color:#40566a!important}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:#176f73!important}
.section-kicker{font-size:.69rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#16877f;margin:.3rem 0 .2rem}
.section-title{font-size:1.4rem;font-weight:760;letter-spacing:-.025em;color:#17243a;margin:0}
.section-copy{color:#64748b;font-size:.9rem;margin:.2rem 0 1rem}
@media(max-width:900px){.block-container{padding-left:1rem;padding-right:1rem}.hero{padding:1.5rem}}
@media(max-width:600px){.block-container{padding-top:.8rem}.hero h1{font-size:1.85rem}.section-title{font-size:1.2rem}[data-testid="stMetric"]{padding:10px}}
button:focus-visible,input:focus-visible{outline:3px solid rgba(22,135,127,.35)!important;outline-offset:2px}

/* Premium product-shell design system */
:root{--brand-accent:#27B69A;--brand-accent-rgb:39,182,154;--brand-dark:#102A2B;--brand-mid:#174E4B;--brand-deep:#8A6634}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:radial-gradient(ellipse at 92% 0%,rgba(39,182,154,.075),transparent 31%),linear-gradient(180deg,#f8faff 0%,#f2f5fa 100%)!important}
[data-testid="stHeader"]{background:rgba(248,250,255,.78)!important;backdrop-filter:blur(14px)}
.block-container{max-width:1580px!important;padding-top:1.15rem!important;padding-bottom:3.2rem!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#102A2B 0%,#174E4B 58%,#8A6634 100%)!important;border-right:1px solid rgba(255,255,255,.08)!important}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:transparent!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,[data-testid="stSidebar"] label,[data-testid="stSidebar"] [data-testid="stWidgetLabel"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#d9e4f2!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong{color:#fff!important}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.12)!important}
.product-brand{display:flex;align-items:center;gap:12px;padding:13px 12px;margin:0 0 15px;border:1px solid rgba(255,255,255,.13);border-radius:16px;background:linear-gradient(135deg,rgba(255,255,255,.11),rgba(255,255,255,.035));box-shadow:0 12px 28px rgba(0,0,0,.12)}
.product-mark{display:grid;place-items:center;flex:0 0 42px;height:42px;border-radius:13px;color:#fff;font-size:22px;font-weight:800;background:linear-gradient(145deg,var(--brand-accent),var(--brand-deep));box-shadow:0 7px 18px rgba(39,182,154,.25)}
.product-copy{display:flex;flex:1;min-width:0;flex-direction:column;gap:3px}.product-copy strong{font-size:.78rem;letter-spacing:.09em;line-height:1.2;color:#fff}.product-copy span{font-size:.62rem;letter-spacing:.12em;text-transform:uppercase;color:#aebed1}.product-index{font-size:.7rem;font-weight:800;color:#cbd8e8;border-left:1px solid rgba(255,255,255,.14);padding-left:10px}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]{gap:6px}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label{width:100%;padding:9px 11px;border:1px solid transparent;border-radius:11px;background:rgba(255,255,255,.035);transition:all .16s ease}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:hover{background:rgba(255,255,255,.09);border-color:rgba(255,255,255,.1)}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:has(input:checked){background:linear-gradient(100deg,rgba(39,182,154,.28),rgba(255,255,255,.075));border-color:rgba(39,182,154,.48);box-shadow:inset 3px 0 0 var(--brand-accent)}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{font-size:.84rem;font-weight:620;color:#dce8f5!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{color:#fff!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{background:rgba(255,255,255,.09)!important;border-color:rgba(255,255,255,.18)!important;color:#fff!important}
[data-testid="stSidebar"] [data-baseweb="select"] input{color:#fff!important}
[data-testid="stSidebar"] .stButton>button{border:1px solid rgba(255,255,255,.18)!important;border-radius:11px!important;background:rgba(255,255,255,.085)!important;color:#f7fbff!important;font-weight:680;transition:all .16s ease}
[data-testid="stSidebar"] .stButton>button:hover{background:rgba(39,182,154,.22)!important;border-color:rgba(39,182,154,.48)!important;transform:translateY(-1px)}
.hero{position:relative;isolation:isolate;overflow:hidden;border:1px solid rgba(255,255,255,.12)!important;border-radius:25px!important;padding:2.35rem 2.55rem!important;background:radial-gradient(circle at 83% 22%,rgba(39,182,154,.34),transparent 27%),linear-gradient(118deg,#102A2B 0%,#174E4B 58%,#8A6634 100%)!important;box-shadow:0 22px 55px rgba(17,31,53,.18)!important}
.hero:before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;opacity:.18;background-image:linear-gradient(rgba(255,255,255,.22) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.22) 1px,transparent 1px);background-size:34px 34px;mask-image:linear-gradient(90deg,transparent 5%,#000 100%)}
.hero:after{content:"";position:absolute;z-index:-1;width:310px;height:310px;right:-95px;top:-180px;border:1px solid rgba(255,255,255,.23);border-radius:50%;box-shadow:0 0 0 32px rgba(255,255,255,.045),0 0 0 70px rgba(255,255,255,.025)}
.hero h1{font-size:clamp(2.25rem,4.5vw,3.55rem)!important;letter-spacing:-.055em!important;line-height:1.02!important;color:#fff!important}
.hero p{font-size:.98rem!important;max-width:900px!important;color:#e5eef8!important}
.hero .eyebrow{font-size:.68rem!important;letter-spacing:.19em!important;color:#c8dcf3!important}
.section-title{font-size:1.5rem!important;letter-spacing:-.04em!important;font-weight:790!important}
.section-copy{font-size:.92rem!important;line-height:1.55!important;color:#697b91!important}
.section-kicker{letter-spacing:.17em!important;font-size:.67rem!important;color:var(--brand-accent)!important}
[data-testid="stMetric"]{position:relative;overflow:hidden;background:linear-gradient(180deg,#fff 0%,#fbfcff 100%)!important;border:1px solid #e1e8f1!important;border-radius:17px!important;padding:17px 18px!important;box-shadow:0 8px 22px rgba(22,42,70,.055)!important;transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease}
[data-testid="stMetric"]:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,var(--brand-accent),var(--brand-deep))}
[data-testid="stMetric"]:hover{transform:translateY(-2px);box-shadow:0 15px 30px rgba(22,42,70,.1)!important;border-color:#cbd8e8!important}
[data-testid="stMetricLabel"] p{font-size:.76rem!important;font-weight:680!important;color:#708096!important}
[data-testid="stMetricValue"]{font-size:1.65rem!important;font-weight:790!important;letter-spacing:-.04em;color:#15263d!important}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"]{background:#fff!important;border:1px solid #e2e9f1!important;border-radius:17px!important;padding:9px!important;box-shadow:0 7px 20px rgba(22,42,70,.04)!important}
[data-testid="stTabs"] [data-baseweb="tab-list"]{gap:7px;border-bottom:1px solid #e3eaf2}
[data-testid="stTabs"] button[role="tab"]{border-radius:10px 10px 0 0;font-weight:680;padding:.75rem 1rem}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:var(--brand-accent)!important;border-bottom-color:var(--brand-accent)!important}
div[data-testid="stExpander"]{background:#fff;border:1px solid #e2e9f1;border-radius:13px;overflow:hidden}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea{border-radius:10px!important;border-color:#dbe4ee!important;background:#fff!important}
[data-baseweb="select"]>div{border-radius:10px!important;border-color:#dbe4ee!important}
.stButton>button,.stDownloadButton>button{min-height:2.65rem;border-radius:11px!important;font-weight:720!important;transition:transform .16s ease,box-shadow .16s ease,filter .16s ease}
.stButton>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"]{background:linear-gradient(110deg,var(--brand-accent),var(--brand-deep))!important;color:#fff!important;border:0!important;box-shadow:0 7px 18px rgba(39,182,154,.2)!important}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{filter:brightness(1.06);transform:translateY(-1px);box-shadow:0 11px 24px rgba(39,182,154,.26)!important}
.stDownloadButton>button{background:#fff!important;border:1px solid #d9e3ee!important;color:#304761!important}
.stDownloadButton>button:hover{border-color:var(--brand-accent)!important;transform:translateY(-1px)}
[data-testid="stAlert"]{border-radius:13px!important}
[data-testid="stProgressBar"]>div>div{background:linear-gradient(90deg,var(--brand-accent),var(--brand-deep))!important}
.footer{border-top:1px solid #e0e7f0;margin-top:2.2rem;padding-top:1.15rem;color:#75849a;font-size:.78rem}
button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid rgba(39,182,154,.34)!important;outline-offset:2px}
@media(max-width:900px){.block-container{padding-left:1rem!important;padding-right:1rem!important}.hero{padding:1.65rem!important}}
@media(max-width:600px){.block-container{padding-top:.75rem!important}.hero{border-radius:17px!important;padding:1.35rem!important}.hero h1{font-size:2rem!important}.section-title{font-size:1.2rem!important}[data-testid="stMetric"]{padding:11px!important}}


/* Modern product refinement: typography, surfaces, motion and responsive spacing */
html,body,[class*="css"]{font-family:"DM Sans","Inter",system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif!important}
h1,h2,h3,h4,[data-testid="stMetricValue"]{font-family:"Manrope","DM Sans",sans-serif!important}
[data-testid="stMain"]{background-image:radial-gradient(ellipse at 5% 18%,rgba(39,182,154,.045),transparent 28%)}
.product-topbar{
  position:relative;display:flex;align-items:center;justify-content:space-between;gap:14px;
  overflow:hidden;padding:11px 15px;margin:0 0 15px;border:1px solid rgba(218,228,240,.92);
  border-radius:16px;background:rgba(255,255,255,.78);
  box-shadow:0 8px 24px rgba(18,38,63,.045);backdrop-filter:blur(18px)
}
.product-topbar:after{content:"";position:absolute;right:-45px;top:-85px;width:180px;height:180px;border-radius:50%;background:radial-gradient(circle,rgba(39,182,154,.12),transparent 68%);pointer-events:none}
.product-topbar__left{display:flex;align-items:center;gap:11px;min-width:0}
.product-topbar__mark{display:grid;place-items:center;width:34px;height:34px;flex:0 0 34px;border-radius:11px;color:#fff;font-size:18px;font-weight:800;background:linear-gradient(145deg,#27B69A,#27B69A99);box-shadow:0 5px 14px rgba(39,182,154,.22)}
.product-topbar__identity{display:flex;flex-direction:column;gap:2px;min-width:0}
.product-topbar__identity strong{font-size:.72rem;letter-spacing:.1em;color:#182b43;line-height:1.2}
.product-topbar__identity small{font-size:.62rem;letter-spacing:.105em;text-transform:uppercase;color:#8290a3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.product-topbar__right{display:flex;align-items:center;gap:10px;z-index:1}
.product-topbar__tag{display:inline-flex;align-items:center;gap:7px;border:1px solid rgba(39,182,154,.2);border-radius:999px;padding:6px 10px;background:rgba(39,182,154,.07);font-size:.61rem;font-weight:800;letter-spacing:.1em;color:#3d526b;white-space:nowrap}
.product-topbar__dot{width:6px;height:6px;border-radius:50%;background:#27B69A;box-shadow:0 0 0 4px rgba(39,182,154,.12)}
.product-topbar__index{font-size:.62rem;font-weight:800;letter-spacing:.1em;color:#8a97a8;white-space:nowrap}
.hero{transition:box-shadow .22s ease,transform .22s ease}
.hero:hover{box-shadow:0 25px 62px rgba(17,31,53,.21)!important}
.hero h1{font-family:"Manrope","DM Sans",sans-serif!important}
.hero .chips span,.hero .hero-chip{backdrop-filter:blur(10px);transition:background .16s ease,border-color .16s ease,transform .16s ease}
.hero .chips span:hover,.hero .hero-chip:hover{background:rgba(255,255,255,.16);border-color:rgba(255,255,255,.36);transform:translateY(-1px)}
.section-title{font-family:"Manrope","DM Sans",sans-serif!important}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:17px!important;border-color:#e1e8f1!important;background:rgba(255,255,255,.7)!important}
[data-testid="stForm"]{padding:16px 17px!important;border:1px solid #e2e9f1!important;border-radius:17px!important;background:rgba(255,255,255,.76)!important;box-shadow:0 7px 22px rgba(22,42,70,.035)!important}
[data-testid="stPlotlyChart"]{transition:transform .18s ease,box-shadow .18s ease}
[data-testid="stPlotlyChart"]:hover{transform:translateY(-1px);box-shadow:0 13px 28px rgba(22,42,70,.075)!important}
[data-testid="stDataFrame"]{overflow:hidden}
[data-testid="stDataFrame"] iframe{border-radius:11px}
[data-testid="stTabs"] button[role="tab"]{transition:color .16s ease,background .16s ease}
[data-testid="stTabs"] button[role="tab"]:hover{background:rgba(39,182,154,.055)}
[data-testid="stExpander"] summary{font-weight:650}
.stButton>button,.stDownloadButton>button{letter-spacing:.005em}
.stButton>button:active,.stDownloadButton>button:active{transform:translateY(1px) scale(.995)}
[data-testid="stFileUploader"] section{border-radius:14px;border-color:#d7e2ed;background:rgba(255,255,255,.72)}
[data-testid="stAlert"]{box-shadow:0 4px 14px rgba(22,42,70,.035)}
[data-testid="stCaptionContainer"] p{letter-spacing:.005em}
@media(max-width:760px){
 .product-topbar{align-items:flex-start;padding:10px 11px}
 .product-topbar__right{flex-direction:column;align-items:flex-end;gap:5px}
 .product-topbar__index{font-size:.55rem}
 .product-topbar__tag{font-size:.55rem;padding:5px 8px}
 .product-topbar__identity small{max-width:180px}
}
@media(prefers-reduced-motion:reduce){
 *,*::before,*::after{scroll-behavior:auto!important;transition:none!important;animation:none!important}
}


/* GradeHelperAI-inspired premium product experience */
:root{
  --gh-navy:#123B70;
  --gh-blue:#2878D0;
  --gh-blue-deep:#1E5FA8;
  --gh-gold:#F4A62A;
  --gh-ink:#26384D;
  --gh-muted:#697B90;
  --gh-line:#E3EBF4;
  --gh-canvas:#F4F7FB;
}
html,body,[class*="css"]{font-family:"DM Sans",Inter,Arial,sans-serif!important}
h1,h2,h3,h4,[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3{font-family:"Manrope","DM Sans",sans-serif!important;letter-spacing:-.025em}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
  background:radial-gradient(ellipse at 92% 0%,rgba(40,120,208,.055),transparent 30%),linear-gradient(180deg,#F8FBFF 0%,var(--gh-canvas) 100%)!important;
  color:var(--gh-ink)!important;
}
[data-testid="stHeader"]{background:rgba(248,251,255,.88)!important;border-bottom:1px solid rgba(227,235,244,.72)!important;backdrop-filter:blur(14px)}
.block-container{max-width:1560px!important;padding:1.25rem clamp(1rem,2.2vw,2.15rem) 3.2rem!important}
[data-testid="stSidebar"]{
  background:#FFFFFF!important;
  border-right:1px solid var(--gh-line)!important;
  box-shadow:8px 0 24px rgba(18,59,112,.035)!important;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:#FFFFFF!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li{
  color:var(--gh-ink)!important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:var(--gh-muted)!important}
[data-testid="stSidebar"] hr{border-color:var(--gh-line)!important}
[data-testid="stSidebar"] .product-brand{
  background:linear-gradient(135deg,#FFFFFF 0%,#F4F8FD 100%)!important;
  border:1px solid var(--gh-line)!important;
  border-radius:16px!important;
  box-shadow:0 8px 22px rgba(18,59,112,.055)!important;
}
[data-testid="stSidebar"] .product-mark{
  background:linear-gradient(145deg,var(--gh-blue),var(--gh-navy))!important;
  color:#FFFFFF!important;
  box-shadow:0 7px 18px rgba(40,120,208,.22)!important;
}
[data-testid="stSidebar"] .product-copy strong{color:var(--gh-navy)!important;font-family:"Manrope","DM Sans",sans-serif!important}
[data-testid="stSidebar"] .product-copy span{color:var(--gh-muted)!important}
[data-testid="stSidebar"] .product-index{color:var(--gh-blue)!important;border-left-color:var(--gh-line)!important}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]{gap:5px!important}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label{
  width:100%!important;
  padding:9px 11px!important;
  margin:1px 0!important;
  border:1px solid transparent!important;
  border-radius:11px!important;
  background:transparent!important;
  transition:background .16s ease,border-color .16s ease,transform .16s ease!important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:hover{
  background:#F4F8FD!important;border-color:#E5EEF8!important;transform:translateX(1px)
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:has(input:checked){
  background:#EAF3FF!important;
  border-color:#D7E8FA!important;
  box-shadow:inset 3px 0 0 var(--gh-blue)!important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:#52677F!important;font-size:.84rem!important;font-weight:620!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{color:var(--gh-navy)!important;font-weight:760!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{
  background:#FFFFFF!important;border:1px solid #DCE6F0!important;border-radius:10px!important;color:var(--gh-ink)!important
}
[data-testid="stSidebar"] .stButton>button,
[data-testid="stSidebar"] .stDownloadButton>button{
  background:#F1F6FC!important;color:var(--gh-navy)!important;border:1px solid #D7E5F4!important;border-radius:11px!important;font-weight:700!important
}
[data-testid="stSidebar"] .stButton>button:hover,
[data-testid="stSidebar"] .stDownloadButton>button:hover{
  background:#E6F1FD!important;border-color:#BFD7F1!important;box-shadow:0 6px 16px rgba(40,120,208,.10)!important
}
.hero{
  position:relative!important;isolation:isolate!important;overflow:hidden!important;
  border:1px solid rgba(255,255,255,.22)!important;border-radius:24px!important;
  padding:2.15rem 2.35rem!important;margin-bottom:1.15rem!important;
  background:radial-gradient(circle at 88% 18%,rgba(244,166,42,.22),transparent 24%),linear-gradient(118deg,#123B70 0%,#1D5794 66%,#2878D0 115%)!important;
  box-shadow:0 18px 42px rgba(18,59,112,.15)!important;
}
.hero .eyebrow{display:block!important;position:relative!important;z-index:1!important;margin:0 0 1rem!important;padding-top:.2rem!important;font-size:.68rem!important;line-height:1.45!important;color:#F8D99F!important;font-weight:800!important;letter-spacing:.16em!important}
.hero h1{font-family:"Manrope","DM Sans",sans-serif!important;color:#FFFFFF!important;letter-spacing:-.045em!important;line-height:1.08!important}
.hero p{color:#E5EFFA!important;line-height:1.68!important}
.hero .chips span,.hero .hero-chip{border-color:rgba(255,255,255,.25)!important;background:rgba(255,255,255,.09)!important;backdrop-filter:blur(10px)}
.product-topbar{
  background:rgba(255,255,255,.94)!important;border:1px solid var(--gh-line)!important;border-radius:15px!important;
  box-shadow:0 7px 20px rgba(18,59,112,.045)!important;
}
.product-topbar__mark{background:linear-gradient(145deg,var(--gh-blue),var(--gh-navy))!important;color:#FFFFFF!important}
.product-topbar__identity strong{color:var(--gh-navy)!important}
.product-topbar__identity small{color:var(--gh-muted)!important}
.section-kicker,.kicker{color:var(--gh-blue)!important;letter-spacing:.14em!important}
.section-title{font-family:"Manrope","DM Sans",sans-serif!important;color:var(--gh-navy)!important}
.section-copy{color:var(--gh-muted)!important}
[data-testid="stMetric"]{
  background:#FFFFFF!important;border:1px solid var(--gh-line)!important;border-radius:17px!important;
  padding:15px 17px!important;box-shadow:0 5px 17px rgba(18,59,112,.045)!important;
  transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease!important;
}
[data-testid="stMetric"]:hover{
  transform:translateY(-2px);border-color:#C9DDF2!important;box-shadow:0 12px 26px rgba(18,59,112,.085)!important
}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p{color:var(--gh-muted)!important;font-weight:650!important}
[data-testid="stMetricValue"]{color:var(--gh-navy)!important;font-family:"Manrope","DM Sans",sans-serif!important;font-weight:800!important}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"],[data-testid="stTable"]{
  background:#FFFFFF!important;border:1px solid var(--gh-line)!important;border-radius:16px!important;
  box-shadow:0 5px 18px rgba(18,59,112,.035)!important;
}
[data-testid="stTabs"] [data-baseweb="tab-list"]{
  gap:6px!important;padding:5px!important;background:#EAF1F8!important;border:0!important;border-radius:13px!important
}
[data-testid="stTabs"] button[role="tab"]{
  border:0!important;border-radius:9px!important;padding:.62rem .95rem!important;
  color:#60758C!important;font-weight:680!important;transition:background .16s ease,color .16s ease!important
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{
  background:#FFFFFF!important;color:var(--gh-navy)!important;box-shadow:0 2px 8px rgba(18,59,112,.09)!important
}
.stButton>button,.stDownloadButton>button{
  min-height:2.55rem!important;border-radius:11px!important;font-weight:700!important;
  border:1px solid #D5E4F3!important;background:#F1F6FC!important;color:var(--gh-navy)!important;
  transition:transform .16s ease,box-shadow .16s ease,background .16s ease!important
}
.stButton>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"]{
  background:linear-gradient(110deg,#2878D0,#1F5FA8)!important;color:#FFFFFF!important;border:0!important;
  box-shadow:0 7px 18px rgba(40,120,208,.19)!important
}
.stButton>button:hover,.stDownloadButton>button:hover{
  transform:translateY(-1px)!important;box-shadow:0 8px 19px rgba(18,59,112,.12)!important;border-color:#BFD6EE!important
}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{
  background:linear-gradient(110deg,#1F6CBF,#174F91)!important;color:#FFFFFF!important
}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,[data-baseweb="select"]>div{
  border-radius:10px!important;border-color:#D9E4EF!important;background:#FFFFFF!important
}
[data-testid="stTextInput"] input:focus,[data-testid="stTextArea"] textarea:focus,[data-testid="stNumberInput"] input:focus{
  border-color:var(--gh-blue)!important;box-shadow:0 0 0 3px rgba(40,120,208,.12)!important
}
div[data-testid="stExpander"],[data-testid="stForm"]{
  background:#FFFFFF!important;border:1px solid var(--gh-line)!important;border-radius:14px!important
}
.notice,.callout{
  border:1px solid #D7E7F7!important;background:#EEF6FF!important;color:#31516F!important;border-radius:13px!important
}
.footer{border-top:1px solid var(--gh-line)!important;color:var(--gh-muted)!important}
button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid rgba(40,120,208,.30)!important;outline-offset:2px}
@media(max-width:900px){
  .block-container{padding-left:1rem!important;padding-right:1rem!important}
  .hero{padding:1.55rem!important;border-radius:18px!important}
}
@media(max-width:600px){
  .block-container{padding-top:.8rem!important}
  .hero h1{font-size:1.95rem!important}
  .section-title{font-size:1.2rem!important}
  [data-testid="stMetric"]{padding:11px!important}
  [data-testid="stTabs"] [data-baseweb="tab-list"]{overflow-x:auto!important}
}
@media(prefers-reduced-motion:reduce){
  *,*::before,*::after{scroll-behavior:auto!important;transition:none!important;animation:none!important}
}


/* Accessibility contrast repair: keep every label readable on the light workspace. */
:root{
  --gh-ink:#1f2f43;
  --gh-muted:#53657a;
  --gh-subtle:#5d6f83;
}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
  color:#26384d!important;
}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] *,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{
  color:#53657a!important;
  opacity:1!important;
  filter:none!important;
}
[data-testid="stSidebar"]{
  background:#ffffff!important;
  color:#26384d!important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] a,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p,
[data-testid="stSidebar"] [data-testid="stRadio"] label p,
[data-testid="stSidebar"] [data-testid="stSlider"] label,
[data-testid="stSidebar"] [data-testid="stNumberInput"] label,
[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
[data-testid="stSidebar"] [data-testid="stTextInput"] label{
  color:#33465c!important;
  opacity:1!important;
}
[data-testid="stSidebar"] .product-copy strong{
  color:#123b70!important;
}
[data-testid="stSidebar"] .product-copy span{
  color:#53657a!important;
  opacity:1!important;
}
[data-testid="stSidebar"] .product-index{
  color:#2878d0!important;
}
[data-testid="stSidebar"] .product-mark{
  color:#ffffff!important;
}
[data-testid="stSidebar"] [data-baseweb="select"]>div{
  background:#ffffff!important;
  border-color:#d6e1ec!important;
  color:#26384d!important;
}
[data-testid="stSidebar"] [data-baseweb="select"] *{
  color:#26384d!important;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea{
  color:#26384d!important;
  -webkit-text-fill-color:#26384d!important;
}
[data-testid="stSidebar"] input::placeholder,
[data-testid="stSidebar"] textarea::placeholder{
  color:#718096!important;
  -webkit-text-fill-color:#718096!important;
  opacity:1!important;
}
/* Primary actions always use white text on a saturated blue surface. */
.stButton>button[kind="primary"],
.stButton>button[data-testid*="primary"],
.stFormSubmitButton>button[kind="primary"],
.stFormSubmitButton>button[data-testid*="primary"],
[data-testid="stBaseButton-primary"],
button[data-testid*="BaseButton-primary"],
[data-testid="stSidebar"] .stButton>button[kind="primary"],
[data-testid="stSidebar"] .stButton>button[data-testid*="primary"]{
  background:linear-gradient(110deg,#2878d0,#174f91)!important;
  color:#ffffff!important;
  -webkit-text-fill-color:#ffffff!important;
  border:1px solid transparent!important;
  font-weight:750!important;
}
.stButton>button[kind="primary"] *,
.stButton>button[data-testid*="primary"] *,
.stFormSubmitButton>button[kind="primary"] *,
[data-testid="stBaseButton-primary"] *,
button[data-testid*="BaseButton-primary"] *{
  color:inherit!important;
  -webkit-text-fill-color:inherit!important;
}
.stButton>button[kind="primary"]:hover,
.stButton>button[data-testid*="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover{
  background:linear-gradient(110deg,#1f6bbd,#123f78)!important;
  color:#ffffff!important;
}
/* Secondary buttons remain pale with dark, readable labels. */
.stButton>button:not([kind="primary"]):not([data-testid*="primary"]),
.stDownloadButton>button,
.stFormSubmitButton>button:not([kind="primary"]):not([data-testid*="primary"]){
  color:#23466b!important;
  -webkit-text-fill-color:#23466b!important;
}
.stButton>button:not([kind="primary"]):not([data-testid*="primary"]) *,
.stDownloadButton>button *,
.stFormSubmitButton>button:not([kind="primary"]):not([data-testid*="primary"]) *{
  color:inherit!important;
  -webkit-text-fill-color:inherit!important;
}
/* Form values, placeholders, dropdowns, radios and checkboxes. */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-baseweb="select"]>div{
  color:#26384d!important;
  -webkit-text-fill-color:#26384d!important;
  opacity:1!important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stNumberInput"] input::placeholder{
  color:#718096!important;
  -webkit-text-fill-color:#718096!important;
  opacity:1!important;
}
[data-testid="stRadio"] label,
[data-testid="stRadio"] label p,
[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] label p,
[data-testid="stSelectbox"] label,
[data-testid="stMultiSelect"] label,
[data-testid="stSlider"] label,
[data-testid="stNumberInput"] label,
[data-testid="stTextInput"] label,
[data-testid="stTextArea"] label{
  color:#33465c!important;
  opacity:1!important;
}
/* Tables and dataframe cells use dark text on light surfaces. */
[data-testid="stDataFrame"],
[data-testid="stTable"]{
  color:#26384d!important;
  --gdg-text-dark:#26384d;
  --gdg-text-medium:#53657a;
  --gdg-bg-cell:#ffffff;
  --gdg-bg-header:#edf3f9;
  --gdg-accent-color:#2878d0;
}
/* Alerts, expanders and code blocks have explicit foreground colours. */
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *{
  color:#33465c!important;
  opacity:1!important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary *{
  color:#26384d!important;
}
[data-testid="stCode"] pre,
[data-testid="stCode"] code{
  color:#e7eff8!important;
}
[data-testid="stMarkdownContainer"] a{
  color:#1f65ad!important;
  text-decoration-color:rgba(31,101,173,.45);
}
[data-testid="stMarkdownContainer"] a:hover{
  color:#12477f!important;
}
[data-testid="stTabs"] button[role="tab"]{
  color:#53657a!important;
  opacity:1!important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{
  color:#123b70!important;
}


/* Final portfolio accessibility layer: explicit light-surface contrast for Streamlit widgets. */
:root{color-scheme:light}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{color:#26384D!important}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] *,
[data-testid="stMain"] label{color:#33465C!important;opacity:1!important}
[data-testid="stMain"] .hero h1,[data-testid="stMain"] .hero h2,[data-testid="stMain"] .hero h3,
[data-testid="stMain"] .hero p,[data-testid="stMain"] .hero span,[data-testid="stMain"] .hero strong,
[data-testid="stMain"] .hero small{color:#FFFFFF!important}
[data-testid="stSidebar"],[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:#FFFFFF!important;color:#26384D!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] label,[data-testid="stSidebar"] label *,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:#33465C!important;opacity:1!important}
[data-baseweb="select"]>div{background:#FFFFFF!important;color:#26384D!important;border-color:#D6E1EC!important}
[data-baseweb="select"] input,[data-baseweb="select"] [role="combobox"],[data-baseweb="select"] span,[data-baseweb="select"] div{color:#26384D!important;-webkit-text-fill-color:#26384D!important;opacity:1!important}
[data-baseweb="select"] svg{fill:#53657A!important;color:#53657A!important}
[data-baseweb="popover"],[data-baseweb="popover"]>div,[data-baseweb="menu"],[role="listbox"]{background:#FFFFFF!important;color:#26384D!important}
[role="option"],[role="listbox"] [role="option"]{background:#FFFFFF!important;color:#26384D!important;-webkit-text-fill-color:#26384D!important;opacity:1!important}
[role="option"]:hover,[role="option"][aria-selected="true"],[role="option"][data-highlighted="true"]{background:#EAF3FF!important;color:#123B70!important;-webkit-text-fill-color:#123B70!important}
[role="option"] *{color:inherit!important;-webkit-text-fill-color:inherit!important}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input{background:#FFFFFF!important;color:#26384D!important;-webkit-text-fill-color:#26384D!important;border-color:#D6E1EC!important}
[data-testid="stTextInput"] input::placeholder,[data-testid="stNumberInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#718096!important;-webkit-text-fill-color:#718096!important;opacity:1!important}
[data-testid="stAlert"],[data-testid="stAlert"]>div{background:#EEF6FF!important;color:#24425E!important;border-color:#CFE0F2!important}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#24425E!important;-webkit-text-fill-color:#24425E!important;opacity:1!important}
.notice,.callout{background:#EEF6FF!important;color:#31516F!important;border:1px solid #D7E7F7!important}
.notice *,.callout *{color:#31516F!important;opacity:1!important}
[data-testid="stExpander"],[data-testid="stExpander"] details,[data-testid="stForm"]{background:#FFFFFF!important;color:#26384D!important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"],[data-testid="stExpander"] [data-testid="stMarkdownContainer"] *{color:#26384D!important;opacity:1!important}
.stButton>button[kind="primary"],.stButton>button[data-testid*="primary"],.stFormSubmitButton>button[kind="primary"],[data-testid="stBaseButton-primary"]{background:#2878D0!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;border-color:#2878D0!important}
.stButton>button:not([kind="primary"]),.stDownloadButton>button,.stFormSubmitButton>button:not([kind="primary"]){background:#F1F6FC!important;color:#23466B!important;-webkit-text-fill-color:#23466B!important;border-color:#D5E4F3!important}
.stButton>button:disabled,.stDownloadButton>button:disabled{background:#F1F4F7!important;color:#718096!important;-webkit-text-fill-color:#718096!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{--gdg-text-dark:#26384D;--gdg-text-medium:#53657A;--gdg-bg-cell:#FFFFFF;--gdg-bg-header:#EDF3F9;--gdg-accent-color:#2878D0}


/* Portfolio-wide accessibility repair: explicit contrast for Streamlit and BaseWeb widgets. */
:root { color-scheme: light; --portfolio-ink:#26384D; --portfolio-muted:#53657A; --portfolio-border:#D9E4EF; }
html,body,[data-testid="stAppViewContainer"],[data-testid="stMain"],.stApp{color:var(--portfolio-ink)!important}
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,[data-testid="stWidgetLabel"],[data-testid="stWidgetLabel"] *,[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p,[data-testid="stMetricLabel"],[data-testid="stMetricValue"],label{color:var(--portfolio-ink)!important;opacity:1!important}
.hero,.hero *{color:#FFFFFF}.hero p{color:#E5EFFA!important}.hero .eyebrow{color:#F8D99F!important}
[data-testid="stSidebar"],[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:#FFFFFF!important;color:var(--portfolio-ink)!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,[data-testid="stSidebar"] [data-testid="stWidgetLabel"],[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,[data-testid="stSidebar"] label,[data-testid="stSidebar"] label *,[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:var(--portfolio-ink)!important;opacity:1!important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:var(--portfolio-muted)!important}
[data-testid="stSidebar"] .product-copy strong{color:#123B70!important}[data-testid="stSidebar"] .product-copy span{color:#53657A!important}[data-testid="stSidebar"] .product-index{color:#2878D0!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:#33465C!important}[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{color:#123B70!important}
[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div,[data-baseweb="select"]>div{background:#FFFFFF!important;color:var(--portfolio-ink)!important;border-color:var(--portfolio-border)!important}
[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *,[data-baseweb="select"] input,[data-baseweb="select"] [role="combobox"]{color:var(--portfolio-ink)!important;-webkit-text-fill-color:var(--portfolio-ink)!important}
[data-baseweb="popover"],[data-baseweb="popover"]>div,[data-baseweb="menu"],ul[role="listbox"]{background:#FFFFFF!important;color:var(--portfolio-ink)!important}
[data-baseweb="popover"] *,[data-baseweb="menu"] *,[role="listbox"] *,[role="option"]{color:var(--portfolio-ink)!important;-webkit-text-fill-color:var(--portfolio-ink)!important}
[role="option"]:hover,[role="option"][aria-selected="true"]{background:#EAF3FF!important;color:#123B70!important}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input{background:#FFFFFF!important;color:var(--portfolio-ink)!important;-webkit-text-fill-color:var(--portfolio-ink)!important;border-color:var(--portfolio-border)!important}
[data-testid="stTextInput"] input::placeholder,[data-testid="stNumberInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#718096!important;-webkit-text-fill-color:#718096!important;opacity:1!important}
[data-testid="stAlert"]{background:#EEF6FF!important;border:1px solid #CFE0F2!important;color:#294967!important}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#294967!important;-webkit-text-fill-color:#294967!important;opacity:1!important}
.notice,.callout{background:#EEF6FF!important;color:#294967!important;border:1px solid #CFE0F2!important}.notice *,.callout *{color:#294967!important}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{background:#F1F6FC!important;color:#123B70!important;-webkit-text-fill-color:#123B70!important;border:1px solid #D5E4F3!important}
.stButton>button[kind="primary"],.stButton>button[data-testid*="primary"],.stFormSubmitButton>button[kind="primary"],[data-testid="stBaseButton-primary"]{background:#2878D0!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;border-color:#2878D0!important}
.stButton>button:disabled,.stDownloadButton>button:disabled{background:#F1F4F7!important;color:#7A8796!important;-webkit-text-fill-color:#7A8796!important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *,[data-testid="stTabs"] button[role="tab"]{color:#33465C!important;opacity:1!important}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:#123B70!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{--gdg-text-dark:#26384D;--gdg-text-medium:#53657A;--gdg-bg-cell:#FFFFFF;--gdg-bg-header:#EDF3F9;--gdg-accent-color:#2878D0}
[data-testid="stCode"] pre,[data-testid="stCode"] code{background:#14243A!important;color:#E7EFF8!important}

</style>
""",unsafe_allow_html=True)

with st.sidebar:
    st.markdown(
        """<div class="product-brand"><div class="product-mark">⌖</div><div class="product-copy"><strong>CIVICSHIELD</strong><span>URBAN RESILIENCE TWIN</span></div><div class="product-index">06</div></div>""",
        unsafe_allow_html=True,
    )
    st.caption("Urban resilience digital twin")
    intensity=st.slider("Simulated rainfall intensity",0,100,75,5,help="Synthetic scenario severity; not a live weather measurement.")
    strategy_key=st.selectbox("Intervention strategy",list(STRATEGIES),format_func=lambda key:STRATEGIES[key])
    incident_count=st.slider("Simulated incidents",5,30,18,1)
    ambulance_capacity=st.slider("Ambulances per station",1,4,2,1)
    page=st.radio(
        "COMMAND CENTRE NAVIGATION",
        ["Digital twin","Resilience comparison","Emergency response","Infrastructure inventory","Methodology & exports","Resilience sensitivity lab"],
        label_visibility="collapsed",
    )
    st.caption("Road geometry is sourced from OpenStreetMap when available. Facilities, incidents and flood scenarios remain illustrative.")
    st.markdown("[GitHub repository ↗](https://github.com/trevorsixey-svg/civicshield-nairobi-urban-resilience)")

@st.cache_resource(show_spinner=False)
def cached_analysis(intensity_value, count_value, capacity_value, strategy_selection):
    # Cache the large graph/scenario bundle in memory without repeated pickling.
    # The compatibility fallback also handles a transient mixed-module reload on
    # Streamlit Cloud while the multi-file deployment is restarting.
    try:
        return run_analysis(
            intensity_value,
            count_value,
            capacity_value,
            strategy_keys=strategy_selection,
        )
    except TypeError as exc:
        if "strategy_keys" not in str(exc):
            raise
        return run_analysis(intensity_value, count_value, capacity_value)


@st.cache_data(show_spinner=False)
def cached_sensitivity(intensities: tuple[int, ...], count: int, ambulance_capacity: int) -> pd.DataFrame:
    frames = []
    for intensity_value in intensities:
        _, _, _, result, _ = run_analysis(intensity_value, count, ambulance_capacity)
        frame = result.copy()
        frame["rainfall_intensity_pct"] = intensity_value
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)

# The default Digital twin page evaluates only the chosen strategy. The full
# three-strategy comparison is calculated only when the user opens that page.
strategy_selection = (
    tuple(STRATEGIES)
    if page in {"Resilience comparison", "Resilience sensitivity lab"}
    else (strategy_key,)
)
with st.spinner("Loading Nairobi roads and calculating the selected scenario..."):
    graph,facilities,incidents,comparison,details=cached_analysis(
        intensity,incident_count,ambulance_capacity,strategy_selection
    )

selected=details[strategy_key]
selected_row=comparison[comparison["strategy"]==strategy_key].iloc[0]
dispatch=selected["dispatch"]
st.markdown(
    """<div class="product-topbar">
      <div class="product-topbar__left">
        <span class="product-topbar__mark">⌖</span>
        <span class="product-topbar__identity">
          <strong>CIVICSHIELD</strong>
          <small>URBAN RESILIENCE TWIN</small>
        </span>
      </div>
      <div class="product-topbar__right">
        <span class="product-topbar__tag"><span class="product-topbar__dot"></span> INTERACTIVE WORKSPACE</span>
        <span class="product-topbar__index">PORTFOLIO / 06 OF 10</span>
      </div>
    </div>""",
    unsafe_allow_html=True,
)

st.markdown("""
<section class="hero">
<div class="eyebrow">GEOSPATIAL COMPUTING · DISASTER SIMULATION · RESILIENCE OPTIMISATION</div>
<h1>CIVICSHIELD<br>Nairobi Urban Resilience Digital Twin</h1>
<p>Explore synthetic infrastructure disruption, essential-facility accessibility and emergency-response strategies in an interactive research environment.</p>
</section>
""",unsafe_allow_html=True)
if graph.graph.get("network_source") == "openstreetmap":
    st.info(
        "Real OpenStreetMap road geometry is active for the central-Nairobi study area. "
        "Facility markers, incidents and flood scenarios are illustrative; travel times are "
        "free-flow estimates, not live traffic or operational emergency guidance."
    )
else:
    st.warning(
        "OpenStreetMap roads could not be retrieved. The application is using its clearly "
        "labelled synthetic fallback network. Check the Digital twin page for the retrieval reason."
    )
metrics=st.columns(4)
metrics[0].metric("Road-network nodes",f"{graph.number_of_nodes():,}")
metrics[1].metric("Road links remaining",f"{selected['public_graph'].number_of_edges():,}")
metrics[2].metric("Simulated road closures",f"{selected_row['road_closures']:,}")
metrics[3].metric("Hospital access within 15 min",f"{selected_row['hospital_access_pct']:.1f}%")

with st.sidebar:
    st.divider()
    st.caption("ACTIVE SCENARIO")
    st.markdown(f"**{STRATEGIES[strategy_key]}**")
    st.caption(f"Rainfall intensity · {intensity}%")
    st.caption(f"Simulated incidents · {incident_count}")
    st.divider()
    st.markdown("[GitHub repository ↗](https://github.com/trevorsixey-svg/civicshield-nairobi-urban-resilience)")

if page=="Digital twin":
    st.markdown(f"### Scenario: {STRATEGIES[strategy_key]}")
    map_mode = st.radio(
        "Map view",
        ["3D city view", "2D schematic view"],
        horizontal=True,
        index=0,
        key="civicshield_map_mode",
    )
    if map_mode == "3D city view":
        demo_route = None
        served_routes = selected["dispatch"].query("status == 'served'")
        for incident in served_routes.itertuples():
            station = facilities[
                (facilities["type"] == "emergency_station")
                & (facilities["name"] == incident.station)
            ]
            hospital = facilities[
                (facilities["type"] == "hospital")
                & (facilities["name"] == incident.hospital)
            ]
            if station.empty or hospital.empty:
                continue
            station_node = int(station.iloc[0]["node_id"])
            hospital_node = int(hospital.iloc[0]["node_id"])
            incident_node = int(incident.node_id)
            outbound_path = route_path(
                selected["emergency_graph"], station_node, incident_node
            )
            transfer_path = route_path(
                selected["emergency_graph"], incident_node, hospital_node
            )
            if outbound_path and transfer_path:
                demo_route = outbound_path + transfer_path[1:]
                break

        network_source = graph.graph.get("network_source", "synthetic_fallback")
        if network_source == "openstreetmap":
            st.caption(
                f"Real OpenStreetMap driving network · {graph.number_of_nodes():,} mapped road junctions · "
                f"{graph.number_of_edges():,} directed road links. The 3D city uses mapped building "
                "footprints and AWS terrain. Facilities and flood scenarios remain illustrative."
            )
        else:
            fallback_reason = graph.graph.get("network_fallback_reason", "OpenStreetMap data unavailable")
            st.warning(
                "OpenStreetMap road data could not be loaded. CIVICSHIELD is using its "
                f"160-node synthetic fallback. Reason: {fallback_reason[:220]}"
            )
        st.caption(
            "The road network is derived from OpenStreetMap where available. Coloured flood "
            "closures and response overlays are simulated, not live traffic or verified flood data."
        )
        components.html(
            city_network_3d_html(
                graph,
                facilities,
                selected["edge_status"],
                intensity_pct=intensity,
                route=demo_route,
            ),
            height=790,
            scrolling=False,
        )
        if demo_route:
            st.caption(
                "Purple route: illustrative station → incident → hospital path from the "
                "selected synthetic emergency scenario; it is not a verified real-world route."
            )
        else:
            st.caption(
                "No served incident produced a continuous illustrative route in this scenario."
            )
        st.caption(
            "Map data: © OpenStreetMap contributors · © OpenMapTiles · Terrain: Mapzen / AWS Open Data. "
            "Road geometry is OSM-derived when available; facilities and hazard overlays are illustrative."
        )
    else:
        st.plotly_chart(
            city_network_figure(graph, facilities, selected["edge_status"]),
            use_container_width=True,
        )
        if graph.graph.get("network_source") == "openstreetmap":
            st.caption(
                "OpenStreetMap-derived Nairobi driving network with mapped road curvature. "
                "Facility markers remain illustrative placeholders."
            )
        else:
            st.caption(
                "Synthetic 2D fallback network. This is used only when OpenStreetMap roads "
                "cannot be downloaded."
            )
    a,b=st.columns(2)
    a.metric("Largest connected component",f"{selected_row['largest_component_pct']:.1f}%")
    b.metric("Critical facilities reachable within 20 min",f"{selected_row['critical_facilities_reachable_pct']:.1f}%")
elif page=="Resilience comparison":
    st.markdown("### Intervention strategy ranking")
    chart=px.bar(comparison,x="strategy_name",y="score",color="strategy_name",text=comparison["score"].map(lambda x:f"{x:.3f}"),title="Transparent weighted resilience score",template="portfolio_modern")
    chart.update_layout(showlegend=False,paper_bgcolor="white",plot_bgcolor="white",font_color="#17243A")
    st.plotly_chart(chart,use_container_width=True)
    columns=["rank","strategy_name","score","mean_response_min","hospital_access_pct","largest_component_pct","critical_facilities_reachable_pct","road_closures"]
    st.dataframe(comparison[columns].round(2),use_container_width=True,hide_index=True)
    st.caption("Illustrative decision weights: emergency response 45%, hospital accessibility 35%, network connectivity 20%. These are transparent demonstration preferences, not an officially validated policy.")
elif page=="Emergency response":
    st.markdown("### Discrete-event emergency dispatch")
    a,b,c=st.columns(3)
    served=dispatch[dispatch["response_min"].notna()]
    a.metric("Incidents simulated",len(dispatch))
    b.metric("Mean response time",f"{served['response_min'].mean():.1f} min" if not served.empty else "Unavailable")
    c.metric("Mean dispatch queue",f"{served['queue_min'].mean():.1f} min" if not served.empty else "Unavailable")
    if not served.empty:
        hist=px.histogram(served,x="response_min",nbins=12,title="Simulated response-time distribution",template="portfolio_modern")
        hist.update_layout(paper_bgcolor="white",plot_bgcolor="white",font_color="#17243A")
        st.plotly_chart(hist,use_container_width=True)
    st.dataframe(dispatch[["incident_id","arrival_min","severity","station","hospital","queue_min","response_min","status"]].round(2),use_container_width=True,hide_index=True)
    st.download_button("Download dispatch simulation CSV",dispatch.to_csv(index=False).encode(),"civicshield_dispatch.csv","text/csv")
elif page=="Infrastructure inventory":
    st.markdown("### Synthetic critical infrastructure inventory")
    st.dataframe(facilities[["facility_id","name","type","category","node_id","capacity"]],use_container_width=True,hide_index=True)
    st.caption("Facility names and locations are synthetic placeholders; they do not identify actual service providers.")
elif page=="Methodology & exports":
    st.markdown("### Scenario assumptions and metric definitions")
    st.write("Flood severity is generated from three synthetic spatial zones and the user-selected rainfall intensity. Road links above the closure threshold are removed from the public road graph. Emergency-corridor clearance restores selected primary roads only for emergency routing.")
    st.write("Hospital accessibility is the share of road junctions with a shortest-path travel time of 15 minutes or less to at least one simulated hospital. Network connectivity is the share of nodes in the largest connected component.")
    st.write("The response model uses SimPy resources to represent limited ambulance capacity, dispatch queues, outbound travel, hospital handover and return to station.")
    st.json({"strategy":strategy_key,"rainfall_intensity_pct":intensity,"incident_count":incident_count,"ambulances_per_station":ambulance_capacity,"strategy_weights":{"response":0.45,"hospital_access":0.35,"connectivity":0.20}})
    report={"scenario":{"intensity_pct":intensity,"strategy":strategy_key,"incidents":incident_count,"ambulances_per_station":ambulance_capacity},"strategy_comparison":comparison.to_dict(orient="records"),"resilience_metrics":selected["resilience"]}
    st.download_button("Download scenario summary JSON",json.dumps(report,indent=2,default=str),"civicshield_scenario_summary.json","application/json")
else:
    st.markdown("### Urban resilience sensitivity lab")
    st.caption("Compare intervention strategies across matched synthetic rainfall intensities. The same incident schedule is reused at each intensity to isolate the effect of hazard severity.")
    controls=st.columns(3)
    with controls[0]:
        intensity_range=st.slider("Rainfall intensity range (%)",10,100,(20,100),step=5)
    with controls[1]:
        intensity_step=st.select_slider("Intensity interval",options=[10,20,25,30,40],value=20)
    with controls[2]:
        sweep_incidents=st.slider("Incidents per scenario",5,50,18,step=1)
    sweep_capacity=st.slider("Ambulances per station",1,4,2,step=1)
    intensities=list(range(intensity_range[0],intensity_range[1]+1,intensity_step))
    if intensities[-1]!=intensity_range[1]:
        intensities.append(intensity_range[1])
    with st.spinner(f"Evaluating {len(intensities)} hazard levels across all intervention strategies..."):
        sweep=cached_sensitivity(tuple(intensities),sweep_incidents,sweep_capacity)

    robustness=sweep.groupby("strategy_name").agg(
        mean_score=("score","mean"),
        worst_case_score=("score","min"),
        mean_response=("mean_response_min","mean"),
        mean_hospital_access=("hospital_access_pct","mean"),
        total_unreachable=("incidents_unreachable","sum"),
    ).reset_index().sort_values("mean_score",ascending=False)
    best=robustness.iloc[0]
    summary_metrics=st.columns(4)
    summary_metrics[0].metric("Hazard levels tested",len(intensities))
    summary_metrics[1].metric("Strategy configurations",len(sweep))
    summary_metrics[2].metric("Most robust strategy",best["strategy_name"])
    summary_metrics[3].metric("Best mean resilience score",f"{best['mean_score']:.3f}")

    left,right=st.columns(2)
    with left:
        score_chart=px.line(
            sweep,x="rainfall_intensity_pct",y="score",color="strategy_name",markers=True,
            title="Composite resilience score under rising flood intensity",
            labels={"rainfall_intensity_pct":"Synthetic rainfall intensity (%)","score":"Resilience score","strategy_name":"Intervention"},
        )
        st.plotly_chart(score_chart,use_container_width=True)
    with right:
        response_chart=px.line(
            sweep,x="rainfall_intensity_pct",y="mean_response_min",color="strategy_name",markers=True,
            title="Emergency response time under rising flood intensity",
            labels={"rainfall_intensity_pct":"Synthetic rainfall intensity (%)","mean_response_min":"Mean response (minutes)","strategy_name":"Intervention"},
        )
        st.plotly_chart(response_chart,use_container_width=True)

    pivot=sweep.pivot(index="strategy_name",columns="rainfall_intensity_pct",values="score")
    heatmap=px.imshow(
        pivot,text_auto=".2f",aspect="auto",color_continuous_scale="Tealgrn",
        title="Resilience score matrix · intervention × hazard level",
        labels={"x":"Rainfall intensity (%)","y":"Intervention","color":"Score"},
    )
    st.plotly_chart(heatmap,use_container_width=True)
    st.markdown("### Robustness ranking across the tested range")
    st.dataframe(robustness.round(3),use_container_width=True,hide_index=True)
    st.download_button(
        "Download full sensitivity experiment (CSV)",
        sweep.to_csv(index=False).encode("utf-8"),
        "civicshield_resilience_sensitivity.csv",
        "text/csv",
    )
    st.warning(
        "These are matched synthetic scenario experiments on a schematic road graph. "
        "Results are planning-support signals, not validated forecasts of real Nairobi flood impacts or guaranteed intervention effects."
    )
st.markdown("---")
st.caption("CIVICSHIELD v1.4.1 · Central Nairobi OpenStreetMap digital twin · Illustrative resilience simulation")
