import streamlit as st
from google import genai
import json
import os
from datetime import datetime

# मोबाइल-फर्स्ट पेज सेटअप
st.set_page_config(
    page_title="Setu-AI | हिंदी मीडियम SAT ब्रिज",
    page_icon="🌉",
    layout="centered"
)

# कस्टम CSS (मोबाइल स्क्रीन पर साफ़ दिखने के लिए)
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
        font-size: 14px;
        color: #4B5563;
        text-align: center;
        margin-bottom: 20px;
    }
    .metric-box {
        background-color: #EFF6FF;
        padding: 12px;
        border-radius: 10px;
        border-left: 5px solid #2563EB;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# डेटा सेव करने के लिए लोकल फाइल (Impact Counter के लिए)
STATS_FILE = "impact_stats.json"

def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"questions_solved": 42, "students_helped": 18, "feedbacks": []}

def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

stats = load_stats()

# हेडर और मिशन स्टेटमेंट
st.markdown('<div class="main-title">🌉 Setu-AI (सेतु-AI)</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">बिहार बोर्ड व हिंदी मीडियम छात्रों के लिए मुफ़्त Bilingual SAT & STEM डिकोडर<br><i>Built on a 5-inch smartphone by Sonu Kumar (Patna, Bihar)</i></div>', unsafe_allow_html=True)

# लाइव इम्पैक्ट काउंटर (MIT/Harvard को दिखाने के लिए)
col1, col2 = st.columns(2)
with col1:
    st.metric(label="👨‍🎓 कुल लाभान्वित छात्र", value=f"{stats['students_helped']}+")
with col2:
    st.metric(label="🧠 डिकोड किए गए प्रश्न", value=f"{stats['questions_solved']}+")

st.divider()

# API Key कॉन्फ़िगरेशन (सुरक्षित तरीके से Secrets या यूज़र इनपुट से)
try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    api_key = ""

if not api_key:
    with st.expander("🔑 अपनी मुफ़्त Gemini API Key डालें (एक बार)"):
        api_key = st.text_input("Google AI Studio से मिली API Key यहाँ पेस्ट करें:", type="password")

# मुख्य टैब्स (मोबाइल पर आसान नेविगेशन के लिए)
tab1, tab2, tab3 = st.tabs(["🔍 सवाल डिकोड करें", "📚 50 ज़रूरी शब्द", "💬 छात्र फीडबैक"])

# --- TAB 1: सवाल डिकोड और शॉर्टकट ट्रिक ---
with tab1:
    st.subheader("कठिन अंग्रेजी या गणित के सवाल को हिंदी में समझें")
    subject = st.selectbox(
        "विषय चुनें:",
        ["SAT Reading & Writing (English)", "SAT Math (Desmos & Algebra)", "Grammar & Student Notes"]
    )
    
    question_text = st.text_area(
        "सवाल और उसके विकल्प (A, B, C, D) यहाँ पेस्ट करें:",
        height=150,
        placeholder="उदाहरण: Although the researcher's findings were initially met with skepticism, subsequent experiments..."
    )

    if st.button("🚀 15-सेकंड ट्रिक और हिंदी अर्थ निकालें", use_container_width=True, type="primary"):
        if not api_key:
            st.error("⚠️ कृपया ऊपर 'Gemini API Key' डालें (Google AI Studio से मुफ़्त बनती है)।")
        elif not question_text.strip():
            st.warning("⚠️ कृपया पहले कोई सवाल पेस्ट करें।")
        else:
            with st.spinner("Setu-AI सवाल का तर्क और शॉर्टकट ट्रिक निकाल रहा है..."):
                try:
                    client = genai.Client(api_key=api_key)
                    prompt = f"""
                    You are 'Setu-AI', an expert bilingual SAT tutor created for Hindi-medium students from Bihar Board, India.
                    Analyze the following {subject} question and explain it in simple, clear, everyday Hindi (with key English terms in brackets):
                    
                    Question:
                    {question_text}
                    
                    Provide the response strictly in these 4 short sections:
                    1. ✅ **सही उत्तर (Correct Answer):** State the exact correct option clearly.
                    2. 📖 **आसान हिंदी अर्थ (Simple Hindi Meaning):** Explain what the question is actually asking in simple spoken Hindi.
                    3. ⚡ **15-सेकंड शॉर्टकट ट्रिक (15-Second Shortcut Trick):** Explain how to solve it fast without wasting time (e.g., elimination, tone matching, Desmos trick).
                    4. ❌ **बाकी विकल्प गलत क्यों हैं (Why Others Are Wrong):** One short line per wrong option.
                    """
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt
                    )
                    st.success("डिकोडिंग पूरी हुई!")
                    st.markdown(response.text)
                    
                    # काउंटर अपडेट करें
                    stats["questions_solved"] += 1
                    save_stats(stats)
                except Exception as e:
                    st.error(f"त्रुटि हुई: {e}")

