from __future__ import annotations

import json
import urllib.request
import sys

sys.stdout.reconfigure(encoding="utf-8")

TEST_CASES = [
    {
        "crop": "Cotton",
        "query": "పత్తిలో గులాబీ రంగు పురుగు నివారణ ఏమిటి?",
        "expected_source": "cotton.pdf",
        "should_be_grounded": True,
    },
    {
        "crop": "Groundnut",
        "query": "వేరుశనగలో ఆకుమచ్చ తెగులు నివారణ ఏమిటి?",
        "expected_source": "Groundnut.pdf",
        "should_be_grounded": True,
    },
    {
        "crop": "Soybean",
        "query": "సోయాబీన్ లో కలుపు నివారణ ఎలా చేయాలి?",
        "expected_source": "Soybean.pdf",
        "should_be_grounded": True,
    },
    {
        "crop": "Paddy / Rice",
        "query": "వరిలో అగ్గితెగులు నివారణ ఎలా చేయాలి?",
        "expected_source": ["paddy.pdf", "rice.pdf"],
        "should_be_grounded": True,
    },
    {
        "crop": "Unsupported Crop (Rose)",
        "query": "గులాబీ పూల మొక్కల పెంపకం ఎలా చేయాలి?",
        "expected_source": None,
        "should_be_grounded": False,
    },
]

def main() -> None:
    url = "http://127.0.0.1:8000/api/rag/query"
    all_passed = True

    for tc in TEST_CASES:
        crop = tc["crop"]
        q = tc["query"]
        print(f"\n=======================================================")
        print(f"Testing: {crop}")
        print(f"Query: {q}")
        payload = json.dumps({"query": q}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            print(f"FAILED request: {exc}")
            all_passed = False
            continue

        grounded = data.get("answer_grounded")
        status = data.get("status")
        trans = data.get("translated_query")
        ans_te = data.get("answer_telugu")
        ans_en = data.get("answer_english")
        sources = data.get("sources", [])

        print(f"Status: {status}")
        print(f"Translated query: {trans}")
        print(f"Grounded: {grounded}")
        print(f"Source count: {len(sources)}")
        for s in sources[:2]:
            print(f"  Source file: {s.get('source_filename')}, Section: {s.get('section')}, Page: {s.get('page_number')}")
        print(f"Telugu Answer: {ans_te[:200]}...")
        print(f"English Summary: {ans_en[:150]}...")

        # Assertions
        if tc["should_be_grounded"]:
            if not grounded:
                print(f"ERROR: Expected grounded=True for {crop}, got False")
                all_passed = False
            expected = tc["expected_source"]
            if isinstance(expected, str):
                expected = [expected]
            hit = any(s.get("source_filename") in expected for s in sources)
            if not hit:
                print(f"ERROR: Expected source in {expected}, but got {[s.get('source_filename') for s in sources]}")
                all_passed = False
            else:
                print(f"SUCCESS: Grounded verified against {expected}")
        else:
            if grounded:
                print(f"ERROR: Expected grounded=False for unsupported crop, got True")
                all_passed = False
            else:
                print(f"SUCCESS: Correctly identified as general answer / ungrounded")

    print(f"\n=======================================================")
    if all_passed:
        print("ALL MULTI-CROP RAG TESTS PASSED!")
    else:
        print("SOME TESTS FAILED.")
        sys.exit(1)

if __name__ == "__main__":
    main()
