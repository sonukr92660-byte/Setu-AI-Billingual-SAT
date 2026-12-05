# 🌉 Setu-AI (सेतु-AI): Bilingual SAT & STEM Decoder

**Bridging the Linguistic Divide for Hindi-Medium & Bihar Board Students**  
*Built from scratch on a 5-inch smartphone by Sonu Kumar (Patna, Bihar, India)*

🔗 **Live Web App:** [Launch Setu-AI on Streamlit](https://streamlit.app) *(Replace with your full Streamlit URL)*

---

## 🎯 The Problem
Millions of bright high school students in rural and semi-urban India—particularly those studying under the **Bihar School Examination Board (BSEB)** and other Hindi-medium state boards—possess strong analytical minds but face a massive language barrier when preparing for global standardized tests like the **Digital SAT** and advanced **STEM** curricula. Existing prep resources are overwhelmingly expensive and written in complex academic English.

## 💡 The Solution: Setu-AI
**Setu-AI** ("Setu" means *Bridge* in Hindi) is a free, mobile-first AI tutor designed specifically for Hindi-medium students. Instead of mere word-for-word translation, it acts as a conceptual bridge by providing:
1. **Simple Spoken Hindi Explanations:** Breaks down dense English passages and math word problems into relatable, everyday Hindi while retaining key English terminology in brackets.
2. **15-Second Shortcut Tricks:** Teaches rapid elimination strategies, tone matching, and Desmos graphing techniques tailored for the Digital SAT.
3. **Distractor Analysis:** Explains concisely why each incorrect option is a trap.
4. **High-Frequency SAT Vocabulary Vault:** Curated list of recurring SAT words with Hindi meanings, emotional tone indicators (`+`/`-`), and context sentences.

---

## 🛠️ Technical Architecture & Constraints
- **Frontend & Deployment:** Python, Streamlit (Mobile-First Responsive UI)
- **AI Engine:** Google Gemini (`gemini-2.5-flash` via `google-genai` SDK)
- **Development Environment:** Coded, debugged, and deployed entirely on a **5-inch Android smartphone** using mobile browser tools and GitHub—demonstrating resourcefulness and low-bandwidth accessibility.

---

## 📊 Community Impact & Vision
- **Target Audience:** Underserved Hindi-medium high school students in Patna and across Bihar.
- **Built-in Impact Tracker:** Live counter tracking questions decoded and student feedback to measure real-world educational outcomes.
- **Next Steps:** Expanding the vocabulary module, adding voice-to-text support for students who struggle with typing English, and integrating persistent cloud storage for student progress.

---

## 🚀 How to Run Locally
```bash
git clone https://github.com
cd Setu-AI-Billingual-SAT
pip install -r requirements.txt
streamlit run app.py
```
*(Requires a free `GEMINI_API_KEY` from Google AI Studio configured in `.streamlit/secrets.toml`.)*
