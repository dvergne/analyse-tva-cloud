import streamlit as st
import pandas as pd
import os
from datetime import datetime

# Configuration de l'app
st.set_page_config(page_title="Analyse TVA - Cloud", layout="wide")
st.title("📊 Analyse TVA – Version Cloud")
st.markdown("Déposez votre **fichier Grand Livre (Excel)** pour analyser et enregistrer les factures.")

output_path = "factures_validées.xlsx"

# --- Upload fichier Grand Livre ---
uploaded_file = st.file_uploader("📁 Charger le fichier Grand Livre (Excel)", type=["xlsx"])

if uploaded_file:
    try:
        df_gl = pd.read_excel(uploaded_file)
        st.success("📄 Fichier Grand Livre chargé avec succès.")
        st.dataframe(df_gl, use_container_width=True)
    except Exception as e:
        st.error(f"❌ Erreur de lecture du fichier : {e}")

# --- Lecture des factures déjà enregistrées ---
try:
    df_factures = pd.read_excel(output_path)
except FileNotFoundError:
    df_factures = pd.DataFrame(columns=[
        "Fournisseur", "Numéro de facture", "Date", "Montant HT",
        "Montant TTC", "Net à payer", "Date de paiement"
    ])

# --- Saisie / correction facture ---
st.markdown("## ✏️ Ajouter ou corriger une facture")

with st.form("form_saisie"):
    fournisseur = st.text_input("Fournisseur")
    numero = st.text_input("Numéro de facture")
    date = st.text_input("Date")
    ht = st.text_input("Montant HT")
    ttc = st.text_input("Montant TTC")
    net = st.text_input("Net à payer")
    submit = st.form_submit_button("💾 Enregistrer")

if submit:
    if numero.strip():
        df_factures = df_factures[df_factures["Numéro de facture"].astype(str).str.strip().str.upper() != numero.strip().upper()]
        new_row = {
            "Fournisseur": fournisseur,
            "Numéro de facture": numero,
            "Date": date,
            "Montant HT": ht,
            "Montant TTC": ttc,
            "Net à payer": net,
            "Date de paiement": pd.NaT
        }
        df_factures = pd.concat([df_factures, pd.DataFrame([new_row])], ignore_index=True)
        df_factures.to_excel(output_path, index=False)
        st.success("✅ Facture enregistrée.")

# --- Téléchargement fichier Excel final ---
if os.path.exists(output_path):
    with open(output_path, "rb") as f:
        st.download_button(
            label="📥 Télécharger les factures validées",
            data=f.read(),
            file_name="factures_validées.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# --- Nettoyage ---
if st.button("🧹 Supprimer les lignes vides"):
    df_factures = df_factures[df_factures["Numéro de facture"].notna()]
    df_factures = df_factures[df_factures["Numéro de facture"].astype(str).str.strip() != ""]
    df_factures.to_excel(output_path, index=False)
    st.success("✨ Nettoyage effectué.")
    st.rerun()

# --- Paiement ---
st.markdown("## 💸 Marquer une facture comme payée")

try:
    if "Date de paiement" not in df_factures.columns:
        df_factures["Date de paiement"] = pd.NaT

    df_non_payees = df_factures[df_factures["Date de paiement"].isna()]
    df_non_payees = df_non_payees[df_non_payees["Numéro de facture"].astype(str).str.strip() != ""]

    if df_non_payees.empty:
        st.info("🎉 Aucune facture en attente de paiement.")
    else:
        selected = st.selectbox("Choisir une facture :", df_non_payees["Numéro de facture"])
        if st.button("💰 Marquer comme payée"):
            df_factures.loc[df_factures["Numéro de facture"] == selected, "Date de paiement"] = datetime.now().date()
            df_factures.to_excel(output_path, index=False)
            st.success(f"Facture {selected} marquée comme payée.")
            st.rerun()

except Exception as e:
    st.error(f"❌ Erreur : {e}")

