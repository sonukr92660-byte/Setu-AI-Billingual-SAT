import streamlit as st
import streamlit.components.v1 as components
from google import genai
from PIL import Image
import json

st.set_page_config(page_title="Setu-AI | SAT Bridge", page_icon="🌉", layout="centered")

# आसान और साफ़ CSS
st.markdown("""
<style>
.card {border:1px solid #ddd; border-radius:12px; overflow:hidden; margin:12px 0; background:#fff;}
.card-top {background:#1D63B8; color:white; padding:8px 14px; font-size:12px; font-weight:bold;}
.card-body {padding:14px; color:#1E3A8A;}
</style>
""", unsafe_allow_html=True)

# API Key
api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    api_key = st.text_input("🔑 अपनी Gemini API Key डालें:", type="password")

if "page" not in st.session_state:
    st.session_state["page"] = "home"

st.title("🌉 Setu-AI")
st.caption("बिहार बोर्ड और हिंदी मीडियम छात्रों के लिए SAT प्रैक्टिस और डिकोडर")

# ================= 1. HOME PAGE =================
if st.session_state["page"] == "home":
    c1, c2, c3 = st.columns([5, 1, 1])
    q_input = c1.text_input("Ask", placeholder="🔍 Ask a question...", label_visibility="collapsed")
    if c2.button("🎙️"):
        st.session_state["page"] = "solve"
        st.rerun()
    if c3.button("📸"):
        st.session_state["page"] = "solve"
        st.rerun()

    if q_input:
        st.session_state["q_text"] = q_input
        st.session_state["page"] = "solve"
        st.rerun()

    st.markdown("""
    <div class="card">
        <div class="card-top">TEST PREPARATION</div>
        <div class="card-body">
            <h3 style="margin:0;">☑️ Digital SAT Practice</h3>
            <p style="margin:4px 0 0 0; color:#555;">Topic-wise practice & full-length tests</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_left, col_right = st.columns([2, 1])
    col_left.write("**Test Practice** (सभी विषय + Desmos)")
    if col_right.button("Start", type="primary", use_container_width=True):
        st.session_state["page"] = "test"
        st.rerun()

    st.divider()
    b1, b2 = st.columns(2)
    if b1.button("🔍 सवाल डिकोड करें", use_container_width=True):
        st.session_state["page"] = "solve"
        st.rerun()
    if b2.button("🧮 Desmos कैलकुलेटर", use_container_width=True):
        st.session_state["page"] = "calc"
        st.rerun()

# ================= 2. SOLVE QUESTION =================
elif st.session_state["page"] == "solve":
    if st.button("⬅️ Home"):
        st.session_state["page"] = "home"
        st.rerun()

    st.subheader("🔍 सवाल का हिंदी अर्थ और ट्रिक जानें")
    img_file = st.file_uploader("फोटो अपलोड करें (या नीचे टेक्स्ट लिखें):", type=["jpg", "png", "jpeg"])
    q_text = st.text_area("सवाल यहाँ लिखें:", value=st.session_state.get("q_text", ""), height=120)

    if st.button("🚀 हल निकालें", type="primary", use_container_width=True):
        if not api_key:
            st.error("कृपया पहले API Key डालें।")
        else:
            with st.spinner("Setu-AI जवाब तैयार कर रहा है..."):
                client = genai.Client(api_key=api_key)
                prompt = "Explain this SAT question in simple Hindi for Bihar Board students: 1. Correct Answer 2. Simple Hindi Meaning 3. 15-Second Shortcut Trick 4. Why other options are wrong."
                content = [Image.open(img_file), prompt] if img_file else f"{prompt}\n\n{q_text}"
                res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=content)
                st.markdown(res.text)

# ================= 3. TEST PRACTICE =================
elif st.session_state["page"] == "test":
    if st.button("⬅️ Home"):
        st.session_state["page"] = "home"
        st.rerun()

    st.subheader("📝 Digital SAT Test Practice")
    with st.expander("🧮 Desmos कैलकुलेटर खोलें"):
        components.iframe("https://desmos.com", height=400)

    test_type = st.radio("टेस्ट चुनें:", ["टॉपिक-वाइज़ प्रैक्टिस", "फुल-लेंथ टेस्ट (5 प्रश्न)"])

    if test_type == "टॉपिक-वाइज़ प्रैक्टिस":
        topic = st.selectbox("विषय चुनें:", [
            "English: Grammar & Punctuation",
            "English: Author's Purpose & Reading",
            "English: Essay / Student Notes",
            "Science & Data Graphs",
            "Math: Algebra & Equations",
            "Math: Geometry & Trigonometry"
        ])
        if st.button("🎯 नया सवाल बनाएं", type="primary", use_container_width=True):
            client = genai.Client(api_key=api_key)
            p = f'Create 1 Digital SAT MCQ on {topic}. Return ONLY JSON: {{"q": "question", "opts": ["A) ...", "B) ...", "C) ...", "D) ..."], "ans": "A) ...", "exp": "Hindi explanation"}}'
            res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=p)
            st.session_state["tq"] = json.loads(res.text.strip().replace("```json", "").replace("```", ""))

        if "tq" in st.session_state:
            data = st.session_state["tq"]
            st.write(data["q"])
            choice = st.radio("उत्तर चुनें:", data["opts"])
            if st.button("✅ चेक करें"):
                if choice == data["ans"]:
                    st.success("सही उत्तर! 🎉")
                else:
                    st.error(f"गलत! सही उत्तर है: {data['ans']}")
                st.info(data["exp"])

    else:
        if st.button("🚀 5 प्रश्नों का फुल टेस्ट शुरू करें", type="primary", use_container_width=True):
            client = genai.Client(api_key=api_key)
            p = 'Create 5 mixed Digital SAT MCQs (Grammar, Author, Science, Algebra, Geometry). Return ONLY JSON list: [{"q": "...", "opts": ["A) ...", "B) ...", "C) ...", "D) ..."], "ans": "A) ...", "exp": "Hindi explanation"}]'
            res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=p)
            st.session_state["fq"] = json.loads(res.text.strip().replace("```json", "").replace("```", ""))

        if "fq" in st.session_state:
            user_ans = {}
            for i, item in enumerate(st.session_state["fq"]):
                st.write(f"**Q{i+1}.** {item['q']}")
                user_ans[i] = st.radio(f"विकल्प Q{i+1}:", item["opts"], key=f"q{i}")
            if st.button("🏁 टेस्ट सबमिट करें", type="primary"):
                score = sum(1 for i, item in enumerate(st.session_state["fq"]) if user_ans[i] == item["ans"])
                st.success(f"आपका स्कोर: {score} / 5")
                for i, item in enumerate(st.session_state["fq"]):
                    st.info(f"**Q{i+1} सही उत्तर ({item['ans']}):** {item['exp']}")

# ================= 4. CALCULATOR =================
elif st.session_state["page"] == "calc":
    if st.button("⬅️ Home"):
        st.session_state["page"] = "home"
        st.rerun()
    st.subheader("🧮 Desmos Graphing Calculator")
    components.iframe("https://desmos.com", height=450)

