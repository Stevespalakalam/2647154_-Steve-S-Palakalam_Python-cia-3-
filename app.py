"""
app.py
LearnLink - Connecting Learners with One Another
A professional, real-time academic collaboration and analytics portal
tailored for CHRIST (Deemed to be University).
Aesthetic: Editorial warm beige, soft cream, crisp white, refined charcoal typography, zero emojis.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Vercel entrypoint export: exports 'app' when Vercel inspects app.py
try:
    from api.index import app
except Exception:
    app = None

# Local imports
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
from styles import CHRIST_CSS, render_header

# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="LearnLink | CHRIST University",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply Refined Styling
st.markdown(CHRIST_CSS, unsafe_allow_html=True)

# Plotly Styling Helpers
PLOTLY_CONFIG = {"displayModeBar": False}

CHART_LAYOUT = dict(
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
    font=dict(family="Plus Jakarta Sans, sans-serif", color="#1C1917", size=11),
    margin=dict(t=24, b=24, l=24, r=20),
    xaxis=dict(showgrid=True, gridcolor="#F2EFE9", linecolor="#E5DFD5", automargin=True),
    yaxis=dict(showgrid=True, gridcolor="#F2EFE9", linecolor="#E5DFD5", automargin=True),
    hoverlabel=dict(bgcolor="#1C1917", font_color="#FFFFFF", font_size=12)
)

PALETTE = ["#8B6F47", "#2B3A4A", "#4D6B53", "#A48D72", "#64748B", "#9A5B3A"]

SHORT_CAMPUS = {
    "Central Campus (Hosur Road)": "Central Campus",
    "Bannerghatta Road (BGR) Campus": "BGR Campus",
    "Kengeri Campus": "Kengeri Campus",
    "Yeshwanthpur Campus": "Yeshwanthpur",
    "Delhi NCR Campus": "Delhi NCR",
    "Pune Lavasa Campus": "Pune Lavasa"
}

# ---------------------------------------------------------
# State Management & Data Initialization
# ---------------------------------------------------------
if "students_df" not in st.session_state:
    st.session_state.students_df = generate_christ_students(120)

if "study_pods_df" not in st.session_state:
    st.session_state.study_pods_df = generate_study_pods(st.session_state.students_df)

if "resources_df" not in st.session_state:
    st.session_state.resources_df = generate_peer_resources()

if "doubts_df" not in st.session_state:
    st.session_state.doubts_df = generate_doubt_threads()

if "joined_pods" not in st.session_state:
    st.session_state.joined_pods = set()

if "invited_peers" not in st.session_state:
    st.session_state.invited_peers = set()

if "accessed_resources" not in st.session_state:
    st.session_state.accessed_resources = set()

if "solved_doubts" not in st.session_state:
    st.session_state.solved_doubts = set()

# Initialize Matcher Engine
matcher = LearnLinkMatcher(st.session_state.students_df)

# ---------------------------------------------------------
# Sidebar Navigation & Global Controls
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
        <div style="padding: 0.75rem 0.25rem 1rem 0.25rem; border-bottom: 1px solid #E5DFD5; margin-bottom: 1rem;">
            <div style="font-size: 0.7rem; letter-spacing: 1.6px; text-transform: uppercase; font-weight: 700; color: #8B6F47;">
                Institutional Portal
            </div>
            <div style="font-size: 1.15rem; font-weight: 700; color: #1C1917; margin-top: 0.2rem;">
                CHRIST University
            </div>
            <div style="font-size: 0.78rem; color: #78716C; margin-top: 0.15rem;">
                Bengaluru &middot; Delhi NCR &middot; Pune Lavasa
            </div>
        </div>
    """, unsafe_allow_html=True)

    nav_choice = st.radio(
        "Workspace",
        [
            "Executive Overview",
            "Peer Matchmaker",
            "Study Pods & Circles",
            "CIA Impact Analytics",
            "Resource Vault",
            "Academic Doubt Forum"
        ],
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border: none; border-top: 1px solid #E5DFD5; margin: 1.25rem 0;'>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Cohort Filters</div>", unsafe_allow_html=True)

    selected_campus = st.selectbox(
        "Campus",
        ["All Campuses"] + CAMPUSES,
        index=0
    )

    selected_dept = st.selectbox(
        "Department",
        ["All Departments"] + list(DEPARTMENTS.keys()),
        index=0
    )

    st.markdown("<hr style='border: none; border-top: 1px solid #E5DFD5; margin: 1.25rem 0;'>", unsafe_allow_html=True)
    if st.button("Reset Cohort Data", width="stretch"):
        st.session_state.students_df = generate_christ_students(120)
        st.session_state.study_pods_df = generate_study_pods(st.session_state.students_df)
        st.session_state.joined_pods = set()
        st.session_state.invited_peers = set()
        st.session_state.accessed_resources = set()
        st.session_state.solved_doubts = set()
        st.rerun()

    st.markdown("""
        <div style="margin-top: 1.75rem; font-size: 0.72rem; color: #78716C; line-height: 1.5;">
            LearnLink Academic Architecture<br>
            Trimester 2 &middot; Python Systems Lab
        </div>
    """, unsafe_allow_html=True)

# Filtered Master Data based on Global Sidebar Filters
filtered_df = st.session_state.students_df.copy()
if selected_campus != "All Campuses":
    filtered_df = filtered_df[filtered_df["campus"] == selected_campus]
if selected_dept != "All Departments":
    filtered_df = filtered_df[filtered_df["department"] == selected_dept]

# ---------------------------------------------------------
# Render Header
# ---------------------------------------------------------
st.markdown(render_header(), unsafe_allow_html=True)

# Active filter context strip
if selected_campus != "All Campuses" or selected_dept != "All Departments":
    st.markdown(
        f"<div class='callout-note'><b>Active Filter Scope:</b> {selected_campus} &middot; {selected_dept} "
        f"({len(filtered_df)} students matching criteria)</div>",
        unsafe_allow_html=True
    )

# =========================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =========================================================
if nav_choice == "Executive Overview":
    st.markdown('<div class="section-title">Institutional Overview &amp; Collaborative Activity</div>', unsafe_allow_html=True)

    # Top KPI Metrics Cards
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Enrolled Peer Learners</div>
                <div class="metric-value">{len(filtered_df)}</div>
                <div class="metric-delta">Active across selected scope</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi2:
        pods_scope = st.session_state.study_pods_df[
            st.session_state.study_pods_df["campus"].isin(
                [selected_campus] if selected_campus != "All Campuses" else CAMPUSES
            )
        ]
        live_count = int((pods_scope["status"] == "Live Now").sum())
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Active Study Pods</div>
                <div class="metric-value">{len(pods_scope)}</div>
                <div class="metric-delta">{live_count} currently in session</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi3:
        avg_study_hrs = f"{filtered_df['study_hours_week'].mean():.1f} hrs" if not filtered_df.empty else "0.0 hrs"
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Avg Weekly Peer Study</div>
                <div class="metric-value">{avg_study_hrs}</div>
                <div class="metric-delta">+2.4 hrs vs pre-assessment</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi4:
        avg_cia = f"{filtered_df['total_cia_pct'].mean():.1f}%" if not filtered_df.empty else "0.0%"
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Mean Aggregate CIA</div>
                <div class="metric-value">{avg_cia}</div>
                <div class="metric-delta">Continuous internal average</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    if filtered_df.empty:
        st.info("No learner records match the selected campus and department combination. Adjust the filters in the sidebar to view visual analytics.")
    else:
        # Charts Row 1: Campus Distribution & Pod Breakdown
        col_chart1, col_chart2 = st.columns(2, gap="medium")

        with col_chart1:
            with st.container(border=True):
                st.markdown("<div class='sub-title'>Student Cohort Distribution by Campus</div>", unsafe_allow_html=True)
                campus_counts = filtered_df["campus"].map(lambda c: SHORT_CAMPUS.get(c, c)).value_counts().reset_index()
                campus_counts.columns = ["Campus", "Students"]
                fig_campus = px.pie(
                    campus_counts,
                    values="Students",
                    names="Campus",
                    hole=0.58,
                    color_discrete_sequence=PALETTE
                )
                fig_campus.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    textfont=dict(color="#FFFFFF", size=11),
                    marker=dict(line=dict(color="#FFFFFF", width=2)),
                    hovertemplate="<b>%{label}</b><br>Learners: %{value} (%{percent})<extra></extra>"
                )
                fig_campus.update_layout(
                    **CHART_LAYOUT,
                    height=310,
                    legend=dict(
                        orientation="v",
                        yanchor="middle",
                        y=0.5,
                        xanchor="left",
                        x=1.02,
                        font=dict(size=11, color="#1C1917")
                    )
                )
                st.plotly_chart(fig_campus, width="stretch", config=PLOTLY_CONFIG)

        with col_chart2:
            with st.container(border=True):
                st.markdown("<div class='sub-title'>Study Pod Status Distribution</div>", unsafe_allow_html=True)
                pod_status = pods_scope["status"].value_counts().reset_index()
                pod_status.columns = ["Status", "Count"]
                if pod_status.empty:
                    st.info("No active study pods for the selected campus.")
                else:
                    fig_pod = px.bar(
                        pod_status,
                        x="Status",
                        y="Count",
                        color="Status",
                        color_discrete_map={"Live Now": "#4D6B53", "Open": "#2B3A4A", "Almost Full": "#8B6F47"},
                        text_auto=True
                    )
                    fig_pod.update_traces(
                        textposition="outside",
                        cliponaxis=False,
                        marker=dict(line=dict(color="#FFFFFF", width=1)),
                        hovertemplate="<b>%{x}</b><br>Study Pods: %{y}<extra></extra>"
                    )
                    fig_pod.update_layout(
                        **CHART_LAYOUT,
                        height=310,
                        showlegend=False,
                        yaxis_title="Number of Pods",
                        xaxis_title="",
                        yaxis_range=[0, max(pod_status["Count"].max() * 1.25, 4)]
                    )
                    st.plotly_chart(fig_pod, width="stretch", config=PLOTLY_CONFIG)

        # Charts Row 2: Skill Demand vs Skill Supply (Horizontal Bar for crisp readability)
        with st.container(border=True):
            st.markdown("<div class='sub-title'>Campus Skill Supply versus Learning Demand (Top Competencies)</div>", unsafe_allow_html=True)
            all_offered = [s for sublist in filtered_df["skills_offered_list"] for s in sublist]
            all_needed = [s for sublist in filtered_df["skills_needed_list"] for s in sublist]

            df_offered = pd.Series(all_offered).value_counts().head(8).reset_index()
            df_offered.columns = ["Skill", "Mentors Offering"]

            df_needed = pd.Series(all_needed).value_counts().head(8).reset_index()
            df_needed.columns = ["Skill", "Learners Seeking"]

            merged_skills = pd.merge(df_offered, df_needed, on="Skill", how="outer").fillna(0)
            merged_skills["Total"] = merged_skills["Mentors Offering"] + merged_skills["Learners Seeking"]
            merged_skills = merged_skills.sort_values("Total", ascending=True).tail(8)

            fig_skills = go.Figure(data=[
                go.Bar(
                    name="Mentors Offering (Supply)",
                    y=merged_skills["Skill"],
                    x=merged_skills["Mentors Offering"],
                    orientation="h",
                    marker_color="#2B3A4A"
                ),
                go.Bar(
                    name="Learners Seeking (Demand)",
                    y=merged_skills["Skill"],
                    x=merged_skills["Learners Seeking"],
                    orientation="h",
                    marker_color="#8B6F47"
                )
            ])
            fig_skills.update_layout(
                **CHART_LAYOUT,
                barmode="group",
                height=390,
                xaxis_title="Number of Students",
                yaxis_title="",
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(size=11, color="#1C1917")
                )
            )
            st.plotly_chart(fig_skills, width="stretch", config=PLOTLY_CONFIG)

    # Activity Log
    st.markdown('<div class="section-title">Institutional Collaboration Activity Log</div>', unsafe_allow_html=True)
    sample_activities = [
        ("ACTIVE NOW", "Arjun Reddy (MSc Data Science)", "convened a study pod for Python & Pandas Assessment at Central Library"),
        ("10 MINS AGO", "Sneha Kulkarni (BSc Mathematics)", "provided peer solution for Econometrics regression model question"),
        ("25 MINS AGO", "Ananya Iyer (B.Tech CSE)", "matched with Rohan Nair for Data Structures & Algorithms collaboration"),
        ("40 MINS AGO", "Tanvi Shetty (MBA Finance)", "accessed CHRIST Solved Past Exam Papers from the BGR Repository"),
        ("1 HOUR AGO", "Kavya Patel (BCA)", "completed mock laboratory assessment review via Pod 104")
    ]
    for tag, student, act in sample_activities:
        st.markdown(f"""
            <div class="record-card" style="padding: 0.85rem 1.15rem; margin-bottom: 0.5rem;">
                <span class="badge badge-accent">{tag}</span>
                <span style="color: #1C1917; font-size: 0.86rem;"><b>{student}</b> &mdash; {act}</span>
            </div>
        """, unsafe_allow_html=True)


