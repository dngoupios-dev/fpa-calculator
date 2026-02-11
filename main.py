import streamlit as st
import google.generativeai as genai
import os

# 1. ΡΥΘΜΙΣΕΙΣ ΣΕΛΙΔΑΣ (UI)
st.set_page_config(page_title="AI Email Pro", page_icon="🚀", layout="wide")

# 2. ΣΥΝΔΕΣΗ ME TO AI
try:
    api_key = os.environ["GOOGLE_API_KEY"]
    genai.configure(api_key=api_key)
except KeyError:
    st.error("⚠️ Λείπει το GOOGLE_API_KEY!")
    st.stop()

# 3. ΜΝΗΜΗ (SESSION STATE)
if "history" not in st.session_state:
    st.session_state.history = []

# --- SIDEBAR (Είσοδος) ---
with st.sidebar:
    st.header("⚙️ Ρυθμίσεις")
    model_choice = st.selectbox("Μοντέλο:", ["Gemini 2.5 Flash", "Gemini 2.0 Flash"])

    # Αντιστοίχιση μοντέλων
    model_map = {
        "Gemini 2.5 Flash": "models/gemini-2.5-flash", 
        "Gemini 2.0 Flash": "models/gemini-2.0-flash"
    }

    tone = st.select_slider("Ύφος:", ["Φιλικό", "Χαλαρό", "Επαγγελματικό", "Επίσημο"], value="Επαγγελματικό")
    language = st.radio("Γλώσσα:", ["Ελληνικά", "English"], horizontal=True)
    length = st.radio("Μήκος:", ["Σύντομο", "Κανονικό", "Αναλυτικό"], index=1)

    if st.button("🗑️ Καθαρισμός Ιστορικού"):
        st.session_state.history = []
        st.rerun()

# --- ΚΥΡΙΩΣ ΜΕΡΟΣ ---
st.title("🚀 AI Email Architect")
st.markdown("Δημιούργησε, επεξεργάσου και κατέβασε επαγγελματικά emails.")

# Χωρίζουμε την οθόνη σε 2 στήλες (Input και Output)
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Τα Δεδομένα σου")
    recipient = st.text_input("Παραλήπτης:", placeholder="π.χ. Διευθυντής Προσωπικού")
    topic = st.text_area("Θέμα / Σημεία κλειδιά:", height=150, placeholder="π.χ. Ζητάω άδεια για Παρασκευή...")

    generate_btn = st.button("✨ Δημιουργία Email", type="primary", use_container_width=True)

with col2:
    st.subheader("📧 Το Αποτέλεσμα")

    if generate_btn and topic and recipient:
        with st.spinner("Γράφω..."):
            # PROMPT ENGINEERING (Η Διόρθωση)
            prompt = f"""
            Είσαι επαγγελματίας γραμματέας. Γράψε ένα email.

            ΛΕΠΤΟΜΕΡΕΙΕΣ:
            - Προς: {recipient}
            - Θέμα: {topic}
            - Ύφος: {tone}
            - Γλώσσα: {language}
            - Μήκος: {length} (Αν είναι 'Αναλυτικό', γράψε τουλάχιστον 3 παραγράφους).

            ΟΔΗΓΙΕΣ:
            1. Μην βάλεις placeholders.
            2. Ξεκίνα με προσφώνηση και κλείσε με υπογραφή.
            3. Προσάρμοσε το λεξιλόγιο στο ύφος.
            """

            try:
                # Κλήση στο AI
                model = genai.GenerativeModel(model_map[model_choice])
                response = model.generate_content(prompt)
                email_text = response.text

                # Εμφάνιση
                st.text_area("Προεπισκόπηση:", value=email_text, height=300)

                # Αποθήκευση στη μνήμη
                st.session_state.history.insert(0, {"to": recipient, "topic": topic, "body": email_text})

                # DOWNLOAD BUTTON
                st.download_button(
                    label="💾 Κατέβασε το (.txt)",
                    data=email_text,
                    file_name="email_draft.txt",
                    mime="text/plain"
                )

            except Exception as e:
                st.error(f"Σφάλμα: {e}")

# --- ΙΣΤΟΡΙΚΟ (Κάτω από τις στήλες) ---
st.divider()
if st.session_state.history:
    st.caption("📜 Πρόσφατο Ιστορικό")
    for email in st.session_state.history:
        with st.expander(f"Προς: {email['to']} | Θέμα: {email['topic'][:30]}..."):
            st.text(email['body']) 