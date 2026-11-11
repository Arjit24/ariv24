from django.contrib import admin

from .models import Note, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ["title", "site", "status", "published_at", "reading_minutes", "updated_at"]
    list_filter = ["status", "site", "tags"]
    search_fields = ["title", "summary", "body"]
    prepopulated_fields = {"slug": ["title"]}
    filter_horizontal = ["tags"]
    readonly_fields = ["reading_minutes", "updated_at"]
    fieldsets = [
        (None, {"fields": ["title", "slug", "summary", "site", "tags"]}),
        ("Publishing", {"fields": ["status", "position", "published_at"]}),
        ("Body", {"fields": ["body"]}),
        ("Info", {"fields": ["reading_minutes", "updated_at"], "classes": ["collapse"]}),
    ]
