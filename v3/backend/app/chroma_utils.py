import json
import uuid
from typing import List, Dict, Any, Optional, Union

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama.embeddings import OllamaEmbeddings

import os

_chroma_client = None
_embedding_model = None

# Path to store ChromaDB data locally
CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chroma_db")


def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = OllamaEmbeddings(model="embeddinggemma:latest")
    return _embedding_model


def get_chroma_client():
    global _chroma_client
    if _chroma_client is None:
        import chromadb
        _chroma_client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    return _chroma_client



def get_vectorstore(collection_name: str = "general_collection") -> Chroma:
    return Chroma(
        client=get_chroma_client(),
        collection_name=collection_name,
        embedding_function=get_embedding_model(),
        collection_metadata={"hnsw:space": "cosine"},
    )


def process_metadata(metadata: Dict[str, Any]) -> Dict[str, Union[str, int, float, bool]]:
    processed = {}
    for key, value in metadata.items():
        if isinstance(value, (str, int, float, bool)):
            processed[str(key)] = value
        elif value is not None:
            processed[str(key)] = str(value)
    return processed


def add_documents(documents: List[Dict[str, Any]], collection_name: str = "general_collection") -> bool:
    try:
        vectorstore = get_vectorstore(collection_name)
        processed_docs = []
        vector_ids = []

        for data in documents:
            content = str(data["content"])
            processed_metadata = process_metadata(data["metadata"])
            doc = Document(page_content=content, metadata=processed_metadata)
            processed_docs.append(doc)
            vector_ids.append(str(uuid.uuid4()))

        if processed_docs:
            vectorstore.add_documents(processed_docs, ids=vector_ids)
        return True
    except Exception as e:
        print(f"Error adding documents: {e}")
        return False


def search_similar_documents(
        query: str,
        top_k: int = 5,
        collection_name: str = "general_collection",
) -> List[Dict[str, Any]]:
    try:
        vectorstore = get_vectorstore(collection_name)
        results = vectorstore.similarity_search_with_score(query=query, k=top_k)
        return [
            {
                "rank": i + 1,
                "content": doc.page_content,
                "score": float(score)
            }
            for i, (doc, score) in enumerate(results)
        ]
    except Exception as e:
        print(f"Error searching: {e}")
        return []


def delete_collection(collection_name: str = "general_collection") -> bool:
    try:
        get_chroma_client().delete_collection(collection_name)
        return True
    except Exception as e:
        print(f"Error deleting collection: {e}")
        return False


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


# def ingest_course_text(course_text: str, conversation_id: int) -> bool:
#     collection_name = f"conv_{conversation_id}"
#     chunks = chunk_text(course_text)
#     documents = [
#         {
#             "content": chunk,
#             "metadata": {
#                 "id": f"conv-{conversation_id}-chunk-{i}",
#                 "conversation_id": str(conversation_id),
#                 "chunk_index": i,
#             }
#         }
#         for i, chunk in enumerate(chunks)
#     ]
#     return add_documents(documents, collection_name=collection_name)

def ingest_course_pdf(pdf_path: str, conversation_id: int) -> bool:
    """Parse PDF page by page and store each page as a document in ChromaDB."""
    from PyPDF2 import PdfReader

    try:
        reader = PdfReader(pdf_path)
        collection_name = f"conv_{conversation_id}"
        documents = []

        print("=" * 60)
        print("INGESTION DU COURS")
        print(f"Mode PDF: {pdf_path}")
        print(f"Nombre de pages: {len(reader.pages)}")

        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            if not text or not text.strip():
                print(f"  [Page {page_num + 1}] (vide, ignorée)")
                continue

            print(f"  [Page {page_num + 1}] ({len(text)} cars)")

            documents.append({
                "content": text.strip(),
                "metadata": {
                    "id": f"conv-{conversation_id}-page-{page_num + 1}",
                    "conversation_id": str(conversation_id),
                    "page_number": page_num + 1,
                    "total_pages": len(reader.pages),
                }
            })

        if not documents:
            print("No text extracted from PDF")
            return False

        result = add_documents(documents, collection_name=collection_name)
        print(f"Cours indexe et sauvegarde! ({len(documents)} documents)")

        # Print all documents
        print("=" * 60)
        print(f"CHROMADB SESSION: {collection_name}")
        print_collection_documents(collection_name)

        return result

    except Exception as e:
        print(f"Error ingesting PDF: {e}")
        return False

def print_collection_documents(collection_name: str) -> None:
    """Print all documents in a collection with details."""
    try:
        vectorstore = get_vectorstore(collection_name)
        collection = vectorstore._collection

        results = collection.get(include=["metadatas", "documents"])
        total = len(results["ids"])

        print(f"Total Documents: {total}")
        print("=" * 60)

        for i in range(total):
            doc_id = results["ids"][i]
            metadata = results["metadatas"][i] if results["metadatas"] else None
            content = results["documents"][i] if results["documents"] else None

            print(f"\n  Document {i + 1}:")
            print(f"    ID:       {doc_id}")
            print(f"    Metadata: {metadata}")
            if content:
                preview = content[:500].replace("\n", "\n              ")
                print(f"    Contenu:  {preview}")
            print("-" * 40)

    except Exception as e:
        print(f"Error printing collection: {e}")
