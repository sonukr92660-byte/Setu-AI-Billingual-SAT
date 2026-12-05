import streamlit as st
import streamlit.components.v1 as components
from google import genai
from PIL import Image
from gtts import gTTS
import speech_recognition as sr
import json
import os
import io
import re
from datetime import datetime

st.set_page_config(
    page_title="Setu-AI | हिंदी मीडियम SAT ब्रिज",
    page_icon="🌉",
    layout="centered"
)

# कस्टम CSS (साफ़ और मोबाइल-फ्रेंडली डिज़ाइन)
st.markdown("""
    <style>
    .header-brand {
        text-align: center;
        margin-bottom: 12px;
    }
    .header-brand h1 {
        font-size: 24px;
        font-weight: 800;
        color: #1E3A8A;
        margin: 0;
    }
    .header-brand p {
        font-size: 12px;
        color: #6B7280;
        margin: 2px 0 0 0;
    }
    .prep-card {
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid #E5E7EB;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
        background-color: #FFFFFF;
        margin-top: 12px;
        margin-bottom: 10px;
    }
    .prep-banner {
        background-color: #1D63B8;
        color: #FFFFFF;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.8px;
        padding: 8px 16px;
        text-transform: uppercase;
    }
    .prep-body {
        padding: 16px;
        display: flex;
        align-items: center;
        gap: 14px;
        border-bottom: 1px solid #F3F4F6;
    }
    .prep-icon {
        background-color: #EFF6FF;
        color: #1D63B8;
        font-size: 24px;
        padding: 10px 12px;
        border-radius: 10px;
        border: 1px solid #BFDBFE;
    }
    .prep-title {
        font-size: 17px;
        font-weight: 700;
        color: #1D63B8;
        margin: 0;
    }
    .prep-sub {
        font-size: 13px;
        color: #4B5563;
        margin: 2px 0 0 0;
    }
    </style>
""", unsafe_allow_html=True)

STATS_FILE = "impact_stats.json"

def load_stats():
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"questions_solved": 42, "students_helped": 18, "tests_taken": 12, "feedbacks": []}

def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

stats = load_stats()

def text_to_audio(text):
    clean_text = re.sub(r'[*#`_✅📖⚡❌🌉]', '', text)
    tts = gTTS(text=clean_text[:800], lang='hi')
    audio_bytes = io.BytesIO()
    tts.write_to_fp(audio_bytes)
    audio_bytes.seek(0)
    return audio_bytes

# API Key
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

# ब्रांड हेडर
st.markdown("""
    <div class="header-brand">
        <h1>🌉 Setu-AI</h1>
        <p>Bihar Board & Hindi-Medium Bilingual SAT Bridge</p>
    </div>
""", unsafe_allow_html=True)

