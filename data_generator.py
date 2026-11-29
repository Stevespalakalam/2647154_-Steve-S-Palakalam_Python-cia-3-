"""
data_generator.py
Synthesizes realistic academic, peer-learning, and study pod datasets
tailored specifically to the CHRIST (Deemed to be University) ecosystem.
"""

import pandas as pd
import numpy as np
import random

# Set seed for reproducible synthetic data
random.seed(42)
np.random.seed(42)

CAMPUSES = [
    "Central Campus (Hosur Road)",
    "Bannerghatta Road (BGR) Campus",
    "Kengeri Campus",
    "Yeshwanthpur Campus",
    "Delhi NCR Campus",
    "Pune Lavasa Campus"
]

DEPARTMENTS = {
    "Computer Science": ["BCA", "BSc Data Science", "MSc Data Science", "MCA"],
    "Engineering & Technology": ["B.Tech CSE", "B.Tech AI & ML", "B.Tech ECE"],
    "School of Business & Management": ["BBA Honours", "BBA Decision Science", "MBA Finance", "MBA Business Analytics"],
    "Commerce & Accountancy": ["B.Com Honours", "B.Com International Finance", "M.Com"],
    "Sciences (Math & Stats)": ["BSc Mathematics", "BSc Statistics & Data Analytics"],
    "Arts & Humanities": ["BA Media Studies", "BSc Psychology"]
}

SKILLS_POOL = [
    "Python Programming", "Data Structures & Algorithms", "Machine Learning", 
    "SQL & Database Systems", "Power BI & Tableau", "Web Development (React/Node)",
    "Financial Modeling & Excel", "Statistics & Probability", "Econometrics & R",
    "Deep Learning & NLP", "Corporate Finance", "Research Paper Writing",
    "Computer Networks", "Cybersecurity Basics", "Cloud Computing (AWS/GCP)",
    "Accounting & GST", "Business Strategy & Case Analysis", "Linear Algebra & Calculus"
]

STUDY_SPOTS = {
    "Central Campus (Hosur Road)": [
        "Central Library - 3rd Floor Quiet Zone",
        "Knowledge Centre (Block II) - Discussion Pod A",
        "Birds Park Gazebo Pod 2",
        "Audi Block - 4th Floor Study Lounge",
        "Ivy Hall Open Tables"
    ],
    "Bannerghatta Road (BGR) Campus": [
        "BGR Library - Discussion Room 1",
        "Block A - 5th Floor Innovation Deck",
        "Canteen Terrace Study Pod"
    ],
    "Kengeri Campus": [
        "Engineering Block - Research & Incubation Pod",
        "Kengeri Central Library Reading Room",
        "Faculty of Engineering Open Atrium"
    ],
    "Yeshwanthpur Campus": [
        "Block 1 - Learning Resource Centre",
        "Level 3 Peer Collaboration Hub"
    ],
    "Delhi NCR Campus": [
        "Academic Block Library - Pod 3",
        "Amphitheatre Side Study Nook"
    ],
    "Pune Lavasa Campus": [
        "Analytics Hub - Room 204",
        "Valley View Quiet Study Deck"
    ]
}

NAMES = [
    ("Aarav", "Sharma"), ("Ananya", "Iyer"), ("Rohan", "Nair"), ("Diya", "Menon"),
    ("Kavya", "Patel"), ("Aditya", "Rao"), ("Sneha", "Kulkarni"), ("Varun", "Pillai"),
    ("Meera", "Sen"), ("Arjun", "Reddy"), ("Pooja", "Hegde"), ("Gautam", "Verma"),
    ("Ishaan", "Bhat"), ("Rhea", "Deshmukh"), ("Tanvi", "Shetty"), ("Nikhil", "Chopra"),
    ("Zoya", "Khan"), ("Kunal", "Mukherjee"), ("Tara", "Banerjee"), ("Siddharth", "Joshi"),
    ("Amrita", "Kurian"), ("Farhan", "Akhtar"), ("Divya", "Srinivasan"), ("Ayush", "Mishra"),
    ("Preeti", "Bhandari"), ("Harsh", "Singhania"), ("Neha", "Nambiar"), ("Rahul", "Dravid"),
    ("Swati", "Kapoor"), ("Vikram", "Mehta"), ("Shreya", "Ghosal"), ("Manish", "Pandey"),
    ("Deepika", "Prabhu"), ("Abhinav", "Gupta"), ("Kiran", "Babu"), ("Pallavi", "Jain"),
    ("Dev", "Thakur"), ("Ritika", "Chawla"), ("Pranav", "Nambisan"), ("Natasha", "Varghese")
]


