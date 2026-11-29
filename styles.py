"""
styles.py
Professional, elegant, editorial styling for LearnLink (CHRIST University).
Palette: Warm beige, soft cream, crisp white, deep slate charcoal, and subtle bronze accents.
Zero emojis, clean typography, minimalist cards and borders.
"""

CHRIST_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Cinzel:wght@600;700&display=swap');

    :root {
        --bg-page: #FBF9F5;
        --bg-card: #FFFFFF;
        --bg-surface: #F5F2EB;
        --bg-subtle: #EFECE6;
        --border-subtle: #E7E2DA;
        --border-focus: #C4BAAA;
        --text-primary: #1C1917;
        --text-secondary: #57534E;
        --text-muted: #8C827A;
        --accent-bronze: #8B6F47;
        --accent-navy: #1E293B;
        --accent-sage: #4D6B53;
        --accent-terracotta: #A0522D;
    }

    /* Overall App Background */
    .stApp {
        background-color: var(--bg-page);
        color: var(--text-primary);
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    /* Block Container */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3.5rem;
        max-width: 1200px;
    }

    /* Sidebar Clean Styling */
    section[data-testid="stSidebar"] {
        background-color: #F7F4EE;
        border-right: 1px solid var(--border-subtle);
    }

    /* Elegant Editorial Header Banner */
    .portal-header {
        background-color: #FFFFFF;
        padding: 2.2rem 2.4rem;
        border-radius: 4px;
        border: 1px solid var(--border-subtle);
        border-top: 3px solid var(--accent-bronze);
        margin-bottom: 2rem;
        box-shadow: 0 1px 3px rgba(28, 25, 23, 0.03);
    }
    
    .portal-header .institution-tag {
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: var(--accent-bronze);
        margin-bottom: 0.5rem;
    }

    .portal-header h1 {
        font-family: 'Cinzel', Georgia, 'Times New Roman', serif;
        font-size: 2.1rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        color: var(--text-primary);
        margin: 0;
        line-height: 1.2;
    }

    .portal-header .tagline {
        font-size: 0.95rem;
        color: var(--text-secondary);
        margin-top: 0.4rem;
        font-weight: 400;
    }

    .portal-header .meta-box {
        background-color: var(--bg-surface);
        padding: 0.75rem 1.2rem;
        border-radius: 4px;
        border: 1px solid var(--border-subtle);
        text-align: right;
    }

    .portal-header .meta-title {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: var(--text-secondary);
    }

    .portal-header .meta-subtitle {
        font-size: 0.8rem;
        color: var(--text-muted);
        margin-top: 0.15rem;
    }

    /* Minimal Metric Card */
    .metric-card {
        background-color: var(--bg-card);
        padding: 1.4rem;
        border-radius: 4px;
        border: 1px solid var(--border-subtle);
        box-shadow: 0 1px 2px rgba(28, 25, 23, 0.02);
    }

    .metric-title {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: var(--text-muted);
        margin-bottom: 0.4rem;
    }

    .metric-value {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.85rem;
        font-weight: 600;
        color: var(--text-primary);
        line-height: 1.2;
        margin-bottom: 0.35rem;
    }

    .metric-delta {
        font-size: 0.8rem;
        color: var(--accent-sage);
        font-weight: 500;
    }

    /* Minimal Peer / Pod Card */
    .record-card {
        background-color: var(--bg-card);
        padding: 1.4rem;
        border-radius: 4px;
        border: 1px solid var(--border-subtle);
        box-shadow: 0 1px 2px rgba(28, 25, 23, 0.02);
        margin-bottom: 1rem;
        transition: border-color 0.15s ease;
    }

    .record-card:hover {
        border-color: var(--border-focus);
    }

    .record-card h3, .record-card h4 {
        color: var(--text-primary);
        font-weight: 600;
        margin: 0;
        font-size: 1.05rem;
        letter-spacing: -0.2px;
    }

    /* Refined Clean Badges */
    .badge {
        display: inline-block;
        padding: 0.2rem 0.55rem;
        border-radius: 2px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-right: 0.35rem;
        margin-top: 0.25rem;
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
        background-color: #EEF4F0;
        color: #2F5738;
        border: 1px solid #D1E2D6;
    }

    .badge-status-open {
        background-color: #EEF2F6;
        color: #2D4A6B;
        border: 1px solid #D4DFEC;
    }

    .badge-status-full {
        background-color: #F7EFEA;
        color: #7D4327;
        border: 1px solid #E8D3C8;
    }

    /* Section Header */
    .section-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: var(--text-primary);
        padding-bottom: 0.5rem;
        border-bottom: 1px solid var(--border-subtle);
        margin-top: 1.5rem;
        margin-bottom: 1.2rem;
        letter-spacing: -0.2px;
    }

    /* Subheader */
    .sub-title {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: var(--text-secondary);
        margin-bottom: 0.8rem;
    }

    /* Buttons */
    .stButton > button {
        background-color: #FFFFFF;
        color: var(--text-primary);
        border: 1px solid var(--border-subtle);
        border-radius: 3px;
        font-size: 0.82rem;
        font-weight: 500;
        padding: 0.45rem 0.9rem;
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
        background-color: #775E3B;
        border-color: #775E3B;
        color: #FFFFFF;
    }

    /* Clean Input Fields */
    div[data-baseweb="input"], div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        border-color: var(--border-subtle) !important;
        border-radius: 3px !important;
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
                <div class="tagline">Smart Peer-to-Peer Learning & Institutional Academic Analytics</div>
            </div>
            <div class="meta-box">
                <div class="meta-title">Continuous Internal Assessment</div>
                <div class="meta-subtitle">Trimester 2 Evaluation &middot; Python Systems Lab</div>
            </div>
        </div>
    </div>
    """
