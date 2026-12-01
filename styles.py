"""
styles.py
Editorial UI/UX Design System for LearnLink (CHRIST University).
Palette: Warm Alabaster (#FBF9F5), Stone Beige (#F4F0E8), Crisp White (#FFFFFF),
Deep Espresso Charcoal (#1C1917), and Heritage Bronze (#8B6F47).
Zero emojis. High-contrast accessible typography and unified card components.
"""

CHRIST_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Cinzel:wght@600;700&display=swap');

    :root {
        --bg-page: #FBF9F5;
        --bg-card: #FFFFFF;
        --bg-surface: #F4F0E8;
        --bg-subtle: #EAE4D9;
        --border-subtle: #E5DFD5;
        --border-focus: #B8AA96;
        --text-primary: #1C1917;
        --text-secondary: #57534E;
        --text-muted: #78716C;
        --accent-bronze: #8B6F47;
        --accent-bronze-dark: #725937;
        --accent-navy: #2B3A4A;
        --accent-sage: #3D5A45;
    }

    /* Base App & Top Bar */
    .stApp {
        background-color: var(--bg-page);
        color: var(--text-primary);
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    header[data-testid="stHeader"] {
        background-color: rgba(251, 249, 245, 0.92);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid var(--border-subtle);
    }

    .block-container {
        padding-top: 3.8rem;
        padding-bottom: 3.5rem;
        max-width: 1240px;
    }

    /* Force High-Contrast Readable Text Across Native Widgets */
    .stMarkdown, .stText, p, label, span, div[data-testid="stCaptionContainer"] {
        color: var(--text-primary);
    }

    div[data-testid="stCaptionContainer"] p {
        color: var(--text-secondary) !important;
        font-size: 0.88rem !important;
    }

    /* Sidebar Refinement */
    section[data-testid="stSidebar"] {
        background-color: #F4F0E8;
        border-right: 1px solid var(--border-subtle);
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    /* Sidebar Radio Navigation as Clean Pill List */
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 0.25rem;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 6px;
        padding: 0.5rem 0.75rem;
        margin: 0;
        transition: all 0.15s ease;
        cursor: pointer;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background-color: rgba(255, 255, 255, 0.65);
        border-color: var(--border-subtle);
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background-color: #FFFFFF;
        border-color: var(--border-subtle);
        box-shadow: 0 1px 2px rgba(28, 25, 23, 0.04);
        font-weight: 600;
    }

    /* Native Bordered Containers Styled as Crisp White Cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 6px !important;
        padding: 0.25rem;
        box-shadow: 0 1px 3px rgba(28, 25, 23, 0.03);
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: var(--border-focus) !important;
        box-shadow: 0 3px 10px rgba(28, 25, 23, 0.04);
    }

    /* Editorial Header Banner */
    .portal-header {
        background-color: #FFFFFF;
        padding: 1.85rem 2.2rem;
        border-radius: 6px;
        border: 1px solid var(--border-subtle);
        border-top: 3px solid var(--accent-bronze);
        margin-bottom: 1.75rem;
        box-shadow: 0 1px 4px rgba(28, 25, 23, 0.03);
    }

    .portal-header .institution-tag {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: var(--accent-bronze);
        margin-bottom: 0.4rem;
    }

    .portal-header h1 {
        font-family: 'Cinzel', Georgia, 'Times New Roman', serif;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: 0.4px;
        color: var(--text-primary);
        margin: 0;
        line-height: 1.2;
    }

    .portal-header .tagline {
        font-size: 0.94rem;
        color: var(--text-secondary);
        margin-top: 0.35rem;
        font-weight: 400;
    }

    .portal-header .meta-box {
        background-color: var(--bg-surface);
        padding: 0.75rem 1.15rem;
        border-radius: 4px;
        border: 1px solid var(--border-subtle);
        text-align: right;
    }

    .portal-header .meta-title {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        color: var(--text-secondary);
    }

    .portal-header .meta-subtitle {
        font-size: 0.8rem;
        color: var(--text-muted);
        margin-top: 0.15rem;
    }

    /* Metric Cards */
    .metric-card {
        background-color: var(--bg-card);
        padding: 1.35rem 1.4rem;
        border-radius: 6px;
        border: 1px solid var(--border-subtle);
        box-shadow: 0 1px 3px rgba(28, 25, 23, 0.02);
        height: 100%;
    }

    .metric-title {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        color: var(--text-muted);
        margin-bottom: 0.45rem;
    }

    .metric-value {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.85rem;
        font-weight: 700;
        color: var(--text-primary);
        line-height: 1.15;
        margin-bottom: 0.4rem;
    }

    .metric-delta {
        font-size: 0.8rem;
        color: var(--accent-sage);
        font-weight: 500;
    }

    /* Native st.metric styling */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-radius: 6px;
        padding: 1rem 1.15rem;
    }

    div[data-testid="stMetricLabel"] p {
        font-size: 0.74rem !important;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        color: var(--text-muted) !important;
        font-weight: 600 !important;
    }

    div[data-testid="stMetricValue"] {
        color: var(--text-primary) !important;
        font-weight: 700 !important;
    }

    /* Record Cards (for static HTML blocks) */
    .record-card {
        background-color: var(--bg-card);
        padding: 1.25rem 1.4rem;
        border-radius: 6px;
        border: 1px solid var(--border-subtle);
        box-shadow: 0 1px 2px rgba(28, 25, 23, 0.02);
        margin-bottom: 0.75rem;
    }

    .card-title {
        color: var(--text-primary);
        font-weight: 600;
        font-size: 1.04rem;
        margin: 0;
        line-height: 1.35;
    }

    .card-meta {
        font-size: 0.84rem;
        color: var(--text-secondary);
        line-height: 1.6;
        margin-top: 0.4rem;
    }

    .card-foot {
        font-size: 0.76rem;
        color: var(--text-muted);
        margin-top: 0.45rem;
    }

    /* Clean Pill Badges */
    .badge {
        display: inline-block;
        padding: 0.2rem 0.55rem;
        border-radius: 3px;
        font-size: 0.71rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-right: 0.35rem;
        margin-top: 0.2rem;
        vertical-align: middle;
    }

    .badge-neutral {
        background-color: var(--bg-surface);
        color: var(--text-secondary);
        border: 1px solid var(--border-subtle);
    }

    .badge-accent {
        background-color: #F7F2EB;
        color: var(--accent-bronze);
        border: 1px solid #E4DACB;
    }

    .badge-status-live {
        background-color: #EDF4EF;
        color: #2D5236;
        border: 1px solid #CCE0D2;
    }

    .badge-status-open {
        background-color: #EDF2F7;
        color: #2B4562;
        border: 1px solid #D0DCE8;
    }

    .badge-status-full {
        background-color: #F7EFEA;
        color: #7D4327;
        border: 1px solid #E8D3C8;
    }

    /* Section & Chart Titles */
    .section-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: var(--text-primary);
        padding-bottom: 0.55rem;
        border-bottom: 1px solid var(--border-subtle);
        margin-top: 1.2rem;
        margin-bottom: 1rem;
        letter-spacing: -0.2px;
    }

    .sub-title {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.1px;
        color: var(--text-secondary);
        margin-bottom: 0.65rem;
    }

    .callout-note {
        background-color: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-left: 3px solid var(--accent-bronze);
        border-radius: 4px;
        padding: 0.85rem 1.1rem;
        font-size: 0.85rem;
        color: var(--text-secondary);
        line-height: 1.55;
        margin-bottom: 1.2rem;
    }

    /* Buttons */
    .stButton > button {
        background-color: #FFFFFF;
        color: var(--text-primary);
        border: 1px solid var(--border-subtle);
        border-radius: 4px;
        font-size: 0.82rem;
        font-weight: 500;
        padding: 0.45rem 0.95rem;
        transition: all 0.15s ease;
    }

    .stButton > button:hover {
        background-color: var(--bg-surface);
        border-color: var(--border-focus);
        color: var(--text-primary);
    }

    .stButton > button[kind="primary"] {
        background-color: var(--accent-bronze);
        color: #FFFFFF;
        border: 1px solid var(--accent-bronze);
    }

    .stButton > button[kind="primary"]:hover {
        background-color: var(--accent-bronze-dark);
        border-color: var(--accent-bronze-dark);
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"] p {
        color: #FFFFFF !important;
    }

    /* Inputs, Selectboxes, Expanders */
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="base-input"] {
        background-color: #FFFFFF !important;
        border-color: var(--border-subtle) !important;
        border-radius: 4px !important;
        color: var(--text-primary) !important;
    }

    div[data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-radius: 6px;
    }

    div[data-testid="stExpander"] summary {
        color: var(--text-primary) !important;
        font-weight: 500;
    }

    /* Responsive adjustments */
    @media (max-width: 768px) {
        .portal-header {
            padding: 1.35rem 1.25rem;
        }
        .portal-header h1 {
            font-size: 1.55rem;
        }
        .portal-header .meta-box {
            text-align: left;
            width: 100%;
        }
    }
</style>
"""


def render_header():
    return """
    <div class="portal-header">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 1rem;">
            <div>
                <div class="institution-tag">CHRIST (Deemed to be University)</div>
                <h1>LearnLink Academic Portal</h1>
                <div class="tagline">Smart Peer-to-Peer Learning &amp; Institutional Academic Analytics</div>
            </div>
            <div class="meta-box">
                <div class="meta-title">Continuous Internal Assessment</div>
                <div class="meta-subtitle">Trimester 2 Evaluation &middot; Python Systems Lab</div>
            </div>
        </div>
    </div>
    """
