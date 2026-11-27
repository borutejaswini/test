import requests

test_queries = [
    ("Turmeric Rhizome Rot", "turmeric rhizome rot pythium metalaxyl mancozeb drench"),
    ("Turmeric Leaf Blotch", "turmeric leaf blotch taphrina azoxystrobin difenoconazole"),
    ("Tomato Early Blight", "tomato early blight alternaria solani mancozeb chlorothalonil"),
    ("Tomato Fruit Borer", "tomato fruit borer helicoverpa armigera chlorantraniliprole coragen"),
    ("Chilli Thrips", "chilli thrips yellow mite control measures"),
    ("Maize Shoot Fly", "maize shoot fly stem borer management"),
]

print("=== TESTING FAISS + RERANKER RETRIEVAL (PORT 8004) ===")
for label, q in test_queries:
    res = requests.post("http://127.0.0.1:8004/retrieve", json={"query": q, "top_k": 4}).json()
    print(f"\n[{label}] Query: '{q}'")
    for idx, r in enumerate(res.get("results", []), 1):
        doc = r.get("source_filename")
        page = r.get("page_number")
        sec = r.get("section")
        f_score = round(r.get("faiss_score", 0), 3)
        r_score = round(r.get("reranker_score", 0), 3)
        snippet = (r.get("text") or "").replace("\n", " ")[:100]
        print(f"  {idx}. {doc} (p.{page}) [{sec}] | faiss={f_score}, reranker={r_score}")
        print(f"     \"{snippet}...\"")
