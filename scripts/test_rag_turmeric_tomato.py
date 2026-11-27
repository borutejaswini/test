import json
import requests

queries = [
    ("Turmeric (Rhizome Rot)", "పసుపులో కొమ్ముకుళ్ళు తెగులు నివారణ ఏమిటి"),
    ("Turmeric (Leaf Blotch)", "పసుపులో ఆకు మచ్చ తెగులు నివారణ ఏమిటి"),
    ("Tomato (Early Blight)", "టమాటలో ముందస్తు ఎండు తెగులు నివారణ ఏమిటి"),
    ("Tomato (Fruit Borer)", "టమాటలో కాయ తొలుచు పురుగు నివారణ ఏమిటి"),
    ("Chilli (Mites)", "మిరపలో నల్లి నివారణ ఏమిటి"),
    ("Redgram (Pod Borer)", "కందిలో పొద పురుగు నివారణ ఏమిటి"),
]

output_lines = ["=== TESTING END-TO-END RAG FOR TURMERIC & TOMATO (PORT 8000) ===\n"]

for label, q in queries:
    try:
        res = requests.post("http://127.0.0.1:8000/api/rag/query", json={"query": q, "language": "te"}, timeout=30)
        if res.status_code != 200:
            msg = f"[{label}] FAILED: {res.status_code} {res.text}"
            print(msg)
            output_lines.append(msg + "\n")
            continue
        data = res.json()
        grounded = data.get("answer_grounded")
        status = data.get("status")
        english = data.get("translated_query")
        sources = [s.get("source_filename") for s in data.get("sources", [])]
        answer = data.get("answer", "")
        
        info = (
            f"[{label}]\n"
            f"  Telugu Input:      {q}\n"
            f"  English Query:     {english}\n"
            f"  Grounded in Docs:  {grounded} (Status: {status})\n"
            f"  Sources Used:      {sources}\n"
            f"  Answer:            {answer[:150]}...\n\n"
        )
        output_lines.append(info)
        print(f"[{label}] Grounded: {grounded} | Sources: {sources} | Translated: {english}")
    except Exception as e:
        print(f"[{label}] Error: {e}")
        output_lines.append(f"[{label}] Error: {e}\n")

with open(r"C:\Users\Harsha\OneDrive\Desktop\sdcproject\telugubridge\data\logs\turmeric_tomato_rag_results.txt", "w", encoding="utf-8") as f:
    f.writelines(output_lines)

print("\nResults saved to data/logs/turmeric_tomato_rag_results.txt with UTF-8 encoding.")
