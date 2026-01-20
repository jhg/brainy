from django.tasks import task
from notes import qdrant
from notes.models import NoteChunk


@task
def create_note_chunk_embedding(note_chunk_id):
    note_chunk = NoteChunk.objects.get(pk=note_chunk_id)
    qdrant.create_note_chunk_embedding(note_chunk)


@task
def delete_note_chunk_embedding(note_chunk_id):
    qdrant.delete_note_chunk_embedding(note_chunk_id)
