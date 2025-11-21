import streamlit as st
import pandas as pd
from dhlab_api import (
    document_corpus,
    word_concordance,
    get_word_frequencies,
)

from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

# ---------------------------
# Lokal HF-modell (TinyLlama)
# ---------------------------
MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

_tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
_tokenizer.model_max_length = 4096


_model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    device_map="auto",
)
_model.config.max_length = 4096  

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
    # Naivt: ta alt etter siste 'Svar:' – kan strammes inn senere
    if "Svar:" in out:
        out = out.split("Svar:")[-1]
    return out.strip()


# ---------------------------
# Last manifest
# ---------------------------
with open("tiny_manifest.md", encoding="utf-8") as f:
    manifest_text = f.read()


# ---------------------------
# Streamlit UI
# ---------------------------
st.title("DH-lab vibe runner — direkte LLM-integrasjon (lokal modell)")

st.markdown(
    '''
Dette er en prototype av full pipeline med lokal modell:

**Naturlig språk → TinyLlama → Python-kode → kjøring → resultater**
'''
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
# Generer kode via lokal LLM
# ---------------------------
if st.button("▶ Generer Python-kode med lokal språkmodell"):
    try:
        code_from_llm = generate_code(manifest_text, user_instruction)
        st.session_state["generated_code"] = code_from_llm
    except Exception as e:
        st.error(f"Feil ved lokal modell: {e}")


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
