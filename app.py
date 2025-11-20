import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Analyse TVA - Cloud", layout="wide")

st.title("📊 Analyse TVA – Version Cloud (sans OCR)")
st.markdown("Cette version permet d'ajouter, modifier et marquer comme payées les factures déjà connues.")

OUTPUT_FILE = "factures_pdf_validées.xlsx"

# ======================
# CHARGEMENT DES DONNÉES
# ======================
def charger_base():
    if os.path.exists(OUTPUT_FILE):
        try:
            df = pd.read_excel(OUTPUT_FILE)
        except:
            df = pd.DataFrame(columns=["Fournisseur", "Numéro de facture", "Date", "Montant HT", "Montant TTC", "Net à payer", "Date de paiement"])
    else:
        df = pd.DataFrame(columns=["Fournisseur", "Numéro de facture", "Date", "Montant HT", "Montant TTC", "Net à payer", "Date de paiement"])

    if "Date de paiement" not in df.columns:
        df["Date de paiement"] = pd.NaT

    return df

def sauvegarder(df):
    df.to_excel(OUTPUT_FILE, index=False)

df_factures = charger_base()

# ======================
# AJOUT / MODIFICATION
# ======================
st.subheader("➕ Ajouter ou modifier une facture")

with st.form("form_ajout"):
    fournisseur = st.text_input("Fournisseur")
    numero = st.text_input("Numéro de facture")
    date_facture = st.text_input("Date")
    ht = st.text_input("Montant HT")
    ttc = st.text_input("Montant TTC")
    net = st.text_input("Net à payer")
    submit = st.form_submit_button("💾 Enregistrer")

if submit and numero.strip():
    # Supprimer un éventuel doublon existant
    df_factures = df_factures[df_factures["Numéro de facture"].astype(str).str.upper() != numero.strip().upper()]

    nouvelle_ligne = {
        "Fournisseur": fournisseur,
        "Numéro de facture": numero,
        "Date": date_facture,
        "Montant HT": ht,
        "Montant TTC": ttc,
        "Net à payer": net,
        "Date de paiement": pd.NaT
    }

    df_factures = pd.concat([df_factures, pd.DataFrame([nouvelle_ligne])], ignore_index=True)
    sauvegarder(df_factures)
    st.success("✅ Facture enregistrée.")
    st.rerun()

# ======================
# MARQUER COMME PAYÉE
# ======================

st.subheader("💼 Paiement des factures")

afficher_toutes = st.checkbox("Afficher aussi les factures payées")

df_affichage = df_factures if afficher_toutes else df_factures[df_factures["Date de paiement"].isna()]
df_affichage = df_affichage[df_affichage["Numéro de facture"].notna()]

if df_affichage.empty:
    st.info("🎉 Aucune facture à afficher.")
else:
    num = st.selectbox("Sélectionner une facture :", df_affichage["Numéro de facture"])

    ligne = df_factures[df_factures["Numéro de facture"] == num].iloc[0]
    date_payee = ligne["Date de paiement"]

    if pd.isna(date_payee):
        if st.button("💸 Marquer comme payée"):
            df_factures.loc[df_factures["Numéro de facture"] == num, "Date de paiement"] = datetime.now().date()
            sauvegarder(df_factures)
            st.success("💰 Facture marquée comme payée.")
            st.rerun()
    else:
        st.write(f"Déjà payée le : **{date_payee}**")
        if st.button("❌ Supprimer la date de paiement"):
            df_factures.loc[df_factures["Numéro de facture"] == num, "Date de paiement"] = pd.NaT
            sauvegarder(df_factures)
            st.success("🔁 Paiement annulé.")
            st.rerun()

# ======================
# TÉLÉCHARGEMENT
# ======================
st.subheader("📥 Télécharger le fichier complet")

if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, "rb") as f:
        st.download_button(
            label="📥 Télécharger les factures validées",
            data=f.read(),
            file_name="factures_pdf_validées.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
