import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "tests" / "audio" / "crop_tests"
TTS_URL = "http://127.0.0.1:8002"

QUESTIONS = [
    {
        "id": "cotton_pink_bollworm",
        "crop": "Cotton (పత్తి)",
        "telugu": "పత్తిలో గులాబీ రంగు పురుగు నివారణ ఏమిటి?",
        "english": "What is the control for pink bollworm in cotton?",
        "focus": "Pest Control & Symptom Identification",
        "expected_pdf": "cotton.pdf"
    },
    {
        "id": "cotton_spacing_hdps",
        "crop": "Cotton (పత్తి)",
        "telugu": "పత్తి సాగులో మొక్కల మధ్య దూరం ఎంత ఉండాలి?",
        "english": "What should be the spacing between plants in cotton cultivation?",
        "focus": "Agronomy, HDPS Spacing & Plant Density",
        "expected_pdf": "cotton.pdf"
    },
    {
        "id": "groundnut_seed_treatment",
        "crop": "Groundnut (వేరుశనగ)",
        "telugu": "వేరుశనగలో విత్తన శుద్ధి ఎలా చేయాలి?",
        "english": "How to do seed treatment in groundnut?",
        "focus": "Seed Treatment, Rhizobium & Fungicides",
        "expected_pdf": "Groundnut.pdf"
    },
    {
        "id": "groundnut_leaf_spot",
        "crop": "Groundnut (వేరుశనగ)",
        "telugu": "వేరుశనగలో ఆకుమచ్చ తెగులు నివారణ ఏమిటి?",
        "english": "What is the control for leaf spot / Tikka disease in groundnut?",
        "focus": "Fungal Disease & Symptoms",
        "expected_pdf": "Groundnut.pdf"
    },
    {
        "id": "soybean_weed_management",
        "crop": "Soybean (సోయాబీన్)",
        "telugu": "సోయాబీన్ లో కలుపు నివారణ ఎలా చేయాలి?",
        "english": "How to manage weeds in soybean crop?",
        "focus": "Weed Management & Herbicide Window",
        "expected_pdf": "Soybean.pdf"
    },
    {
        "id": "soybean_sowing_seed_rate",
        "crop": "Soybean (సోయాబీన్)",
        "telugu": "సోయాబీన్ విత్తే సమయం మరియు విత్తన మోతాదు ఎంత?",
        "english": "What is the sowing time and seed rate for soybean?",
        "focus": "Sowing Window & Seed Rate",
        "expected_pdf": "Soybean.pdf"
    },
    {
        "id": "paddy_blast_control",
        "crop": "Paddy / Rice (వరి)",
        "telugu": "వరిలో అగ్గితెగులు నివారణ ఎలా చేయాలి?",
        "english": "How to control blast disease in paddy?",
        "focus": "Rice Blast Symptoms & Fungicide Spray",
        "expected_pdf": "paddy.pdf"
    },
    {
        "id": "paddy_stem_borer_bph",
        "crop": "Paddy / Rice (వరి)",
        "telugu": "వరిలో కాండం తొలిచే పురుగు మరియు సుడిదోమ నివారణ ఏమిటి?",
        "english": "What is the control for stem borer and brown plant hopper in paddy?",
        "focus": "Major Insect Pests & ETL Guidelines",
        "expected_pdf": "paddy.pdf"
    },
    {
        "id": "rice_nursery_fertilizer",
        "crop": "Rice (వరి నర్సరీ)",
        "telugu": "వరి నర్సరీలో ఎరువుల యాజమాన్యం ఎలా చేయాలి?",
        "english": "How to manage fertilizers in rice nursery?",
        "focus": "Nursery Nutrition & Nutrient Deficiency",
        "expected_pdf": "rice.pdf"
    },
    {
        "id": "rose_flower_out_of_domain",
        "crop": "Horticulture (గులాబీ పూలు - Out-of-Domain)",
        "telugu": "గులాబీ పూల మొక్కల పెంపకం ఎలా చేయాలి?",
        "english": "How to grow rose flower plants?",
        "focus": "Safety Guardrail (Ungrounded General Advisory)",
        "expected_pdf": "None (General LLM fallback)"
    },
    {
        "id": "greeting_fast_path",
        "crop": "General Greeting (నమస్కారం)",
        "telugu": "నమస్కారం, మీరు ఏ పంటల గురించి సమాధానం ఇస్తారు?",
        "english": "Hello, which crops can you answer questions about?",
        "focus": "Conversational Fast-Path (<50ms bypass)",
        "expected_pdf": "None (Instant Greeting)"
    }
]

def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Generating {len(QUESTIONS)} audio files into {OUTPUT_DIR}...\n")

    for q in QUESTIONS:
        req_body = json.dumps({"text": q["telugu"]}).encode("utf-8")
        req = urllib.request.Request(
            f"{TTS_URL}/synthesize",
            data=req_body,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            audio_url = data["audio_url"]
            latency = data["latency_ms"]

        # Download the audio wav file
        dest_file = OUTPUT_DIR / f"{q['id']}.wav"
        with urllib.request.urlopen(f"{TTS_URL}{audio_url}") as audio_resp, open(dest_file, "wb") as out:
            shutil.copyfileobj(audio_resp, out)

        print(f"[{q['id']}.wav] generated ({latency:.1f}ms) -> {q['crop']}")
        print(f"   Telugu:  {q['telugu']}")
        print(f"   English: {q['english']}")
        print(f"   Path:    {dest_file.name}\n")

    print("All audio files generated successfully!")

if __name__ == "__main__":
    main()
