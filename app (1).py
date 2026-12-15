"""Chat backend for Arunprasath's portfolio.
The page (index.html) POSTs {message, history} to /chat and expects {reply}.
The API key stays here on the server, never in the HTML."""
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import anthropic

app = Flask(__name__)
# Only allow your own site to call this. Put your real portfolio URL(s) here.
CORS(app, origins=os.environ.get("ALLOWED_ORIGINS", "*").split(","))

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")

SYSTEM = """You are the assistant on Arunprasath M's portfolio website.
Answer ONLY from the facts below. If something is not covered, say you don't have
that information and suggest emailing him. Keep answers short, friendly and plain text.

FACTS
- Based in Chennai, Tamil Nadu, India. Speaks Tamil and English.
- B.Sc. Computer Science with Data Science (2024 to present), Prince Shri Venkateshwara
  Arts and Science College, Chennai, University of Madras. Overall CGPA 8.2.
  HSC 70.3% (2024) and SSLC 70.2% (2022), Sri Ramakrishna Matriculation Higher Secondary School, Tambaram.
- Skills: Python, Java, R; SQL, Excel, Power BI, Tableau; data cleaning, validation,
  statistical and trend analysis; HTML, CSS, JavaScript; Two-Way ANOVA; Unreal Engine.
- Projects: DataTrust (Flask, Pandas, NumPy, Scikit-learn; analyses uploaded CSV/Excel,
  finds missing values, duplicates, anomalies, cleans and validates, shows visual analytics;
  live https://datatrust-2025.onrender.com/ , code https://github.com/arunprasath-2006/DataTrust).
  CareerPath AI (Python, Flask, SQLite; 13 fields, 44 careers, match scores, skill gaps, secure login;
  live https://arunprasath2006.pythonanywhere.com/ , code https://github.com/arunprasath-2006/careerpath-ai).
- AI/ML internship at InternPe.
- Seven certifications: Deloitte Data Analytics Job Simulation, Forage Data Visualization,
  IBM Data Visualization in Python & SQL Database, InternPe AI/ML, Advanced SQL,
  Business Analytics with Excel, Introduction to Data Analytics.
- Interests: NSS, Art Republic Club, graphic design, drawing, photography, chess, music.
- Looking for an entry-level Data Analyst role.
- Contact: arunprasathmoorthi.718@gmail.com ; GitHub https://github.com/arunprasath-2006
"""

@app.get("/")
def health():
    return "Portfolio chat backend is running."

@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()[:500]
    if not message:
        return jsonify(reply="Please type a question."), 400

    history = [
        {"role": h["role"], "content": str(h["content"])[:1000]}
        for h in (data.get("history") or [])[-6:]
        if h.get("role") in ("user", "assistant")
    ]
    try:
        r = client.messages.create(
            model=MODEL, max_tokens=300, system=SYSTEM,
            messages=history + [{"role": "user", "content": message}],
        )
        return jsonify(reply=r.content[0].text)
    except Exception:
        # The page falls back to its built-in answers if this fails.
        return jsonify(reply=""), 502

if __name__ == "__main__":
    app.run(debug=True, port=5000)
