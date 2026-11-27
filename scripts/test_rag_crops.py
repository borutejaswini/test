import json
import requests

queries = [
    ("Chilli", "మిరపలో నల్లి నివారణ ఏమిటి"),
    ("Redgram", "కందిలో పొద పురుగు నివారణ ఏమిటి"),
    ("Bengalgram", "శనగలో వడలు తెగులు నివారణ ఏమిటి"),
    ("Maize", "మొక్కజొన్నలో కాండం దోమ నివారణ"),
    ("Groundnut", "వేరు సనగలో ఆకుమచ్చతెగులు నివారణ ఏమిటి"),
]

output_lines = ["=== TESTING END-TO-END RAG API (PORT 8000) ===\n"]

for label, q in queries:
    try:
        res = requests.post("http://127.0.0.1:8000/api/rag/query", json={"query": q, "language": "te"}, timeout=30)
        if res.status_code != 200:
            msg = f"[{label}] FAILED with status {res.status_code}: {res.text}"
            print(msg)
            output_lines.append(msg + "\n")
            continue
        data = res.json()
        grounded = data.get("answer_grounded")
        english = data.get("translated_query")
        status = data.get("status")
        sources = [s.get("source_filename") for s in data.get("sources", [])]
        answer = data.get("answer", "")
        
        info = (
            f"[{label}]\n"
            f"  Telugu Input:      {q}\n"
            f"  English Query:     {english}\n"
            f"  Grounded in Docs:  {grounded} (Status: {status})\n"
            f"  Sources Used:      {sources}\n"
            f"  Answer:            {answer[:150]}...\n"
        )
        output_lines.append(info)
        print(f"[{label}] Grounded: {grounded} | Status: {status} | Sources: {sources} | Translated: {english}")
    except Exception as e:
        print(f"[{label}] Exception: {e}")
        output_lines.append(f"[{label}] Exception: {e}\n")

with open(r"C:\Users\Harsha\OneDrive\Desktop\sdcproject\telugubridge\data\logs\rag_test_results.txt", "w", encoding="utf-8") as f:
    f.writelines(output_lines)

print("\nFull results saved to data/logs/rag_test_results.txt with UTF-8 encoding.")
