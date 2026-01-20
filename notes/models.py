import uuid

from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
from django.db import models

from notes.utils import note_upload_path


class NoteProject(models.Model):
    """
    Project to group notes together.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'note_projects'


class NoteOriginType(models.TextChoices):
    URL = 'URL', _('URL')
    FILE = 'FILE', _('File')
    AI_MEMORY = 'AI_MEMORY', _('AI Memory')
    UNKNOWN = 'UNKNOWN', _('Unknown')


# IMPORTANT: Does NOT do bulk updates of note files, and never do bulk deletes of notes, or handle first its files!
class Note(models.Model):
    """
    Note obsidian-style in a markdown file, with relationships to metadata to help to find it.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    project = models.ForeignKey(NoteProject, on_delete=models.CASCADE, related_name='notes', blank=True, null=True)
    title = models.CharField(max_length=255, blank=True, null=True)
    file = models.FileField(upload_to=note_upload_path, blank=False, null=False)
    origin_type = models.CharField(max_length=15, blank=True, null=True, choices=NoteOriginType, default=NoteOriginType.UNKNOWN)
    origin_url = models.URLField(blank=True, null=True)
    origin_file_name = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'notes'


class NoteChunkSection(models.Model):
    """
    Section of a Note, to help with organization and context.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='sections')
    title = models.CharField(max_length=255)
    order = models.IntegerField()
    parent = models.ForeignKey('self', on_delete=models.CASCADE, related_name='children', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'note_chunk_sections'
        constraints = [
            models.UniqueConstraint(fields=['note', 'parent', 'order'], name='unique_section_order_per_note_and_parent')
        ]


class NoteChunkEmbeddingStatus(models.TextChoices):
    PENDING = 'PENDING', _('Pending')
    IN_PROGRESS = 'IN_PROGRESS', _('In Progress')
    FAILED = 'FAILED', _('Failed')
    COMPLETED = 'COMPLETED', _('Completed')


class NoteChunk(models.Model):
    """
    Chunk of a Note, to help with embeddings, RAG and search.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='chunks')
    section = models.ForeignKey(NoteChunkSection, on_delete=models.CASCADE, related_name='chunks', blank=True, null=True)
    order = models.IntegerField()
    content = models.TextField()
    embedding_status = models.CharField(max_length=15, choices=NoteChunkEmbeddingStatus, default=NoteChunkEmbeddingStatus.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'note_chunks'
        constraints = [
            models.UniqueConstraint(fields=['note', 'order'], name='unique_chunk_order_per_note')
        ]


class NoteChunkLang(models.Model):
    """
    Language of a NoteChunk, to help with language-specific processing.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    note_chunk = models.ForeignKey(NoteChunk, on_delete=models.CASCADE, related_name='languages')
    language_code = models.CharField(max_length=5)
    confidence = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'note_chunk_languages'
        constraints = [
            models.UniqueConstraint(fields=['note_chunk', 'language_code'], name='unique_language_per_note_chunk')
        ]


class NoteChunkKeywordRelevance(models.Model):
    """
    Through model to represent the relevance of a keyword to a NoteChunk.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    note_chunk = models.ForeignKey(NoteChunk, on_delete=models.CASCADE)
    keyword = models.ForeignKey('NoteChunkKeyword', on_delete=models.CASCADE)
    relevance = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'note_chunk_keywords_relevance'
        constraints = [
            models.UniqueConstraint(fields=['note_chunk', 'keyword'], name='unique_keyword_per_note_chunk')
        ]


class NoteChunkKeyword(models.Model):
    """
    Keyword extracted from a NoteChunk, to help with search and indexing.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    keyword = models.CharField(max_length=255)
    note_chunks = models.ManyToManyField(NoteChunk, related_name='keywords', through='NoteChunkKeywordRelevance')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'note_chunk_keywords'
