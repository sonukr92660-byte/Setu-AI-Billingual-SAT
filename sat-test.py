import streamlit as st
import streamlit.components.v1 as components
from google import genai
import json, time

def show_test_page(api_key):
    if st.button("⬅️ वापस Home पर जाएं"):
        st.session_state["page"] = "home"
        st.rerun()

    st.subheader("📝 Digital SAT Test Practice")
    with st.expander("🧮 Desmos कैलकुलेटर खोलें (यहीं हल करें)"):
        components.iframe("https://desmos.com", height=400)

    test_type = st.radio("अभ्यास का तरीका चुनें:", [
        "🎯 1. टॉपिक-वाइज़ पार्ट प्रैक्टिस (हर पार्ट में 20 प्रश्न)",
        "🏆 2. फुल-लेंथ टेस्ट (कुल 98 प्रश्न: Section A & B)"
    ])

    # =========================================================
    # MODE 1: TOPIC-WISE PART BY PART (20 QUESTIONS PER PART)
    # =========================================================
    if "टॉपिक-वाइज़" in test_type:
        topic = st.selectbox("विषय (Topic) चुनें:", [
            "English: Grammar & Punctuation",
            "English: Reading & Author's Purpose (लेखक का उद्देश्य)",
            "English: Vocabulary in Context",
            "English: Essay / Student Notes",
            "Science & Data Graphs",
            "Math: Algebra & Equations",
            "Math: Quadratics & Polynomials",
            "Math: Geometry & Trigonometry"
        ])

        if st.session_state.get("current_topic") != topic:
            st.session_state["current_topic"] = topic
            st.session_state["part_num"] = 1
            st.session_state.pop("part_questions", None)
            st.session_state["part_submitted"] = False

        part_no = st.session_state.get("part_num", 1)
        start_q = (part_no - 1) * 20 + 1
        end_q = part_no * 20

        st.info(f"📌 **{topic}** — **Part {part_no}** (सीरियल नंबर: **Q{start_q} से Q{end_q}** तक • कुल 20 प्रश्न)")

        if st.button(f"🚀 Part {part_no} के 20 प्रश्न शुरू करें (Q{start_q}–Q{end_q})", type="primary", use_container_width=True):
            if not api_key:
                st.error("⚠️ कृपया पहले API Key डालें।")
            else:
                with st.spinner(f"AI द्वारा {topic} के Part {part_no} (20 प्रश्न) तैयार हो रहे हैं..."):
                    try:
                        client = genai.Client(api_key=api_key)
                        p = (
                            f"Generate exactly 20 unique, authentic Digital SAT multiple-choice questions for Part {part_no} on the topic: '{topic}'. "
                            "Keep passages concise so all 20 questions load fast and cleanly. "
                            'Return ONLY a valid JSON list without markdown blocks: [{"q": "Question text", "opts": ["A) ...", "B) ...", "C) ...", "D) ..."], "ans": "A) ...", "exp": "Short Hindi explanation & trick"}]'
                        )
                        res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=p)
                        clean_j = res.text.strip().replace("```json", "").replace("```", "").strip()
                        st.session_state["part_questions"] = json.loads(clean_j)
                        st.session_state["part_submitted"] = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"प्रश्न बनाने में त्रुटि हुई, कृपया दोबारा बटन दबाएं: {e}")

        if "part_questions" in st.session_state:
            q_list = st.session_state["part_questions"]
            st.markdown("---")
            u_ans = {}

            for i, item in enumerate(q_list):
                serial_no = start_q + i
                st.markdown(f"#### Q{serial_no}. {item['q']}")
                u_ans[i] = st.radio(
                    f"Q{serial_no} का उत्तर चुनें:",
                    item["opts"],
                    key=f"p{part_no}_q{serial_no}"
                )
                st.divider()

            if st.button(f"✅ Part {part_no} सबमिट करें और नंबर (Marks) देखें", type="primary", use_container_width=True):
                st.session_state["part_submitted"] = True
                st.rerun()

            if st.session_state.get("part_submitted"):
                total_q = len(q_list)
                correct_q = sum(1 for i, item in enumerate(q_list) if u_ans[i] == item["ans"])
                wrong_q = total_q - correct_q
                percent = round((correct_q / total_q) * 100, 1)

                st.balloons()
                st.markdown(f"### 🏆 Part {part_no} स्कोरकार्ड (Result)")
                m1, m2, m3 = st.columns(3)
                m1.metric("कुल नंबर (Marks)", f"{correct_q} / {total_q}")
                m2.metric("सही / गलत", f"✅ {correct_q} | ❌ {wrong_q}")
                m3.metric("प्रतिशत (Score %)", f"{percent}%")

                for i, item in enumerate(q_list):
                    serial_no = start_q + i
                    is_right = u_ans[i] == item["ans"]
                    mark = "✅ (+1 नंबर)" if is_right else "❌ (0 नंबर)"
                    with st.expander(f"{mark} | Q{serial_no} — सही उत्तर: {item['ans']}"):
                        st.write(f"**आपका उत्तर:** {u_ans[i]}")
                        st.info(f"**हिंदी अर्थ व ट्रिक:** {item['exp']}")

                st.markdown("---")
                if st.button(f"➡️ Part {part_no + 1} के अगले 20 प्रश्न बनाएं (Q{end_q + 1}–Q{end_q + 20})", type="primary", use_container_width=True):
                    st.session_state["part_num"] = part_no + 1
                    st.session_state.pop("part_questions", None)
                    st.session_state["part_submitted"] = False
                    st.rerun()

    # =========================================================
    # MODE 2: FULL-LENGTH 98 QUESTIONS (SECTIONS A & B)
    # =========================================================
    else:
        st.markdown("### 🏆 Full-Length Digital SAT (98 Questions)")
        if "sat_scores" not in st.session_state:
            st.session_state["sat_scores"] = {"Eng A": 0, "Eng B": 0, "Math A": 0, "Math B": 0}

        sc = st.session_state["sat_scores"]
        eng_correct = sc["Eng A"] + sc["Eng B"]
        math_correct = sc["Math A"] + sc["Math B"]
        total_correct = eng_correct + math_correct

        eng_scaled = 200 + int((eng_correct / 54) * 600)
        math_scaled = 200 + int((math_correct / 44) * 600)
        total_scaled = eng_scaled + math_scaled

        # पूरा SAT स्कोरकार्ड (400 - 1600 स्केल पर)
        c1, c2, c3 = st.columns(3)
        c1.metric("कुल SAT नंबर", f"{total_scaled} / 1600", f"{total_correct}/98 सही")
        c2.metric("English (54 Q)", f"{eng_scaled} / 800", f"A:{sc['Eng A']}/27, B:{sc['Eng B']}/27")
        c3.metric("Math (44 Q)", f"{math_scaled} / 800", f"A:{sc['Math A']}/22, B:{sc['Math B']}/22")

        modules = {
            "English Section A (Module 1 - Q1 to Q27 | 32 Mins)": ("Eng A", 27, 32, 1, "Digital SAT Reading & Writing Module 1 (Grammar, Vocab, Author Purpose, Essay Notes)"),
            "English Section B (Module 2 - Q28 to Q54 | 32 Mins)": ("Eng B", 27, 32, 28, "Digital SAT Reading & Writing Module 2 (Harder Reading, Science Passages, Synthesis)"),
            "Math Section A (Module 1 - Q55 to Q76 | 35 Mins)": ("Math A", 22, 35, 55, "Digital SAT Math Module 1 (Algebra, Linear Equations, Ratios)"),
            "Math Section B (Module 2 - Q77 to Q98 | 35 Mins)": ("Math B", 22, 35, 77, "Digital SAT Math Module 2 (Quadratics, Geometry, Trigonometry, Data)")
        }

        selected_mod = st.selectbox("सेक्शन (Section) चुनें:", list(modules.keys()))
        mod_key, q_count, mins, start_serial, mod_desc = modules[selected_mod]

        if st.button(f"🚀 {mod_key} शुरू करें ({q_count} प्रश्न • {mins} मिनट)", type="primary", use_container_width=True):
            if not api_key:
                st.error("⚠️ कृपया पहले API Key डालें।")
            else:
                with st.spinner(f"{mod_key} के {q_count} प्रश्न तैयार हो रहे हैं..."):
                    try:
                        client = genai.Client(api_key=api_key)
                        p = (
                            f"Generate exactly {q_count} authentic {mod_desc} MCQs. Keep passages concise. "
                            'Return ONLY raw JSON list: [{"q": "Question", "opts": ["A) ...", "B) ...", "C) ...", "D) ..."], "ans": "A) ...", "exp": "Short Hindi explanation"}]'
                        )
                        res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=p)
                        clean_text = res.text.strip().replace("```json", "").replace("```", "").strip()
                        st.session_state["mod_questions"] = json.loads(clean_text)
                        st.session_state["active_mod_key"] = mod_key
                        st.session_state["end_time"] = time.time() + (mins * 60)
                        st.session_state["mod_submitted"] = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"त्रुटि हुई, कृपया दोबारा प्रयास करें: {e}")

        if "mod_questions" in st.session_state and st.session_state.get("active_mod_key") == mod_key:
            rem_sec = max(0, int(st.session_state["end_time"] - time.time()))
            m_left, s_left = divmod(rem_sec, 60)

            col_t1, col_t2 = st.columns([3, 1])
            col_t1.warning(f"⏱️ बचा हुआ समय: **{m_left:02d}:{s_left:02d} मिनट**")
            if col_t2.button("🔄 समय देखें"):
                st.rerun()

            q_list = st.session_state["mod_questions"]
            u_ans = {}
            for i, item in enumerate(q_list):
                s_no = start_serial + i
                st.markdown(f"#### Q{s_no}. {item['q']}")
                u_ans[i] = st.radio(f"Q{s_no} विकल्प:", item["opts"], key=f"{mod_key}_q{s_no}")
                st.divider()

            if st.button(f"🏁 {mod_key} सबमिट करें और नंबर देखें", type="primary", use_container_width=True):
                score = sum(1 for i, item in enumerate(q_list) if u_ans[i] == item["ans"])
