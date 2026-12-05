import streamlit as st
import streamlit.components.v1 as components
from google import genai
from PIL import Image
from sat_test import show_test_page

st.set_page_config(page_title="Setu-AI | Digital SAT", page_icon="🌉", layout="centered")

# साफ़ और आधुनिक CSS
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
st.caption("बिहार बोर्ड व हिंदी मीडियम छात्रों के लिए SAT तैयारी और शॉर्टकट डिकोडर")

# ================= 1. HOME PAGE =================
if st.session_state["page"] == "home":
    c1, c2, c3 = st.columns([5, 1, 1])
    q_input = c1.text_input("Ask", placeholder="🔍 सवाल लिखें या पूछें...", label_visibility="collapsed")
    if c2.button("🎙️", help="बोलकर या टेक्स्ट से पूछें"):
        st.session_state["page"] = "solve"
        st.rerun()
    if c3.button("📸", help="फोटो अपलोड करें"):
        st.session_state["page"] = "solve"
        st.rerun()

    if q_input:
        st.session_state["q_text"] = q_input
        st.session_state["page"] = "solve"
        st.rerun()

    # Digital SAT Practice Card
    st.markdown("""
    <div class="card">
        <div class="card-top">TEST PREPARATION</div>
        <div class="card-body">
            <h3 style="margin:0;">☑️ Digital SAT Practice</h3>
            <p style="margin:4px 0 0 0; color:#555;">Topic-wise & 98-Question Full-Length Test</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_left, col_right = st.columns([2, 1])
    col_left.write("**Test Practice** *(98 प्रश्न • 4 मॉड्यूल • टाइमर)*")
    if col_right.button("Start", type="primary", use_container_width=True):
        st.session_state["page"] = "test"
        st.rerun()

    st.divider()

    # मुख्य टूल्स: सवाल हल, तैयारी गाइड और कैलकुलेटर
    b1, b2, b3 = st.columns(3)
    if b1.button("🔍 सवाल हल & ट्रिक", use_container_width=True):
        st.session_state["page"] = "solve"
        st.rerun()
    if b2.button("📖 तैयारी कैसे करें?", use_container_width=True):
        st.session_state["page"] = "guide"
        st.rerun()
    if b3.button("🧮 Desmos", use_container_width=True):
        st.session_state["page"] = "calc"
        st.rerun()

# ================= 2. QUESTION SOLUTION & SHORTCUT TRICKS =================
elif st.session_state["page"] == "solve":
    if st.button("⬅️ वापस Home पर जाएं"):
        st.session_state["page"] = "home"
        st.rerun()

    st.subheader("🔍 सवाल का हल और 15-सेकंड शॉर्टकट ट्रिक")
    img_file = st.file_uploader("सवाल का फोटो या स्क्रीनशॉट अपलोड करें:", type=["jpg", "png", "jpeg"])
    q_text = st.text_area("या सवाल और विकल्प (A, B, C, D) यहाँ लिखें:", value=st.session_state.get("q_text", ""), height=130)

    if st.button("🚀 हल और शॉर्टकट ट्रिक निकालें", type="primary", use_container_width=True):
        if not api_key:
            st.error("कृपया पहले API Key डालें।")
        elif not img_file and not q_text.strip():
            st.warning("कृपया पहले फोटो अपलोड करें या सवाल लिखें।")
        else:
            with st.spinner("Setu-AI आसान हिंदी में हल और ट्रिक तैयार कर रहा है..."):
                client = genai.Client(api_key=api_key)
                prompt = (
                    "You are 'Setu-AI', a bilingual SAT tutor for Hindi-medium Bihar Board students. "
                    "Explain this question in simple, clear Hindi (with English keywords in brackets) using these 4 exact headings:\n"
                    "1. ✅ **सही उत्तर (Correct Answer)**\n"
                    "2. 📖 **सवाल का आसान हिंदी अर्थ (Simple Hindi Meaning)**\n"
                    "3. ⚡ **15-सेकंड शॉर्टकट ट्रिक (Shortcut Trick)**\n"
                    "4. ❌ **बाकी विकल्प गलत क्यों हैं (Why Others Are Wrong)**"
                )
                content = [Image.open(img_file), prompt] if img_file else f"{prompt}\n\n{q_text}"
                res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=content)
                st.markdown(res.text)

# ================= 3. SAT PREPARATION INSTRUCTIONS (तैयारी कैसे करें) =================
elif st.session_state["page"] == "guide":
    if st.button("⬅️ वापस Home पर जाएं"):
        st.session_state["page"] = "home"
        st.rerun()

    st.subheader("📖 हिंदी मीडियम छात्रों के लिए SAT तैयारी गाइड")
    st.info("बिहार बोर्ड या किसी भी हिंदी मीडियम बैकग्राउंड से होते हुए भी आप सही रणनीति से **1450+ स्कोर** ला सकते हैं। नीचे दिए गए 4 चरणों का पालन करें:")

    with st.expander("चरण 1: Digital SAT के पैटर्न को समझें (98 प्रश्न • 1600 अंक)", expanded=True):
        st.write("""
        * **कुल समय:** 2 घंटे 14 मिनट (कोई नेगेटिव मार्किंग नहीं है—इसलिए कोई भी प्रश्न खाली न छोड़ें)।
        * **Reading & Writing (800 अंक):** इसमें 2 सेक्शन (Module A और B) होते हैं। हर सेक्शन में **27 प्रश्न** और **32 मिनट** मिलते हैं।
        * **Math (800 अंक):** इसमें भी 2 सेक्शन (Module A और B) होते हैं। हर सेक्शन में **22 प्रश्न** और **35 मिनट** मिलते हैं।
        """)

    with st.expander("चरण 2: English (Reading & Writing) की तैयारी कैसे करें?"):
        st.write("""
        * **लंबे गद्यांश से न डरें:** Digital SAT में अब छोटे-छोटे 1 पैराग्राफ वाले सवाल आते हैं। पहले **सवाल की आखिरी लाइन** पढ़ें कि पूछा क्या गया है।
        * **Grammar के नियम पक्के करें:** Punctuation (कौमा, सेमीकॉलन), Subject-Verb Agreement और Transitions (However, Therefore) से सीधे 10-12 सवाल आते हैं।
        * **Student Notes (Essay Synthesis):** इसमें बुलेट पॉइंट्स दिए होते हैं। पूरा पैराग्राफ पढ़ने के बजाय सीधे प्रश्न के लक्ष्य (Goal) से विकल्प मिलाएं।
        """)

    with st.expander("चरण 3: Math और Desmos कैलकुलेटर का जादू"):
        st.write("""
        * **बिहार बोर्ड का फायदा:** हिंदी मीडियम के छात्रों का गणित (Algebra और Geometry) पहले से मज़बूत होता है—आपको बस अंग्रेजी के शब्दों (जैसे *Integer, Slope, Intercept, Parallel*) का मतलब समझना है।
        * **Desmos कैलकुलेटर सीखें:** परीक्षा में स्क्रीन पर Desmos कैलकुलेटर मिलता है। समीकरण (Equations) हल करने के लिए पेन चलाने के बजाय ग्राफ़ बनाकर उत्तर निकालें।
        """)

    with st.expander("चरण 4: इस ऐप (Setu-AI) का रोज़ाना उपयोग कैसे करें?"):
        st.write("""
        1. **पहले 15 दिन:** 'Test Practice' में जाकर **टॉपिक-वाइज़ प्रैक्टिस** से रोज़ हर टॉपिक के 5-5 सवाल हल करें।
        2. **डाउट क्लियर करें:** जो सवाल समझ न आए, उसका फोटो खींचकर **'सवाल हल & ट्रिक'** में डालें और उसकी 15-सेकंड की ट्रिक नोट करें।
        3. **आखिरी महीने में:** हर रविवार को **98 प्रश्नों वाला फुल-लेंथ टेस्ट (Section A & B)** टाइमर लगाकर दें।
        """)

# ================= 4. TEST PRACTICE (sat_test.py से लोड) =================
elif st.session_state["page"] == "test":
    show_test_page(api_key)

# ================= 5. DESMOS CALCULATOR =================
elif st.session_state["page"] == "calc":
    if st.button("⬅️ वापस Home पर जाएं"):
        st.session_state["page"] = "home"
        st.rerun()
    st.subheader("🧮 Desmos Graphing Calculator")
    components.iframe("https://desmos.com", height=450)