def generate_christ_students(num_students=120):
    """Generates synthetic student profiles with skills, CIA marks, and Christite Karma."""
    students = []
    
    for i in range(num_students):
        fname, lname = random.choice(NAMES)
        # Ensure unique student ID starting with typical Christ Reg No format (e.g., 2341xxx, 2441xxx)
        batch = random.choice([23, 24])
        reg_no = int(f"{batch}4{1000 + i}")
        
        campus = random.choice(CAMPUSES)
        dept = random.choice(list(DEPARTMENTS.keys()))
        course = random.choice(DEPARTMENTS[dept])
        term = f"Trimester {random.choice([1, 2, 3, 4, 5, 6])}" if "MBA" in course or "Data Science" in course else f"Semester {random.choice([1, 2, 3, 4, 5, 6])}"
        
        # Sample skills offered (can teach/mentor) and skills needed (want to learn)
        offered_k = random.randint(2, 4)
        needed_k = random.randint(2, 4)
        
        skills_can_teach = random.sample(SKILLS_POOL, offered_k)
        # Pick skills needed that are distinct from teach skills
        remaining_skills = [s for s in SKILLS_POOL if s not in skills_can_teach]
        skills_want_to_learn = random.sample(remaining_skills, needed_k)
        
        # Collaborative learning metrics
        peer_study_hours_week = round(random.uniform(2.0, 18.0), 1)
        attendance_pct = round(random.uniform(75.0, 99.0), 1)
        
        # Simulated CIA scores: Strong positive correlation with peer study hours
        boost = (peer_study_hours_week / 18.0) * 4.0
        noise = random.uniform(-1.5, 2.0)
        
        cia1 = min(20.0, max(8.0, round(12.0 + boost + noise, 1)))
        cia2 = min(25.0, max(10.0, round(15.0 + (boost * 1.25) + noise, 1)))
        cia3 = min(20.0, max(9.0, round(13.0 + boost + noise + random.uniform(0.5, 1.5), 1)))
        
        total_cia_pct = round(((cia1 + cia2 + cia3) / 65.0) * 100, 1)
        
        # Peer rating & Karma
        karma_points = int(50 + (peer_study_hours_week * 18) + random.randint(10, 120))
        rating = round(min(5.0, max(3.5, 3.8 + (karma_points / 500) + random.uniform(-0.3, 0.3))), 2)
        
        preferred_spot = random.choice(STUDY_SPOTS[campus])
        availability = random.choice([
            "Mon & Wed (4:30 PM - 6:30 PM)",
            "Tue & Thu (4:00 PM - 6:00 PM)",
            "Friday Evenings (3:30 PM - 6:00 PM)",
            "Saturday Mornings (9:30 AM - 1:00 PM)",
            "Free Hour Slots & Evenings"
        ])

        students.append({
            "reg_no": reg_no,
            "name": f"{fname} {lname}",
            "email": f"{fname.lower()}.{lname.lower()}{reg_no % 100}@res.christuniversity.in",
            "campus": campus,
            "department": dept,
            "course": course,
            "term": term,
            "skills_offered": ", ".join(skills_can_teach),
            "skills_needed": ", ".join(skills_want_to_learn),
            "skills_offered_list": skills_can_teach,
            "skills_needed_list": skills_want_to_learn,
            "study_hours_week": peer_study_hours_week,
            "attendance_pct": attendance_pct,
            "cia1_score": cia1,
            "cia2_score": cia2,
            "cia3_score": cia3,
            "total_cia_pct": total_cia_pct,
            "karma_points": karma_points,
            "peer_rating": rating,
            "preferred_spot": preferred_spot,
            "availability": availability
        })
        
    return pd.DataFrame(students)


