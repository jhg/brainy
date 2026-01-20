import os

from django.db import transaction
from django.db.models.signals import post_delete, pre_save, post_save
from django.dispatch import receiver

from notes.models import Note, NoteChunk
from notes.tasks import delete_note_chunk_embedding, create_note_chunk_embedding


# Signals to handle note file cleanup without data loss in case of transaction rollback
# IMPORTANT: Does NOT do bulk updates of note files, and never do bulk deletes of notes, or handle first its files!

@receiver(post_delete, sender=Note)
def note_cleanup_file_on_delete(sender, instance, **kwargs):
    if instance.file:
        if os.path.isfile(instance.file.path):
            old_file_path = instance.file.path
            transaction.on_commit(lambda: os.remove(old_file_path))

@receiver(pre_save, sender=Note)
def note_cleanup_file_on_update(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old_instance = Note.objects.get(pk=instance.pk)
    except Note.DoesNotExist:
        return

    if old_instance.file and old_instance.file != instance.file:
        if os.path.isfile(old_instance.file.path):
            old_file_path = old_instance.file.path
            transaction.on_commit(lambda: os.remove(old_file_path))


@receiver(post_delete, sender=NoteChunk)
def note_chunk_cleanup_embedding_on_delete(sender, instance, **kwargs):
    note_chunk_id = instance.pk
    transaction.on_commit(lambda: delete_note_chunk_embedding.enqueue(
        note_chunk_id=str(note_chunk_id),
    ))

@receiver(post_save, sender=NoteChunk)
def note_chunk_upsert_embedding_on_save(sender, instance, created, **kwargs):
    note_chunk_id = instance.pk
    transaction.on_commit(lambda: create_note_chunk_embedding.enqueue(
        note_chunk_id=str(note_chunk_id),
    ))
