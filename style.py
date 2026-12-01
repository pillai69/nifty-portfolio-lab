import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

COLORS = {
    "paper": "#F7F7F5", "surface": "#FFFFFF", "ink": "#15181D", "muted": "#6B7480",
    "rule": "#E6E8EA", "accent": "#1F5F5B", "blue": "#3B5B8C", "amber": "#C26A2E",
    "gray": "#5E6B78", "pos": "#1E7B4F", "neg": "#B3402E",
}
STRATEGY_COLORS = {
    "Max Sharpe": COLORS["accent"], "Min Variance": COLORS["blue"],
    "Equal Weight": COLORS["amber"], "Nifty 50 Index": COLORS["gray"],
}
BODY_FONT = "Manrope, system-ui, -apple-system, Segoe UI, sans-serif"
LINKEDIN = "https://www.linkedin.com/in/pillaianant/"
GITHUB = "https://github.com/pillai69"
REPO = "https://github.com/pillai69/nifty-portfolio-lab"

# ---------- One chart style for the whole app ----------
_axis = dict(showgrid=True, gridcolor=COLORS["rule"], zeroline=False, automargin=True,
             linecolor=COLORS["rule"], ticks="outside", tickcolor=COLORS["rule"],
             tickfont=dict(size=12, color=COLORS["muted"]),
             title=dict(font=dict(size=12, color=COLORS["muted"])))

LAB = go.layout.Template(layout=dict(
    font=dict(family=BODY_FONT, size=13, color=COLORS["ink"]),
    colorway=["#1F5F5B", "#C26A2E", "#3B5B8C", "#8A7A3A", "#7A4E78", "#4F8A6B",
              "#A33B3B", "#5E6B78", "#2F7F9E", "#B08A3E"],
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    xaxis=_axis, yaxis=_axis,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                title=dict(text=""), font=dict(size=12)),
    margin=dict(l=8, r=8, t=44, b=8),
    hoverlabel=dict(bgcolor="white", bordercolor=COLORS["rule"],
                    font=dict(family=BODY_FONT, size=12, color=COLORS["ink"])),
    transition=dict(duration=400, easing="cubic-in-out"),
))
pio.templates["lab"] = LAB
pio.templates.default = "lab"

def show(fig, key=None):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False}, key=key)

def range_buttons(fig):
    # 6M / 1Y / 3Y / All buttons on the top right of a time-series chart
    fig.update_xaxes(rangeselector=dict(
        buttons=[dict(count=6, label="6M", step="month", stepmode="backward"),
                 dict(count=1, label="1Y", step="year", stepmode="backward"),
                 dict(count=3, label="3Y", step="year", stepmode="backward"),
                 dict(step="all", label="All")],
        x=1, xanchor="right", y=1.02, yanchor="bottom",
        bgcolor="rgba(0,0,0,0)", activecolor=COLORS["rule"], bordercolor=COLORS["rule"],
        borderwidth=1, font=dict(size=12, color=COLORS["ink"])))

# ---------- Page styling ----------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;500;600&family=Manrope:wght@400;500;600&display=swap');
:root {--paper:#F7F7F5; --surface:#FFFFFF; --ink:#15181D; --muted:#6B7480; --rule:#E6E8EA;
       --accent:#1F5F5B; --pos:#1E7B4F; --neg:#B3402E;
       --display:'Bricolage Grotesque', 'Segoe UI', system-ui, sans-serif;
       --sans:'Manrope', system-ui, -apple-system, 'Segoe UI', sans-serif;
       --grad:linear-gradient(135deg, #2B7F78 0%, #1F5F5B 100%);
       --ease:cubic-bezier(.22,.7,.2,1);}
html {scroll-behavior: smooth;}

/* Page: flat and quiet */
.stApp {background-color: var(--paper); background-image: none;}
[data-testid="stAppViewContainer"], [data-testid="stMain"], .main {background: transparent !important;}
header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {display: none;}
#MainMenu, footer {visibility: hidden;}
.block-container {max-width: 1120px; padding-top: 0.5rem; padding-bottom: 5rem;}

/* Type: a display face for titles and figures, a clean sans for everything else */
html, body, .stApp, p, li, label, button, input, textarea, th, td,
[data-baseweb="tab"], [data-testid="stMarkdownContainer"] {font-family: var(--sans); color: var(--ink);}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    font-family: var(--display) !important; font-weight: 500 !important;
    letter-spacing: -0.025em; color: var(--ink) !important; line-height: 1.12;}
