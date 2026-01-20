from django.contrib import admin

from .models import Note, NoteChunk, NoteChunkLang, NoteChunkSection, NoteChunkKeywordRelevance, NoteChunkKeyword, \
    NoteProject


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    pass


@admin.register(NoteProject)
class NoteProjectAdmin(admin.ModelAdmin):
    pass


@admin.register(NoteChunkSection)
class NoteChunkSectionAdmin(admin.ModelAdmin):
    pass


@admin.register(NoteChunk)
class NoteChunkAdmin(admin.ModelAdmin):
    pass


@admin.register(NoteChunkLang)
class NoteChunkLangAdmin(admin.ModelAdmin):
    pass


@admin.register(NoteChunkKeywordRelevance)
class NoteChunkKeywordRelevanceAdmin(admin.ModelAdmin):
    pass


@admin.register(NoteChunkKeyword)
class NoteChunkKeywordAdmin(admin.ModelAdmin):
    pass
