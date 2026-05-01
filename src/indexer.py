"""Document indexing and vector search module."""
import chromadb
from sentence_transformers import SentenceTransformer
import re


class DocumentIndexer:
    def __init__(self, db_path="./chroma_db"):
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection = self.client.get_or_create_collection("documents")
    
    def _chunk_text(self, text: str, chunk_size=500, overlap=50) -> list:
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence.split())
            if current_length + sentence_length > chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                # Keep overlap sentences
                overlap_words = sum(len(s.split()) for s in current_chunk)
                while overlap_words > overlap and len(current_chunk) > 1:
                    removed = current_chunk.pop(0)
                    overlap_words -= len(removed.split())
                current_length = overlap_words
            
            current_chunk.append(sentence)
            current_length += sentence_length
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
    
    def index_document(self, doc_id: str, text: str, metadata: dict = None):
        chunks = self._chunk_text(text)
        if not chunks:
            return 0
        
        embeddings = self.encoder.encode(chunks).tolist()
        chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{**(metadata or {}), 'chunk_index': i, 'doc_id': doc_id} for i in range(len(chunks))]
        
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )
        return len(chunks)
    
    def search(self, query: str, n_results: int = 5):
        query_embedding = self.encoder.encode([query]).tolist()
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            include=['documents', 'metadatas', 'distances']
        )
        return results
    
    def delete_document(self, doc_id: str):
        self.collection.delete(where={"doc_id": doc_id})
    
    def get_stats(self):
        count = self.collection.count()
        return {"total_chunks": count}
    
    def clear_all(self):
        self.client.delete_collection("documents")
        self.collection = self.client.get_or_create_collection("documents")