.stApp h3 {font-size: 1.5rem !important; margin-top: 2.2rem;}
[data-testid="stMarkdownContainer"] p {max-width: 70ch; line-height: 1.65;}
[data-testid="stCaptionContainer"] {color: var(--muted);}

/* Navbar: a single quiet line */
[data-testid="stLayoutWrapper"]:has(> .st-key-navbar) {position: sticky; top: 0; z-index: 100;
    background: color-mix(in srgb, var(--paper) 78%, transparent);
    -webkit-backdrop-filter: blur(18px) saturate(160%); backdrop-filter: blur(18px) saturate(160%);}
.st-key-navbar {margin: 0 0 34px 0; padding: 20px 0 14px 0; background: transparent; border: 0;
    border-bottom: 1px solid var(--rule); border-radius: 0; animation: drop 0.6s cubic-bezier(.2,.7,.2,1) both;}
.st-key-navbar [data-testid="stHorizontalBlock"] {flex-wrap: nowrap !important; align-items: center; gap: 2rem;}
.st-key-navbar [data-testid="stColumn"] {flex: 0 0 auto !important; width: auto !important; min-width: 0 !important;}
.nav-brand {font-family: var(--display); font-size: 1.3rem; font-weight: 600; letter-spacing: -0.02em;
    white-space: nowrap; transition: color 0.25s ease; height: 28px; line-height: 28px;}
.nav-brand:hover {color: var(--accent);}
.nav-brand .short {display: none;}
.st-key-navbar a[data-testid="stPageLink-NavLink"] {
    background: linear-gradient(var(--accent), var(--accent)) left bottom / 0 1px no-repeat !important;
    border-radius: 0; padding: 0; min-height: 24px; transition: background-size 0.4s var(--ease);}
.st-key-navbar a[data-testid="stPageLink-NavLink"] p {color: var(--muted); font-weight: 500; font-size: 0.93rem;
    transition: color 0.25s ease;}
.st-key-navbar a[data-testid="stPageLink-NavLink"]:hover {background-size: 100% 1px !important;}
.st-key-navbar a[data-testid="stPageLink-NavLink"]:hover p {color: var(--ink);}
.nav-right {text-align: right; white-space: nowrap; height: 24px; line-height: 24px;}
.nav-right a {color: var(--muted); text-decoration: none; font-size: 0.9rem; font-weight: 500; display: inline-block;
    height: 24px; line-height: 24px; background: linear-gradient(var(--accent), var(--accent)) left bottom / 0 1px no-repeat;
    transition: background-size 0.35s cubic-bezier(.2,.7,.2,1), color 0.25s ease;}
.nav-right a:hover {color: var(--ink); background-size: 100% 1px;}
.nav-right a + a {margin-left: 24px;}
.st-key-navbar label p {font-size: 0.85rem; color: var(--muted); white-space: nowrap;}
.st-key-navbar p {margin: 0 !important; line-height: 1.3;}
.st-key-navbar [data-testid="stMarkdownContainer"] {margin-bottom: 0 !important;}
@media (max-width: 760px) {
    .st-key-navbar {padding: 14px 0 10px 0;}
    .st-key-navbar [data-testid="stHorizontalBlock"] {gap: 0.9rem;}
    .st-key-navbar label p {display: none;}
    .nav-brand {font-size: 1.15rem;}
    .nav-brand .long {display: none;}
    .nav-brand .short {display: inline;}
}

/* Title block and key figures */
.masthead {padding: 6px 0 4px 0; margin-bottom: 30px; animation: rise 0.6s cubic-bezier(.2,.7,.2,1) both;}
.masthead h1 {font-family: var(--display); font-weight: 500; font-size: 3rem; line-height: 1.04;
    letter-spacing: -0.035em; margin: 0 0 12px 0; padding: 0; color: var(--ink);}
