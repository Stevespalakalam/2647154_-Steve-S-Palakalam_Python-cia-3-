"""
api/index.py
Vercel Serverless Production Entrypoint for LearnLink (CHRIST University).
Serves a complete, interactive, production-grade academic dashboard with:
- Unified warm beige, cream, white & bronze editorial design system (zero emojis)
- Global Campus & Department cohort filtering
- Interactive Plotly.js visualizations (no label clipping, responsive resize)
- Full 6-module navigation: Executive Overview, Peer Matchmaker (/api/match),
  Study Pods & Circles, CIA Impact Analytics, Resource Vault, and Academic Doubt Forum
- Non-blocking toast feedback and accessible form controls (zero browser alert() popups)
Exported variable: 'app' (Starlette ASGI Application).
"""

import sys
import os
import json
import numpy as np

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

from data_generator import (
    generate_christ_students,
    generate_study_pods,
    generate_peer_resources,
    generate_doubt_threads,
    CAMPUSES,
    DEPARTMENTS,
    SKILLS_POOL,
    STUDY_SPOTS
)
from matcher import LearnLinkMatcher

# Initialize Master Datasets
students_df = generate_christ_students(120)
study_pods_df = generate_study_pods(students_df)
resources_df = generate_peer_resources()
doubts_df = generate_doubt_threads()
matcher = LearnLinkMatcher(students_df)

SHORT_CAMPUS = {
    "Central Campus (Hosur Road)": "Central Campus",
    "Bannerghatta Road (BGR) Campus": "BGR Campus",
    "Kengeri Campus": "Kengeri Campus",
    "Yeshwanthpur Campus": "Yeshwanthpur",
    "Delhi NCR Campus": "Delhi NCR",
    "Pune Lavasa Campus": "Pune Lavasa"
}


def build_initial_payload():
    """Serializes institutional datasets for reactive client-side rendering."""
    students_records = students_df[[
        "reg_no", "name", "email", "campus", "department", "course", "term",
        "skills_offered", "skills_needed", "skills_offered_list", "skills_needed_list",
        "study_hours_week", "attendance_pct", "cia1_score", "cia2_score", "cia3_score",
        "total_cia_pct", "karma_points", "peer_rating", "preferred_spot", "availability"
    ]].to_dict(orient="records")

    pods_records = study_pods_df.to_dict(orient="records")
    resources_records = resources_df.to_dict(orient="records")
    doubts_records = doubts_df.to_dict(orient="records")

    return {
        "students": students_records,
        "pods": pods_records,
        "resources": resources_records,
        "doubts": doubts_records,
        "campuses": CAMPUSES,
        "departments": list(DEPARTMENTS.keys()),
        "skills": SKILLS_POOL,
        "studySpots": STUDY_SPOTS,
        "shortCampus": SHORT_CAMPUS
    }