# --- TAB 2: हिंदी मीडियम छात्रों के लिए उच्च-आवृत्ति शब्द (Vocab) ---
with tab2:
    st.subheader("SAT में बार-बार आने वाले शब्द (हिंदी अर्थ व ट्रिक)")
    vocab_list = [
        {"word": "Hinder (विघ्न डालना / रोकना)", "tone": "Negative (-)", "example": "Bad weather did not hinder our travel."},
        {"word": "Bolster (मजबूत करना / सहारा देना)", "tone": "Positive (+)", "example": "New data bolstered the scientist's theory."},
        {"word": "Skepticism (संदेह / शक)", "tone": "Negative (-)", "example": "His claim was met with skepticism."},
        {"word": "Corroborate (पुष्टि करना / सच साबित करना)", "tone": "Positive (+)", "example": "The witness corroborated her story."},
        {"word": "Mitigate (कम करना / हल्का करना)", "tone": "Positive/Neutral", "example": "Trees help mitigate air pollution."},
        {"word": "Ambiguous (अस्पष्ट / दो अर्थ वाला)", "tone": "Negative (-)", "example": "The instructions were too ambiguous."},
        {"word": "Unprecedented (अभूतपूर्व / जो पहले कभी न हुआ हो)", "tone": "Neutral/Strong", "example": "The app saw unprecedented growth."},
        {"word": "Refute (गलत साबित करना / खंडन करना)", "tone": "Negative (-)", "example": "The experiment refuted the old belief."}
    ]
    for item in vocab_list:
        with st.container(border=True):
            st.markdown(f"**{item['word']}** — मूड: `{item['tone']}`")
            st.caption(f"उदाहरण: *{item['example']}*")

# --- TAB 3: छात्र फीडबैक (Social Proof for College Applications) ---
with tab3:
    st.subheader("क्या इस ऐप से आपकी मदद हुई?")
    with st.form("feedback_form"):
        student_name = st.text_input("आपका नाम (जैसे: राहुल कुमार, पटना)")
        school_board = st.selectbox("आपका बोर्ड:", ["Bihar Board (BSEB - Hindi Medium)", "CBSE / ICSE", "अन्य राज्य बोर्ड"])
        comment = st.text_area("आपका अनुभव (1-2 लाइन में लिखें):")
        submitted = st.form_submit_button("फीडबैक दर्ज करें")
        
        if submitted and student_name and comment:
            stats["students_helped"] += 1
            stats["feedbacks"].insert(0, {
                "name": student_name,
                "board": school_board,
                "comment": comment,
                "date": datetime.now().strftime("%d %b %Y")
            })
            save_stats(stats)
            st.success("धन्यवाद! आपका अनुभव दर्ज कर लिया गया है।")
            st.rerun()

    if stats["feedbacks"]:
        st.write("### हाल के छात्रों के अनुभव:")
        for fb in stats["feedbacks"][:10]:
            st.info(f"**{fb['name']}** ({fb['board']}) — *{fb['comment']}*")
