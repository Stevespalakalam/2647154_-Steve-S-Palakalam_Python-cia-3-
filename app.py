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

# Vercel entrypoint export: exports 'app' when Vercel analyzes app.py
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

# Plotly theme styling helper
CHART_LAYOUT = dict(
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
    font=dict(family="Plus Jakarta Sans, sans-serif", color="#1C1917", size=11),
    margin=dict(t=30, b=30, l=30, r=20),
    xaxis=dict(showgrid=True, gridcolor="#F2EFE9", linecolor="#E7E2DA"),
    yaxis=dict(showgrid=True, gridcolor="#F2EFE9", linecolor="#E7E2DA")
)

PALETTE = ["#8B6F47", "#2B3A4A", "#4D6B53", "#9C826B", "#64748B", "#A0522D"]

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

# Initialize Matcher Engine
matcher = LearnLinkMatcher(st.session_state.students_df)

# ---------------------------------------------------------
# Sidebar Navigation & Global Controls
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
        <div style="padding: 1.2rem 0.5rem 0.8rem 0.5rem; border-bottom: 1px solid #E7E2DA; margin-bottom: 1.2rem;">
            <div style="font-size: 0.72rem; letter-spacing: 1.5px; text-transform: uppercase; font-weight: 700; color: #8B6F47;">
                Institutional Portal
            </div>
            <div style="font-size: 1.15rem; font-weight: 700; color: #1C1917; margin-top: 0.15rem;">
                CHRIST University
            </div>
            <div style="font-size: 0.78rem; color: #78716C; margin-top: 0.2rem;">
                Bengaluru &middot; Delhi NCR &middot; Pune Lavasa
            </div>
        </div>
    """, unsafe_allow_html=True)

    nav_choice = st.radio(
        "Navigation",
        [
            "Executive Overview",
            "Peer Matchmaker",
            "Study Pods & Circles",
            "CIA Impact Analytics",
            "Resource Vault",
            "Academic Doubt Forum"
        ],
        index=0
    )

    st.markdown("<hr style='border: none; border-top: 1px solid #E7E2DA; margin: 1.2rem 0;'>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Campus Filter</div>", unsafe_allow_html=True)
    
    selected_campus = st.selectbox(
        "Select Campus",
        ["All Campuses"] + CAMPUSES,
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("<div class='sub-title' style='margin-top: 0.8rem;'>Department Filter</div>", unsafe_allow_html=True)
    selected_dept = st.selectbox(
        "Select Department",
        ["All Departments"] + list(DEPARTMENTS.keys()),
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border: none; border-top: 1px solid #E7E2DA; margin: 1.2rem 0;'>", unsafe_allow_html=True)
    if st.button("Reset / Refresh Cohort Data", width="stretch"):
        st.session_state.students_df = generate_christ_students(120)
        st.session_state.study_pods_df = generate_study_pods(st.session_state.students_df)
        st.session_state.joined_pods = set()
        st.rerun()

    st.markdown("""
        <div style="margin-top: 2rem; font-size: 0.72rem; color: #A8A29E; line-height: 1.4;">
            LearnLink Academic Architecture<br>
            Trimester 2 &middot; Systems Lab CIA 3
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

