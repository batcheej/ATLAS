import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any
from app.services.llm_client import OllamaClient
import uuid

class OllamaEmbeddingFunction(chromadb.EmbeddingFunction):
    def __init__(self, client: OllamaClient, model_name: str = "nomic-embed-text"):
        self.client = client
        self.model_name = model_name

    def __call__(self, input: chromadb.Documents) -> chromadb.Embeddings:
        embeddings = []
        for text in input:
            embeddings.append(self.client.embed(self.model_name, text))
        return embeddings

class RAGPipeline:
    def __init__(self, persist_directory: str = "chroma_db", collection_name: str = "aitlg_docs"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.ollama_client = OllamaClient()
        self.embedding_fn = OllamaEmbeddingFunction(self.ollama_client)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn
        )

    def add_documents(self, documents: List[Dict[str, Any]]):
        """
        Add processed text segments to the vector store.
        documents: List of dicts with 'content', 'page', 'source'.
        """
        ids = [str(uuid.uuid4()) for _ in documents]
        documents_text = [doc['content'] for doc in documents]
        metadatas = [{"page": doc['page'], "source": doc['source']} for doc in documents]

        self.collection.add(
            documents=documents_text,
            metadatas=metadatas,
            ids=ids
        )

    def query(self, query_text: str, n_results: int = 5) -> List[str]:
        """
        Retrieve relevant documents for a query.
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        return results['documents'][0] if results['documents'] else []