def generate_study_pods(students_df):
    """Generates real-time active study pods across Christ University campuses."""
    topics = [
        ("Python & Pandas for CIA 3 Lab Exam", "Python Programming", "Central Campus (Hosur Road)", "Central Library - 3rd Floor Quiet Zone"),
        ("Data Structures: Trees & Graphs Marathon", "Data Structures & Algorithms", "Kengeri Campus", "Engineering Block - Research & Incubation Pod"),
        ("Corporate Valuation & DCF Modeling Circle", "Financial Modeling & Excel", "Bannerghatta Road (BGR) Campus", "BGR Library - Discussion Room 1"),
        ("Machine Learning: Loss Functions & Backprop", "Machine Learning", "Central Campus (Hosur Road)", "Knowledge Centre (Block II) - Discussion Pod A"),
        ("SQL Window Functions & CTE Problem Solving", "SQL & Database Systems", "Yeshwanthpur Campus", "Block 1 - Learning Resource Centre"),
        ("Econometrics & Time Series Analysis Hub", "Econometrics & R", "Pune Lavasa Campus", "Analytics Hub - Room 204"),
        ("Linear Algebra & Eigenvectors Crash Review", "Linear Algebra & Calculus", "Central Campus (Hosur Road)", "Audi Block - 4th Floor Study Lounge"),
        ("Deep Learning / PyTorch Project Collaboration", "Deep Learning & NLP", "Delhi NCR Campus", "Academic Block Library - Pod 3"),
        ("Research Paper Formatting & APA Citation Pod", "Research Paper Writing", "Bannerghatta Road (BGR) Campus", "Block A - 5th Floor Innovation Deck"),
        ("Tableau & Power BI Interactive Dashboarding", "Power BI & Tableau", "Central Campus (Hosur Road)", "Ivy Hall Open Tables"),
        ("Full-Stack React & FastAPI Hackathon Prep", "Web Development (React/Node)", "Kengeri Campus", "Faculty of Engineering Open Atrium"),
        ("Business Statistics & Hypothesis Testing", "Statistics & Probability", "Central Campus (Hosur Road)", "Birds Park Gazebo Pod 2")
    ]
    
    pods = []
    for idx, (title, subject, campus, venue) in enumerate(topics):
        host = students_df[students_df["campus"] == campus].iloc[idx % len(students_df[students_df["campus"] == campus])]
        max_m = random.choice([4, 5, 6, 8])
        curr_m = random.randint(2, max_m)
        status = "Live Now" if idx < 3 else ("Almost Full" if curr_m >= max_m - 1 else "Open")
        meeting_time = random.choice([
            "Today, 4:30 PM - 6:00 PM",
            "Today, 5:00 PM - 7:00 PM",
            "Tomorrow, 3:45 PM - 5:30 PM",
            "Saturday, 10:00 AM - 12:30 PM",
            "Every Free Hour (Daily)"
        ])
        
        pods.append({
            "pod_id": f"POD-CHR-{101 + idx}",
            "title": title,
            "subject": subject,
            "campus": campus,
            "venue": venue,
            "host_name": host["name"],
            "host_reg": host["reg_no"],
            "host_course": host["course"],
            "current_members": curr_m,
            "max_members": max_m,
            "meeting_time": meeting_time,
            "status": status,
            "tags": f"#{subject.split()[0]} #CIA3 #PeerPrep"
        })
        
    return pd.DataFrame(pods)


