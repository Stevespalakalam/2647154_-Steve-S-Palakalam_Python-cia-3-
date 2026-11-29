# LearnLink ✦ CHRIST (Deemed to be University)
## Smart Real-Time Academic Peer Connection & Collaboration Dashboard

**Domain:** *LearnLink – Connecting Learners with One Another*  
**Course:** Python Lab – Trimester 2 (CIA 3 Evaluation)  
**Institution:** CHRIST (Deemed to be University), Bengaluru, India  
**Framework:** Python 3.11 + Streamlit + Starlette (ASGI Serverless) + Plotly + Scikit-Learn + Pandas  

---

## 📌 Project Overview & Objective

In CHRIST University's trimester academic structure, continuous internal assessments (**CIA 1, CIA 2 / Mid-Sem, CIA 3, and End Sem Exams**) require intensive collaborative preparation. Students across diverse deaneries and campuses often encounter difficulty finding study partners or peer mentors in tough subjects (*e.g., Python Programming, Data Structures, Financial Modeling, Econometrics*).

**LearnLink** is an innovative real-time smart dashboard designed to solve this problem. It bridges the academic divide across CHRIST University's campuses (Central, BGR, Kengeri, Yeshwanthpur, Pune Lavasa, and Delhi NCR) by:
1. Intelligently matching students using **TF-IDF vector cosine similarity** based on skills offered ("I can teach") and skills sought ("I want to learn").
2. Organizing physical and virtual **Campus Study Pods** in designated library discussion rooms and learning spaces.
3. Providing **empirical academic impact analytics** that correlate collaborative peer study hours with CIA grade progression.
4. Curating a peer-driven **Resource Vault** and gamified **Doubt Forum** powered by *Christite Karma points*.

---

## 🌐 Production Deployment Options

This repository features a **Dual-Engine Architecture** that supports both Serverless hosting (Vercel) and Dedicated Streamlit hosting (Streamlit Cloud):

### 1. Vercel Production Hosting (Serverless ASGI)
- Configured via [`vercel.json`](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/vercel.json) and [`api/index.py`](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/api/index.py).
- Resolves the `[PYTHON_ENTRYPOINT_NOT_FOUND]` error by exposing a production-grade Starlette ASGI `app` callable.
- Automatically builds on Vercel with zero errors.

### 2. Streamlit Community Cloud (Free Dedicated Streamlit Hosting)
1. Navigate to [share.streamlit.io](https://share.streamlit.io/).
2. Click **New app** and select repository `Stevespalakalam/2647154_-Steve-S-Palakalam_Python-cia-3-`.
3. Set the Main file path to `app.py` and click **Deploy**.
4. Provides full persistent WebSocket support and real-time state management.

### 3. Local Execution
```powershell
python -m streamlit run app.py
```
Access at `http://localhost:8501`.

---

## 🛠️ File Structure

- [app.py](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/app.py): The main multi-page Streamlit application orchestrating all 6 dashboard modules and exporting top-level `app` for Vercel.
- [api/index.py](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/api/index.py): Vercel production serverless entrypoint exporting `app` (Starlette ASGI).
- [vercel.json](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/vercel.json): Vercel build and routing configuration.
- [data_generator.py](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/data_generator.py): Realistic synthetic data generator modeling CHRIST students, departments, deaneries, campuses, CIA scores, and campus study spots.
- [matcher.py](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/matcher.py): Scikit-learn TF-IDF Vectorizer and Cosine Similarity engine for multi-attribute peer compatibility matching.
- [styles.py](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/styles.py): Refined editorial CSS palette (warm beige, white, cream, and bronze).
- [requirements.txt](file:///c:/Users/steve/OneDrive/Desktop/Christ%20University/Trim%202/Python/Labs/CIA%203/requirements.txt): Environment dependencies.
