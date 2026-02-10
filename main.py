import streamlit as st
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
import io

st.set_page_config(page_title="Υπολογιστής ΦΠΑ", page_icon="📊")

# --- ΜΝΗΜΗ ---
if 'history' not in st.session_state:
    st.session_state.history = []

st.title("📊 Υπολογιστής ΦΠΑ Pro")
st.markdown("---")

# --- SIDEBAR ---
st.sidebar.header("⚙️ Ρυθμίσεις")
litourgia = st.sidebar.radio("Τι υπολογισμό να κάνω;", 
                             ["Πρόσθεση ΦΠΑ", "Αποφορολόγηση"])
fpa = st.sidebar.number_input("Ποσοστό ΦΠΑ (%):", value=24.0)
timi = st.sidebar.number_input("Ποσό (€):", min_value=0.0)

# --- ΥΠΟΛΟΓΙΣΜΟΣ ---
if st.sidebar.button("Υπολογισμός"):
    if litourgia == "Πρόσθεση ΦΠΑ":
        teliki = timi * (1 + (fpa / 100))
        raw_val = teliki
        res_text = f"{teliki:.2f} €"
        op_desc = f"{timi}€ + {fpa}% ΦΠΑ"
        category = "Πρόσθεση ΦΠΑ"

        st.info(f"Αρχικό Ποσό: {timi} €")
        st.success(f"📌 Τελική Τιμή: {res_text}")
    else:
        arxiki = timi / (1 + (fpa / 100))
        raw_val = arxiki
        res_text = f"{arxiki:.2f} €"
        op_desc = f"{timi}€ αποφορολόγηση ({fpa}%)"
        category = "Αποφορολόγηση"

        st.info(f"Τελικό Ποσό: {timi} €")
        st.success(f"📌 Αρχική Τιμή (καθαρή): {res_text}")

    now = datetime.now()
    new_entry = {
        "Ημερομηνία": now.strftime("%d/%m/%Y"),
        "Ώρα": now.strftime("%H:%M:%S"),
        "Πράξη": op_desc,
        "Αποτέλεσμα": res_text,
        "Κατηγορία": category,
        "Ποσό": raw_val
    }
    st.session_state.history.insert(0, new_entry)

# --- ΑΝΑΛΥΣΗ & EXPORT ---
st.markdown("---")
st.subheader("📈 Ανάλυση & Εξαγωγή")

if len(st.session_state.history) > 0:
    df = pd.DataFrame(st.session_state.history)

    # 1. Φίλτρα
    col1, col2 = st.columns(2)
    with col1:
        filtro = st.selectbox("Φίλτρο Δεδομένων:", ["Όλα", "Πρόσθεση ΦΠΑ", "Αποφορολόγηση"])

    if filtro == "Όλα":
        df_filtered = df
    else:
        df_filtered = df[df['Κατηγορία'] == filtro]

    # --- ΔΗΜΙΟΥΡΓΙΑ ΓΡΑΦΗΜΑΤΟΣ ---
    if not df_filtered.empty:
        # Δημιουργία Figure Object
        fig, ax = plt.subplots(figsize=(8, 4))

        colors = ['#4CAF50' if x == "Πρόσθεση ΦΠΑ" else '#FF5722' for x in df_filtered['Κατηγορία']]
        ax.bar(df_filtered['Ώρα'], df_filtered['Ποσό'], color=colors)

        ax.set_ylabel('Ποσό (€)')
        ax.set_title(f'Ιστορικό: {filtro}')
        plt.xticks(rotation=45)
        plt.tight_layout() # Αυτό βοηθάει να μην κόβονται τα γράμματα

        # Εμφάνιση στην οθόνη
        st.pyplot(fig)

        # --- ΕΠΙΛΟΓΕΣ ΛΗΨΗΣ (ΔΙΟΡΘΩΜΕΝΟ) ---
        col_img1, col_img2 = st.columns([1, 2])
        with col_img1:
            format_type = st.radio("Μορφή:", ["PNG", "PDF"])

        with col_img2:
            # Αποθήκευση στη μνήμη
            img_buffer = io.BytesIO()

            # Η ΔΙΟΡΘΩΣΗ: Χρησιμοποιούμε το 'fig.savefig' αντί για 'plt.savefig'
            fig.savefig(img_buffer, format=format_type.lower(), bbox_inches='tight')
            img_buffer.seek(0)

            st.write("") 
            st.write("") 
            st.download_button(
                label=f"📥 Λήψη ({format_type})",
                data=img_buffer,
                file_name=f"grafima.{format_type.lower()}",
                mime=f"image/{format_type.lower()}" if format_type == "PNG" else "application/pdf"
            )
    else:
        st.warning("Δεν υπάρχουν δεδομένα για εμφάνιση.")

    # --- ΠΙΝΑΚΑΣ & ΛΗΨΗ CSV ---
    st.markdown("### 📋 Δεδομένα")
    csv = df_filtered.to_csv(index=False).encode('utf-8')

    col_table1, col_table2 = st.columns([3, 1])
    with col_table1:
        with st.expander("Προβολή Πίνακα", expanded=True):
            st.dataframe(df_filtered[["Ημερομηνία", "Ώρα", "Πράξη", "Αποτέλεσμα"]], 
                         use_container_width=True)

    with col_table2:
        st.write("") 
        st.download_button(
            label="📥 Λήψη CSV",
            data=csv,
            file_name="istoriko.csv",
            mime="text/csv",
        )

else:
    st.write("Κάνε υπολογισμούς για να ενεργοποιηθούν τα εργαλεία.") 