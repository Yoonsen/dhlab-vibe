import streamlit as st
import pandas as pd
from dhlab_api import (
    document_corpus,
    word_concordance,
    get_word_frequencies,
)
from openai import OpenAI

# ---------------------------
# Init LLM-klient
# ---------------------------
client = OpenAI()  # bruker OPENAI_API_KEY fra env eller st.secrets


# ---------------------------
# Last manifest
# ---------------------------
with open("dhlab_manifest.md", encoding="utf-8") as f:
    manifest_text = f.read()


from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

_tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
_model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    device_map="auto",
)

_pipe = pipeline(
    "text-generation",
    model=_model,
    tokenizer=_tokenizer,
    max_new_tokens=256,
    do_sample=True,
    temperature=0.2,
)


def generate_code(manifest_text: str, user_instruction: str) -> str:
    """Bruk lokal HF-modell til å lage Pythonkode ut fra manifest + instruksjon."""
    system_prompt = (
        "Du er en kodegenerator for Nasjonalbibliotekets DH-lab.\n"
        "Følg reglene i manifestet. Svar KUN med gyldig Python-kode som kan kjøres i et eksisterende miljø.\n"
        "Ikke bruk import, ikke def, ikke if __name__ == '__main__'.\n\n"
        "MANIFEST:\n"
        f"{manifest_text}\n\n"
        "SLUTT PÅ MANIFEST.\n\n"
        "Brukerens forespørsel kommer nå."
    )

    full_prompt = (
        system_prompt
        + "\n\nBrukerens forespørsel:\n"
        + user_instruction
        + "\n\nSvar: (kun Python-kode)\n"
    )

    out = _pipe(full_prompt)[0]["generated_text"]
    # Naivt: ta alt etter siste 'Svar:' – du kan stramme inn senere
    if "Svar:" in out:
        out = out.split("Svar:")[-1]
    return out.strip()




# ---------------------------
# Streamlit UI
# ---------------------------
st.title("DH-lab vibe runner — direkte LLM-integrasjon")

st.markdown(
    """
Dette er en prototype av full pipeline:

**Naturlig språk → LLM → Python-kode → kjøring → resultater**
"""
)

# ---------------------------
# Input: naturlig språk
# ---------------------------
user_instruction = st.text_area(
    "1) Beskriv hva du vil gjøre (på norsk):",
    "Lag et korpus med Jon Fosse 1980–2024 og vis frekvenser for klima og miljø.",
    height=120,
)

# init session state for code
if "generated_code" not in st.session_state:
    st.session_state["generated_code"] = ""


# ---------------------------
# Generer kode via LLM
# ---------------------------
if st.button("▶ Generer Python-kode med språkmodellen"):
    system_msg = (
        "Du er en kodegenerator for Nasjonalbibliotekets DH-lab.\n"
        "Følg reglene i manifestet under. Svar KUN med Python-kode.\n\n"
        + manifest_text
    )

    try:
        resp = client.chat.completions.create(
            model="gpt-5.1-mini",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_instruction},
            ],
        )
        code_from_llm = resp.choices[0].message.content
        st.session_state["generated_code"] = code_from_llm
    except Exception as e:
        st.error(f"Feil ved kall til språkmodell: {e}")


# ---------------------------
# Kodevindu
# ---------------------------
st.subheader("2) Python-koden som skal kjøres")

code = st.text_area(
    "Du kan redigere koden før kjøring:",
    value=st.session_state.get("generated_code", ""),
    height=260,
)


# ---------------------------
# Sandbox for kjøring
# ---------------------------

SAFE_GLOBALS = {
    "document_corpus": document_corpus,
    "word_concordance": word_concordance,
    "get_word_frequencies": get_word_frequencies,
    "pd": pd,
    "DEFAULT_CORPUS": [],
    "DEFAULT_CORPUS_URNS": [],
}

# ---------------------------
# Kjør kodeknapp
# ---------------------------
if st.button("▶ Kjør koden"):
    local_env = {}
    try:
        exec(code, SAFE_GLOBALS, local_env)
    except Exception as e:
        st.error(f"Feil ved kjøring: {e}")
    else:
        st.success("Kjørte uten feil!")

        # vis alle objekter
        for name, val in local_env.items():
            if name.startswith("_"):
                continue

            if isinstance(val, pd.DataFrame):
                st.subheader(f"DataFrame: `{name}`")
                st.dataframe(val)
            else:
                st.write(f"`{name}` =", val)
