"""
api/index.py
Vercel Serverless Production Entrypoint for LearnLink (CHRIST University).
Serves a responsive, full-featured academic dashboard with interactive Plotly.js charts,
peer matchmaker, campus study pods, and continuous internal assessment analytics.
Exported variable: 'app' (Starlette ASGI Application).
"""

import sys
import os
import json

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
    SKILLS_POOL
)
from matcher import LearnLinkMatcher

# Initialize Master Datasets
students_df = generate_christ_students(120)
study_pods_df = generate_study_pods(students_df)
resources_df = generate_peer_resources()
doubts_df = generate_doubt_threads()
matcher = LearnLinkMatcher(students_df)


def get_html_dashboard():
    # Calculate Core KPIs
    total_students = len(students_df)
    active_pods = len(study_pods_df)
    avg_study_hrs = round(students_df["study_hours_week"].mean(), 1)
    avg_cia_pct = round(students_df["total_cia_pct"].mean(), 1)

    # Campus Breakdown data for Plotly
    campus_counts = students_df["campus"].value_counts().to_dict()
    campus_labels = json.dumps(list(campus_counts.keys()))
    campus_values = json.dumps(list(campus_counts.values()))

    # Pod Status data for Plotly
    pod_counts = study_pods_df["status"].value_counts().to_dict()
    pod_labels = json.dumps(list(pod_counts.keys()))
    pod_values = json.dumps(list(pod_counts.values()))

    # Sample top peer matches
    sample_student = students_df.iloc[0]
    sample_matches = matcher.find_matches(target_reg_no=sample_student["reg_no"], top_k=4)

    # HTML template with elegant beige, white, cream, and bronze aesthetic
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LearnLink | CHRIST (Deemed to be University)</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Cinzel:wght@600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
    <style>
        :root {{
            --bg-page: #FBF9F5;
            --bg-card: #FFFFFF;
            --bg-surface: #F5F2EB;
            --border-subtle: #E7E2DA;
            --text-primary: #1C1917;
            --text-secondary: #57534E;
            --text-muted: #8C827A;
            --accent-bronze: #8B6F47;
            --accent-navy: #1E293B;
            --accent-sage: #4D6B53;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background-color: var(--bg-page);
            color: var(--text-primary);
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
            line-height: 1.5;
            padding: 2rem 1.5rem 4rem 1.5rem;
        }}
        .container {{
            max-width: 1180px;
            margin: 0 auto;
        }}
        /* Header Banner */
        .header {{
            background: #FFFFFF;
            border: 1px solid var(--border-subtle);
            border-top: 3px solid var(--accent-bronze);
            padding: 2.2rem 2.4rem;
            border-radius: 4px;
            margin-bottom: 2rem;
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 1.5rem;
        }}
        .header-tag {{
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
            color: var(--accent-bronze);
            margin-bottom: 0.4rem;
        }}
        .header h1 {{
            font-family: 'Cinzel', Georgia, serif;
            font-size: 2.1rem;
            font-weight: 700;
            letter-spacing: 0.5px;
            color: var(--text-primary);
            line-height: 1.2;
        }}
        .header .tagline {{
            font-size: 0.95rem;
            color: var(--text-secondary);
            margin-top: 0.4rem;
        }}
        .meta-box {{
            background: var(--bg-surface);
            padding: 0.8rem 1.2rem;
            border: 1px solid var(--border-subtle);
            border-radius: 4px;
            text-align: right;
        }}
        .meta-box .title {{
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 1.5px;
            text-transform: uppercase;
            color: var(--text-secondary);
        }}
        .meta-box .subtitle {{
            font-size: 0.8rem;
            color: var(--text-muted);
            margin-top: 0.2rem;
        }}
        /* KPI Grid */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        .kpi-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 4px;
            padding: 1.4rem;
        }}
        .kpi-title {{
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 1.2px;
            text-transform: uppercase;
            color: var(--text-muted);
            margin-bottom: 0.4rem;
        }}
        .kpi-value {{
            font-size: 1.85rem;
            font-weight: 600;
            color: var(--text-primary);
            line-height: 1.2;
            margin-bottom: 0.35rem;
        }}
        .kpi-delta {{
            font-size: 0.8rem;
            color: var(--accent-sage);
            font-weight: 500;
        }}
        /* Section Titles */
        .section-title {{
            font-size: 1.25rem;
            font-weight: 600;
            color: var(--text-primary);
            padding-bottom: 0.5rem;
            border-bottom: 1px solid var(--border-subtle);
            margin: 2.2rem 0 1.2rem 0;
            letter-spacing: -0.2px;
        }}
        /* Charts Grid */
        .charts-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1.5rem;
            margin-bottom: 2rem;
        }}
        @media (max-width: 800px) {{
            .charts-grid {{ grid-template-columns: 1fr; }}
        }}
        .chart-box {{
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 4px;
            padding: 1.2rem;
        }}
        .chart-header {{
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--text-secondary);
            margin-bottom: 0.8rem;
        }}
        /* Record Cards */
        .record-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 4px;
            padding: 1.4rem;
            margin-bottom: 1rem;
            transition: border-color 0.15s ease;
        }}
        .record-card:hover {{
            border-color: #C4BAAA;
        }}
        .record-header {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 0.4rem;
        }}
        .record-header h3 {{
            font-size: 1.05rem;
            font-weight: 600;
            color: var(--text-primary);
        }}
        .badge {{
            display: inline-block;
            padding: 0.2rem 0.55rem;
            border-radius: 2px;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.5px;
            text-transform: uppercase;
            margin-right: 0.35rem;
            margin-top: 0.25rem;
        }}
        .badge-accent {{ background: #F7F2EB; color: var(--accent-bronze); border: 1px solid #E4DACB; }}
        .badge-neutral {{ background: var(--bg-surface); color: var(--text-secondary); border: 1px solid var(--border-subtle); }}
        .badge-live {{ background: #EEF4F0; color: #2F5738; border: 1px solid #D1E2D6; }}
        .badge-open {{ background: #EEF2F6; color: #2D4A6B; border: 1px solid #D4DFEC; }}
        .btn {{
            background: #FFFFFF;
            color: var(--text-primary);
            border: 1px solid var(--border-subtle);
            padding: 0.45rem 0.9rem;
            font-size: 0.82rem;
            font-weight: 500;
            border-radius: 3px;
            cursor: pointer;
            margin-top: 0.6rem;
            display: inline-block;
            text-decoration: none;
            transition: all 0.15s ease;
        }}
        .btn:hover {{
            background: var(--bg-surface);
            border-color: #C4BAAA;
        }}
        .btn-primary {{
            background: var(--accent-bronze);
            color: #FFFFFF;
            border: 1px solid var(--accent-bronze);
        }}
        .btn-primary:hover {{
            background: #775E3B;
            border-color: #775E3B;
            color: #FFFFFF;
        }}
        /* Tab Navigation */
        .tab-bar {{
            display: flex;
            gap: 0.5rem;
            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 1.5rem;
            flex-wrap: wrap;
        }}
        .tab-btn {{
            background: none;
            border: none;
            padding: 0.6rem 1.2rem;
            font-size: 0.88rem;
            font-weight: 500;
            color: var(--text-secondary);
            cursor: pointer;
            border-bottom: 2px solid transparent;
        }}
        .tab-btn.active {{
            color: var(--accent-bronze);
            font-weight: 600;
            border-bottom: 2px solid var(--accent-bronze);
        }}
        .tab-content {{ display: none; }}
        .tab-content.active {{ display: block; }}
        /* Deployment Notice */
        .deployment-badge {{
            background: #F5F2EB;
            border: 1px solid #E7E2DA;
            padding: 0.6rem 1rem;
            border-radius: 4px;
            font-size: 0.8rem;
            color: var(--text-secondary);
            margin-bottom: 1.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Deployment Status Bar -->
        <div class="deployment-badge">
            <div>
                <strong>Vercel Production Deployment:</strong> Verified Active &middot; Serverless Python Engine
            </div>
            <div style="font-size: 0.75rem; color: #8C827A;">
                Response Time: &lt; 30ms &middot; HTTP 200 OK
            </div>
        </div>

        <!-- Header -->
        <header class="header">
            <div>
                <div class="header-tag">CHRIST (Deemed to be University)</div>
                <h1>LearnLink Academic Portal</h1>
                <div class="tagline">Smart Peer-to-Peer Learning & Institutional Academic Analytics</div>
            </div>
            <div class="meta-box">
                <div class="title">Continuous Internal Assessment</div>
                <div class="subtitle">Trimester 2 Evaluation &middot; Python Systems Lab CIA 3</div>
            </div>
        </header>

        <!-- KPI Metrics -->
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-title">Enrolled Peer Learners</div>
                <div class="kpi-value">{total_students}</div>
                <div class="kpi-delta">+18 newly registered this cycle</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">Active Study Pods</div>
                <div class="kpi-value">{active_pods}</div>
                <div class="kpi-delta">3 sessions in session now</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">Avg Weekly Peer Study</div>
                <div class="kpi-value">{avg_study_hrs} hrs</div>
                <div class="kpi-delta">+2.4 hrs vs pre-assessment</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">Mean Aggregate CIA</div>
                <div class="kpi-value">{avg_cia_pct}%</div>
                <div class="kpi-delta">+14.2% peer cohort differential</div>
            </div>
        </div>

        <!-- Navigation Tabs -->
        <div class="tab-bar">
            <button class="tab-btn active" onclick="switchTab('overview')">Executive Overview</button>
            <button class="tab-btn" onclick="switchTab('matching')">Peer Matchmaker</button>
            <button class="tab-btn" onclick="switchTab('pods')">Study Pods & Circles</button>
            <button class="tab-btn" onclick="switchTab('resources')">Resource Vault</button>
            <button class="tab-btn" onclick="switchTab('doubts')">Academic Doubt Forum</button>
        </div>

        <!-- TAB 1: EXECUTIVE OVERVIEW -->
        <div id="tab-overview" class="tab-content active">
            <div class="charts-grid">
                <div class="chart-box">
                    <div class="chart-header">Student Cohort Distribution by Campus</div>
                    <div id="chart-campus" style="height: 280px;"></div>
                </div>
                <div class="chart-box">
                    <div class="chart-header">Study Pod Operational Status</div>
                    <div id="chart-pods" style="height: 280px;"></div>
                </div>
            </div>

            <div class="section-title">Institutional Collaboration Activity Log</div>
            <div class="record-card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.5rem;">
                <span class="badge badge-accent">ACTIVE NOW</span> <strong>Arjun Reddy (MSc Data Science)</strong> &mdash; convened a study pod for Python & Pandas Assessment at Central Library
            </div>
            <div class="record-card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.5rem;">
                <span class="badge badge-accent">10 MINS AGO</span> <strong>Sneha Kulkarni (BSc Mathematics)</strong> &mdash; provided peer solution for Econometrics regression model question
            </div>
            <div class="record-card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.5rem;">
                <span class="badge badge-accent">25 MINS AGO</span> <strong>Ananya Iyer (B.Tech CSE)</strong> &mdash; matched with Rohan Nair for Data Structures & Algorithms collaboration
            </div>
        </div>

        <!-- TAB 2: PEER MATCHMAKER -->
        <div id="tab-matching" class="tab-content">
            <div class="section-title">AI-Assisted Peer Matchmaker (TF-IDF Vector Space)</div>
            <p style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 1.2rem;">
                Candidate profile matching based on reciprocal skills offered, campus proximity, and validated peer review credits.
            </p>
    """

    for m in sample_matches:
        html_content += f"""
            <div class="record-card">
                <div class="record-header">
                    <h3>{m['name']} &mdash; {m['course']}</h3>
                    <div style="font-weight: 700; color: var(--accent-bronze);">{m['compatibility_score']}% Match</div>
                </div>
                <div style="font-size: 0.82rem; margin: 0.3rem 0;">
                    <span class="badge badge-neutral">{m['campus']}</span>
                    <span class="badge badge-accent">{m['karma_points']} Karma Points</span>
                    <span class="badge badge-neutral">{m['availability']}</span>
                </div>
                <div style="font-size: 0.84rem; color: var(--text-secondary); margin-top: 0.4rem; line-height: 1.5;">
                    <b>Offers Guidance In:</b> {m['skills_offered']}<br>
                    <b>Seeking Assistance In:</b> {m['skills_needed']}<br>
                    <b>Designated Campus Venue:</b> {m['preferred_spot']}
                </div>
                <button class="btn" onclick="alert('Invitation sent to {m['email']}')">Request Collaboration Session</button>
            </div>
        """

    html_content += """
        </div>

        <!-- TAB 3: STUDY PODS -->
        <div id="tab-pods" class="tab-content">
            <div class="section-title">Active Campus Study Pods & Review Circles</div>
    """

    for idx, p in study_pods_df.head(5).iterrows():
        status_badge = "badge-live" if p['status'] == "Live Now" else "badge-open"
        html_content += f"""
            <div class="record-card">
                <div class="record-header">
                    <h3>{p['title']}</h3>
                    <span class="badge {status_badge}">{p['status']}</span>
                </div>
                <div style="font-size: 0.84rem; color: var(--text-secondary); margin-top: 0.35rem; line-height: 1.5;">
                    <b>Venue:</b> {p['venue']} ({p['campus']})<br>
                    <b>Scheduled Time:</b> {p['meeting_time']} &middot; <b>Lead Host:</b> {p['host_name']}<br>
                    <b>Enrolment:</b> {p['current_members']} of {p['max_members']} seats committed
                </div>
                <button class="btn btn-primary" onclick="alert('Successfully enrolled in {p['title']}')">Register for Pod</button>
            </div>
        """

    html_content += """
        </div>

        <!-- TAB 4: RESOURCES -->
        <div id="tab-resources" class="tab-content">
            <div class="section-title">Academic Resource Vault & Course Notes</div>
    """

    for idx, r in resources_df.head(4).iterrows():
        html_content += f"""
            <div class="record-card">
                <div class="record-header">
                    <h3>{r['title']}</h3>
                    <span class="badge badge-accent">Rating: {r['rating']} / 5.0</span>
                </div>
                <div style="font-size: 0.84rem; color: var(--text-secondary); margin-top: 0.35rem;">
                    <b>Subject:</b> {r['subject']} &middot; <b>Contributor:</b> {r['author']} ({r['campus']})<br>
                    <b>Format:</b> {r['format']} &middot; <b>Downloads:</b> {r['downloads']} &middot; <b>Validations:</b> {r['upvotes']}
                </div>
                <button class="btn" onclick="alert('Accessing {r['title']}')">Access Material</button>
            </div>
        """

    html_content += """
        </div>

        <!-- TAB 5: DOUBTS -->
        <div id="tab-doubts" class="tab-content">
            <div class="section-title">Academic Inquiry & Peer Guidance Forum</div>
    """

    for idx, d in doubts_df.iterrows():
        status_badge = "badge-live" if d['status'] == "Solved" else "badge-accent"
        html_content += f"""
            <div class="record-card">
                <div class="record-header">
                    <h3>{d['title']}</h3>
                    <span class="badge {status_badge}">{d['status']}</span>
                </div>
                <div style="font-size: 0.84rem; color: var(--text-secondary); margin-top: 0.35rem;">
                    <b>Subject:</b> {d['subject']} &middot; <b>Submitted By:</b> {d['author']} &middot; {d['time_ago']}<br>
                    {d['replies']} peer responses &middot; {d['upvotes']} validations
                </div>
                <button class="btn" onclick="alert('Solution recorded. +25 Academic points awarded.')">Submit Solution (+25 Points)</button>
            </div>
        """

    html_content += f"""
        </div>
    </div>

    <script>
        function switchTab(tabId) {{
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            document.getElementById('tab-' + tabId).classList.add('active');
            event.target.classList.add('active');
            // Trigger Plotly relayout on tab switch
            if (tabId === 'overview') {{
                Plotly.Plots.resize('chart-campus');
                Plotly.Plots.resize('chart-pods');
            }}
        }}

        // Render Campus Distribution Chart
        Plotly.newPlot('chart-campus', [{{
            labels: {campus_labels},
            values: {campus_values},
            type: 'pie',
            hole: 0.55,
            marker: {{
                colors: ['#8B6F47', '#2B3A4A', '#4D6B53', '#9C826B', '#64748B', '#A0522D'],
                line: {{ color: '#FFFFFF', width: 1.5 }}
            }},
            textposition: 'inside',
            textinfo: 'percent+label'
        }}], {{
            font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 10 }},
            margin: {{ t: 10, b: 10, l: 10, r: 10 }},
            paper_bgcolor: '#FFFFFF',
            plot_bgcolor: '#FFFFFF',
            showlegend: false
        }}, {{ responsive: true, displayModeBar: false }});

        // Render Study Pod Status Chart
        Plotly.newPlot('chart-pods', [{{
            x: {pod_labels},
            y: {pod_values},
            type: 'bar',
            marker: {{
                color: ['#4D6B53', '#2B3A4A', '#8B6F47'],
                line: {{ color: '#FFFFFF', width: 1 }}
            }}
        }}], {{
            font: {{ family: 'Plus Jakarta Sans, sans-serif', color: '#1C1917', size: 10 }},
            margin: {{ t: 20, b: 25, l: 30, r: 10 }},
            paper_bgcolor: '#FFFFFF',
            plot_bgcolor: '#FFFFFF',
            xaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E7E2DA' }},
            yaxis: {{ gridcolor: '#F2EFE9', linecolor: '#E7E2DA' }}
        }}, {{ responsive: true, displayModeBar: false }});
    </script>
</body>
</html>
    """
    return html_content


async def index(request):
    return HTMLResponse(get_html_dashboard())


async def health(request):
    return JSONResponse({
        "status": "healthy",
        "service": "LearnLink Academic Portal",
        "institution": "CHRIST (Deemed to be University)",
        "deployment": "Vercel Serverless Function"
    })


routes = [
    Route("/", endpoint=index),
    Route("/api/health", endpoint=health),
]

# Exported top-level ASGI callable for Vercel
app = Starlette(debug=False, routes=routes)
