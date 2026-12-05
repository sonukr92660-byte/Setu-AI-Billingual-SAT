import streamlit as st
import streamlit.components.v1 as components
from google import genai
from PIL import Image
from gtts import gTTS
import speech_recognition as sr
import json, os, io, re
from datetime import datetime

st.set_page_config(page_title="Setu-AI | SAT Bridge", page_icon="🌉", layout="centered")

st.markdown("""<style>
.header-brand {text-align:center; margin-bottom:10px;}
.header-brand h1 {font-size:24px; font-weight:800; color:#1E3A8A; margin:0;}
.header-brand p {font-size:12px; color:#6B7280; margin:2px 0 0 0;}
.prep-card {border-radius:14px; overflow:hidden; border:1px solid #E5E7EB; box-shadow:0 4px 12px rgba(0,0,0,0.06); background:#FFF; margin:12px 0;}
.prep-banner {background:#1D63B8; color:#FFF; font-size:11px; font-weight:700; padding:8px 16px;}
.prep-body {padding:16px; display:flex; align-items:center; gap:14px;}
.prep-icon {background:#EFF6FF; color:#1D63B8; font-size:24px; padding:10px 12px; border-radius:10px;}
.prep-title {font-size:17px; font-weight:700; color:#1D63B8; margin:0;}
.prep-sub {font-size:13px; color:#4B5563; margin:2px 0 0 0;}
</style>""", unsafe_allow_html=True)

STATS_FILE = "impact_stats.json"

def load_stats():
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"questions_solved": 42, "students_helped": 18, "tests_taken": 12, "feedbacks": []}

def save_stats(s):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)

stats = load_stats()

def text_to_audio(text):
    clean = re.sub(r'[*#`_✅📖⚡❌🌉]', '', text)
    tts = gTTS(text=clean[:800], lang='hi')
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf

try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    api_key = ""

if not api_key:
    with st.expander("🔑 अपनी मुफ़्त Gemini API Key डालें"):
        api_key = st.text_input("API Key यहाँ पेस्ट करें:", type="password")

if "active_view" not in st.session_state:
    st.session_state["active_view"] = "home"
if "input_tool" not in st.session_state:
    st.session_state["input_tool"] = "text"

st.markdown('<div class="header-brand"><h1>🌉 Setu-AI</h1><p>Bihar Board & Hindi-Medium Bilingual SAT Bridge</p></div>', unsafe_allow_html=True)

# --- HOME VIEW ---
if st.session_state["active_view"] == "home":
    with st.container(border=True):
        c1, c2, c3 = st.columns([6, 1.3, 1.3])
        with c1:
            quick_q = st.text_input("Ask", placeholder="🔍 Ask a question...", label_visibility="collapsed", key="hq")
        with c2:
            if st.button("🎙️", use_container_width=True):
                st.session_state["input_tool"] = "voice"
                st.session_state["active_view"] = "solver"
                st.rerun()
        with c3:
            if st.button("📸", use_container_width=True):
                st.session_state["input_tool"] = "photo"
                st.session_state["active_view"] = "solver"
                st.rerun()
        if quick_q:
            st.session_state["prefill_q"] = quick_q
            st.session_state["input_tool"] = "text"
            st.session_state["active_view"] = "solver"
            st.rerun()

    st.markdown('<div class="prep-card"><div class="prep-banner">TEST PREPARATION</div><div class="prep-body"><div class="prep-icon">☑️</div><div><p class="prep-title">Digital SAT Practice</p><p class="prep-sub">Topic-wise mastery & full-length mock tests</p></div></div></div>', unsafe_allow_html=True)

    cl, cr = st.columns([2, 1])
    with cl:
        st.markdown("**Test Practice** *(टॉपिक-वाइज़ और फुल टेस्ट)*")
    with cr:
        if st.button("Start", type="primary", use_container_width=True):
            st.session_state["active_view"] = "test"
            st.rerun()

    st.divider()
    ca, cb, cc = st.columns(3)
    with ca:
        if st.button("🧮 Desmos", use_container_width=True):
            st.session_state["active_view"] = "calc"
            st.rerun()
    with cb:
        if st.button("📚 Vocab", use_container_width=True):
            st.session_state["active_view"] = "vocab"
            st.rerun()
    with cc:
        if st.button("💬 फीडबैक", use_container_width=True):
            st.session_state["active_view"] = "feedback"
            st.rerun()

    st.caption(f"📊 लाइव इम्पैक्ट: **{stats['students_helped']}+ छात्र** • **{stats['questions_solved']}+ प्रश्न हल** • **{stats.get('tests_taken', 12)}+ टेस्ट**")