# =========================================================
# PAGE 2: PEER MATCHMAKER
# =========================================================
elif nav_choice == "Peer Matchmaker":
    st.markdown('<div class="section-title">Peer Matchmaker &amp; Academic Compatibility</div>', unsafe_allow_html=True)
    st.markdown("""
        <div class="callout-note">
            Matches are computed using TF-IDF vector-space cosine similarity across reciprocal skill competencies, campus proximity, department alignment, and peer review credits.
        </div>
    """, unsafe_allow_html=True)

    match_mode = st.radio(
        "Matching Mode",
        ["Match for Registered Student Profile", "Custom Competency Query"],
        horizontal=True
    )

    if match_mode == "Match for Registered Student Profile":
        student_names = filtered_df["name"].tolist()
        if not student_names:
            st.warning("No student records available for current filter selection.")
        else:
            sel_col1, sel_col2, sel_col3 = st.columns([2, 1, 1])
            with sel_col1:
                selected_student_name = st.selectbox("Select Student Profile", student_names)
            with sel_col2:
                top_k = st.slider("Recommended Matches", 3, 8, 4)
            with sel_col3:
                st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
                same_campus_only = st.checkbox("Restrict to Same Campus", value=False)

            curr_student = filtered_df[filtered_df["name"] == selected_student_name].iloc[0]
            c_filter = curr_student["campus"] if same_campus_only else None

            col_p1, col_p2 = st.columns([1, 2], gap="medium")
            with col_p1:
                st.markdown(f"""
                    <div class="record-card">
                        <div class="sub-title">Candidate Profile</div>
                        <div class="card-title">{curr_student['name']}</div>
                        <div class="card-meta">
                            <b>Registration No:</b> {curr_student['reg_no']}<br>
                            <b>Program:</b> {curr_student['course']} ({curr_student['term']})<br>
                            <b>Campus:</b> {curr_student['campus']}<br>
                            <b>Academic Karma:</b> {curr_student['karma_points']} Points
                        </div>
                        <hr style="border: none; border-top: 1px solid #E5DFD5; margin: 0.9rem 0;">
                        <span class="badge badge-accent">Skills Offered</span>
                        <div class="card-meta" style="margin-top: 0.25rem; color: #1C1917;">{curr_student['skills_offered']}</div>
                        <div style="height: 0.7rem;"></div>
                        <span class="badge badge-neutral">Skills Requested</span>
                        <div class="card-meta" style="margin-top: 0.25rem; color: #1C1917;">{curr_student['skills_needed']}</div>
                    </div>
                """, unsafe_allow_html=True)

            with col_p2:
                matches = matcher.find_matches(
                    target_reg_no=curr_student["reg_no"],
                    top_k=top_k,
                    campus_filter=c_filter
                )

                st.markdown(f"<div class='sub-title'>Top {len(matches)} Compatible Peer Mentors</div>", unsafe_allow_html=True)
                if not matches:
                    st.info("No compatible peers found under the selected campus constraint. Uncheck 'Restrict to Same Campus' to discover cross-campus mentors.")
                else:
                    for m in matches:
                        with st.container(border=True):
                            c_info, c_btn = st.columns([3, 1], vertical_alignment="center")
                            with c_info:
                                st.markdown(f"""
                                    <div style="display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 0.5rem;">
                                        <span class="card-title">{m['name']}</span>
                                        <span class="badge badge-accent">{m['compatibility_score']}% Compatibility</span>
                                    </div>
                                    <div style="margin: 0.35rem 0;">
                                        <span class="badge badge-neutral">{SHORT_CAMPUS.get(m['campus'], m['campus'])}</span>
                                        <span class="badge badge-neutral">{m['course']}</span>
                                        <span class="badge badge-neutral">{m['karma_points']} Karma</span>
                                    </div>
                                    <div class="card-meta">
                                        <b>Provides guidance in:</b> {m['skills_offered']}<br>
                                        <b>Seeking guidance in:</b> {m['skills_needed']}<br>
                                        <b>Preferred venue:</b> {m['preferred_spot']} &middot; {m['availability']}
                                    </div>
                                """, unsafe_allow_html=True)
                            with c_btn:
                                invite_key = f"{curr_student['reg_no']}_{m['reg_no']}"
                                if invite_key in st.session_state.invited_peers:
                                    st.markdown("<div style='text-align: center;'><span class='badge badge-status-live'>Invite Sent</span></div>", unsafe_allow_html=True)
                                else:
                                    if st.button("Request Session", key=f"btn_{invite_key}", width="stretch", type="primary"):
                                        st.session_state.invited_peers.add(invite_key)
                                        st.toast(f"Collaboration invitation sent to {m['email']}.")
                                        st.rerun()

    else:
        st.markdown("<div class='sub-title'>Search Peer Mentors by Academic Competencies</div>", unsafe_allow_html=True)
        with st.container(border=True):
            c1, c2, c3 = st.columns([2, 2, 1.5])
            with c1:
                custom_needs = st.text_input("Skills you require assistance with", "Python Programming")
            with c2:
                custom_offers = st.text_input("Skills you can offer in return", "SQL & Database Systems")
            with c3:
                custom_campus = st.selectbox("Preferred Campus", CAMPUSES)

            search_clicked = st.button("Search Compatible Peers", type="primary")

        if search_clicked:
            custom_matches = matcher.find_matches(
                target_needs=custom_needs,
                target_offers=custom_offers,
                target_campus=custom_campus,
                top_k=5
            )
            st.markdown(f"<div class='sub-title' style='margin-top: 1.2rem;'>Search Results: {len(custom_matches)} Compatible Candidates</div>", unsafe_allow_html=True)
            for m in custom_matches:
                with st.container(border=True):
                    c_info, c_btn = st.columns([3, 1], vertical_alignment="center")
                    with c_info:
                        st.markdown(f"""
                            <div style="display: flex; justify-content: space-between; align-items: baseline;">
                                <span class="card-title">{m['name']} &mdash; {m['course']}</span>
                                <span class="badge badge-accent">{m['compatibility_score']}% Match</span>
                            </div>
                            <div class="card-meta">
                                <b>Campus:</b> {m['campus']} &middot; <b>Email:</b> {m['email']}<br>
                                <b>Competencies offered:</b> {m['skills_offered']}<br>
                                <b>Primary venue:</b> {m['preferred_spot']} ({m['availability']})
                            </div>
                        """, unsafe_allow_html=True)
                    with c_btn:
                        st.markdown(f"<div style='text-align: center;'><span class='badge badge-neutral'>{m['karma_points']} Karma</span></div>", unsafe_allow_html=True)


