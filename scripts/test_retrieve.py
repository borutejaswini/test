import urllib.request
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

for q in ['cotton pink bollworm control', 'groundnut leaf spot disease control', 'cotton pink bollworm', 'groundnut leaf spot']:
    req = urllib.request.Request('http://127.0.0.1:8004/retrieve', data=json.dumps({'query': q}).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode())
        print(f"=== Query: {q} ===")
        for r in res.get('results', [])[:3]:
            print(f"  file={r.get('source_filename')} | page={r.get('page_number')} | section={r.get('section')} | faiss={r.get('faiss_score'):.4f} | reranker={r.get('reranker_score'):.4f}")