def get_html_dashboard():
    payload_json = json.dumps(build_initial_payload())

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LearnLink | CHRIST (Deemed to be University)</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Cinzel:wght@600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
    <style>
        :root {{
            --bg-page: #FBF9F5;
            --bg-card: #FFFFFF;
            --bg-surface: #F4F0E8;
            --border-subtle: #E5DFD5;
            --border-focus: #B8AA96;
            --text-primary: #1C1917;
            --text-secondary: #57534E;
            --text-muted: #78716C;
            --accent-bronze: #8B6F47;
            --accent-bronze-dark: #725937;
            --accent-navy: #2B3A4A;
            --accent-sage: #3D5A45;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background-color: var(--bg-page);
            color: var(--text-primary);
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.5;
            min-height: 100vh;
        }}

        /* Layout Shell */
        .app-shell {{
            display: grid;
            grid-template-columns: 270px 1fr;
            min-height: 100vh;
        }}
        @media (max-width: 960px) {{
            .app-shell {{ grid-template-columns: 1fr; }}
            .sidebar {{ border-right: none !important; border-bottom: 1px solid var(--border-subtle); }}
        }}

        /* Sidebar */
        .sidebar {{
            background: var(--bg-surface);
            border-right: 1px solid var(--border-subtle);
            padding: 1.75rem 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 1.25rem;
        }}
        .brand-block {{
            padding-bottom: 1rem;
            border-bottom: 1px solid var(--border-subtle);
        }}
        .brand-kicker {{
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 1.6px;
            text-transform: uppercase;
            color: var(--accent-bronze);
        }}
        .brand-title {{
            font-size: 1.15rem;
            font-weight: 700;
            color: var(--text-primary);
            margin-top: 0.2rem;
        }}
        .brand-sub {{
            font-size: 0.78rem;
            color: var(--text-muted);
            margin-top: 0.15rem;
        }}

        .nav-list {{
            display: flex;
            flex-direction: column;
            gap: 0.3rem;
        }}
        .nav-btn {{
            width: 100%;
            text-align: left;
            background: transparent;
            border: 1px solid transparent;
            border-radius: 6px;
            padding: 0.6rem 0.85rem;
            font-family: inherit;
            font-size: 0.88rem;
            font-weight: 500;
            color: var(--text-secondary);
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        .nav-btn:hover {{
            background: rgba(255, 255, 255, 0.7);
            border-color: var(--border-subtle);
            color: var(--text-primary);
        }}
        .nav-btn.active {{
            background: #FFFFFF;
            border-color: var(--border-subtle);
            color: var(--text-primary);
            font-weight: 600;
            box-shadow: 0 1px 2px rgba(28, 25, 23, 0.04);
        }}

        .sidebar-section {{
            border-top: 1px solid var(--border-subtle);
            padding-top: 1rem;
        }}
        .sub-title {{
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1.1px;
            color: var(--text-secondary);
            margin-bottom: 0.55rem;
        }}
        .form-label {{
            display: block;
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--text-secondary);
            margin-bottom: 0.3rem;
        }}
        .input-control, .select-control {{
            width: 100%;
            background: #FFFFFF;
            border: 1px solid var(--border-subtle);
            border-radius: 4px;
            padding: 0.5rem 0.7rem;
            font-family: inherit;
            font-size: 0.84rem;
            color: var(--text-primary);
            outline: none;
            transition: border-color 0.15s ease;
        }}
        .input-control:focus, .select-control:focus {{
            border-color: var(--accent-bronze);
        }}
        .sidebar-footer {{
            margin-top: auto;
            font-size: 0.72rem;
            color: var(--text-muted);
            line-height: 1.5;
            padding-top: 1rem;
            border-top: 1px solid var(--border-subtle);
        }}

        /* Main Area */
        .main-content {{
            padding: 2rem 2.5rem 4rem 2.5rem;
            max-width: 1240px;
            width: 100%;
            margin: 0 auto;
        }}
        @media (max-width: 640px) {{
            .main-content {{ padding: 1.25rem 1rem 3rem 1rem; }}
        }}

        /* Header Banner */
        .portal-header {{
            background: #FFFFFF;
            border: 1px solid var(--border-subtle);
            border-top: 3px solid var(--accent-bronze);
            border-radius: 6px;
            padding: 1.85rem 2.2rem;
            margin-bottom: 1.75rem;
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 1.25rem;
            box-shadow: 0 1px 4px rgba(28, 25, 23, 0.03);
        }}
        .institution-tag {{
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
            color: var(--accent-bronze);
            margin-bottom: 0.35rem;
        }}
        .portal-header h1 {{
            font-family: 'Cinzel', Georgia, serif;
            font-size: 1.95rem;
            font-weight: 700;
            letter-spacing: 0.4px;
            color: var(--text-primary);
            line-height: 1.2;
        }}
        .portal-header .tagline {{
            font-size: 0.92rem;
            color: var(--text-secondary);
            margin-top: 0.35rem;
        }}
        .meta-box {{
            background: var(--bg-surface);
            padding: 0.75rem 1.15rem;
            border: 1px solid var(--border-subtle);
            border-radius: 4px;
            text-align: right;
        }}
        .meta-box .title {{
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 1.4px;
            text-transform: uppercase;
            color: var(--text-secondary);
        }}
        .meta-box .subtitle {{
            font-size: 0.78rem;
            color: var(--text-muted);
            margin-top: 0.15rem;
        }}

        /* Section Titles & Callouts */
        .section-title {{
            font-size: 1.2rem;
            font-weight: 600;
            color: var(--text-primary);
            padding-bottom: 0.55rem;
            border-bottom: 1px solid var(--border-subtle);
            margin: 1.25rem 0 1rem 0;
            letter-spacing: -0.2px;
        }}
        .section-caption {{
            font-size: 0.86rem;
            color: var(--text-secondary);
            margin-bottom: 1.15rem;
        }}
        .callout-note {{
            background: #FFFFFF;
            border: 1px solid var(--border-subtle);
            border-left: 3px solid var(--accent-bronze);
            border-radius: 4px;
            padding: 0.85rem 1.1rem;
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin-bottom: 1.25rem;
        }}

        /* KPI Grid */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1rem;
            margin-bottom: 1.5rem;
        }}
        @media (max-width: 1024px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
        @media (max-width: 560px) {{ .kpi-grid {{ grid-template-columns: 1fr; }} }}
        .metric-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 6px;
            padding: 1.3rem 1.4rem;
            box-shadow: 0 1px 2px rgba(28, 25, 23, 0.02);
        }}
        .metric-title {{
            font-size: 0.71rem;
            font-weight: 600;
            letter-spacing: 1.1px;
            text-transform: uppercase;
            color: var(--text-muted);
            margin-bottom: 0.4rem;
        }}
        .metric-value {{
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.15;
            margin-bottom: 0.35rem;
        }}
        .metric-delta {{
            font-size: 0.8rem;
            color: var(--accent-sage);
            font-weight: 500;
        }}

        /* Cards & Grids */
        .grid-2 {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1.25rem;
            margin-bottom: 1.25rem;
        }}
        .grid-sidebar-main {{
            display: grid;
            grid-template-columns: 1fr 2fr;
            gap: 1.25rem;
            align-items: start;
        }}
        .grid-analytics {{
            display: grid;
            grid-template-columns: 2.1fr 1fr;
            gap: 1.25rem;
            align-items: start;
            margin-bottom: 1.25rem;
        }}
        @media (max-width: 900px) {{
            .grid-2, .grid-sidebar-main, .grid-analytics {{ grid-template-columns: 1fr; }}
        }}

        .card {{
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 6px;
            padding: 1.35rem 1.45rem;
            margin-bottom: 1rem;
            box-shadow: 0 1px 3px rgba(28, 25, 23, 0.02);
            transition: border-color 0.15s ease;
        }}
        .card:hover {{
            border-color: var(--border-focus);
        }}
        .card-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1.25rem;
            flex-wrap: wrap;
        }}
        .card-body {{ flex: 1; min-width: 240px; }}
        .card-action {{ min-width: 150px; text-align: right; }}
        @media (max-width: 640px) {{ .card-action {{ text-align: left; width: 100%; }} }}

        .card-title-row {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.6rem;
            flex-wrap: wrap;
        }}
        .card-title {{
            font-size: 1.03rem;
            font-weight: 600;
            color: var(--text-primary);
        }}
        .card-meta {{
            font-size: 0.84rem;
            color: var(--text-secondary);
            line-height: 1.6;
            margin-top: 0.4rem;
        }}
        .card-foot {{
            font-size: 0.76rem;
            color: var(--text-muted);
            margin-top: 0.45rem;
        }}

        /* Badges */
        .badge {{
            display: inline-block;
            padding: 0.2rem 0.55rem;
            border-radius: 3px;
            font-size: 0.71rem;
            font-weight: 600;
            letter-spacing: 0.5px;
            text-transform: uppercase;
            margin-right: 0.3rem;
            margin-top: 0.2rem;
        }}
        .badge-neutral {{ background: var(--bg-surface); color: var(--text-secondary); border: 1px solid var(--border-subtle); }}
        .badge-accent {{ background: #F7F2EB; color: var(--accent-bronze); border: 1px solid #E4DACB; }}
        .badge-live {{ background: #EDF4EF; color: #2D5236; border: 1px solid #CCE0D2; }}
        .badge-open {{ background: #EDF2F7; color: #2B4562; border: 1px solid #D0DCE8; }}
        .badge-full {{ background: #F7EFEA; color: #7D4327; border: 1px solid #E8D3C8; }}

        /* Buttons */
        .btn {{
            background: #FFFFFF;
            color: var(--text-primary);
            border: 1px solid var(--border-subtle);
            padding: 0.5rem 1rem;
            font-family: inherit;
            font-size: 0.82rem;
            font-weight: 500;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        .btn:hover:not(:disabled) {{
            background: var(--bg-surface);
            border-color: var(--border-focus);
        }}
        .btn-primary {{
            background: var(--accent-bronze);
            color: #FFFFFF;
            border: 1px solid var(--accent-bronze);
        }}
        .btn-primary:hover:not(:disabled) {{
            background: var(--accent-bronze-dark);
            border-color: var(--accent-bronze-dark);
        }}
        .btn:disabled {{
            opacity: 0.55;
            cursor: not-allowed;
        }}

        /* Sub-tabs / Controls */
        .controls-bar {{
            display: flex;
            gap: 1rem;
            align-items: flex-end;
            flex-wrap: wrap;
            margin-bottom: 1.25rem;
        }}
        .control-group {{ flex: 1; min-width: 190px; }}

        .panel-section {{ display: none; }}
        .panel-section.active {{ display: block; }}

        /* Toast Notification */
        .toast {{
            position: fixed;
            bottom: 1.5rem;
            right: 1.5rem;
            background: #1C1917;
            color: #FFFFFF;
            padding: 0.8rem 1.2rem;
            border-radius: 6px;
            border-left: 3px solid var(--accent-bronze);
            font-size: 0.85rem;
            box-shadow: 0 8px 24px rgba(28, 25, 23, 0.18);
            z-index: 9999;
            opacity: 0;
            transform: translateY(10px);
            pointer-events: none;
            transition: all 0.2s ease;
        }}
        .toast.show {{
            opacity: 1;
            transform: translateY(0);
        }}

        /* Collapsible Form Card */
        details.card summary {{
            cursor: pointer;
            font-weight: 600;
            font-size: 0.92rem;
            color: var(--text-primary);
            list-style: none;
        }}
        details.card summary::-webkit-details-marker {{ display: none; }}
        .form-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 0.9rem;
            margin-top: 1rem;
        }}
        .empty-state {{
            background: #FFFFFF;
            border: 1px dashed var(--border-focus);
            border-radius: 6px;
            padding: 2rem;
            text-align: center;
            color: var(--text-secondary);
            font-size: 0.9rem;
        }}
    </style>
</head>
<body>
    <div class="app-shell">
        <!-- Sidebar -->
        <aside class="sidebar">
            <div class="brand-block">
                <div class="brand-kicker">Institutional Portal</div>
                <div class="brand-title">CHRIST University</div>
                <div class="brand-sub">Bengaluru &middot; Delhi NCR &middot; Pune Lavasa</div>
            </div>

            <nav class="nav-list" id="navList">
                <button class="nav-btn active" data-tab="overview">Executive Overview</button>
                <button class="nav-btn" data-tab="matching">Peer Matchmaker</button>
                <button class="nav-btn" data-tab="pods">Study Pods &amp; Circles</button>
                <button class="nav-btn" data-tab="analytics">CIA Impact Analytics</button>
                <button class="nav-btn" data-tab="resources">Resource Vault</button>
                <button class="nav-btn" data-tab="doubts">Academic Doubt Forum</button>
            </nav>

            <div class="sidebar-section">
                <div class="sub-title">Cohort Filters</div>
                <div style="margin-bottom: 0.85rem;">
                    <label class="form-label" for="campusFilter">Campus</label>
                    <select id="campusFilter" class="select-control"></select>
                </div>
                <div style="margin-bottom: 0.95rem;">
                    <label class="form-label" for="deptFilter">Department</label>
                    <select id="deptFilter" class="select-control"></select>
                </div>
                <button class="btn" style="width: 100%;" onclick="resetFilters()">Reset Cohort Filters</button>
            </div>

            <div class="sidebar-footer">
                LearnLink Academic Architecture<br>
                Trimester 2 &middot; Python Systems Lab
            </div>
        </aside>

        <!-- Main Content -->
        <main class="main-content">
            <header class="portal-header">
                <div>
                    <div class="institution-tag">CHRIST (Deemed to be University)</div>
                    <h1>LearnLink Academic Portal</h1>
                    <div class="tagline">Smart Peer-to-Peer Learning &amp; Institutional Academic Analytics</div>
                </div>
                <div class="meta-box">
                    <div class="title">Continuous Internal Assessment</div>
                    <div class="subtitle">Trimester 2 Evaluation &middot; Python Systems Lab</div>
                </div>
            </header>

            <div id="filterBanner" class="callout-note" style="display: none;"></div>

            <!-- 1. EXECUTIVE OVERVIEW -->
            <section id="tab-overview" class="panel-section active">
                <div class="section-title">Institutional Overview &amp; Collaborative Activity</div>
                <div class="kpi-grid" id="kpiGrid"></div>

                <div id="overviewChartsArea">
                    <div class="grid-2">
                        <div class="card">
                            <div class="sub-title">Student Cohort Distribution by Campus</div>
                            <div id="chart-campus" style="height: 300px;"></div>
                        </div>
                        <div class="card">
                            <div class="sub-title">Study Pod Status Distribution</div>
                            <div id="chart-pods" style="height: 300px;"></div>
                        </div>
                    </div>

                    <div class="card">
                        <div class="sub-title">Campus Skill Supply versus Learning Demand (Top Competencies)</div>
                        <div id="chart-skills" style="height: 370px;"></div>
                    </div>
                </div>

                <div class="section-title">Institutional Collaboration Activity Log</div>
                <div class="card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.55rem;">
                    <span class="badge badge-accent">ACTIVE NOW</span>
                    <span style="font-size: 0.86rem;"><b>Arjun Reddy (MSc Data Science)</b> &mdash; convened a study pod for Python &amp; Pandas Assessment at Central Library</span>
                </div>
                <div class="card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.55rem;">
                    <span class="badge badge-accent">10 MINS AGO</span>
                    <span style="font-size: 0.86rem;"><b>Sneha Kulkarni (BSc Mathematics)</b> &mdash; provided peer solution for Econometrics regression model question</span>
                </div>
                <div class="card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.55rem;">
                    <span class="badge badge-accent">25 MINS AGO</span>
                    <span style="font-size: 0.86rem;"><b>Ananya Iyer (B.Tech CSE)</b> &mdash; matched with Rohan Nair for Data Structures &amp; Algorithms collaboration</span>
                </div>
            </section>

            <!-- 2. PEER MATCHMAKER -->
            <section id="tab-matching" class="panel-section">
                <div class="section-title">Peer Matchmaker &amp; Academic Compatibility</div>
                <div class="callout-note">
                    Matches are computed using TF-IDF vector-space cosine similarity across reciprocal skill competencies, campus proximity, department alignment, and peer review credits.
                </div>

                <div class="controls-bar">
                    <button class="btn btn-primary" id="modeProfileBtn" onclick="setMatchMode('profile')">Match for Registered Student</button>
                    <button class="btn" id="modeCustomBtn" onclick="setMatchMode('custom')">Custom Competency Query</button>
                </div>

                <div id="matchProfileView">
                    <div class="card">
                        <div class="controls-bar" style="margin-bottom: 0;">
                            <div class="control-group">
                                <label class="form-label" for="studentSelect">Select Student Profile</label>
                                <select id="studentSelect" class="select-control" onchange="runProfileMatch()"></select>
                            </div>
                            <div class="control-group" style="max-width: 180px;">
                                <label class="form-label" for="topKSelect">Recommended Matches</label>
                                <select id="topKSelect" class="select-control" onchange="runProfileMatch()">
                                    <option value="3">Top 3</option>
                                    <option value="4" selected>Top 4</option>
                                    <option value="6">Top 6</option>
                                </select>
                            </div>
                            <div style="display: flex; align-items: center; gap: 0.5rem; padding-bottom: 0.45rem;">
                                <input type="checkbox" id="sameCampusCheck" onchange="runProfileMatch()">
                                <label for="sameCampusCheck" style="font-size: 0.84rem; color: var(--text-secondary); cursor: pointer;">Restrict to Same Campus</label>
                            </div>
                        </div>
                    </div>

                    <div class="grid-sidebar-main">
                        <div id="candidateCardContainer"></div>
                        <div>
                            <div class="sub-title" id="matchListTitle">Compatible Peer Mentors</div>
                            <div id="matchResultsContainer"></div>
                        </div>
                    </div>
                </div>

                <div id="matchCustomView" style="display: none;">
                    <div class="card">
                        <div class="form-grid" style="margin-top: 0;">
                            <div>
                                <label class="form-label" for="customNeeds">Skills you require assistance with</label>
                                <input id="customNeeds" class="input-control" value="Python Programming">
                            </div>
                            <div>
                                <label class="form-label" for="customOffers">Skills you can offer in return</label>
                                <input id="customOffers" class="input-control" value="SQL &amp; Database Systems">
                            </div>
                            <div>
                                <label class="form-label" for="customCampus">Preferred Campus</label>
                                <select id="customCampus" class="select-control"></select>
                            </div>
                        </div>
                        <div style="margin-top: 1rem;">
                            <button class="btn btn-primary" onclick="runCustomMatch()">Search Compatible Peers</button>
                        </div>
                    </div>
                    <div class="sub-title" id="customMatchTitle">Recommended Candidates</div>
                    <div id="customMatchResults"></div>
                </div>
            </section>

            <!-- 3. STUDY PODS -->
            <section id="tab-pods" class="panel-section">
                <div class="section-title">Active Campus Study Pods &amp; Review Circles</div>
                <p class="section-caption">Structured collaborative study pods operating across university library reading rooms, knowledge centres, and discussion halls.</p>

                <div class="controls-bar">
                    <div class="control-group" style="max-width: 260px;">
                        <label class="form-label" for="podStatusFilter">Operational Status</label>
                        <select id="podStatusFilter" class="select-control" onchange="renderPods()">
                            <option value="All">All Statuses</option>
                            <option value="Live Now">Live Now</option>
                            <option value="Open">Open</option>
                            <option value="Almost Full">Almost Full</option>
                        </select>
                    </div>
                </div>

                <details class="card" style="margin-bottom: 1.25rem;">
                    <summary>+ Create New Study Pod</summary>
                    <div class="form-grid">
                        <div>
                            <label class="form-label" for="newPodTitle">Pod Topic / Objective</label>
                            <input id="newPodTitle" class="input-control" value="CIA 3 Python Systems Review">
                        </div>
                        <div>
                            <label class="form-label" for="newPodSubject">Subject Focus</label>
                            <select id="newPodSubject" class="select-control"></select>
                        </div>
                        <div>
                            <label class="form-label" for="newPodCampus">Campus</label>
                            <select id="newPodCampus" class="select-control" onchange="syncSpotOptions()"></select>
                        </div>
                        <div>
                            <label class="form-label" for="newPodVenue">Designated Venue</label>
                            <select id="newPodVenue" class="select-control"></select>
                        </div>
                        <div>
                            <label class="form-label" for="newPodTime">Scheduled Hours</label>
                            <input id="newPodTime" class="input-control" value="Today, 4:45 PM - 6:15 PM">
                        </div>
                        <div>
                            <label class="form-label" for="newPodHost">Lead Host</label>
                            <input id="newPodHost" class="input-control" value="Candidate Coordinator">
                        </div>
                    </div>
                    <div style="margin-top: 1rem;">
                        <button class="btn btn-primary" onclick="createStudyPod()">Publish Study Pod</button>
                    </div>
                </details>

                <div id="podsContainer"></div>
            </section>

            <!-- 4. CIA IMPACT ANALYTICS -->
            <section id="tab-analytics" class="panel-section">
                <div class="section-title">CIA Performance &amp; Collaborative Study Analytics</div>
                <p class="section-caption">Quantitative correlation analysis between structured peer study participation, student attendance, and continuous assessment achievement.</p>

                <div id="analyticsArea">
                    <div class="grid-analytics">
                        <div class="card" style="margin-bottom: 0;">
                            <div class="sub-title">Peer Study Hours versus Aggregate Assessment Score</div>
                            <div id="chart-scatter" style="height: 380px;"></div>
                        </div>
                        <div style="display: flex; flex-direction: column; gap: 0.9rem;">
                            <div class="metric-card">
                                <div class="metric-title">Study Hours / CIA Correlation</div>
                                <div class="metric-value" id="statCorr">--</div>
                                <div class="metric-delta">Pearson correlation coefficient</div>
                            </div>
                            <div class="metric-card">
                                <div class="metric-title">Study Circle Differential</div>
                                <div class="metric-value" id="statDiff">--</div>
                                <div class="metric-delta">&ge;10 hrs vs &lt;10 hrs weekly cohort</div>
                            </div>
                            <div class="callout-note" style="margin-bottom: 0;">
                                <b>Analysis Summary:</b> Learners committing 10 or more hours weekly to verified peer study circles demonstrate consistent performance gains from CIA 1 through CIA 3.
                            </div>
                        </div>
                    </div>

                    <div class="card">
                        <div class="sub-title">Continuous Assessment Progression: CIA 1 to CIA 3</div>
                        <div id="chart-progression" style="height: 280px;"></div>
                    </div>

                    <div class="card">
                        <div class="sub-title">Attendance Distribution by Academic Department</div>
                        <div id="chart-attendance" style="height: 330px;"></div>
                    </div>
                </div>
            </section>

            <!-- 5. RESOURCE VAULT -->
            <section id="tab-resources" class="panel-section">
                <div class="section-title">Academic Resource Vault &amp; Course Notes</div>
                <p class="section-caption">Institutional repository of peer-reviewed revision summaries, past solved CIA assessment papers, and laboratory templates.</p>

                <div class="controls-bar">
                    <div class="control-group">
                        <label class="form-label" for="resourceSearch">Search catalog by subject title, curriculum topic, or author</label>
                        <input id="resourceSearch" class="input-control" placeholder="e.g., Python, Machine Learning, Financial Modeling..." oninput="renderResources()">
                    </div>
                </div>

                <div id="resourcesContainer"></div>
            </section>

            <!-- 6. DOUBT FORUM -->
            <section id="tab-doubts" class="panel-section">
                <div class="section-title">Academic Inquiry &amp; Peer Guidance Forum</div>
                <p class="section-caption">Post academic inquiries, provide peer solutions, and accrue verified academic participation credits.</p>

                <details class="card" style="margin-bottom: 1.25rem;">
                    <summary>+ Submit New Academic Query</summary>
                    <div class="form-grid">
                        <div>
                            <label class="form-label" for="newDoubtTitle">Inquiry Title / Theoretical Concept</label>
                            <input id="newDoubtTitle" class="input-control" placeholder="Enter your academic question...">
                        </div>
                        <div>
                            <label class="form-label" for="newDoubtSubject">Academic Subject</label>
                            <select id="newDoubtSubject" class="select-control"></select>
                        </div>
                        <div>
                            <label class="form-label" for="newDoubtAuthor">Author Name &amp; Program</label>
                            <input id="newDoubtAuthor" class="input-control" value="Student Inquirer (Trimester 2)">
                        </div>
                    </div>
                    <div style="margin-top: 1rem;">
                        <button class="btn btn-primary" onclick="submitDoubt()">Submit to Institutional Forum</button>
                    </div>
                </details>

                <div id="doubtsContainer"></div>
            </section>
        </main>
    </div>

    <div id="toast" class="toast"></div>

    <script>
        const DATA = {payload_json};
        const STATE = {{
            activeTab: 'overview',
            campus: 'All Campuses',
            dept: 'All Departments',
            matchMode: 'profile',
            joinedPods: new Set(),
            invitedPeers: new Set(),
            accessedResources: new Set(),
            solvedDoubts: new Set()
        }};

        const PALETTE = ['#8B6F47', '#2B3A4A', '#4D6B53', '#A48D72', '#64748B', '#9A5B3A'];
        const PLOT_CONFIG = {{ responsive: true, displayModeBar: false }};

        function escapeHtml(str) {{
            return String(str ?? '').replace(/[&<>"']/g, m => ({{
                '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
            }}[m]));
        }}

        function showToast(msg) {{
            const toast = document.getElementById('toast');
            toast.textContent = msg;
            toast.classList.add('show');
            clearTimeout(window._toastTimer);
            window._toastTimer = setTimeout(() => toast.classList.remove('show'), 3200);
        }}

        function getFilteredStudents() {{
            return DATA.students.filter(s => {{
                const cOk = STATE.campus === 'All Campuses' || s.campus === STATE.campus;
                const dOk = STATE.dept === 'All Departments' || s.department === STATE.dept;
                return cOk && dOk;
            }});
        }}

        function getFilteredPods() {{
            const status = document.getElementById('podStatusFilter').value;
            return DATA.pods.filter(p => {{
                const cOk = STATE.campus === 'All Campuses' || p.campus === STATE.campus;
                const sOk = status === 'All' || p.status === status;
                return cOk && sOk;
            }});
        }}

        function initControls() {{
            const campusSel = document.getElementById('campusFilter');
            campusSel.innerHTML = '<option value="All Campuses">All Campuses</option>' +
                DATA.campuses.map(c => `<option value="${{escapeHtml(c)}}">${{escapeHtml(c)}}</option>`).join('');
            campusSel.addEventListener('change', e => {{
                STATE.campus = e.target.value;
                refreshAll();
            }});

            const deptSel = document.getElementById('deptFilter');
            deptSel.innerHTML = '<option value="All Departments">All Departments</option>' +
                DATA.departments.map(d => `<option value="${{escapeHtml(d)}}">${{escapeHtml(d)}}</option>`).join('');
            deptSel.addEventListener('change', e => {{
                STATE.dept = e.target.value;
                refreshAll();
            }});

            const customCampus = document.getElementById('customCampus');
            customCampus.innerHTML = DATA.campuses.map(c => `<option value="${{escapeHtml(c)}}">${{escapeHtml(c)}}</option>`).join('');

            const newPodCampus = document.getElementById('newPodCampus');
            newPodCampus.innerHTML = DATA.campuses.map(c => `<option value="${{escapeHtml(c)}}">${{escapeHtml(c)}}</option>`).join('');
            syncSpotOptions();

            const skillOpts = DATA.skills.map(s => `<option value="${{escapeHtml(s)}}">${{escapeHtml(s)}}</option>`).join('');
            document.getElementById('newPodSubject').innerHTML = skillOpts;
            document.getElementById('newDoubtSubject').innerHTML = skillOpts;

            document.querySelectorAll('#navList .nav-btn').forEach(btn => {{
                btn.addEventListener('click', () => switchTab(btn.dataset.tab));
            }});
        }}

        function syncSpotOptions() {{
            const campus = document.getElementById('newPodCampus').value;
            const spots = DATA.studySpots[campus] || ['Central Library'];
            document.getElementById('newPodVenue').innerHTML = spots.map(s => `<option value="${{escapeHtml(s)}}">${{escapeHtml(s)}}</option>`).join('');
        }}

        function resetFilters() {{
            STATE.campus = 'All Campuses';
            STATE.dept = 'All Departments';
            document.getElementById('campusFilter').value = 'All Campuses';
            document.getElementById('deptFilter').value = 'All Departments';
            refreshAll();
            showToast('Cohort filters reset.');
        }}

        function switchTab(tabId) {{
            STATE.activeTab = tabId;
            document.querySelectorAll('.panel-section').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('#navList .nav-btn').forEach(btn => btn.classList.toggle('active', btn.dataset.tab === tabId));
            document.getElementById('tab-' + tabId).classList.add('active');
            if (tabId === 'overview') renderOverviewCharts();
            if (tabId === 'analytics') renderAnalytics();
        }}

        function refreshAll() {{
            const filtered = getFilteredStudents();
            const banner = document.getElementById('filterBanner');
            if (STATE.campus !== 'All Campuses' || STATE.dept !== 'All Departments') {{
                banner.style.display = 'block';
                banner.innerHTML = `<b>Active Filter Scope:</b> ${{escapeHtml(STATE.campus)}} &middot; ${{escapeHtml(STATE.dept)}} (${{filtered.length}} students matching criteria)`;
            }} else {{
                banner.style.display = 'none';
            }}

            renderOverview();
            populateStudentSelector();
            renderPods();
            renderResources();
            renderDoubts();
            if (STATE.activeTab === 'analytics') renderAnalytics();
        }}

        function renderOverview() {{
            const filtered = getFilteredStudents();
            const podsScope = DATA.pods.filter(p => STATE.campus === 'All Campuses' || p.campus === STATE.campus);
            const liveCount = podsScope.filter(p => p.status === 'Live Now').length;
            const avgHrs = filtered.length ? (filtered.reduce((a, b) => a + b.study_hours_week, 0) / filtered.length).toFixed(1) : '0.0';
            const avgCia = filtered.length ? (filtered.reduce((a, b) => a + b.total_cia_pct, 0) / filtered.length).toFixed(1) : '0.0';

            document.getElementById('kpiGrid').innerHTML = `
                <div class="metric-card">
                    <div class="metric-title">Enrolled Peer Learners</div>
                    <div class="metric-value">${{filtered.length}}</div>
                    <div class="metric-delta">Active across selected scope</div>
                </div>
                <div class="metric-card">
                    <div class="metric-title">Active Study Pods</div>
                    <div class="metric-value">${{podsScope.length}}</div>
                    <div class="metric-delta">${{liveCount}} currently in session</div>
                </div>
                <div class="metric-card">
                    <div class="metric-title">Avg Weekly Peer Study</div>
                    <div class="metric-value">${{avgHrs}} hrs</div>
                    <div class="metric-delta">+2.4 hrs vs pre-assessment</div>
                </div>
                <div class="metric-card">
                    <div class="metric-title">Mean Aggregate CIA</div>
                    <div class="metric-value">${{avgCia}}%</div>
                    <div class="metric-delta">Continuous internal average</div>
                </div>
            `;
            renderOverviewCharts();
        }}

        function renderOverviewCharts() {{
            const filtered = getFilteredStudents();
            const area = document.getElementById('overviewChartsArea');
            if (!filtered.length) {{
                area.style.display = 'none';
                return;
            }}
            area.style.display = 'block';

            // Campus Pie
            const cMap = {{}};
            filtered.forEach(s => {{
                const lbl = DATA.shortCampus[s.campus] || s.campus;
                cMap[lbl] = (cMap[lbl] || 0) + 1;
            }});
            Plotly.newPlot('chart-campus', [{{
                labels: Object.keys(cMap),
                values: Object.values(cMap),
                type: 'pie',
                hole: 0.58,
                marker: {{ colors: PALETTE, line: {{ color: '#FFFFFF', width: 2 }} }},
                textposition: 'inside',
                textinfo: 'percent',
                textfont: {{ color: '#FFFFFF', size: 11 }},
                hovertemplate: '<b>%{{label}}</b><br>Learners: %{{value}} (%{{percent}})<extra></extra>'
            }}], {{
                font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 11 }},
                margin: {{ t: 15, b: 15, l: 15, r: 10 }},
                paper_bgcolor: '#FFFFFF',
                legend: {{ orientation: 'v', y: 0.5, x: 1.02, font: {{ size: 11 }} }}
            }}, PLOT_CONFIG);

            // Pod Bar
            const podsScope = DATA.pods.filter(p => STATE.campus === 'All Campuses' || p.campus === STATE.campus);
            const pMap = {{}};
            podsScope.forEach(p => {{ pMap[p.status] = (pMap[p.status] || 0) + 1; }});
            const pLabels = Object.keys(pMap);
            const pVals = Object.values(pMap);
            const pColors = pLabels.map(l => l === 'Live Now' ? '#4D6B53' : (l === 'Almost Full' ? '#8B6F47' : '#2B3A4A'));

            Plotly.newPlot('chart-pods', [{{
                x: pLabels,
                y: pVals,
                type: 'bar',
                text: pVals,
                textposition: 'outside',
                cliponaxis: false,
                marker: {{ color: pColors, line: {{ color: '#FFFFFF', width: 1 }} }}
            }}], {{
                font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 11 }},
                margin: {{ t: 24, b: 30, l: 40, r: 16 }},
                paper_bgcolor: '#FFFFFF',
                plot_bgcolor: '#FFFFFF',
                xaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5' }},
                yaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', title: 'Pods', range: [0, Math.max(4, ...pVals) * 1.25] }}
            }}, PLOT_CONFIG);

            // Horizontal Skill Supply vs Demand
            const off = {{}}, need = {{}};
            filtered.forEach(s => {{
                s.skills_offered_list.forEach(k => off[k] = (off[k] || 0) + 1);
                s.skills_needed_list.forEach(k => need[k] = (need[k] || 0) + 1);
            }});
            const allKeys = Array.from(new Set([...Object.keys(off), ...Object.keys(need)]));
            const ranked = allKeys.map(k => ({{ skill: k, o: off[k] || 0, n: need[k] || 0, t: (off[k] || 0) + (need[k] || 0) }}))
                .sort((a, b) => a.t - b.t).slice(-8);

            Plotly.newPlot('chart-skills', [
                {{ name: 'Mentors Offering (Supply)', y: ranked.map(r => r.skill), x: ranked.map(r => r.o), type: 'bar', orientation: 'h', marker: {{ color: '#2B3A4A' }} }},
                {{ name: 'Learners Seeking (Demand)', y: ranked.map(r => r.skill), x: ranked.map(r => r.n), type: 'bar', orientation: 'h', marker: {{ color: '#8B6F47' }} }}
            ], {{
                barmode: 'group',
                font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 11 }},
                margin: {{ t: 36, b: 35, l: 210, r: 20 }},
                paper_bgcolor: '#FFFFFF',
                plot_bgcolor: '#FFFFFF',
                xaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', title: 'Number of Students' }},
                yaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', automargin: true }},
                legend: {{ orientation: 'h', y: 1.08, x: 1, xanchor: 'right' }}
            }}, PLOT_CONFIG);
        }}

        function setMatchMode(mode) {{
            STATE.matchMode = mode;
            document.getElementById('matchProfileView').style.display = mode === 'profile' ? 'block' : 'none';
            document.getElementById('matchCustomView').style.display = mode === 'custom' ? 'block' : 'none';
            document.getElementById('modeProfileBtn').className = mode === 'profile' ? 'btn btn-primary' : 'btn';
            document.getElementById('modeCustomBtn').className = mode === 'custom' ? 'btn btn-primary' : 'btn';
        }}

        function populateStudentSelector() {{
            const filtered = getFilteredStudents();
            const sel = document.getElementById('studentSelect');
            if (!filtered.length) {{
                sel.innerHTML = '<option value="">No students match filters</option>';
                document.getElementById('candidateCardContainer').innerHTML = '<div class="empty-state">No candidate records available for current filters.</div>';
                document.getElementById('matchResultsContainer').innerHTML = '';
                return;
            }}
            sel.innerHTML = filtered.map(s => `<option value="${{s.reg_no}}">${{escapeHtml(s.name)}} &mdash; ${{escapeHtml(s.course)}}</option>`).join('');
            runProfileMatch();
        }}

        async function runProfileMatch() {{
            const regNo = parseInt(document.getElementById('studentSelect').value, 10);
            if (!regNo) return;
            const student = DATA.students.find(s => s.reg_no === regNo);
            if (!student) return;

            document.getElementById('candidateCardContainer').innerHTML = `
                <div class="card">
                    <div class="sub-title">Candidate Profile</div>
                    <div class="card-title">${{escapeHtml(student.name)}}</div>
                    <div class="card-meta">
                        <b>Registration No:</b> ${{student.reg_no}}<br>
                        <b>Program:</b> ${{escapeHtml(student.course)}} (${{escapeHtml(student.term)}})<br>
                        <b>Campus:</b> ${{escapeHtml(student.campus)}}<br>
                        <b>Academic Karma:</b> ${{student.karma_points}} Points
                    </div>
                    <hr style="border: none; border-top: 1px solid var(--border-subtle); margin: 0.9rem 0;">
                    <span class="badge badge-accent">Skills Offered</span>
                    <div class="card-meta" style="color: var(--text-primary); margin-top: 0.25rem;">${{escapeHtml(student.skills_offered)}}</div>
                    <div style="height: 0.65rem;"></div>
                    <span class="badge badge-neutral">Skills Requested</span>
                    <div class="card-meta" style="color: var(--text-primary); margin-top: 0.25rem;">${{escapeHtml(student.skills_needed)}}</div>
                </div>
            `;

            const topK = parseInt(document.getElementById('topKSelect').value, 10);
            const sameCampus = document.getElementById('sameCampusCheck').checked;
            const res = await fetch('/api/match', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{
                    target_reg_no: regNo,
                    top_k: topK,
                    campus_filter: sameCampus ? student.campus : null
                }})
            }});
            const data = await res.json();
            renderMatchCards(data.matches || [], 'matchResultsContainer', 'matchListTitle', regNo);
        }}

        async function runCustomMatch() {{
            const needs = document.getElementById('customNeeds').value;
            const offers = document.getElementById('customOffers').value;
            const campus = document.getElementById('customCampus').value;
            const res = await fetch('/api/match', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{
                    target_needs: needs,
                    target_offers: offers,
                    target_campus: campus,
                    top_k: 5
                }})
            }});
            const data = await res.json();
            renderMatchCards(data.matches || [], 'customMatchResults', 'customMatchTitle', 'custom');
        }}

        function renderMatchCards(matches, containerId, titleId, scopeKey) {{
            document.getElementById(titleId).textContent = `Top ${{matches.length}} Compatible Peer Mentors`;
            const container = document.getElementById(containerId);
            if (!matches.length) {{
                container.innerHTML = '<div class="empty-state">No compatible peers found under the selected filter constraints.</div>';
                return;
            }}
            container.innerHTML = matches.map(m => {{
                const key = `${{scopeKey}}_${{m.reg_no}}`;
                const invited = STATE.invitedPeers.has(key);
                const shortC = DATA.shortCampus[m.campus] || m.campus;
                return `
                    <div class="card">
                        <div class="card-row">
                            <div class="card-body">
                                <div class="card-title-row">
                                    <span class="card-title">${{escapeHtml(m.name)}}</span>
                                    <span class="badge badge-accent">${{m.compatibility_score}}% Compatibility</span>
                                </div>
                                <div style="margin: 0.35rem 0;">
                                    <span class="badge badge-neutral">${{escapeHtml(shortC)}}</span>
                                    <span class="badge badge-neutral">${{escapeHtml(m.course)}}</span>
                                    <span class="badge badge-neutral">${{m.karma_points}} Karma</span>
                                </div>
                                <div class="card-meta">
                                    <b>Provides guidance in:</b> ${{escapeHtml(m.skills_offered)}}<br>
                                    <b>Seeking guidance in:</b> ${{escapeHtml(m.skills_needed)}}<br>
                                    <b>Preferred venue:</b> ${{escapeHtml(m.preferred_spot)}} &middot; ${{escapeHtml(m.availability)}}
                                </div>
                            </div>
                            <div class="card-action">
                                ${{invited
                                    ? '<span class="badge badge-live">Invite Sent</span>'
                                    : `<button class="btn btn-primary" onclick="sendInvite('${{key}}', '${{escapeHtml(m.email)}}')">Request Session</button>`
                                }}
                            </div>
                        </div>
                    </div>
                `;
            }}).join('');
        }}

        function sendInvite(key, email) {{
            STATE.invitedPeers.add(key);
            if (STATE.matchMode === 'profile') runProfileMatch();
            else runCustomMatch();
            showToast(`Collaboration invitation sent to ${{email}}.`);
        }}

        function renderPods() {{
            const pods = getFilteredPods();
            const container = document.getElementById('podsContainer');
            if (!pods.length) {{
                container.innerHTML = '<div class="empty-state">No study pods match the current filter criteria.</div>';
                return;
            }}
            container.innerHTML = pods.map(p => {{
                const joined = STATE.joinedPods.has(p.pod_id);
                const full = p.current_members >= p.max_members;
                const badgeCls = p.status === 'Live Now' ? 'badge-live' : (p.status === 'Almost Full' ? 'badge-full' : 'badge-open');
                return `
                    <div class="card">
                        <div class="card-row">
                            <div class="card-body">
                                <div class="card-title-row">
                                    <span class="card-title">${{escapeHtml(p.title)}}</span>
                                    <span class="badge ${{badgeCls}}">${{escapeHtml(p.status)}}</span>
                                </div>
                                <div class="card-meta">
                                    <b>Location:</b> ${{escapeHtml(p.venue)}} (${{escapeHtml(p.campus)}})<br>
                                    <b>Timing:</b> ${{escapeHtml(p.meeting_time)}} &middot; <b>Lead Host:</b> ${{escapeHtml(p.host_name)}}<br>
                                    <b>Enrolment:</b> ${{p.current_members}} of ${{p.max_members}} seats committed
                                </div>
                                <div class="card-foot">Reference ID: ${{escapeHtml(p.pod_id)}} &middot; Focus: ${{escapeHtml(p.subject)}}</div>
                            </div>
                            <div class="card-action">
                                ${{joined
                                    ? '<span class="badge badge-live">Enrolled</span>'
                                    : (full
                                        ? '<button class="btn" disabled>Capacity Full</button>'
                                        : `<button class="btn btn-primary" onclick="joinPod('${{escapeHtml(p.pod_id)}}')">Register for Pod</button>`)
                                }}
                            </div>
                        </div>
                    </div>
                `;
            }}).join('');
        }}

        function joinPod(podId) {{
            const pod = DATA.pods.find(p => p.pod_id === podId);
            if (!pod || pod.current_members >= pod.max_members) return;
            STATE.joinedPods.add(podId);
            pod.current_members += 1;
            renderPods();
            renderOverview();
            showToast(`Registered for ${{pod.title}}.`);
        }}

        function createStudyPod() {{
            const title = document.getElementById('newPodTitle').value.trim();
            if (!title) return showToast('Please enter a pod topic.');
            const subject = document.getElementById('newPodSubject').value;
            const campus = document.getElementById('newPodCampus').value;
            const venue = document.getElementById('newPodVenue').value;
            const time = document.getElementById('newPodTime').value.trim() || 'Today, 5:00 PM';
            const host = document.getElementById('newPodHost').value.trim() || 'Peer Host';
            const newPod = {{
                pod_id: `POD-CHR-${{101 + DATA.pods.length}}`,
                title, subject, campus, venue,
                host_name: host,
                host_course: 'Trimester 2 Cohort',
                current_members: 1,
                max_members: 5,
                meeting_time: time,
                status: 'Open'
            }};
            DATA.pods.unshift(newPod);
            renderPods();
            renderOverview();
            showToast('Study Pod registered in central schedule.');
        }}

        function renderAnalytics() {{
            const filtered = getFilteredStudents();
            if (filtered.length < 2) {{
                document.getElementById('statCorr').textContent = 'N/A';
                document.getElementById('statDiff').textContent = 'N/A';
                Plotly.purge('chart-scatter');
                Plotly.purge('chart-progression');
                Plotly.purge('chart-attendance');
                return;
            }}

            // Pearson correlation & differential
            const xs = filtered.map(s => s.study_hours_week);
            const ys = filtered.map(s => s.total_cia_pct);
            const mx = xs.reduce((a, b) => a + b, 0) / xs.length;
            const my = ys.reduce((a, b) => a + b, 0) / ys.length;
            let num = 0, dx2 = 0, dy2 = 0;
            for (let i = 0; i < xs.length; i++) {{
                const dx = xs[i] - mx, dy = ys[i] - my;
                num += dx * dy; dx2 += dx * dx; dy2 += dy * dy;
            }}
            const corr = (dx2 && dy2) ? (num / Math.sqrt(dx2 * dy2)) : 0;
            document.getElementById('statCorr').textContent = (corr >= 0 ? '+' : '') + corr.toFixed(2);

            const hi = filtered.filter(s => s.study_hours_week >= 10);
            const lo = filtered.filter(s => s.study_hours_week < 10);
            const hiMean = hi.length ? hi.reduce((a, b) => a + b.total_cia_pct, 0) / hi.length : 0;
            const loMean = lo.length ? lo.reduce((a, b) => a + b.total_cia_pct, 0) / lo.length : 0;
            const diff = (hi.length && lo.length) ? (hiMean - loMean) : 0;
            document.getElementById('statDiff').textContent = (diff >= 0 ? '+' : '') + diff.toFixed(1) + '%';

            // Scatter by department + OLS line
            const depts = Array.from(new Set(filtered.map(s => s.department)));
            const traces = depts.map((dept, i) => {{
                const sub = filtered.filter(s => s.department === dept);
                return {{
                    name: dept,
                    x: sub.map(s => s.study_hours_week),
                    y: sub.map(s => s.total_cia_pct),
                    text: sub.map(s => `${{s.name}} (${{s.course}})`),
                    mode: 'markers',
                    type: 'scatter',
                    marker: {{ color: PALETTE[i % PALETTE.length], size: 8, opacity: 0.85 }}
                }};
            }});
            const slope = dx2 ? (num / dx2) : 0;
            const intercept = my - slope * mx;
            const minX = Math.min(...xs), maxX = Math.max(...xs);
            traces.push({{
                name: 'OLS Trendline',
                x: [minX, maxX],
                y: [slope * minX + intercept, slope * maxX + intercept],
                mode: 'lines',
                line: {{ color: '#1C1917', width: 2, dash: 'dash' }}
            }});
            Plotly.newPlot('chart-scatter', traces, {{
                font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 11 }},
                margin: {{ t: 15, b: 65, l: 50, r: 15 }},
                paper_bgcolor: '#FFFFFF',
                plot_bgcolor: '#FFFFFF',
                xaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', title: 'Weekly Collaborative Study Hours' }},
                yaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', title: 'Aggregate CIA (%)' }},
                legend: {{ orientation: 'h', y: -0.22, x: 0.5, xanchor: 'center', font: {{ size: 10 }} }}
            }}, PLOT_CONFIG);

            // Progression Line
            const c1 = filtered.reduce((a, b) => a + b.cia1_score, 0) / filtered.length / 20 * 100;
            const c2 = filtered.reduce((a, b) => a + b.cia2_score, 0) / filtered.length / 25 * 100;
            const c3 = filtered.reduce((a, b) => a + b.cia3_score, 0) / filtered.length / 20 * 100;
            Plotly.newPlot('chart-progression', [{{
                x: ['CIA 1 (Max 20)', 'CIA 2 / Mid-Semester (Max 25)', 'CIA 3 (Max 20)'],
                y: [c1, c2, c3],
                text: [c1.toFixed(1) + '%', c2.toFixed(1) + '%', c3.toFixed(1) + '%'],
                textposition: 'top center',
                mode: 'lines+markers+text',
                line: {{ color: '#8B6F47', width: 2.5 }},
                marker: {{ color: '#2B3A4A', size: 9 }}
            }}], {{
                font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 11 }},
                margin: {{ t: 25, b: 35, l: 50, r: 20 }},
                paper_bgcolor: '#FFFFFF',
                plot_bgcolor: '#FFFFFF',
                xaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5' }},
                yaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', title: 'Normalized Score (%)', range: [55, 100] }}
            }}, PLOT_CONFIG);

            // Attendance Boxplot
            const boxTraces = depts.map((dept, i) => ({{
                name: dept,
                y: filtered.filter(s => s.department === dept).map(s => s.attendance_pct),
                type: 'box',
                boxpoints: 'all',
                marker: {{ color: PALETTE[i % PALETTE.length], size: 4 }}
            }}));
            Plotly.newPlot('chart-attendance', boxTraces, {{
                font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 11 }},
                margin: {{ t: 15, b: 75, l: 50, r: 15 }},
                paper_bgcolor: '#FFFFFF',
                plot_bgcolor: '#FFFFFF',
                showlegend: false,
                xaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', tickangle: -15, automargin: true }},
                yaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E5DFD5', title: 'Attendance (%)' }}
            }}, PLOT_CONFIG);
        }}

        function renderResources() {{
            const q = document.getElementById('resourceSearch').value.trim().toLowerCase();
            const items = DATA.resources.filter(r =>
                !q || r.title.toLowerCase().includes(q) || r.subject.toLowerCase().includes(q) || r.author.toLowerCase().includes(q)
            );
            const container = document.getElementById('resourcesContainer');
            if (!items.length) {{
                container.innerHTML = '<div class="empty-state">No academic resources matched your search query.</div>';
                return;
            }}
            container.innerHTML = items.map(r => {{
                const accessed = STATE.accessedResources.has(r.id);
                return `
                    <div class="card">
                        <div class="card-row">
                            <div class="card-body">
                                <div class="card-title-row">
                                    <span class="card-title">${{escapeHtml(r.title)}}</span>
                                    <span class="badge badge-accent">Rating: ${{r.rating}} / 5.0</span>
                                </div>
                                <div class="card-meta">
                                    <b>Curriculum:</b> ${{escapeHtml(r.subject)}} &middot; <b>Contributor:</b> ${{escapeHtml(r.author)}} (${{escapeHtml(r.campus)}})<br>
                                    <b>Document Type:</b> ${{escapeHtml(r.format)}} &middot; <b>Access Count:</b> ${{r.downloads}} &middot; <b>Endorsements:</b> ${{r.upvotes}}
                                </div>
                            </div>
                            <div class="card-action">
                                ${{accessed
                                    ? '<span class="badge badge-live">Accessed</span>'
                                    : `<button class="btn btn-primary" onclick="accessResource('${{escapeHtml(r.id)}}')">Access Material</button>`
                                }}
                            </div>
                        </div>
                    </div>
                `;
            }}).join('');
        }}

        function accessResource(resId) {{
            const item = DATA.resources.find(r => r.id === resId);
            if (!item) return;
            item.downloads += 1;
            STATE.accessedResources.add(resId);
            renderResources();
            showToast(`Retrieved '${{item.title}}'. Contributor record updated.`);
        }}

        function renderDoubts() {{
            const container = document.getElementById('doubtsContainer');
            container.innerHTML = DATA.doubts.map(d => {{
                const solved = STATE.solvedDoubts.has(d.id);
                const badgeCls = d.status === 'Solved' ? 'badge-live' : 'badge-full';
                return `
                    <div class="card">
                        <div class="card-row">
                            <div class="card-body">
                                <div class="card-title-row">
                                    <span class="card-title">${{escapeHtml(d.title)}}</span>
                                    <span class="badge ${{badgeCls}}">${{escapeHtml(d.status)}}</span>
                                </div>
                                <div class="card-meta">
                                    <b>Subject:</b> ${{escapeHtml(d.subject)}} &middot; <b>Submitted by:</b> ${{escapeHtml(d.author)}} &middot; ${{escapeHtml(d.time_ago)}}<br>
                                    ${{d.replies}} peer responses &middot; ${{d.upvotes}} validations
                                </div>
                            </div>
                            <div class="card-action">
                                ${{solved
                                    ? '<span class="badge badge-live">Solution Logged</span>'
                                    : `<button class="btn btn-primary" onclick="solveDoubt('${{escapeHtml(d.id)}}')">Submit Solution (+25)</button>`
                                }}
                            </div>
                        </div>
                    </div>
                `;
            }}).join('');
        }}

        function submitDoubt() {{
            const title = document.getElementById('newDoubtTitle').value.trim();
            if (!title) return showToast('Please enter your academic inquiry title.');
            const subject = document.getElementById('newDoubtSubject').value;
            const author = document.getElementById('newDoubtAuthor').value.trim() || 'Student Inquirer';
            DATA.doubts.unshift({{
                id: `Q-${{201 + DATA.doubts.length}}`,
                title, subject, author,
                replies: 0, upvotes: 1, status: 'Open', time_ago: 'Just now'
            }});
            document.getElementById('newDoubtTitle').value = '';
            renderDoubts();
            showToast('Academic query recorded.');
        }}

        function solveDoubt(qId) {{
            const item = DATA.doubts.find(d => d.id === qId);
            if (!item) return;
            item.replies += 1;
            item.status = 'Solved';
            STATE.solvedDoubts.add(qId);
            renderDoubts();
            showToast('Solution submitted. 25 academic points awarded.');
        }}

        initControls();
        refreshAll();
    </script>
