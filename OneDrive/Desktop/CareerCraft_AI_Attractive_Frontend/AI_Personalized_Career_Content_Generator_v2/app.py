import os
import streamlit as st
from dotenv import load_dotenv
from career_engine import CareerEngine
from database import init_db, save_profile, list_profiles, load_profile
from exporters import make_pdf

load_dotenv()
st.set_page_config(page_title="CareerCraft AI", page_icon="✦", layout="wide", initial_sidebar_state="expanded")
init_db()

# ---------- Visual system ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --ink:#172033; --muted:#718096; --violet:#6757e8; --violet2:#8b5cf6; --line:#e9eaf2; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:linear-gradient(180deg,#f7f7ff 0%,#fbfcff 38%,#f7f9fc 100%); color:var(--ink); }
.block-container { max-width:1280px; padding-top:1.5rem; padding-bottom:3rem; }
[data-testid="stSidebar"] { background:#11172b; border-right:1px solid #252d48; }
[data-testid="stSidebar"] * { color:#edf0ff !important; }
[data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea, [data-testid="stSidebar"] [data-baseweb="select"] { background:#202944 !important; }
[data-testid="stSidebar"] hr { border-color:#303a59; }
.hero { position:relative; overflow:hidden; border-radius:26px; padding:34px 38px; color:white;
 background:radial-gradient(circle at 88% 20%,rgba(255,255,255,.22),transparent 24%),linear-gradient(120deg,#171d3a 0%,#4438a8 58%,#7658e8 100%);
 box-shadow:0 18px 45px rgba(64,55,150,.18); margin-bottom:26px; }
.hero:after { content:'✦'; position:absolute; right:8%; top:-42px; font-size:210px; color:rgba(255,255,255,.08); }
.hero-kicker { font-size:12px; letter-spacing:2px; text-transform:uppercase; color:#d9d7ff; font-weight:700; }
.hero h1 { font-family:'Manrope',sans-serif; font-size:38px; line-height:1.15; margin:10px 0 8px; color:white; font-weight:800; }
.hero p { color:#e8e8ff; font-size:15px; max-width:680px; margin:0; }
.hero-pill { display:inline-block; margin-top:20px; padding:7px 12px; border:1px solid rgba(255,255,255,.25); border-radius:30px; background:rgba(255,255,255,.1); font-size:12px; }
.section-title { font-family:'Manrope',sans-serif; font-size:22px; font-weight:800; color:#1c2540; margin:8px 0 4px; }
.section-sub { color:#778198; font-size:13px; margin-bottom:18px; }
.panel { background:white; border:1px solid var(--line); border-radius:18px; padding:20px 22px; box-shadow:0 7px 24px rgba(28,39,75,.045); margin-bottom:14px; }
.mini-label { color:#7b8197; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; font-weight:700; }
.metric-card { background:white; border:1px solid var(--line); border-radius:17px; padding:18px 20px; box-shadow:0 7px 22px rgba(28,39,75,.04); min-height:112px; }
.metric-value { font-family:'Manrope'; font-size:26px; font-weight:800; color:#262c4a; margin-top:6px; }
.metric-caption { color:#8490a5; font-size:12px; margin-top:2px; }
.badge { display:inline-block; padding:5px 10px; border-radius:30px; font-size:11px; font-weight:700; background:#f0edff; color:#604bd0; }
div.stButton > button, div.stFormSubmitButton > button { border-radius:12px; font-weight:700; min-height:44px; }
div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] { background:linear-gradient(110deg,#6254df,#8b5cf6); border:0; }
div[data-testid="stTextInput"] input, div[data-testid="stTextArea"] textarea { border-radius:10px; border-color:#dfe3ef; background:#fcfcff; }
div[data-testid="stTabs"] button { font-weight:700; }
div[data-testid="stExpander"] { border:1px solid #e8eaf3; border-radius:13px; background:white; }
div[data-testid="stMetric"] { background:white; border:1px solid var(--line); padding:15px; border-radius:14px; }
div[data-testid="stAlert"] { border-radius:12px; }
.footer { color:#9aa3b5; font-size:11px; text-align:center; margin-top:34px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="hero-kicker">Your future, designed with intelligence</div>
  <h1>Build a career that<br>stands out.</h1>
  <p>Turn your skills, interests and ambitions into a clear career direction — with a personalized roadmap, interview preparation and resume-ready content.</p>
  <span class="hero-pill">✦ AI-powered career companion &nbsp; · &nbsp; Student-friendly &nbsp; · &nbsp; Actionable insights</span>
</div>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## ✦ CareerCraft")
    st.caption("PERSONAL CAREER STUDIO")
    st.divider()
    st.markdown("### ⚙️ AI settings")
    provider = st.radio("Generation engine", ["Ollama (local, no API key)", "Gemini (API key)"], label_visibility="collapsed")
    if provider.startswith("Ollama"):
        st.caption("Runs locally on your computer.")
        ollama_url = st.text_input("Ollama server", value="http://localhost:11434")
        ollama_model = st.text_input("Model name", value="llama3.2")
        api_key, model = "", ollama_model
    else:
        api_key = st.text_input("Gemini API key", type="password", value=os.getenv("GEMINI_API_KEY", ""))
        model = st.selectbox("Gemini model", ["gemini-2.5-flash", "gemini-2.0-flash"])
        ollama_url = ""
    st.divider()
    st.markdown("### 🗂️ Your saved profiles")
    saved = list_profiles()
    selected = st.selectbox("Choose a profile", ["＋ Create new profile"] + [f'{x["id"]} · {x["name"]} · {x["goal"]}' for x in saved])
    loaded = None
    if selected != "＋ Create new profile":
        pid = int(selected.split(" · ")[0])
        loaded = load_profile(pid)
        if loaded:
            loaded_result = loaded.pop("_saved_result", None)
            st.session_state["career_result"] = loaded_result
            st.session_state["career_profile"] = loaded
    st.markdown("---")
    st.caption("Designed to help you take the next step with confidence.")

engine = CareerEngine(provider=provider, api_key=api_key, model=model,
                      ollama_url=ollama_url if provider.startswith("Ollama") else "")

# ---------- Profile form ----------
default = loaded or {}
st.markdown('<div class="section-title">01 — Tell us about yourself</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">A few details help us create career guidance that reflects your real experience.</div>', unsafe_allow_html=True)

with st.form("profile_form"):
    st.markdown('<div class="mini-label">Your profile</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        name = st.text_input("Full name *", value=default.get("name", ""), placeholder="e.g. Alex Johnson")
        education = st.text_input("Course / degree and year", value=default.get("education", ""), placeholder="e.g. B.E. Artificial Intelligence, 3rd year")
        institution = st.text_input("College / institution", value=default.get("institution", ""), placeholder="Your college (optional)")
        goal = st.text_input("Target career role *", value=default.get("goal", "AI Engineer"), placeholder="e.g. AI Engineer")
    with c2:
        interests = st.text_input("Career interests", value=default.get("interests", "Artificial Intelligence, Machine Learning"), placeholder="AI, web development, data science...")
        skills = st.text_area("Current skills *", value=default.get("skills", "Python, SQL, HTML"), height=95, placeholder="Separate skills with commas")
        projects = st.text_area("Projects / experience", value=default.get("projects", "Student Performance Predictor"), height=95, placeholder="One project or experience per line")
    c3, c4 = st.columns(2)
    with c3:
        strengths = st.text_input("Your strengths", value=default.get("strengths", "Problem solving, teamwork"), placeholder="Problem solving, communication...")
        level_options = ["Beginner", "Intermediate", "Advanced"]
        old_level = default.get("level", "Beginner")
        level = st.selectbox("Experience level", level_options, index=level_options.index(old_level) if old_level in level_options else 0)
    with c4:
        goals = st.text_area("What do you want to achieve?", value=default.get("career_goals", "Build practical skills and prepare for internships."), height=95)
    st.caption("* Required fields")
    submitted = st.form_submit_button("✦  Generate my career plan", type="primary", use_container_width=True)

if submitted:
    if not name.strip() or not goal.strip() or not skills.strip():
        st.error("Please enter your name, target career role and at least one current skill.")
    else:
        profile = {"name":name.strip(),"education":education.strip(),"institution":institution.strip(),
                   "goal":goal.strip(),"interests":interests.strip(),"skills":skills.strip(),
                   "projects":projects.strip(),"strengths":strengths.strip(),"level":level,
                   "career_goals":goals.strip()}
        with st.spinner("✦ Building your personalized career plan..."):
            try:
                result = engine.generate(profile)
                save_profile(profile, result)
                st.session_state["career_result"] = result
                st.session_state["career_profile"] = profile
                st.success("Your career plan is ready!")
            except Exception as e:
                st.error(str(e))
                if provider.startswith("Ollama"):
                    st.info("Check that Ollama is running and that your selected model is downloaded. See SETUP.md.")

# ---------- Results dashboard ----------
result = st.session_state.get("career_result")
profile = st.session_state.get("career_profile")
if result and profile:
    st.markdown("---")
    st.markdown(f'<div class="section-title">02 — Your career dashboard</div><div class="section-sub">A personalized snapshot for <b>{profile["name"]}</b>, targeting <b>{profile["goal"]}</b>.</div>', unsafe_allow_html=True)
    skill_count = len([x for x in profile["skills"].split(",") if x.strip()])
    gap_count = len(result.get("skill_gaps", []))
    roadmap_count = len(result.get("learning_roadmap", []))
    m1, m2, m3, m4 = st.columns(4)
    for col, label, value, caption in [
        (m1, "TARGET ROLE", profile["goal"], "Your career direction"),
        (m2, "CURRENT SKILLS", str(skill_count), "Skills you already have"),
        (m3, "SKILL GAPS", str(gap_count), "Areas to strengthen"),
        (m4, "ROADMAP STAGES", str(roadmap_count), "Your next steps")]:
        with col:
            st.markdown(f'<div class="metric-card"><div class="mini-label">{label}</div><div class="metric-value">{value}</div><div class="metric-caption">{caption}</div></div>', unsafe_allow_html=True)

    st.write("")
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["✦ Overview", "◎ Skill gaps", "↗ Learning roadmap", "☷ Interview prep", "▤ Resume builder"])
    with tab1:
        st.markdown('<div class="section-title">Your professional story</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">A concise introduction shaped around your profile and career goal.</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="panel">{result.get("professional_summary","")}</div>', unsafe_allow_html=True)
        st.markdown("#### Your starting point")
        st.write(f"**Education:** {profile.get('education') or 'Not provided'}")
        st.write(f"**Interests:** {profile.get('interests') or 'Not provided'}")
        st.write(f"**Experience level:** {profile.get('level','Beginner')}")
    with tab2:
        st.markdown('<div class="section-title">Skills to develop</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Prioritized areas that can help you move closer to your target role.</div>', unsafe_allow_html=True)
        for gap in result.get("skill_gaps", []):
            priority = gap.get("priority", "Medium")
            with st.expander(f'{gap.get("skill","Skill")}   ·   {priority} priority', expanded=True):
                st.write(gap.get("why_it_matters", ""))
                st.info("Try this: " + gap.get("evidence", ""))
    with tab3:
        st.markdown('<div class="section-title">Your learning journey</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Follow the stages in order and build momentum step by step.</div>', unsafe_allow_html=True)
        for i, item in enumerate(result.get("learning_roadmap", []), 1):
            st.markdown(f'<div class="panel"><span class="badge">STAGE {i} · {item.get("duration","")}</span><h4>{item.get("stage","Learning stage")}</h4><p>{item.get("focus","")}</p><b>Resources & practice</b><br>{item.get("resources","")}</div>', unsafe_allow_html=True)
    with tab4:
        st.markdown('<div class="section-title">Practice with confidence</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Prepare thoughtful answers for questions related to your target role.</div>', unsafe_allow_html=True)
        for i, q in enumerate(result.get("interview_questions", []), 1):
            with st.expander(f'Q{i}. {q.get("question","Interview question")}', expanded=(i == 1)):
                st.markdown("**Answer direction**")
                st.write(q.get("answer_guidance", ""))
                st.markdown("**Practice tip**")
                st.caption(q.get("practice_tip", ""))
    with tab5:
        st.markdown('<div class="section-title">Resume-ready content</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Review and edit this content before adding it to your resume.</div>', unsafe_allow_html=True)
        resume_text = st.text_area("Your generated resume content", value=result.get("resume_content",""), height=390)
        st.download_button("⬇ Download resume content (.txt)", data=resume_text,
                           file_name=f'{profile["name"].replace(" ","_")}_resume_content.txt', mime="text/plain")
    st.write("")
    left, right = st.columns([2,1])
    with left:
        st.download_button("⬇  Download complete career report (PDF)", data=make_pdf(profile,result),
            file_name=f'{profile["name"].replace(" ","_")}_career_report.pdf', mime="application/pdf",
            use_container_width=True, type="primary")
    with right:
        with st.expander("View structured data"):
            st.json(result)
else:
    st.markdown("""
    <div class="panel" style="text-align:center;padding:32px 20px;margin-top:22px">
      <div style="font-size:34px">✦</div>
      <h3 style="margin:8px 0;color:#252b49">Your career dashboard starts here</h3>
      <p style="color:#818ba0;margin:0">Complete your profile above and generate a plan to reveal your personalized insights.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="footer">CAREERCRAFT AI · Your skills. Your direction. Your next opportunity.</div>', unsafe_allow_html=True)
