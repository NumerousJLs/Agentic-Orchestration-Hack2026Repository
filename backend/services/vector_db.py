"""
Vector database for semantic search and knowledge correlation
"""
import os
from typing import List, Dict

# Make chromadb optional due to numpy compatibility issues
try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except (ImportError, AttributeError):
    CHROMADB_AVAILABLE = False


class VectorDB:
    """Local vector database using ChromaDB"""
    
    def __init__(self):
        if not CHROMADB_AVAILABLE:
            self.client = None
            self.collection = None
            return
        
        try:
            # Use local persistent storage
            self.client = chromadb.PersistentClient(
                path="./data/chroma_db",
                settings=Settings(anonymized_telemetry=False)
            )
            self.collection = self.client.get_or_create_collection(
                name="osint_evidence",
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            print(f"VectorDB initialization error: {e}")
            self.client = None
            self.collection = None
    
    async def store_embedding(
        self,
        evidence_id: str,
        text: str,
        metadata: Dict
    ):
        """Store evidence embedding"""
        if not self.collection:
            return
        
        try:
            self.collection.add(
                ids=[evidence_id],
                documents=[text],
                metadatas=[metadata]
            )
        except Exception as e:
            print(f"Vector DB storage error: {e}")
    
    async def find_similar(
        self,
        text: str,
        n_results: int = 5
    ) -> List[Dict]:
        """Find similar evidence items"""
        if not self.collection:
            return []
        
        try:
            results = self.collection.query(
                query_texts=[text],
                n_results=n_results
            )
            
            similar_items = []
            if results['ids'] and len(results['ids'][0]) > 0:
                for i, evidence_id in enumerate(results['ids'][0]):
                    similar_items.append({
                        "evidence_id": evidence_id,
                        "distance": results['distances'][0][i] if results.get('distances') else None,
                        "metadata": results['metadatas'][0][i] if results.get('metadatas') else {}
                    })
            
            return similar_items
        except Exception as e:
            print(f"Vector DB search error: {e}")
            return []
