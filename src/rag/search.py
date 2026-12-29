from src.config import ROOT

STORE = str(ROOT / "data/chroma")

def collection():
    import chromadb
    from chromadb.utils import embedding_functions
    ef = embedding_functions.SentenceTransformerEmbeddingFunction("intfloat/multilingual-e5-small")
    return chromadb.PersistentClient(path=STORE).get_or_create_collection("docs", embedding_function=ef)

def search_documents(query: str):
    """Search official guides about procedures, regulations and ownership (not market numbers)."""
    try:
        res = collection().query(query_texts=["query: " + query], n_results=4)
    except Exception:
        return {"error": "document search is not set up"}
    return [{"text": t, "source": m["source"]}
            for t, m in zip(res["documents"][0], res["metadatas"][0])]
