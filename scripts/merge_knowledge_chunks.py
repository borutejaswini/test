from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from vector_store.schemas import normalize_chunk

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed_documents"

SOURCES_ORDER = [
    "d1d3a9a2be5898c7236631d42550028f5acbea306e4311cdb26c7953881a58ea.jsonl",  # paddy.pdf (original 22 chunks)
    "70beff905192b49f4c6637e362ccb5af52f0e25770f34fc59561b86969bca440.jsonl",  # cotton.pdf
    "fddd85449dd07c392f4b46f064ed7b8caa4a9996d10b8cf9e0904c637f2a9622.jsonl",  # Groundnut.pdf
    "3c81420733652a48612a004c59407b6b7816e386904fcf72bd580a3304c35dc4.jsonl",  # Soybean.pdf
    "9a30d74b55fcea5b7da278dac67e72db332fbc58a2efdd94f21fa24e6849b47d.jsonl",  # rice.pdf
    "a9318f9c380cd1eafe8e10569d3160f9e639d8b1298ebaca4fed6774448e99c2.jsonl",  # maize.pdf
    "f724eb54b450b8672621e871981e3d5e046fde91284b67dc523c1d7afbc82bbb.jsonl",  # chilli.pdf
    "944019f85ef53a7033faacbbe65648ec99d28d1a24886c63726518daaa639fc0.jsonl",  # redgram.pdf
    "033d76b81779d6322caeab6b36b5632ac824a901ea8e35f34df315bc59250fe0.jsonl",  # bengalgram.pdf
]

def main() -> None:
    combined_chunks = []
    seen_ids = set()

    for filename in SOURCES_ORDER:
        file_path = PROCESSED_DIR / filename
        if not file_path.is_file():
            raise FileNotFoundError(f"Missing processed file: {file_path}")
        
        count = 0
        with file_path.open("r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                raw = json.loads(line)
                chunk = normalize_chunk(raw, line_no)
                chunk_id = str(chunk["chunk_id"])
                if chunk_id in seen_ids:
                    raise ValueError(f"Duplicate chunk_id: {chunk_id}")
                seen_ids.add(chunk_id)
                combined_chunks.append(chunk)
                count += 1
        print(f"Loaded {count} chunks from {filename} ({chunk['source_filename']})")

    out_file = PROCESSED_DIR / "all_crops_knowledge.jsonl"
    with out_file.open("w", encoding="utf-8") as out:
        for chunk in combined_chunks:
            out.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"\nSuccessfully wrote {len(combined_chunks)} total chunks to {out_file}")

if __name__ == "__main__":
    main()