# =========================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =========================================================
if nav_choice == "Executive Overview":
    st.markdown('<div class="section-title">Institutional Overview & Collaborative Activity</div>', unsafe_allow_html=True)

    # Top KPI Metrics Cards
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Enrolled Peer Learners</div>
                <div class="metric-value">{len(filtered_df)}</div>
                <div class="metric-delta">+18 newly registered this cycle</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi2:
        active_pods_count = len(st.session_state.study_pods_df[
            (st.session_state.study_pods_df["campus"].isin([selected_campus] if selected_campus != "All Campuses" else CAMPUSES))
        ])
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Active Study Pods</div>
                <div class="metric-value">{active_pods_count}</div>
                <div class="metric-delta">3 sessions in session now</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi3:
        avg_study_hrs = round(filtered_df["study_hours_week"].mean(), 1) if not filtered_df.empty else 0
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Avg Weekly Peer Study</div>
                <div class="metric-value">{avg_study_hrs} hrs</div>
                <div class="metric-delta">+2.4 hrs vs pre-assessment</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi4:
        avg_cia = round(filtered_df["total_cia_pct"].mean(), 1) if not filtered_df.empty else 0
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Mean Aggregate CIA</div>
                <div class="metric-value">{avg_cia}%</div>
                <div class="metric-delta">+14.2% peer cohort differential</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts Row 1: Campus Distribution & Pod Breakdown
    col_chart1, col_chart2 = st.columns([1, 1])

    with col_chart1:
        st.markdown("<div class='sub-title'>Student Cohort Distribution by Campus</div>", unsafe_allow_html=True)
        campus_counts = filtered_df["campus"].value_counts().reset_index()
        campus_counts.columns = ["Campus", "Students"]
        fig_campus = px.pie(
            campus_counts,
            values="Students",
            names="Campus",
            hole=0.55,
            color_discrete_sequence=PALETTE
        )
        fig_campus.update_layout(**CHART_LAYOUT)
        fig_campus.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color='#FFFFFF', width=1.5)))
        st.plotly_chart(fig_campus, width="stretch")

    with col_chart2:
        st.markdown("<div class='sub-title'>Study Pod Status Distribution</div>", unsafe_allow_html=True)
        pod_status = st.session_state.study_pods_df["status"].value_counts().reset_index()
        pod_status.columns = ["Status", "Count"]
        fig_pod = px.bar(
            pod_status,
            x="Status",
            y="Count",
            color="Status",
            color_discrete_map={"Live Now": "#4D6B53", "Open": "#2B3A4A", "Almost Full": "#8B6F47"},
            text_auto=True
        )
        fig_pod.update_layout(**CHART_LAYOUT, showlegend=False)
        fig_pod.update_traces(marker=dict(line=dict(color='#FFFFFF', width=1)))
        st.plotly_chart(fig_pod, width="stretch")

    # Charts Row 2: Skill Demand vs Skill Supply
    st.markdown("<div class='sub-title' style='margin-top: 1rem;'>Campus Skill Supply versus Learning Demand</div>", unsafe_allow_html=True)
    all_offered = [s for sublist in filtered_df["skills_offered_list"] for s in sublist]
    all_needed = [s for sublist in filtered_df["skills_needed_list"] for s in sublist]
    
    df_offered = pd.Series(all_offered).value_counts().head(8).reset_index()
    df_offered.columns = ["Skill", "Mentors Offering"]
    
    df_needed = pd.Series(all_needed).value_counts().head(8).reset_index()
    df_needed.columns = ["Skill", "Learners Seeking"]
    
    merged_skills = pd.merge(df_offered, df_needed, on="Skill", how="outer").fillna(0)
    
    fig_skills = go.Figure(data=[
        go.Bar(name="Mentors Offering (Supply)", x=merged_skills["Skill"], y=merged_skills["Mentors Offering"], marker_color="#2B3A4A"),
        go.Bar(name="Learners Seeking (Demand)", x=merged_skills["Skill"], y=merged_skills["Learners Seeking"], marker_color="#8B6F47")
    ])
    fig_skills.update_layout(**CHART_LAYOUT, barmode='group', height=360, xaxis_tickangle=-20)
    st.plotly_chart(fig_skills, width="stretch")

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
            <div style="background: #FFFFFF; padding: 0.75rem 1rem; border-radius: 3px; margin-bottom: 0.4rem; border: 1px solid #E7E2DA; font-size: 0.85rem;">
                <span class="badge badge-accent">{tag}</span> <b>{student}</b> &mdash; {act}
            </div>
        """, unsafe_allow_html=True)


# =========================================================
# PAGE 2: PEER MATCHMAKER
# =========================================================
elif nav_choice == "Peer Matchmaker":
    st.markdown('<div class="section-title">Peer Matchmaker & Academic Compatibility</div>', unsafe_allow_html=True)
    st.markdown("""
        <div style="background: #FFFFFF; padding: 0.9rem 1.2rem; border-radius: 4px; border: 1px solid #E7E2DA; font-size: 0.86rem; color: #57534E; margin-bottom: 1.2rem;">
            Matches are calculated using TF-IDF vector-space cosine similarity across mutual skill competencies, geographical campus alignment, and validated peer review credits.
        </div>
    """, unsafe_allow_html=True)

    match_mode = st.radio("Matching Mode", ["Match for Registered Student Profile", "Custom Competency Query"], horizontal=True)

    if match_mode == "Match for Registered Student Profile":
        student_names = filtered_df["name"].tolist()
        if not student_names:
            st.warning("No student records available for current filter selection.")
        else:
            selected_student_name = st.selectbox("Select Student Profile", student_names)
            curr_student = filtered_df[filtered_df["name"] == selected_student_name].iloc[0]

            col_p1, col_p2 = st.columns([1, 2])
            with col_p1:
                st.markdown(f"""
                    <div class="record-card">
                        <div class="sub-title">Candidate Profile</div>
                        <h3>{curr_student['name']}</h3>
                        <div style="font-size: 0.84rem; color: #57534E; margin-top: 0.4rem; line-height: 1.5;">
                            <b>Registration No:</b> {curr_student['reg_no']}<br>
                            <b>Program:</b> {curr_student['course']} ({curr_student['term']})<br>
                            <b>Campus:</b> {curr_student['campus']}<br>
                            <b>Academic Karma:</b> {curr_student['karma_points']} Points
                        </div>
                        <hr style="border: none; border-top: 1px solid #E7E2DA; margin: 0.8rem 0;">
                        <span class="badge badge-accent">Skills Offered:</span><br>
                        <span style="font-size: 0.84rem; color: #1C1917;">{curr_student['skills_offered']}</span><br><br>
                        <span class="badge badge-neutral">Skills Requested:</span><br>
                        <span style="font-size: 0.84rem; color: #1C1917;">{curr_student['skills_needed']}</span>
                    </div>
                """, unsafe_allow_html=True)

            with col_p2:
                top_k = st.slider("Maximum Recommended Matches", 3, 8, 4)
                same_campus_only = st.checkbox("Restrict to Same Campus", value=False)
                c_filter = curr_student["campus"] if same_campus_only else None

                matches = matcher.find_matches(
                    target_reg_no=curr_student["reg_no"],
                    top_k=top_k,
                    campus_filter=c_filter
                )

                st.markdown(f"<div class='sub-title'>Top {len(matches)} Compatible Peer Mentors</div>", unsafe_allow_html=True)
                for m in matches:
                    st.markdown(f"""
                        <div class="record-card">
                            <div style="display: flex; justify-content: space-between; align-items: baseline;">
                                <h3>{m['name']}</h3>
                                <div style="font-weight: 700; font-size: 0.95rem; color: #8B6F47;">
                                    {m['compatibility_score']}% Compatibility
                                </div>
                            </div>
                            <div style="font-size: 0.82rem; margin: 0.4rem 0;">
                                <span class="badge badge-neutral">{m['campus']}</span>
                                <span class="badge badge-neutral">{m['course']}</span>
                                <span class="badge badge-accent">{m['karma_points']} Karma Points</span>
                            </div>
                            <div style="font-size: 0.84rem; color: #44403C; margin-top: 0.5rem; line-height: 1.5;">
                                <b>Can provide instruction in:</b> {m['skills_offered']}<br>
                                <b>Seeking guidance in:</b> {m['skills_needed']}<br>
                                <b>Suggested Campus Location:</b> {m['preferred_spot']} &middot; {m['availability']}
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"Request Collaboration Session with {m['name']}", key=f"btn_{m['reg_no']}"):
                        st.success(f"Formal academic invite dispatched to {m['email']}. Designated venue: {m['preferred_spot']}.")

    else:
        st.markdown("<div class='sub-title'>Search Peer Mentors by Academic Competencies</div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            custom_needs = st.text_input("Skills you require assistance with", "Python Programming")
        with c2:
            custom_offers = st.text_input("Skills you can offer in return", "SQL & Database Systems")

        custom_campus = st.selectbox("Designated Campus Location", CAMPUSES)
        
        if st.button("Search Compatible Peers", type="primary"):
            custom_matches = matcher.find_matches(
                target_needs=custom_needs,
                target_offers=custom_offers,
                target_campus=custom_campus,
                top_k=5
            )
            st.markdown(f"<div class='sub-title' style='margin-top: 1rem;'>Search Results: {len(custom_matches)} Compatible Candidates Found</div>", unsafe_allow_html=True)
            for m in custom_matches:
                st.markdown(f"""
                    <div class="record-card">
                        <div style="display: flex; justify-content: space-between; align-items: baseline;">
                            <h3>{m['name']} &mdash; {m['course']}</h3>
                            <span class="badge badge-accent">{m['compatibility_score']}% Match</span>
                        </div>
                        <div style="font-size: 0.84rem; margin-top: 0.4rem; color: #44403C; line-height: 1.5;">
                            <b>Campus:</b> {m['campus']} &middot; <b>Institutional Email:</b> {m['email']}<br>
                            <b>Competency Offered:</b> {m['skills_offered']}<br>
                            <b>Primary Venue:</b> {m['preferred_spot']} ({m['availability']})
                        </div>
                    </div>
                """, unsafe_allow_html=True)


# =========================================================
# PAGE 3: STUDY PODS & CIRCLES
# =========================================================
elif nav_choice == "Study Pods & Circles":
    st.markdown('<div class="section-title">Active Campus Study Pods & Review Circles</div>', unsafe_allow_html=True)
    st.caption("Structured collaborative study pods operating across university library reading rooms, knowledge centres, and discussion halls.")

    col_filter, col_create = st.columns([2, 1])
    with col_filter:
        pod_status_filter = st.multiselect(
            "Filter by Operational Status:",
            ["Live Now", "Open", "Almost Full"],
            default=["Live Now", "Open", "Almost Full"]
        )

    with col_create:
        with st.expander("Create New Study Pod", expanded=False):
            with st.form("new_pod_form"):
                new_title = st.text_input("Pod Topic / Objective", "CIA 3 Python Systems Review")
                new_subject = st.selectbox("Subject Focus", SKILLS_POOL)
                new_campus = st.selectbox("Campus", CAMPUSES)
                new_venue = st.selectbox("Designated Venue", STUDY_SPOTS[new_campus])
                new_time = st.text_input("Scheduled Hours", "16:45 - 18:15")
                new_max = st.slider("Participant Ceiling", 3, 8, 5)
                new_host = st.text_input("Lead Host", "Candidate Coordinator")
                
                submitted = st.form_submit_button("Publish Study Pod")
                if submitted:
                    new_pod = {
                        "pod_id": f"POD-CHR-{100 + len(st.session_state.study_pods_df) + 1}",
                        "title": new_title,
                        "subject": new_subject,
                        "campus": new_campus,
                        "venue": new_venue,
                        "host_name": new_host,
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
        st.info("No study pods meet the current filter criteria.")
    else:
        for idx, row in pods_view.iterrows():
            pod_id = row["pod_id"]
            status_badge_class = "badge-status-live" if row['status'] == "Live Now" else ("badge-status-full" if row['status'] == "Almost Full" else "badge-status-open")

            col_card, col_action = st.columns([3, 1])
            with col_card:
                st.markdown(f"""
                    <div class="record-card">
                        <div style="display: flex; justify-content: space-between; align-items: baseline;">
                            <h3>{row['title']}</h3>
                            <span class="badge {status_badge_class}">{row['status']}</span>
                        </div>
                        <div style="font-size: 0.84rem; color: #57534E; margin: 0.4rem 0; line-height: 1.5;">
                            <b>Location:</b> {row['venue']} ({row['campus']})<br>
                            <b>Timing:</b> {row['meeting_time']} &middot; <b>Lead Host:</b> {row['host_name']}<br>
                            <b>Enrolment:</b> {row['current_members']} of {row['max_members']} seats committed
                        </div>
                        <div style="font-size: 0.76rem; color: #8C827A;">
                            Reference ID: {row['pod_id']} &middot; Focus: {row['subject']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
            with col_action:
                st.write("")
                st.write("")
                if pod_id in st.session_state.joined_pods:
                    st.markdown("<span class='badge badge-status-live'>Enrolled</span>", unsafe_allow_html=True)
                else:
                    if row["current_members"] >= row["max_members"]:
                        st.button("Capacity Full", key=f"join_{pod_id}", disabled=True)
                    else:
                        if st.button("Register for Pod", key=f"join_{pod_id}", width="stretch"):
                            st.session_state.joined_pods.add(pod_id)
                            st.session_state.study_pods_df.loc[
                                st.session_state.study_pods_df["pod_id"] == pod_id, "current_members"
                            ] += 1
                            st.rerun()


# =========================================================
# PAGE 4: CIA IMPACT ANALYTICS
# =========================================================
elif nav_choice == "CIA Impact Analytics":
    st.markdown('<div class="section-title">CIA Performance & Collaborative Study Analytics</div>', unsafe_allow_html=True)
    st.caption("Quantitative correlation analysis between structured peer study participation, student attendance, and continuous assessment achievement.")

    col_a1, col_a2 = st.columns([2, 1])
    with col_a1:
        st.markdown("<div class='sub-title'>Peer Study Hours versus Aggregate Assessment Score</div>", unsafe_allow_html=True)
        fig_scatter = px.scatter(
            filtered_df,
            x="study_hours_week",
            y="total_cia_pct",
            color="department",
            size="karma_points",
            hover_data=["name", "course", "campus", "attendance_pct"],
            trendline="ols",
            labels={
                "study_hours_week": "Weekly Collaborative Study Hours",
                "total_cia_pct": "Aggregate Assessment Score (%)"
            },
            color_discrete_sequence=PALETTE
        )
        fig_scatter.update_layout(**CHART_LAYOUT, height=380)
        st.plotly_chart(fig_scatter, width="stretch")

    with col_a2:
        st.markdown("<div class='sub-title'>Statistical Indicators</div>", unsafe_allow_html=True)
        corr = filtered_df["study_hours_week"].corr(filtered_df["total_cia_pct"])
        st.metric("Study Hours / CIA Correlation", f"+{round(corr, 2)}", "Statistically Significant")
        
        high_group = filtered_df[filtered_df["study_hours_week"] >= 10]["total_cia_pct"].mean()
        low_group = filtered_df[filtered_df["study_hours_week"] < 10]["total_cia_pct"].mean()
        diff = round(high_group - low_group, 1)
        st.metric("Study Circle Differential", f"+{diff}%", "Higher aggregate score")

        st.markdown("""
            <div style="background: #FFFFFF; border: 1px solid #E7E2DA; border-radius: 4px; padding: 1rem; font-size: 0.82rem; color: #57534E; margin-top: 1.2rem; line-height: 1.5;">
                <b>Analysis Summary:</b> Learners committing 10 or more hours weekly to verified peer study circles demonstrate consistent performance gains from CIA 1 through CIA 3, with lower mark variance across mid-term assessments.
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<div class='sub-title' style='margin-top: 1.5rem;'>Continuous Assessment Progression: CIA 1 to CIA 3</div>", unsafe_allow_html=True)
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
        text=prog_df["Average Normalized Score %"].apply(lambda x: f"{round(x, 1)}%"),
        line_shape="linear"
    )
    fig_prog.update_traces(line_color="#8B6F47", line_width=2.5, marker=dict(size=8, color="#2B3A4A"))
    fig_prog.update_layout(**CHART_LAYOUT, height=270, yaxis_range=[50, 100])
    st.plotly_chart(fig_prog, width="stretch")

    st.markdown("<div class='sub-title' style='margin-top: 1.5rem;'>Attendance Distribution by Academic Department</div>", unsafe_allow_html=True)
    fig_box = px.box(
        filtered_df,
        x="department",
        y="attendance_pct",
        color="department",
        points="all",
        color_discrete_sequence=PALETTE
    )
    fig_box.update_layout(**CHART_LAYOUT, height=330, showlegend=False, xaxis_tickangle=-15)
    st.plotly_chart(fig_box, width="stretch")


# =========================================================
# PAGE 5: RESOURCE VAULT
# =========================================================
elif nav_choice == "Resource Vault":
    st.markdown('<div class="section-title">Academic Resource Vault & Course Notes</div>', unsafe_allow_html=True)
    st.caption("Institutional repository of peer-reviewed revision summaries, past solved CIA assessment papers, and laboratory templates.")

    search_query = st.text_input("Search catalog by subject title, curriculum topic, or author:", "")
    
    res_df = st.session_state.resources_df.copy()
    if search_query:
        res_df = res_df[
            res_df["title"].str.contains(search_query, case=False) |
            res_df["subject"].str.contains(search_query, case=False) |
            res_df["author"].str.contains(search_query, case=False)
        ]

    for idx, r in res_df.iterrows():
        c_meta, c_btn = st.columns([3, 1])
        with c_meta:
            st.markdown(f"""
                <div class="record-card">
                    <div style="display: flex; justify-content: space-between; align-items: baseline;">
                        <h3>{r['title']}</h3>
                        <span class="badge badge-accent">Rating: {r['rating']} / 5.0</span>
                    </div>
                    <div style="font-size: 0.84rem; color: #57534E; margin-top: 0.35rem; line-height: 1.5;">
                        <b>Curriculum:</b> {r['subject']} &middot; <b>Contributor:</b> {r['author']} ({r['campus']})<br>
                        <b>Document Type:</b> {r['format']} &middot; <b>Access Count:</b> {r['downloads']} &middot; <b>Endorsements:</b> {r['upvotes']}
                    </div>
                </div>
            """, unsafe_allow_html=True)
        with c_btn:
            st.write("")
            if st.button(f"Access Material ({r['format']})", key=f"dl_{r['id']}", width="stretch"):
                st.session_state.resources_df.loc[
                    st.session_state.resources_df["id"] == r["id"], "downloads"
                ] += 1
                st.toast(f"Retrieved '{r['title']}'. Contributor record updated.")
                st.rerun()


# =========================================================
# PAGE 6: ACADEMIC DOUBT FORUM
# =========================================================
elif nav_choice == "Academic Doubt Forum":
    st.markdown('<div class="section-title">Academic Inquiry & Peer Guidance Forum</div>', unsafe_allow_html=True)
    st.caption("Post academic inquiries, provide peer solutions, and accrue verified academic participation credits.")

    with st.expander("Submit Academic Query", expanded=False):
        with st.form("new_doubt_form"):
            q_title = st.text_input("Inquiry Title / Theoretical Concept")
            q_subj = st.selectbox("Academic Subject", SKILLS_POOL)
            q_author = st.text_input("Author Name & Academic Program", "Student Inquirer (Trimester 2)")
            q_submit = st.form_submit_button("Submit to Institutional Forum")
            if q_submit and q_title:
                new_q = {
                    "id": f"Q-{len(st.session_state.doubts_df) + 201}",
                    "title": q_title,
                    "subject": q_subj,
                    "author": q_author,
                    "replies": 0,
                    "upvotes": 1,
                    "status": "Open",
                    "time_ago": "Just now"
                }
                st.session_state.doubts_df = pd.concat([pd.DataFrame([new_q]), st.session_state.doubts_df], ignore_index=True)
                st.success("Academic query recorded.")
                st.rerun()

    for idx, d in st.session_state.doubts_df.iterrows():
        col_q, col_act = st.columns([3, 1])
        status_badge_class = "badge-status-live" if d['status'] == "Solved" else "badge-status-full"
        with col_q:
            st.markdown(f"""
                <div class="record-card">
                    <div style="display: flex; justify-content: space-between; align-items: baseline;">
                        <h3>{d['title']}</h3>
                        <span class="badge {status_badge_class}">{d['status']}</span>
                    </div>
                    <div style="font-size: 0.84rem; color: #57534E; margin-top: 0.35rem; line-height: 1.5;">
                        <b>Subject:</b> {d['subject']} &middot; <b>Submitted by:</b> {d['author']} &middot; {d['time_ago']}<br>
                        {d['replies']} peer responses &middot; {d['upvotes']} validations
                    </div>
                </div>
            """, unsafe_allow_html=True)
        with col_act:
            st.write("")
            if st.button("Submit Solution (+25 Points)", key=f"ans_{d['id']}", width="stretch"):
                st.session_state.doubts_df.loc[
                    st.session_state.doubts_df["id"] == d["id"], "replies"
                ] += 1
                st.session_state.doubts_df.loc[
                    st.session_state.doubts_df["id"] == d["id"], "status"
                ] = "Solved"
                st.toast("Solution submitted. 25 academic points awarded.")
                st.rerun()