</body>
</html>
"""


async def index(request):
    return HTMLResponse(get_html_dashboard())


async def match_api(request):
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON payload"}, status_code=400)

    matches = matcher.find_matches(
        target_reg_no=payload.get("target_reg_no"),
        target_needs=payload.get("target_needs"),
        target_offers=payload.get("target_offers"),
        target_campus=payload.get("target_campus"),
        top_k=int(payload.get("top_k", 5)),
        campus_filter=payload.get("campus_filter")
    )
    # Convert numpy types to native Python types for JSON serialization
    clean_matches = []
    for m in matches:
        clean_matches.append({
            k: (int(v) if isinstance(v, (np.integer,)) else float(v) if isinstance(v, (np.floating,)) else v)
            for k, v in m.items()
        })
    return JSONResponse({"matches": clean_matches})


async def health(request):
    return JSONResponse({
        "status": "healthy",
        "service": "LearnLink Academic Portal",
        "institution": "CHRIST (Deemed to be University)",
        "deployment": "Vercel Serverless Function"
    })


routes = [
    Route("/", endpoint=index),
    Route("/api/match", endpoint=match_api, methods=["POST"]),
    Route("/api/health", endpoint=health),
]

# Exported top-level ASGI callable for Vercel
app = Starlette(debug=False, routes=routes)
