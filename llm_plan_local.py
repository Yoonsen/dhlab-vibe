import json
import streamlit as st
import pandas as pd

from dhlab_api import (
    document_corpus,
    word_concordance,
    get_word_frequencies,
)

from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

# ---------------------------------------------------------
# Lokal HF-modell (TinyLlama) brukt som PLAN-generator
# ---------------------------------------------------------

MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"


@st.cache_resource(show_spinner=True)
def load_local_model():
    tokenizer = AutoModelForCausalLM.from_pretrained  # dummy to avoid runtime here


# Denne filen er ment for bruk i ditt eget miljø.
# Bytt ut load_local_model-implementasjonen med den reelle modellen der du kjører appen.

