## 2. `main.py` – Streamlit-app


import streamlit as st
import pandas as pd

from dhlab_api import (
    document_corpus,
    word_concordance,
    get_word_frequencies,
)

st.set_page_config(page_title="DH-lab vibe runner", layout="wide")

st.title("DH-lab vibe runner")
st.write("### Gi manifestet til copilot https://m365.cloud.microsoft/chat/ og be den om noe")
st.write("""lag et korpus basert på agnar mykle og jens bjørneboe velg 5 bøker og finn frekvensene av ord som "kjærlighet" og "by" """)
st.write(
    "LLM-en lager koden. Denne appen kjører den i et begrenset DH-lab-miljø."
)

# --- Les manifestet og vis det ---

try:
    with open("dhlab_manifest.md", encoding="utf-8") as f:
        manifest_text = f.read()
except FileNotFoundError:
    manifest_text = "# Fant ikke dhlab_manifest.md – legg den i samme mappe som main.py."

with st.expander("📜 Manifest (kopier dette inn i Copilot/ChatGPT først)"):
    st.code(manifest_text, language="markdown")

st.markdown("---")

st.subheader("Lim inn Python-koden fra Copilot her")

example_code = """"""

code = st.text_area(
    "Python-kode generert av LLM (kun dhlab_api + pandas):",
    value=example_code,
    height=260,
)

st.markdown(
    "> Tips: Be LLM-en bruke kun document_corpus, concordance, "
    "get_word_frequencies, pd og DEFAULT_CORPUS_URNS."
)

# --- Definer et default-korpus ---

# Tilpass dette slik du vil – eller kommenter det ut hvis du vil styre det manuelt
try:
    DEFAULT_CORPUS = document_corpus(
        doctype="digibok",
        from_year=2000,
        to_year=2005,
        limit=50,
    )
    DEFAULT_CORPUS_URNS = DEFAULT_CORPUS["urn"].tolist()
except Exception as e:
    DEFAULT_CORPUS = None
    DEFAULT_CORPUS_URNS = []
    st.warning(f"Klarte ikke å lage DEFAULT_CORPUS: {e}")

# --- Begrenset exec-miljø ---

SAFE_BUILTINS = {
    "len": len,
    "min": min,
    "max": max,
    "sum": sum,
    "sorted": sorted,
    "range": range,
    "list": list,
}

SAFE_GLOBALS = {
    "__builtins__": SAFE_BUILTINS,
    "__name__": "__main__",
    "document_corpus": document_corpus,
    "word_concordance": word_concordance,
    "get_word_frequencies": get_word_frequencies,
    "pd": pd,
    "DEFAULT_CORPUS": DEFAULT_CORPUS,
    "DEFAULT_CORPUS_URNS": DEFAULT_CORPUS_URNS,
}

if st.button("▶ Kjør koden"):
    # 1) Rens bort imports og __main__-vakt
    cleaned_lines = []
    skip_block = False
    for line in code.splitlines():
        stripped = line.strip()
        # Dropp import-linjer
        if stripped.startswith("import ") or stripped.startswith("from "):
            continue
        # Dropp "if __name__ == '__main__':" og ryk klamme-nivået inn ett hakk
        if stripped.startswith("if __name__ ==") and "__main__" in stripped:
            skip_block = True
            continue
        if skip_block:
            # Fjern ett innrykk-nivå dersom linjen er innrykket
            cleaned_lines.append(line[4:] if line.startswith("    ") else line)
        else:
            cleaned_lines.append(line)

    cleaned_code = "\n".join(cleaned_lines)

    local_env = {}
    try:
        exec(cleaned_code, SAFE_GLOBALS, local_env)
    except Exception as e:
        st.error(f"Feil ved kjøring: {e}")

    else:
        st.success("Kjørte uten unntak. Under ser du objektene som ble opprettet.")
        for name, val in local_env.items():
            if isinstance(val, pd.DataFrame):
                st.subheader(f"DataFrame: `{name}`")
                st.dataframe(val)
            else:
                if name.startswith("_"):
                    continue
                st.write(f"`{name}` =", val)
