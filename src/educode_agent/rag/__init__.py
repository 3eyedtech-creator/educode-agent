"""RAG pipeline — chunk, embed, index, retrieve."""

from educode_agent.rag.chunker import CodeChunk, chunk_source_file, is_indexable_file
from educode_agent.rag.client import COLLECTION_NAME, create_qdrant_client
from educode_agent.rag.collections import ensure_collection
from educode_agent.rag.embedder import DeterministicEmbedder, DocumentEmbedder, create_embedder
from educode_agent.rag.indexer import IndexResult, RepositoryIndexer
from educode_agent.rag.manifest import FileManifestEntry, RagManifest
from educode_agent.rag.retriever import CodeRetriever, RetrievedChunk

__all__ = [
    "COLLECTION_NAME",
    "CodeChunk",
    "CodeRetriever",
    "DeterministicEmbedder",
    "DocumentEmbedder",
    "FileManifestEntry",
    "IndexResult",
    "RagManifest",
    "RepositoryIndexer",
    "RetrievedChunk",
    "chunk_source_file",
    "create_embedder",
    "create_qdrant_client",
    "ensure_collection",
    "is_indexable_file",
]
