"""Put official PDF/TXT/MD files in data/docs, then: python -m src.rag.ingest"""
from pypdf import PdfReader
from src.config import DOCS
from src.rag.search import collection

def read(path):
    if path.suffix.lower() == ".pdf":
        return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")

def main():
    col = collection()
    for path in DOCS.iterdir():
        if path.suffix.lower() not in {".pdf", ".txt", ".md"}:
            continue
        text = read(path)
        chunks = [text[i:i + 1000] for i in range(0, len(text), 850)]
        if not chunks:
            continue
        col.upsert(ids=[f"{path.name}-{i}" for i in range(len(chunks))],
                   documents=["passage: " + c for c in chunks],
                   metadatas=[{"source": path.name}] * len(chunks))
        print(path.name, len(chunks), "chunks")

if __name__ == "__main__":
    main()