def generate_peer_resources():
    """Generates repository of peer-shared notes, code templates, and past question analysis."""
    resources = [
        {"id": "RES-01", "title": "Streamlit & Plotly CIA 3 Quick Cheatsheet", "subject": "Python Programming", "author": "Arjun Reddy (MSc DS)", "campus": "Central Campus", "format": "PDF / Code", "downloads": 342, "upvotes": 89, "rating": 4.9},
        {"id": "RES-02", "title": "Binary Search Trees & Heap Operations Hand-drawn Notes", "subject": "Data Structures & Algorithms", "author": "Ananya Iyer (B.Tech CSE)", "campus": "Kengeri Campus", "format": "PDF", "downloads": 290, "upvotes": 76, "rating": 4.8},
        {"id": "RES-03", "title": "CHRIST CIA 1 & 2 Past Solved Papers (2022-2024)", "subject": "Financial Modeling & Excel", "author": "Rohan Nair (BBA Fin)", "campus": "BGR Campus", "format": "ZIP / Excel", "downloads": 415, "upvotes": 112, "rating": 5.0},
        {"id": "RES-04", "title": "Supervised Learning Algorithms: Math Derivations & Code", "subject": "Machine Learning", "author": "Diya Menon (BSc DS)", "campus": "Central Campus", "format": "Jupyter Notebook", "downloads": 520, "upvotes": 145, "rating": 4.95},
        {"id": "RES-05", "title": "Complex SQL Joins, Indexing & Subqueries Guide", "subject": "SQL & Database Systems", "author": "Varun Pillai (MCA)", "campus": "Central Campus", "format": "PDF / SQL Script", "downloads": 210, "upvotes": 58, "rating": 4.7},
        {"id": "RES-06", "title": "Time Series ARIMA & GARCH Models in R", "subject": "Econometrics & R", "author": "Meera Sen (MSc Stats)", "campus": "Pune Lavasa", "format": "R Markdown", "downloads": 180, "upvotes": 49, "rating": 4.65},
        {"id": "RES-07", "title": "Hypothesis Testing (Z, T, Chi-Sq, ANOVA) Formula Cards", "subject": "Statistics & Probability", "author": "Sneha Kulkarni (BSc Math)", "campus": "Central Campus", "format": "PDF Flashcards", "downloads": 380, "upvotes": 98, "rating": 4.85},
        {"id": "RES-08", "title": "Research Methodology: How to Structure a Scopus Paper", "subject": "Research Paper Writing", "author": "Gautam Verma (PhD Scholar)", "campus": "Delhi NCR", "format": "Docx Template", "downloads": 265, "upvotes": 72, "rating": 4.75}
    ]
    return pd.DataFrame(resources)


def generate_doubt_threads():
    """Generates interactive doubt discussion threads."""
    doubts = [
        {"id": "Q-201", "title": "How to handle session state updates dynamically across tabs in Streamlit?", "subject": "Python Programming", "author": "Kavya Patel (BCA Trim 2)", "replies": 5, "upvotes": 14, "status": "Solved", "time_ago": "2 hours ago"},
        {"id": "Q-202", "title": "What is the key intuition behind Dijkstra vs Bellman-Ford for negative cycle detection?", "subject": "Data Structures & Algorithms", "author": "Nikhil Chopra (B.Tech CSE)", "replies": 8, "upvotes": 21, "status": "Solved", "time_ago": "4 hours ago"},
        {"id": "Q-203", "title": "How to calculate WACC when market value of debt is not explicitly given?", "subject": "Corporate Finance", "author": "Tanvi Shetty (MBA)", "replies": 3, "upvotes": 9, "status": "Open", "time_ago": "5 hours ago"},
        {"id": "Q-204", "title": "Difference between L1 and L2 regularization weight penalization in Ridge vs Lasso?", "subject": "Machine Learning", "author": "Ayush Mishra (MSc DS)", "replies": 11, "upvotes": 32, "status": "Solved", "time_ago": "1 day ago"},
        {"id": "Q-205", "title": "Can anyone clarify the syllabus weightage for Unit 4 in CIA 3?", "subject": "Econometrics & R", "author": "Zoya Khan (BSc Eco)", "replies": 4, "upvotes": 7, "status": "Open", "time_ago": "1 day ago"}
    ]
    return pd.DataFrame(doubts)


if __name__ == "__main__":
    df_st = generate_christ_students(120)
    print(f"Generated {len(df_st)} students.")
    df_pods = generate_study_pods(df_st)
    print(f"Generated {len(df_pods)} study pods.")