.masthead p {color: var(--muted); font-size: 1.05rem; line-height: 1.55; margin: 0; max-width: 64ch;}
@media (max-width: 640px) {.masthead h1 {font-size: 2.2rem;}}
.stat-strip {display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 0 40px;
    border-top: 1px solid var(--rule); margin: 6px 0 36px 0; animation: rise 0.6s cubic-bezier(.2,.7,.2,1) 0.16s both;}
.stat {padding: 22px 0 10px 0;}
.stat-label {color: var(--muted); font-size: 0.82rem;}
.stat-value {font-family: var(--display); font-weight: 500; font-size: 2.3rem; line-height: 1.1; letter-spacing: -0.025em; margin: 6px 0 6px 0;
    transition: color 0.25s ease;}
.stat:hover .stat-value {color: var(--accent);}
.stat-note {color: var(--muted); font-size: 0.82rem; line-height: 1.45;}
.note {border-left: 2px solid var(--accent); padding: 4px 0 4px 20px; margin: 16px 0 30px 0; max-width: 74ch;}
.note-title {font-weight: 500; margin-bottom: 4px;}
.note ul {margin: 6px 0 0 18px; padding: 0;}
.note li {margin: 6px 0; line-height: 1.6;}
.note p {margin: 4px 0 0 0;}

/* Ticker tape */
.tape {display: flex; align-items: stretch; background: transparent; border-top: 1px solid var(--rule);
    border-bottom: 1px solid var(--rule); margin: 0 0 34px 0; animation: rise 0.6s cubic-bezier(.2,.7,.2,1) 0.08s both;}
.tape-label {flex: none; display: flex; align-items: center; padding: 10px 20px 10px 0; color: var(--muted);
    border-right: 1px solid var(--rule); font-size: 0.78rem; white-space: nowrap;}