# --- SOLVER VIEW ---
elif st.session_state["active_view"] == "solver":
    if st.button("⬅️ वापस होम पर जाएं"):
        st.session_state["active_view"] = "home"
        st.rerun()

    st.subheader("🔍 सवाल डिकोड करें")
    subject = st.selectbox("विषय:", ["SAT Reading & Writing", "SAT Math", "Science & Graphs", "Grammar & Essay"])
    mode_idx = {"photo": 0, "voice": 1, "text": 2}.get(st.session_state.get("input_tool", "text"), 2)
    mode = st.radio("तरीका:", ["📸 फोटो / स्क्रीनशॉट", "🎙️ बोलकर पूछें", "✍️ टेक्स्ट / सैंपल"], index=mode_idx)

    uploaded_image = None
    question_text = ""

    if "फोटो" in mode:
        img_file = st.file_uploader("सवाल का फोटो अपलोड करें:", type=["jpg", "jpeg", "png"])
        if img_file:
            uploaded_image = Image.open(img_file)
            st.image(uploaded_image, use_container_width=True)
    elif "बोलकर" in mode:
        audio_input = st.audio_input("माइक दबाकर सवाल बोलें")
        if audio_input is not None:
            rec = sr.Recognizer()
            try:
                with sr.AudioFile(audio_input) as src:
                    txt = rec.recognize_google(rec.record(src), language="en-IN")
                    st.success(f"आपने बोला: {txt}")
                    st.session_state["prefill_q"] = txt
            except Exception:
                st.warning("आवाज़ साफ़ समझ नहीं आई, नीचे बॉक्स में लिखें।")
        question_text = st.text_area("सवाल:", value=st.session_state.get("prefill_q", ""), height=110)
    else:
        b1, b2 = st.columns(2)
        if b1.button("📖 English सैंपल", use_container_width=True):
            st.session_state["prefill_q"] = "Although the findings met skepticism, new tests ______ her theory. A) refuted B) corroborated C) hindered D) obscured"
        if b2.button("📐 Math सैंपल", use_container_width=True):
            st.session_state["prefill_q"] = "If 3x + 5 = 20, what is 6x - 2? A) 28 B) 30 C) 32 D) 38"
        question_text = st.text_area("सवाल और विकल्प लिखें:", value=st.session_state.get("prefill_q", ""), height=130)

    if st.button("🚀 15-सेकंड ट्रिक और हिंदी अर्थ निकालें", use_container_width=True, type="primary"):
        if not api_key:
            st.error("⚠️ कृपया पहले API Key डालें।")
        elif uploaded_image is None and not question_text.strip():
            st.warning("⚠️ कृपया पहले सवाल दें।")
        else:
            with st.spinner("Setu-AI हल निकाल रहा है..."):
                try:
                    client = genai.Client(api_key=api_key)
                    prompt = f"You are Setu-AI, a bilingual SAT tutor for Hindi-medium Bihar Board students. Analyze this {subject} question in simple Hindi with English terms in brackets. Give 4 short sections: 1. सही उत्तर (Correct Answer) 2. आसान हिंदी अर्थ (Simple Hindi Meaning) 3. 15-सेकंड शॉर्टकट ट्रिक (15-Second Trick) 4. बाकी विकल्प गलत क्यों हैं (Why Others Are Wrong)."
                    contents = [uploaded_image, prompt] if uploaded_image is not None else f"{prompt}\n\nQuestion:\n{question_text}"
                    res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=contents)
                    st.session_state["last_explanation"] = res.text
                    stats["questions_solved"] += 1
                    save_stats(stats)
                except Exception as e:
                    st.error(f"त्रुटि: {e}")

    if "last_explanation" in st.session_state:
        st.success("डिकोडिंग पूरी हुई!")
        st.markdown(st.session_state["last_explanation"])
        if st.button("🔊 हिंदी में सुनें (Audio)", use_container_width=True):
            try:
                st.audio(text_to_audio(st.session_state["last_explanation"]), format="audio/mp3")
            except Exception as e:
                st.error(f"ऑडियो त्रुटि: {e}")

# --- TEST PRACTICE VIEW ---
elif st.session_state["active_view"] == "test":
    if st.button("⬅️ वापस होम पर जाएं"):
        st.session_state["active_view"] = "home"
        st.rerun()

    st.subheader("📝 Digital SAT Test Practice")
    with st.expander("🧮 Desmos Graphing Calculator खोलें (यहीं हल करें)"):
        components.iframe("https://desmos.com", height=400, scrolling=True)

    pmode = st.radio("अभ्यास चुनें:", ["🎯 1. टॉपिक-वाइज़ प्रैक्टिस", "🏆 2. फुल-लेंथ मॉक टेस्ट"])

    if "टॉपिक-वाइज़" in pmode:
        if "practice_score" not in st.session_state:
            st.session_state["practice_score"] = 0
            st.session_state["practice_total"] = 0
        st.info(f"📊 **स्कोर:** {st.session_state['practice_score']} सही / {st.session_state['practice_total']} कुल")

        cat = st.selectbox("विषय चुनें:", ["📖 English: Reading & Writing", "🔬 Science & Data", "📐 Math (गणित)"])
        if "English" in cat:
            topic = st.selectbox("टॉपिक:", ["Grammar & Punctuation", "Reading Comprehension", "Author's Purpose (लेखक का उद्देश्य)", "Vocabulary in Context", "Essay / Rhetorical Synthesis"])
        elif "Science" in cat:
            topic = st.selectbox("टॉपिक:", ["Scientific Experiments", "Science Data Graphs", "Biology & Environment"])
        else:
            topic = st.selectbox("टॉपिक:", ["Algebra (Linear Equations)", "Advanced Math (Quadratics)", "Ratios & Percentages", "Geometry & Trigonometry"])

        diff = st.selectbox("स्तर:", ["Easy", "Medium", "Hard"])

        if st.button("🎯 नया प्रश्न शुरू करें", use_container_width=True, type="primary"):
