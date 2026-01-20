from django.conf import settings
from qdrant_client import QdrantClient
from qdrant_client.http.models import PointIdsList, PointStruct
from sentence_transformers import SentenceTransformer


def get_qdrant_client() -> QdrantClient:
    return QdrantClient(
        url=settings.QDRANT["HOST"],
        port=settings.QDRANT["PORT"],
        api_key=settings.QDRANT.get("API_KEY"),
    )


def create_note_chunk_embedding(note_chunk):
    """
    Generate the embedding for a note chunk and store it in the vector store.
    """
    model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-mpnet-base-v2')
    embedding = model.encode(note_chunk.content)

    chunk_language_codes = list(note_chunk.languages.values_list('language_code', flat=True))
    chunk_keywords = list(note_chunk.keywords.values_list('keyword', flat=True))
    payload = {
        "note_id": str(note_chunk.note.id),
        "note_chunk_id": str(note_chunk.id),
        "note_chunk_section_id": str(note_chunk.section.id) if note_chunk.section else None,
        "note_chunk_languages": chunk_language_codes,
        "note_chunk_keywords": chunk_keywords,
        "note_origin_type": note_chunk.note.origin_type,
        "note_origin_url": note_chunk.note.origin_url,
        "note_origin_file_name": note_chunk.note.origin_file_name,
    }

    client = get_qdrant_client()
    collection = settings.QDRANT["COLLECTIONS"]["NOTE_CHUNKS"]["NAME"]
    client.upsert(
        collection_name=collection,
        points=[
            PointStruct(
                id=str(note_chunk.id),
                vector=embedding.tolist(),
                payload=payload
            )
        ]
    )


def delete_note_chunk_embedding(note_chunk_id):
    """
    Delete the embedding from the vector store.
    """
    client = get_qdrant_client()
    collection = settings.QDRANT["COLLECTIONS"]["NOTE_CHUNKS"]["NAME"]
    client.delete(
        collection_name=collection,
        points_selector=PointIdsList(
            points=[str(note_chunk_id)]
        )
    )
