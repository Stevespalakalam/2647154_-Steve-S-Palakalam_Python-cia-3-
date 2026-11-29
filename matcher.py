"""
matcher.py
Smart Peer Matching Engine for LearnLink.
Computes multi-criteria compatibility scores between learners using TF-IDF,
cosine similarity, campus proximity, and Christite Karma metrics.
Optimized with pure Python vector space calculations (zero heavy dependencies).
"""

import math
from collections import Counter
import pandas as pd
import numpy as np


def _tokenize(text: str):
    """Tokenizes text into cleaned lowercase skill tokens."""
    if not text:
        return []
    # Split by comma or whitespace, strip punctuation
    raw = text.replace(",", " ").replace("&", " ").replace("/", " ")
    return [w.strip().lower() for w in raw.split() if len(w.strip()) > 1]


def compute_tfidf_cossim(query_str: str, doc_strings: list):
    """
    Computes TF-IDF vector cosine similarity between query and candidate documents.
    Pure Python implementation: zero external C-dependencies, highly optimized.
    """
    all_docs = [query_str] + list(doc_strings)
    tokenized = [_tokenize(d) for d in all_docs]
    n_docs = len(tokenized)

    # Calculate document frequencies
    dfs = Counter()
    for tokens in tokenized:
        for term in set(tokens):
            dfs[term] += 1

    # Smooth IDF calculation
    idfs = {term: math.log((1 + n_docs) / (1 + df)) + 1.0 for term, df in dfs.items()}

    # Compute normalized TF-IDF vectors
    vectors = []
    for tokens in tokenized:
        if not tokens:
            vectors.append({})
            continue
        tfs = Counter(tokens)
        vec = {term: (tfs[term] / len(tokens)) * idfs[term] for term in tfs}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1e-9
        vectors.append({t: v / norm for t, v in vec.items()})

    q_vec = vectors[0]
    sims = []
    for d_vec in vectors[1:]:
        dot = sum(q_vec[t] * d_vec.get(t, 0.0) for t in q_vec)
        sims.append(max(0.0, min(1.0, dot)))

    return sims


class LearnLinkMatcher:
    def __init__(self, students_df: pd.DataFrame):
        self.df = students_df.copy()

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
        doc_offers = candidates["skills_offered"].tolist()
        try:
            need_sims = compute_tfidf_cossim(target_needs or "", doc_offers)
        except Exception:
            need_sims = [0.0] * len(candidates)

        # 2. Mutual Exchange Bonus (What I offer vs What Candidate needs)
        if target_offers:
            doc_needs = candidates["skills_needed"].tolist()
            try:
                mutual_sims = compute_tfidf_cossim(target_offers, doc_needs)
            except Exception:
                mutual_sims = [0.0] * len(candidates)
        else:
            mutual_sims = [0.0] * len(candidates)

        results = []
        for idx, (_, row) in enumerate(candidates.iterrows()):
            skill_score = (need_sims[idx] * 0.70) + (mutual_sims[idx] * 0.30)
            
            # Campus proximity bonus (same campus gets 1.0, otherwise 0.45)
            campus_score = 1.0 if row["campus"] == target_campus else 0.45
            
            # Department synergy (same department gets 1.0, otherwise 0.75)
            dept_score = 1.0 if target_dept and row["department"] == target_dept else 0.75
            
            # Karma / Credibility normalization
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