.tape-window {flex: 1; overflow: hidden;
    -webkit-mask-image: linear-gradient(90deg, transparent, #000 4%, #000 96%, transparent);
    mask-image: linear-gradient(90deg, transparent, #000 4%, #000 96%, transparent);}
.tape-track {display: inline-flex; white-space: nowrap; animation: tape 40s linear infinite; will-change: transform;}
.tape-window:hover .tape-track {animation-play-state: paused;}
.tk {display: inline-flex; gap: 10px; padding: 10px 26px; font-size: 0.88rem; font-variant-numeric: tabular-nums;}
.tk b {font-weight: 500;} .tk-px {color: var(--muted);} .up {color: var(--pos);} .down {color: var(--neg);}
@keyframes tape {from {transform: translateX(0);} to {transform: translateX(-50%);}}

/* Tabs and panels */
.stTabs [data-baseweb="tab-list"] {gap: 34px; border-bottom: 1px solid var(--rule);}
.stTabs [data-baseweb="tab"] {height: auto; padding: 12px 0; background: transparent; transition: color 0.2s ease;}
.stTabs [data-baseweb="tab-highlight"] {background-color: var(--accent); height: 1px;}
.stTabs [data-baseweb="tab-border"] {display: none;}
.stTabs [data-baseweb="tab-panel"] {animation: fade 0.45s ease both; padding-top: 1.4rem;}
[data-testid="stPlotlyChart"] {background: transparent; border: 0; padding: 0;}
[data-testid="stDataFrame"] {border: 1px solid var(--rule); border-radius: 14px; overflow: hidden;}
[data-testid="stExpander"] {border: 0; border-radius: 18px; background: rgba(21,24,29,0.035);}
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"] {
    border-radius: 12px; transition: border-color 0.25s var(--ease), box-shadow 0.25s var(--ease);}
[data-baseweb="select"] > div:focus-within, [data-baseweb="input"]:focus-within {
    border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(31,95,91,0.16);}

/* Buttons */
[data-testid="stFormSubmitButton"] button, [data-testid="stButton"] button, .stDownloadButton button {
    border-radius: 12px; transition: transform 0.25s var(--ease), box-shadow 0.25s var(--ease), background-color 0.25s ease, border-color 0.25s ease;}
[data-testid="stFormSubmitButton"] button {background: var(--grad); color: #FFFFFF; border: 0; min-height: 2.8rem;}
[data-testid="stFormSubmitButton"] button p {color: #FFFFFF;}
[data-testid="stFormSubmitButton"] button:hover {background: #174A47; transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(31,95,91,0.25);}
[data-testid="stButton"] button, .stDownloadButton button {background: transparent; border: 1px solid var(--rule);}
[data-testid="stButton"] button:hover, .stDownloadButton button:hover {border-color: var(--accent); transform: translateY(-1px);}

/* Chat */
[data-testid="stChatMessage"] {background: transparent; border: 0; border-radius: 0; padding: 0.9rem 0;}
[data-testid="stChatMessage"] p {max-width: 74ch;}
[data-testid="stChatInput"] {border-radius: 18px;}
table {border-collapse: collapse; width: 100%; font-size: 0.93rem;}
th {text-align: left; font-weight: 500; border-bottom: 1px solid var(--ink); padding: 10px 12px;}
td {border-bottom: 1px solid var(--rule); padding: 10px 12px; vertical-align: top;}
.foot {border-top: 1px solid var(--rule); margin-top: 56px; padding-top: 16px; color: var(--muted); font-size: 0.8rem;}

/* Speak: the large button on the assistant page, and the bar at the bottom right */
.voice-hero {margin: 2px 0 26px 0;}
.voice-hero-btn {display: flex; align-items: center; gap: 18px; width: 100%; max-width: 540px; padding: 18px 26px;
    border: 0; border-radius: 24px; cursor: pointer; text-align: left; font: inherit;
    background: var(--grad); color: #FFFFFF; box-shadow: 0 12px 32px rgba(31,95,91,0.26);
    transition: transform 0.3s var(--ease), box-shadow 0.3s var(--ease);}
.voice-hero-btn:hover {transform: translateY(-2px); box-shadow: 0 16px 38px rgba(31,95,91,0.34);}
.voice-hero-btn:disabled {opacity: 0.55; cursor: not-allowed; transform: none;}
.voice-hero-btn svg {flex: none; width: 28px; height: 28px; padding: 9px; border-radius: 50%;
    background: rgba(255,255,255,0.18); box-sizing: content-box;}
.voice-hero-words {display: flex; flex-direction: column; gap: 3px;}
.voice-hero-label {font-family: var(--display); font-weight: 500; font-size: 1.5rem; line-height: 1.1; letter-spacing: -0.02em;}
.voice-hero-sub {font-size: 0.84rem; opacity: 0.85; line-height: 1.35;}
.voice-hero-btn.listening {animation: ring 1.4s ease-out infinite;}
.voice-hero.compact .voice-hero-btn {max-width: 300px; padding: 10px 20px; gap: 12px; box-shadow: none;}
.voice-hero.compact .voice-hero-btn svg {width: 20px; height: 20px; padding: 7px;}
.voice-hero.compact .voice-hero-label {font-size: 1.1rem;}
.voice-hero.compact .voice-hero-sub {display: none;}
.voice-dock {position: fixed; right: 28px; bottom: 116px; z-index: 300; display: flex; align-items: center; gap: 10px;
    font-family: var(--sans);}
.voice-hint {display: none; max-width: 300px; padding: 9px 14px; border: 1px solid var(--rule); border-radius: 12px;
    background: var(--paper); color: var(--ink); font-size: 0.85rem; line-height: 1.4;}
.voice-btn {display: inline-flex; align-items: center; gap: 9px; height: 46px; padding: 0 20px; cursor: pointer;
    border: 1px solid var(--rule); border-radius: 999px; background: var(--paper); color: var(--ink);
    font: inherit; font-size: 0.92rem; font-weight: 500;
    transition: background-color 0.25s ease, border-color 0.25s ease, color 0.25s ease, transform 0.25s var(--ease);}
.voice-btn:hover {border-color: var(--accent); transform: translateY(-1px);}
.voice-btn:disabled {opacity: 0.5; cursor: not-allowed; transform: none;}
.voice-mic {background: var(--grad); border-color: var(--accent); color: #FFFFFF;}
.voice-mic.nudge {animation: ring 2.2s ease-out 1s 5;}
.voice-btn.on {border-color: var(--accent); color: var(--accent);}
.voice-mic.listening {animation: ring 1.4s ease-out infinite;}
@keyframes ring {0% {box-shadow: 0 0 0 0 rgba(31,95,91,0.5);} 100% {box-shadow: 0 0 0 16px rgba(31,95,91,0);}}

/* Ask AI: a floating button that opens a small chat window */
[data-testid="stLayoutWrapper"]:has(> .st-key-fab) {position: fixed; right: 24px; bottom: 24px; z-index: 250; width: auto;}
.st-key-fab [data-testid="stPopoverButton"] {background: var(--grad); border: 0; border-radius: 999px;
    padding: 12px 24px; min-height: 0; box-shadow: 0 10px 28px rgba(31,95,91,0.30);
    transition: transform 0.3s var(--ease), box-shadow 0.3s var(--ease); animation: pulse 2.6s ease-out 1.5s 3;}
.st-key-fab [data-testid="stPopoverButton"]:hover {transform: translateY(-2px); box-shadow: 0 14px 32px rgba(31,95,91,0.38);}
.st-key-fab [data-testid="stPopoverButton"] p, .st-key-fab [data-testid="stPopoverButton"] span,
.st-key-fab [data-testid="stPopoverButton"] svg {color: #FFFFFF !important; fill: #FFFFFF; font-weight: 500;}
[data-testid="stPopoverBody"] {width: 400px; max-width: 92vw; max-height: 72vh; border: 1px solid var(--rule);
    border-radius: 26px; background: var(--paper); box-shadow: 0 30px 70px rgba(21,24,29,0.20); padding: 20px 22px;
    animation: fade 0.3s ease both;}
.pop-title {font-family: var(--display); font-weight: 500; font-size: 1.3rem; letter-spacing: -0.02em; line-height: 1.15; margin: 4px 0 10px 0;}
@keyframes pulse {0% {box-shadow: 0 0 0 0 rgba(31,95,91,0.5);} 70% {box-shadow: 0 0 0 16px rgba(31,95,91,0);} 100% {box-shadow: 0 0 0 0 rgba(31,95,91,0);}}
@media (max-width: 640px) {
    .voice-dock {right: 12px; bottom: 108px; flex-wrap: wrap; justify-content: flex-end;}
    [data-testid="stLayoutWrapper"]:has(> .st-key-fab) {right: 14px; bottom: 16px;}
}

/* Small touches that make everything feel smoother */
[data-testid="stChatMessage"] {animation: rise 0.45s var(--ease) both;}
[data-testid="stPlotlyChart"] {animation: fade 0.7s ease both;}
[data-testid="stDataFrame"] {animation: fade 0.5s ease both;}
:where(button, a, [role="tab"]):focus-visible {
    outline: 2px solid color-mix(in srgb, var(--accent) 60%, transparent); outline-offset: 2px;}
* {scrollbar-width: thin; scrollbar-color: rgba(21,24,29,0.25) transparent;}
::-webkit-scrollbar {width: 10px; height: 10px;}
::-webkit-scrollbar-thumb {background: rgba(21,24,29,0.22); border-radius: 10px; border: 3px solid transparent; background-clip: padding-box;}
::selection {background: rgba(31,95,91,0.25);}

/* One entrance on load, then everything stays still */
@keyframes rise {from {opacity: 0; transform: translateY(10px);} to {opacity: 1; transform: none;}}
@keyframes fade {from {opacity: 0;} to {opacity: 1;}}
@keyframes drop {from {opacity: 0; transform: translateY(-8px);} to {opacity: 1; transform: none;}}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {animation: none !important; transition: none !important;}
    html {scroll-behavior: auto;}
}
"""
# Dark mode works by inverting the light design, so pure white here becomes pure black.
DARK_CSS = ("html {background-color: #FFFFFF; filter: invert(1) hue-rotate(180deg);} "
            ".stApp {background-color: #FFFFFF;} :root {--paper: #FFFFFF;}")
LIGHT_CSS = "html {filter: none;}"

def init_theme():
    # Dark is the default. Only an explicit ?theme=light link starts in light mode.
    if "dark" not in st.session_state:
        st.session_state["dark"] = st.query_params.get("theme", "dark") != "light"

def inject_css():
    extra = DARK_CSS if st.session_state.get("dark", False) else LIGHT_CSS
    # No fade on the very first paint; the fade is only for switching modes afterwards
    move = ("html {transition: filter 0.5s ease, background-color 0.5s ease;}"
            if st.session_state.get("css_seen") else "html {transition: none;}")
    st.session_state["css_seen"] = True
    st.markdown("<style>" + CSS + move + extra + "</style>", unsafe_allow_html=True)

def navbar(pages, current):
    n = len(pages)
    active = [p.title for p in pages].index(current.title) + 2   # column number of the current page
    spacer, links = n + 2, n + 3
    link = f'.st-key-navbar [data-testid="stColumn"]:nth-child({active}) a[data-testid="stPageLink-NavLink"]'
    col = '.st-key-navbar [data-testid="stColumn"]'
    st.markdown(
        f'<style>{col}:nth-child({spacer}) {{flex: 1 1 auto !important;}}'
        f'{link} {{background-size: 100% 2px !important;}}'
        f'{link} p {{color: var(--ink);}}'
        f'@media (max-width: 760px) {{{col}:nth-child({spacer}), {col}:nth-child({links}) '
        f'{{display: none !important;}} {col}:nth-child({n + 1}) {{margin-right: auto;}}'
        f'.st-key-navbar [data-testid="stHorizontalBlock"] {{gap: 0.7rem;}}}}</style>',
        unsafe_allow_html=True)
    with st.container(key="navbar"):
        cols = st.columns(n + 4, vertical_alignment="center")
        cols[0].markdown('<div class="nav-brand"><span class="long">Nifty Portfolio Lab</span>'
                         '<span class="short">Nifty Lab</span></div>', unsafe_allow_html=True)
        for c, page in zip(cols[1:n + 1], pages):
            c.page_link(page, label=page.title)
        cols[n + 2].markdown(
            f'<div class="nav-right"><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>'
            f'<a href="{GITHUB}" target="_blank" rel="noopener">GitHub</a></div>',
            unsafe_allow_html=True)
        cols[n + 3].toggle("Dark mode", key="dark")
    st.query_params["theme"] = "dark" if st.session_state.get("dark") else "light"

def masthead(title, subtitle):
    st.markdown(f'<div class="masthead"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def stat_strip(items):
    cells = "".join(
        f'<div class="stat"><div class="stat-label">{label}</div>'
        f'<div class="stat-value">{value}</div><div class="stat-note">{sub}</div></div>'
        for label, value, sub in items)
    st.markdown(f'<div class="stat-strip">{cells}</div>', unsafe_allow_html=True)

def note(title, items, bullets=True):
    if bullets:
        body = "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
    else:
        body = "<p>" + items[0] + "</p>"
    st.markdown(f'<div class="note"><div class="note-title">{title}</div>{body}</div>',
                unsafe_allow_html=True)

def ticker(prices):
    # Scrolling tape: last close and one-day change for each selected stock
    if len(prices) < 2:
        return
    last, prev = prices.iloc[-1], prices.iloc[-2]
    chg = last / prev - 1
    one = "".join(
        f'<span class="tk"><b>{n}</b><span class="tk-px">{last[n]:,.2f}</span>'
        f'<span class="{"up" if chg[n] >= 0 else "down"}">{chg[n]:+.2%}</span></span>'
        for n in prices.columns)
    dur = max(30, 5 * len(prices.columns))
    st.markdown(
        f'<style>.tape-track{{animation-duration:{dur}s;}}</style>'
        f'<div class="tape"><div class="tape-label">Last close, {prices.index[-1]:%d %b}</div>'
        f'<div class="tape-window"><div class="tape-track">{one}{one}</div></div></div>',
        unsafe_allow_html=True)

def footer():
    st.markdown('<div class="foot">Developed by Anant Aravind Pillai. Data from Yahoo Finance '
                '(daily closing prices). Educational project, not investment advice.</div>',
                unsafe_allow_html=True)