# =========================================================
# PAGE 3: STUDY PODS & CIRCLES
# =========================================================
elif nav_choice == "Study Pods & Circles":
    st.markdown('<div class="section-title">Active Campus Study Pods &amp; Review Circles</div>', unsafe_allow_html=True)
    st.caption("Structured collaborative study pods operating across university library reading rooms, knowledge centres, and discussion halls.")

    col_filter, col_create = st.columns([2, 1], gap="medium")
    with col_filter:
        pod_status_filter = st.multiselect(
            "Filter by Operational Status",
            ["Live Now", "Open", "Almost Full"],
            default=["Live Now", "Open", "Almost Full"]
        )

    with col_create:
        st.markdown("<div style='height: 1.65rem;'></div>", unsafe_allow_html=True)
        with st.expander("Create New Study Pod", expanded=False):
            with st.form("new_pod_form"):
                new_title = st.text_input("Pod Topic / Objective", "CIA 3 Python Systems Review")
                new_subject = st.selectbox("Subject Focus", SKILLS_POOL)
                new_campus = st.selectbox("Campus", CAMPUSES)
                new_venue = st.selectbox("Designated Venue", STUDY_SPOTS[new_campus])
                new_time = st.text_input("Scheduled Hours", "Today, 4:45 PM - 6:15 PM")
                new_max = st.slider("Participant Ceiling", 3, 8, 5)
                new_host = st.text_input("Lead Host", "Candidate Coordinator")

                submitted = st.form_submit_button("Publish Study Pod", type="primary")
                if submitted and new_title.strip():
                    new_pod = {
                        "pod_id": f"POD-CHR-{100 + len(st.session_state.study_pods_df) + 1}",
                        "title": new_title.strip(),
                        "subject": new_subject,
                        "campus": new_campus,
                        "venue": new_venue,
                        "host_name": new_host.strip() or "Peer Host",
                        "host_reg": 2341999,
                        "host_course": "Trimester 2 Cohort",
                        "current_members": 1,
                        "max_members": new_max,
                        "meeting_time": new_time,
                        "status": "Open",
                        "tags": f"#{new_subject.split()[0]} #AssessmentPrep"
                    }
                    st.session_state.study_pods_df = pd.concat(
                        [pd.DataFrame([new_pod]), st.session_state.study_pods_df],
                        ignore_index=True
                    )
                    st.success("Study Pod registered in central schedule.")
                    st.rerun()

    pods_view = st.session_state.study_pods_df.copy()
    if selected_campus != "All Campuses":
        pods_view = pods_view[pods_view["campus"] == selected_campus]
    if pod_status_filter:
        pods_view = pods_view[pods_view["status"].isin(pod_status_filter)]

    if pods_view.empty:
        st.info("No study pods match the current filter criteria.")
    else:
        for _, row in pods_view.iterrows():
            pod_id = row["pod_id"]
            status_badge_class = (
                "badge-status-live" if row["status"] == "Live Now"
                else ("badge-status-full" if row["status"] == "Almost Full" else "badge-status-open")
            )

            with st.container(border=True):
                col_card, col_action = st.columns([3.5, 1], vertical_alignment="center")
                with col_card:
                    st.markdown(f"""
                        <div style="display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 0.5rem;">
                            <span class="card-title">{row['title']}</span>
                            <span class="badge {status_badge_class}">{row['status']}</span>
                        </div>
                        <div class="card-meta">
                            <b>Location:</b> {row['venue']} ({row['campus']})<br>
                            <b>Timing:</b> {row['meeting_time']} &middot; <b>Lead Host:</b> {row['host_name']}<br>
                            <b>Enrolment:</b> {row['current_members']} of {row['max_members']} seats committed
                        </div>
                        <div class="card-foot">
                            Reference ID: {row['pod_id']} &middot; Focus: {row['subject']}
                        </div>
                    """, unsafe_allow_html=True)
                with col_action:
                    if pod_id in st.session_state.joined_pods:
                        st.markdown("<div style='text-align: center;'><span class='badge badge-status-live'>Enrolled</span></div>", unsafe_allow_html=True)
                    elif row["current_members"] >= row["max_members"]:
                        st.button("Capacity Full", key=f"join_{pod_id}", disabled=True, width="stretch")
                    else:
                        if st.button("Register for Pod", key=f"join_{pod_id}", width="stretch", type="primary"):
                            st.session_state.joined_pods.add(pod_id)
                            st.session_state.study_pods_df.loc[
                                st.session_state.study_pods_df["pod_id"] == pod_id, "current_members"
                            ] += 1
                            st.toast(f"Registered for {row['title']}.")
                            st.rerun()


