import streamlit as st
import pdfplumber
import plotly.graph_objects as go

# ----- Job Role Skills Database -----
job_skills = {
    "Software Engineer": ["Python", "Java", "Git", "OOP", "Databases"],
    "Machine Learning Engineer": ["Python", "TensorFlow", "ML", "Statistics", "SQL"],
    "Data Analyst": ["SQL", "Excel", "Python", "Tableau", "Statistics"],
    "UI Developer": ["HTML", "CSS", "JavaScript", "React", "UI/UX"],
    "AI Research Engineer": ["Python", "Deep Learning", "NLP", "Research", "Mathematics"]
}

# ----- Extract text from PDF -----
def extract_resume_text(uploaded_file):
    text = ""
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + " "
    return text

# ----- Extract skills -----
def extract_skills(resume_text):
    skills_found = []
    for role, skills in job_skills.items():
        for skill in skills:
            if skill.lower() in resume_text.lower():
                skills_found.append(skill)
    return list(set(skills_found))

# ----- Compute readiness -----
def compute_scores(resume_skills):
    scores = {}
    for role, skills in job_skills.items():
        matched = set(resume_skills).intersection(set(skills))
        score = (len(matched) / len(skills)) * 100
        scores[role] = {"score": round(score, 2), "missing": list(set(skills) - matched)}
    return scores

# ----- Visualization -----
def plot_radar(scores):
    roles = list(scores.keys())
    values = [scores[r]["score"] for r in roles]
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=roles,
        fill='toself',
        name='Readiness'
    ))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0,100])))
    return fig

# ----- Streamlit UI -----
st.title("📄 Resume-to-Career Insights")

uploaded_file = st.file_uploader("Upload your Resume (PDF)", type="pdf")
if uploaded_file:
    resume_text = extract_resume_text(uploaded_file)
    resume_skills = extract_skills(resume_text)
    
    st.subheader("✅ Extracted Skills")
    st.write(resume_skills)
    
    scores = compute_scores(resume_skills)
    
    st.subheader("📊 Career Progress")
    for role, data in scores.items():
        st.write(f"{role}: {data['score']}%")
        st.progress(int(data['score']))
    
    st.subheader("🕸 Radar Chart")
    st.plotly_chart(plot_radar(scores))
    
    st.subheader("❌ Skill Gaps")
    for role, data in scores.items():
        st.write(f"**{role}** missing skills → {data['missing']}")