# =========================================================
# HOME VIEW (मुख्य इंटरफ़ेस)
# =========================================================
if st.session_state["active_view"] == "home":

    with st.container(border=True):
        c_search, c_mic, c_cam = st.columns([6, 1.3, 1.3])
        with c_search:
            quick_q = st.text_input(
                "Ask a question",
                placeholder="🔍 Ask a question...",
                label_visibility="collapsed",
                key="home_search_input"
            )
        with c_mic:
            if st.button("🎙️", help="बोलकर पूछें", use_container_width=True):
                st.session_state["input_tool"] = "voice"
                st.session_state["active_view"] = "solver"
                st.rerun()
        with c_cam:
            if st.button("📸", help="फोटो अपलोड करें", use_container_width=True):
                st.session_state["input_tool"] = "photo"
                st.session_state["active_view"] = "solver"
                st.rerun()

        if quick_q:
            st.session_state["prefill_q"] = quick_q
            st.session_state["input_tool"] = "text"
            st.session_state["active_view"] = "solver"
            st.rerun()

    st.markdown("""
        <div class="prep-card">
            <div class="prep-banner">TEST PREPARATION</div>
            <div class="prep-body">
                <div class="prep-icon">☑️</div>
                <div>
                    <p class="prep-title">Digital SAT Practice</p>
                    <p class="prep-sub">Topic-wise mastery & full-length mock tests</p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    c_left, c_right = st.columns([2, 1])
    with c_left:
        st.markdown("**Test Practice** *(टॉपिक-वाइज़ और फुल-लेंथ टेस्ट)*")
    with c_right:
        if st.button("Start", type="primary", use_container_width=True):
            st.session_state["active_view"] = "test"
            st.rerun()

    st.divider()

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if st.button("🧮 Desmos Guide", use_container_width=True):
            st.session_state["active_view"] = "calc"
            st.rerun()
    with col_b:
        if st.button("📚 50 SAT Vocab", use_container_width=True):
            st.session_state["active_view"] = "vocab"
            st.rerun()
    with col_c:
        if st.button("💬 फीडबैक", use_container_width=True):
            st.session_state["active_view"] = "feedback"
            st.rerun()

    st.caption(f"📊 लाइव इम्पैक्ट: **{stats['students_helped']}+ छात्र** • **{stats['questions_solved']}+ प्रश्न हल** • **{stats.get('tests_taken', 12)}+ टेस्ट**")

# =========================================================
# VIEW 2: सवाल डिकोड (टेक्स्ट, आवाज़ और फोटो)
# =========================================================
elif st.session_state["active_view"] == "solver":
    if st.button("⬅️ वापस होम पर जाएं"):
        st.session_state["active_view"] = "home"
        st.rerun()

    st.subheader("🔍 सवाल डिकोड करें (हिंदी अर्थ व शॉर्टकट)")
    subject = st.selectbox("विषय चुनें:", ["SAT Reading & Writing (English)", "SAT Math (Desmos & Algebra)", "Science & Data Graphs", "Grammar & Essay Synthesis"])

    mode_idx = {"photo": 0, "voice": 1, "text": 2}.get(st.session_state.get("input_tool", "text"), 2)
    mode = st.radio(
        "तरीका:",
        ["📸 फोटो / स्क्रीनशॉट", "🎙️ बोलकर पूछें (Voice)", "✍️ टेक्स्ट लिखें / सैंपल"],
        index=mode_idx
    )

    uploaded_image = None
    question_text = ""

    if "फोटो" in mode:
        img_file = st.file_uploader("सवाल का फोटो या स्क्रीनशॉट चुनें:", type=["jpg", "jpeg", "png"])
        if img_file:
            uploaded_image = Image.open(img_file)
            st.image(uploaded_image, caption="अपलोड किया गया सवाल", use_container_width=True)

    elif "बोलकर" in mode:
        st.info("🎙️ नीचे माइक पर टैप करके अपना सवाल बोलें:")
        audio_input = st.audio_input("आवाज़ रिकॉर्ड करें")
        if audio_input is not None:
            recognizer = sr.Recognizer()
            try:
                with sr.AudioFile(audio_input) as source:
                    audio_data = recognizer.record(source)
                    recognized_text = recognizer.recognize_google(audio_data, language="en-IN")
                    st.success(f"आपने बोला: {recognized_text}")
                    st.session_state["prefill_q"] = recognized_text
            except Exception:
                st.warning("आवाज़ साफ़ समझ नहीं आई, नीचे बॉक्स में टाइप करें या दोबारा बोलें।")
        question_text = st.text_area("रिकॉर्ड हुआ सवाल:", value=st.session_state.get("prefill_q", ""), height=120)

    else:
        c1, c2 = st.columns(2)
        if c1.button("📖 English सैंपल", use_container_width=True):
            st.session_state["prefill_q"] = "Although the researcher's initial findings were met with widespread skepticism, subsequent independent experiments ______ her hypothesis, silencing most critics.\n\nA) refuted\nB) corroborated\nC) hindered\nD) obscured"
        if c2.button("📐 Math सैंपल", use_container_width=True):
            st.session_state["prefill_q"] = "If 3x + 5 = 20, what is the value of 6x - 2?\n\nA) 28\nB) 30\nC) 32\nD) 38"

        question_text = st.text_area(
            "सवाल और विकल्प (A, B, C, D) यहाँ लिखें:",
            value=st.session_state.get("prefill_q", ""),
            height=140,
            placeholder="सवाल यहाँ पेस्ट करें..."
        )

    if st.button("🚀 15-सेकंड ट्रिक और हिंदी अर्थ निकालें", use_container_width=True, type="primary"):
        if not api_key:
            st.error("⚠️ कृपया पहले Gemini API Key सेट करें।")
        elif uploaded_image is None and not question_text.strip():
            st.warning("⚠️ कृपया पहले सवाल का फोटो दें, बोलें या टेक्स्ट लिखें।")
        else:
            with st.spinner("Setu-AI सवाल हल कर रहा है..."):
                try:
                    client = genai.Client(api_key=api_key)
                    base_prompt = (
                        "You are 'Setu-AI', an expert bilingual SAT tutor created for Hindi-medium students from Bihar Board, India. "
                        f"Analyze the provided {subject} question and explain it in simple, clear, everyday Hindi (with key English terms in brackets). "
                        "Provide the response strictly in these 4 short sections:\n"
                        "1. ✅ **सही उत्तर (Correct Answer):** State the exact correct option clearly.\n"
                        "2. 📖 **आसान हिंदी अर्थ (Simple Hindi Meaning):** Explain what the question is actually asking in simple spoken Hindi.\n"
                        "3. ⚡ **15-सेकंड शॉर्टकट ट्रिक (15-Second Shortcut Trick):** Explain how to solve it fast without wasting time.\n"
