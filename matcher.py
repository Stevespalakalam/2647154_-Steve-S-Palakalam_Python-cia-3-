"""
matcher.py
Smart Peer Matching Engine for LearnLink.
Computes multi-criteria compatibility scores between learners using TF-IDF,
cosine similarity, campus proximity, and Christite Karma metrics.
"""

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class LearnLinkMatcher:
    def __init__(self, students_df: pd.DataFrame):
        self.df = students_df.copy()
        self.vectorizer = TfidfVectorizer(token_pattern=r"(?u)\b[\w\s-]+\b")

    def find_matches(self, target_reg_no=None, target_needs=None, target_offers=None, 
                     target_campus=None, top_k=5, campus_filter=None):
        """
        Finds the most compatible peer learners.
        Can match either for an existing registered student or a custom learner query.
        """
        if target_reg_no is not None:
            student_row = self.df[self.df["reg_no"] == target_reg_no]
            if student_row.empty:
                return []
            s = student_row.iloc[0]
            target_needs = s["skills_needed"]
            target_offers = s["skills_offered"]
            target_campus = s["campus"]
            target_dept = s["department"]
            exclude_reg = target_reg_no
        else:
            target_dept = None
            exclude_reg = None

        candidates = self.df.copy()
        if exclude_reg is not None:
            candidates = candidates[candidates["reg_no"] != exclude_reg].copy()

        if campus_filter and campus_filter != "All Campuses":
            candidates = candidates[candidates["campus"] == campus_filter].copy()

        if candidates.empty:
            return []

        # 1. Skill Complementarity Score (What I need vs What Candidate offers)
        # We compute TF-IDF cosine similarity between target_needs and candidates' skills_offered
        corpus = [target_needs] + candidates["skills_offered"].tolist()
        try:
            tfidf_matrix = self.vectorizer.fit_transform(corpus)
            need_sims = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
        except Exception:
            need_sims = np.zeros(len(candidates))

        # 2. Mutual Exchange Bonus (What I offer vs What Candidate needs)
        if target_offers:
            corpus_mutual = [target_offers] + candidates["skills_needed"].tolist()
            try:
                tfidf_mutual = self.vectorizer.fit_transform(corpus_mutual)
                mutual_sims = cosine_similarity(tfidf_mutual[0:1], tfidf_mutual[1:]).flatten()
            except Exception:
                mutual_sims = np.zeros(len(candidates))
        else:
            mutual_sims = np.zeros(len(candidates))

        results = []
        for idx, (_, row) in enumerate(candidates.iterrows()):
            skill_score = (need_sims[idx] * 0.70) + (mutual_sims[idx] * 0.30)
            
            # Campus proximity bonus (same campus gets 1.0, otherwise 0.4 for virtual/cross-campus)
            campus_score = 1.0 if row["campus"] == target_campus else 0.45
            
            # Department synergy (same department gets 1.0, otherwise 0.7)
            dept_score = 1.0 if target_dept and row["department"] == target_dept else 0.75
            
            # Karma / Credibility normalization (score out of 1.0 based on rating)
            karma_score = min(1.0, (row["peer_rating"] - 3.0) / 2.0)
            
            # Weighted Overall Compatibility Score (0 - 100%)
            final_score = (
                (skill_score * 0.55) +
                (campus_score * 0.20) +
                (dept_score * 0.15) +
                (karma_score * 0.10)
            ) * 100

            # Find matching skill overlaps
            matched_skills = []
            target_need_tokens = [t.strip().lower() for t in (target_needs or "").split(",") if t.strip()]
            candidate_offer_tokens = [t.strip() for t in row["skills_offered"].split(",") if t.strip()]
            for c_skill in candidate_offer_tokens:
                if any(t in c_skill.lower() for t in target_need_tokens):
                    matched_skills.append(c_skill)

            results.append({
                "reg_no": row["reg_no"],
                "name": row["name"],
                "email": row["email"],
                "campus": row["campus"],
                "department": row["department"],
                "course": row["course"],
                "term": row["term"],
                "skills_offered": row["skills_offered"],
                "skills_needed": row["skills_needed"],
                "matched_skills": matched_skills,
                "compatibility_score": round(max(35.0, min(99.0, final_score)), 1),
                "karma_points": row["karma_points"],
                "peer_rating": row["peer_rating"],
                "study_hours_week": row["study_hours_week"],
                "preferred_spot": row["preferred_spot"],
                "availability": row["availability"]
            })

        # Sort by compatibility score descending
        results = sorted(results, key=lambda x: x["compatibility_score"], reverse=True)
        return results[:top_k]
