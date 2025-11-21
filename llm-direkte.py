import streamlit as st
import pandas as pd
from dhlab_api import document_corpus, word_concordance, get_word_frequencies
from openai import OpenAI  # eller annen klient

client = OpenAI()  # API-key via env eller st.secrets

# les manifest
with open("dhlab_manifest.md", encoding="utf-8") as f:
    manifest_text = f.read()

st.title("DH-lab vibe runner v2")

user_instruction = st.text_area(
    "Beskriv hva du vil gjøre (på norsk):",
    "Lag et korpus med Jon Fosse 1980–2024 og vis frekvenser for klima og miljø.",
    height=120,
)

if st.button("1) Generer kode med språkmodellen"):
    system_msg = (
        "Du er en kodegenerator for Nasjonalbibliotekets DH-lab.\n"
        "Følg reglene i manifestet under. Svar KUN med Python-kode.\n\n"
        + manifest_text
    )
    resp = client.chat.completions.create(
        model="gpt-5.1-mini",  # eller hva dere bruker
        messages=[
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_instruction},
        ],
    )
    code = resp.choices[0].message.content
    st.session_state["generated_code"] = code

code = st.text_area(
    "Python-koden som skal kjøres:",
    value=st.session_state.get("generated_code", ""),
    height=260,
)
