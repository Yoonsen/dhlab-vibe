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
