import os
import chromadb
from fastembed import TextEmbedding

class FastEmbedFunction(chromadb.EmbeddingFunction):
    """Embedding function lokal yang sangat ringan dan stabil untuk Python 3.13"""
    def __init__(self):
        self.model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

    def __call__(self, input: list[str]) -> list[list[float]]:
        embeddings = list(self.model.embed(input))
        return [emb.tolist() for emb in embeddings]

class KnowledgeStore:
    def __init__(self, persist_dir: str = "agent/chroma_db"):
        os.makedirs(persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        
        # Gunakan FastEmbed lokal
        self.embedding_fn = FastEmbedFunction()
        
        self.collection = self.client.get_or_create_collection(
            name="sre_runbooks",
            embedding_function=self.embedding_fn
        )

    def ingest_document(self, file_path: str):
        """Membaca file Markdown SOP dan menyimpannya ke Vector DB"""
        if not os.path.exists(file_path):
            print(f"❌ File tidak ditemukan: {file_path}")
            return

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        doc_id = os.path.basename(file_path)
        
        self.collection.upsert(
            documents=[content],
            metadatas=[{"source": doc_id}],
            ids=[doc_id]
        )
        print(f"✅ Berhasil memasukkan SOP ke Vector DB: {doc_id}")

    def query_runbook(self, query: str, n_results: int = 1) -> str:
        """Mencari potongan SOP yang paling mirip dengan insiden yang terjadi"""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        if results and results["documents"] and len(results["documents"][0]) > 0:
            return results["documents"][0][0]
        return "Tidak ditemukan SOP yang relevan."

if __name__ == "__main__":
    print("🧠 Menginisialisasi Vector Database ChromaDB (FastEmbed)...")
    store = KnowledgeStore()
    
    # 1. Simpan SOP ke Vector DB
    store.ingest_document("agent/knowledge/runbook-oom.md")
    
    # 2. Cari SOP berdasarkan error K8s
    query = "Pod crash with exit code 137 OOMKilled memory limit"
    print(f"\n🔎 Melakukan Vector Search dengan query: '{query}'")
    sop_found = store.query_runbook(query)
    
    print("\n📖 SOP YANG DITEMUKAN OLEH RAG:")
    print("=" * 50)
    print(sop_found)
    print("=" * 50)