import streamlit as st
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

st.markdown("""
    <style>
    .main-title {
        font-size: 26px;
        font-weight: 800;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 5px;
    }
    .sub-title {
        font-size: 13px;
        color: #4B5563;
        text-align: center;
        margin-bottom: 15px;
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

st.markdown('<div class="main-title">🌉 Setu-AI (सेतु-AI)</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">बिहार बोर्ड व हिंदी मीडियम छात्रों के लिए मुफ़्त Bilingual SAT & STEM डिकोडर<br><i>Built on a 5-inch smartphone by Sonu Kumar (Patna, Bihar)</i></div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="👨‍🎓 छात्र", value=f"{stats['students_helped']}+")
with col2:
    st.metric(label="🧠 प्रश्न हल", value=f"{stats['questions_solved']}+")
with col3:
    st.metric(label="📝 मॉक टेस्ट", value=f"{stats.get('tests_taken', 12)}+")

st.divider()

try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    api_key = ""

if not api_key:
    with st.expander("🔑 अपनी मुफ़्त Gemini API Key डालें (एक बार)"):
        api_key = st.text_input("Google AI Studio से मिली API Key यहाँ पेस्ट करें:", type="password")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔍 सवाल डिकोड",
    "📝 लाइव SAT टेस्ट",
    "🧮 कैलकुलेटर & Desmos",
    "📚 ज़रूरी शब्द",
    "💬 फीडबैक"
])

# TAB 1: सवाल डिकोड
with tab1:
    st.subheader("सवाल पूछें (फोटो, बोलकर या टाइप करके)")
    subject = st.selectbox(
        "विषय चुनें:",
        ["SAT Reading & Writing (English)", "SAT Math (Desmos & Algebra)", "Grammar & Student Notes"]
    )

    input_mode = st.radio(
        "तरीका चुनें:",
        ["📸 फोटो / स्क्रीनशॉट", "🎙️ बोलकर पूछें (Voice)", "✍️ टेक्स्ट / सैंपल"],
        horizontal=True
    )

    uploaded_image = None
    question_text = ""

    if "फोटो" in input_mode:
        img_file = st.file_uploader("सवाल का फोटो या स्क्रीनशॉट अपलोड करें:", type=["jpg", "jpeg", "png"])
        if img_file:
            uploaded_image = Image.open(img_file)
            st.image(uploaded_image, caption="अपलोड किया गया सवाल", use_container_width=True)

    elif "बोलकर" in input_mode:
        st.info("🎙️ नीचे माइक बटन दबाएं और अपना सवाल या डाउट बोलें:")
        audio_input = st.audio_input("आवाज़ रिकॉर्ड करें")
        if audio_input is not None:
            recognizer = sr.Recognizer()
            try:
                with sr.AudioFile(audio_input) as source:
                    audio_data = recognizer.record(source)
                    recognized_text = recognizer.recognize_google(audio_data, language="en-IN")
                    st.success(f"आपने बोला: {recognized_text}")
                    st.session_state["voice_q"] = recognized_text
            except Exception:
                st.warning("आवाज़ साफ़ समझ नहीं आई, कृपया नीचे बॉक्स में सुधार लें या दोबारा बोलें।")
        question_text = st.text_area(
            "रिकॉर्ड हुआ सवाल (ज़रूरत हो तो सुधारें):",
            value=st.session_state.get("voice_q", ""),
            height=110
        )

    else:
        c1, c2 = st.columns(2)
        if c1.button("📖 English सैंपल", use_container_width=True):
            st.session_state["sample_q"] = "Although the researcher's initial findings were met with widespread skepticism, subsequent independent experiments ______ her hypothesis, silencing most critics.\n\nA) refuted\nB) corroborated\nC) hindered\nD) obscured"
        if c2.button("📐 Math सैंपल", use_container_width=True):
            st.session_state["sample_q"] = "If 3x + 5 = 20, what is the value of 6x - 2?\n\nA) 28\nB) 30\nC) 32\nD) 38"

        question_text = st.text_area(
            "सवाल और विकल्प (A, B, C, D) यहाँ पेस्ट करें:",
            value=st.session_state.get("sample_q", ""),
            height=140,
            placeholder="सवाल यहाँ पेस्ट करें..."
        )

    if st.button("🚀 15-सेकंड ट्रिक और हिंदी अर्थ निकालें", use_container_width=True, type="primary"):
        if not api_key:
            st.error("⚠️ कृपया ऊपर 'Gemini API Key' डालें।")
        elif uploaded_image is None and not question_text.strip():
            st.warning("⚠️ कृपया पहले सवाल का फोटो डालें, बोलें या टेक्स्ट लिखें।")
        else:
            with st.spinner("Setu-AI सवाल का तर्क और शॉर्टकट ट्रिक निकाल रहा है..."):
                try:
                    client = genai.Client(api_key=api_key)
                    base_prompt = (
                        "You are 'Setu-AI', an expert bilingual SAT tutor created for Hindi-medium students from Bihar Board, India. "
                        f"Analyze the provided {subject} question and explain it in simple, clear, everyday Hindi (with key English terms in brackets). "
                        "Provide the response strictly in these 4 short sections:\n"
                        "1. ✅ **सही उत्तर (Correct Answer):** State the exact correct option clearly.\n"
                        "2. 📖 **आसान हिंदी अर्थ (Simple Hindi Meaning):** Explain what the question is actually asking in simple spoken Hindi.\n"
                        "3. ⚡ **15-सेकंड शॉर्टकट ट्रिक (15-Second Shortcut Trick):** Explain how to solve it fast without wasting time.\n"
                        "4. ❌ **बाकी विकल्प गलत क्यों हैं (Why Others Are Wrong):** One short line per wrong option."
                    )
                    contents = [uploaded_image, base_prompt] if uploaded_image is not None else f"{base_prompt}\n\nQuestion:\n{question_text}"
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=contents
                    )
                    st.session_state["last_explanation"] = response.text
                    stats["questions_solved"] += 1
                    save_stats(stats)
                except Exception as e:
                    st.error(f"त्रुटि हुई: {e}")

    if "last_explanation" in st.session_state:
        st.success("डिकोडिंग पूरी हुई!")
        st.markdown(st.session_state["last_explanation"])
        if st.button("🔊 इसे हिंदी में सुनें (Audio Explanation)"):
            with st.spinner("ऑडियो तैयार हो रहा है..."):
                try:
                    audio_fp = text_to_audio(st.session_state["last_explanation"])
                    st.audio(audio_fp, format="audio/mp3")
                except Exception as e:
                    st.error(f"ऑडियो बनाने में समस्या हुई: {e}")

# TAB 2: लाइव SAT प्रैक्टिस टेस्ट
with tab2:
    st.subheader("📝 मिनी SAT प्रैक्टिस टेस्ट (AI द्वारा निर्मित)")
    st.caption("असली परीक्षा की तरह सवाल हल करें और तुरंत हिंदी में विश्लेषण पाएं।")

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        test_section = st.selectbox("टेस्ट का विषय:", ["SAT Reading & Writing", "SAT Math (Algebra & Geometry)"])
    with col_t2:
        difficulty = st.selectbox("कठिनाई स्तर:", ["Easy (शुरुआती)", "Medium (मध्यम)", "Hard (कठिन)"])

    with st.expander("🧮 टेस्ट रफ़ कैलकुलेटर खोलें"):
        calc_expr = st.text_input("गणना लिखें (जैसे: (25*4 + 18)/2):", key="test_calc")
        if calc_expr:
            try:
                allowed = set("0123456789+-*/(). ")
                if all(c in allowed for c in calc_expr):
                    st.info(f"उत्तर: **{eval(calc_expr)}**")
                else:
                    st.warning("केवल संख्याएं और +, -, *, / उपयोग करें।")
            except Exception:
                st.error("सही समीकरण लिखें।")

    if st.button("🎯 नया SAT टेस्ट प्रश्न बनाएं", use_container_width=True, type="primary"):
        if not api_key:
            st.error("⚠️ कृपया पहले API Key सेट करें।")
        else:
            with st.spinner("AI नया SAT सवाल तैयार कर रहा है..."):
                try:
                    client = genai.Client(api_key=api_key)
                    quiz_prompt = (
                        f"Generate 1 authentic Digital SAT multiple-choice question for {test_section} at {difficulty} level. "
                        "Return ONLY valid JSON in this exact format without markdown blocks: "
                        '{"question": "Full English question text here", '
                        '"options": ["A) ...", "B) ...", "C) ...", "D) ..."], '
                        '"correct_option": "A) ...", '
                        '"hindi_explanation": "Detailed explanation and 15-second trick in simple Hindi for Bihar Board students."}'
                    )
                    res = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=quiz_prompt
                    )
                    raw_json = res.text.strip().replace("```json", "").replace("```", "").strip()
                    st.session_state["quiz_data"] = json.loads(raw_json)
                    st.session_state["quiz_submitted"] = False
                except Exception as e:
                    st.error(f"प्रश्न बनाने में त्रुटि: {e}")