# =========================================================
# PAGE 4: CIA IMPACT ANALYTICS
# =========================================================
elif nav_choice == "CIA Impact Analytics":
    st.markdown('<div class="section-title">CIA Performance &amp; Collaborative Study Analytics</div>', unsafe_allow_html=True)
    st.caption("Quantitative correlation analysis between structured peer study participation, student attendance, and continuous assessment achievement.")

    if filtered_df.empty:
        st.info("No student records match the current campus/department filter. Reset or broaden filters in the sidebar.")
    else:
        col_a1, col_a2 = st.columns([2.1, 1], gap="medium")
        with col_a1:
            with st.container(border=True):
                st.markdown("<div class='sub-title'>Peer Study Hours versus Aggregate Assessment Score</div>", unsafe_allow_html=True)
                fig_scatter = px.scatter(
                    filtered_df,
                    x="study_hours_week",
                    y="total_cia_pct",
                    color="department",
                    size="karma_points",
                    hover_data=["name", "course", "campus", "attendance_pct"],
                    labels={
                        "study_hours_week": "Weekly Collaborative Study Hours",
                        "total_cia_pct": "Aggregate Assessment Score (%)",
                        "department": "Department"
                    },
                    color_discrete_sequence=PALETTE
                )
                if len(filtered_df) >= 2 and filtered_df["study_hours_week"].nunique() > 1:
                    slope, intercept = np.polyfit(filtered_df["study_hours_week"], filtered_df["total_cia_pct"], 1)
                    x_line = np.linspace(filtered_df["study_hours_week"].min(), filtered_df["study_hours_week"].max(), 50)
                    y_line = slope * x_line + intercept
                    fig_scatter.add_trace(
                        go.Scatter(
                            x=x_line,
                            y=y_line,
                            mode="lines",
                            name="OLS Trendline",
                            line=dict(color="#1C1917", width=2, dash="dash")
                        )
                    )
                fig_scatter.update_layout(
                    **CHART_LAYOUT,
                    height=380,
                    legend=dict(
                        orientation="h",
                        yanchor="top",
                        y=-0.2,
                        xanchor="center",
                        x=0.5,
                        font=dict(size=10, color="#1C1917")
                    )
                )
                st.plotly_chart(fig_scatter, width="stretch", config=PLOTLY_CONFIG)

        with col_a2:
            st.markdown("<div class='sub-title'>Statistical Indicators</div>", unsafe_allow_html=True)
            corr = filtered_df["study_hours_week"].corr(filtered_df["total_cia_pct"]) if len(filtered_df) >= 2 else np.nan
            corr_display = f"{corr:+.2f}" if pd.notna(corr) else "N/A"
            st.metric("Study Hours / CIA Correlation", corr_display, "Pearson correlation coefficient")

            high_group = filtered_df[filtered_df["study_hours_week"] >= 10]["total_cia_pct"].mean()
            low_group = filtered_df[filtered_df["study_hours_week"] < 10]["total_cia_pct"].mean()
            diff = round(high_group - low_group, 1) if pd.notna(high_group) and pd.notna(low_group) else 0.0
            st.metric("Study Circle Differential", f"{diff:+.1f}%", ">=10 hrs vs <10 hrs cohort")

            st.markdown("""
                <div class="callout-note" style="margin-top: 1rem;">
                    <b>Analysis Summary:</b> Learners committing 10 or more hours weekly to verified peer study circles demonstrate consistent performance gains from CIA 1 through CIA 3, with lower score variance across mid-term assessments.
                </div>
            """, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("<div class='sub-title'>Continuous Assessment Progression: CIA 1 to CIA 3</div>", unsafe_allow_html=True)
            avg_cia1_pct = (filtered_df["cia1_score"].mean() / 20.0) * 100
            avg_cia2_pct = (filtered_df["cia2_score"].mean() / 25.0) * 100
            avg_cia3_pct = (filtered_df["cia3_score"].mean() / 20.0) * 100

            prog_df = pd.DataFrame({
                "Assessment": ["CIA 1 (Max 20)", "CIA 2 / Mid-Semester (Max 25)", "CIA 3 (Max 20)"],
                "Average Normalized Score %": [avg_cia1_pct, avg_cia2_pct, avg_cia3_pct]
            })

            fig_prog = px.line(
                prog_df,
                x="Assessment",
                y="Average Normalized Score %",
                markers=True,
                text=prog_df["Average Normalized Score %"].apply(lambda x: f"{x:.1f}%"),
                line_shape="linear"
            )
            fig_prog.update_traces(
                line_color="#8B6F47",
                line_width=2.5,
                marker=dict(size=9, color="#2B3A4A"),
                textposition="top center"
            )
            fig_prog.update_layout(**CHART_LAYOUT, height=280, yaxis_range=[55, 100], xaxis_title="")
            st.plotly_chart(fig_prog, width="stretch", config=PLOTLY_CONFIG)

        with st.container(border=True):
            st.markdown("<div class='sub-title'>Attendance Distribution by Academic Department</div>", unsafe_allow_html=True)
            fig_box = px.box(
                filtered_df,
                x="department",
                y="attendance_pct",
                color="department",
                points="all",
                labels={"department": "", "attendance_pct": "Attendance (%)"},
                color_discrete_sequence=PALETTE
            )
            fig_box.update_layout(**CHART_LAYOUT, height=340, showlegend=False, xaxis_tickangle=-15)
            st.plotly_chart(fig_box, width="stretch", config=PLOTLY_CONFIG)


# =========================================================
# PAGE 5: RESOURCE VAULT
# =========================================================
elif nav_choice == "Resource Vault":
    st.markdown('<div class="section-title">Academic Resource Vault &amp; Course Notes</div>', unsafe_allow_html=True)
    st.caption("Institutional repository of peer-reviewed revision summaries, past solved CIA assessment papers, and laboratory templates.")

    search_query = st.text_input("Search catalog by subject title, curriculum topic, or author", "")

    res_df = st.session_state.resources_df.copy()
    if search_query:
        res_df = res_df[
            res_df["title"].str.contains(search_query, case=False) |
            res_df["subject"].str.contains(search_query, case=False) |
            res_df["author"].str.contains(search_query, case=False)
        ]

    if res_df.empty:
        st.info("No academic resources matched your search query.")
    else:
        for _, r in res_df.iterrows():
            res_id = r["id"]
            with st.container(border=True):
                c_meta, c_btn = st.columns([3.5, 1], vertical_alignment="center")
                with c_meta:
                    st.markdown(f"""
                        <div style="display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 0.5rem;">
                            <span class="card-title">{r['title']}</span>
                            <span class="badge badge-accent">Rating: {r['rating']} / 5.0</span>
                        </div>
                        <div class="card-meta">
                            <b>Curriculum:</b> {r['subject']} &middot; <b>Contributor:</b> {r['author']} ({r['campus']})<br>
                            <b>Document Type:</b> {r['format']} &middot; <b>Access Count:</b> {r['downloads']} &middot; <b>Endorsements:</b> {r['upvotes']}
                        </div>
                    """, unsafe_allow_html=True)
                with c_btn:
                    if res_id in st.session_state.accessed_resources:
                        st.markdown("<div style='text-align: center;'><span class='badge badge-status-live'>Accessed</span></div>", unsafe_allow_html=True)
                    else:
                        if st.button(f"Access Material", key=f"dl_{res_id}", width="stretch", type="primary"):
                            st.session_state.resources_df.loc[
                                st.session_state.resources_df["id"] == res_id, "downloads"
                            ] += 1
                            st.session_state.accessed_resources.add(res_id)
                            st.toast(f"Retrieved '{r['title']}'. Contributor record updated.")
                            st.rerun()


# =========================================================
# PAGE 6: ACADEMIC DOUBT FORUM
# =========================================================
elif nav_choice == "Academic Doubt Forum":
    st.markdown('<div class="section-title">Academic Inquiry &amp; Peer Guidance Forum</div>', unsafe_allow_html=True)
    st.caption("Post academic inquiries, provide peer solutions, and accrue verified academic participation credits.")

    with st.expander("Submit New Academic Query", expanded=False):
        with st.form("new_doubt_form"):
            q_title = st.text_input("Inquiry Title / Theoretical Concept")
            q_subj = st.selectbox("Academic Subject", SKILLS_POOL)
            q_author = st.text_input("Author Name & Academic Program", "Student Inquirer (Trimester 2)")
            q_submit = st.form_submit_button("Submit to Institutional Forum", type="primary")
            if q_submit and q_title.strip():
                new_q = {
                    "id": f"Q-{len(st.session_state.doubts_df) + 201}",
                    "title": q_title.strip(),
                    "subject": q_subj,
                    "author": q_author.strip() or "Anonymous Student",
                    "replies": 0,
                    "upvotes": 1,
                    "status": "Open",
                    "time_ago": "Just now"
                }
                st.session_state.doubts_df = pd.concat([pd.DataFrame([new_q]), st.session_state.doubts_df], ignore_index=True)
                st.success("Academic query recorded.")
                st.rerun()

    for _, d in st.session_state.doubts_df.iterrows():
        q_id = d["id"]
        status_badge_class = "badge-status-live" if d["status"] == "Solved" else "badge-status-full"
        with st.container(border=True):
            col_q, col_act = st.columns([3.5, 1], vertical_alignment="center")
            with col_q:
                st.markdown(f"""
                    <div style="display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 0.5rem;">
                        <span class="card-title">{d['title']}</span>
                        <span class="badge {status_badge_class}">{d['status']}</span>
                    </div>
                    <div class="card-meta">
                        <b>Subject:</b> {d['subject']} &middot; <b>Submitted by:</b> {d['author']} &middot; {d['time_ago']}<br>
                        {d['replies']} peer responses &middot; {d['upvotes']} validations
                    </div>
                """, unsafe_allow_html=True)
            with col_act:
                if q_id in st.session_state.solved_doubts:
                    st.markdown("<div style='text-align: center;'><span class='badge badge-status-live'>Solution Logged</span></div>", unsafe_allow_html=True)
                else:
                    if st.button("Submit Solution (+25)", key=f"ans_{q_id}", width="stretch", type="primary"):
                        st.session_state.doubts_df.loc[
                            st.session_state.doubts_df["id"] == q_id, "replies"
                        ] += 1
                        st.session_state.doubts_df.loc[
                            st.session_state.doubts_df["id"] == q_id, "status"
                        ] = "Solved"
                        st.session_state.solved_doubts.add(q_id)
                        st.toast("Solution submitted. 25 academic points awarded.")
                        st.rerun()
