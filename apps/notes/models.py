import math
import re
from html import unescape

from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags

from .markdown import render_markdown

WORDS_PER_MINUTE = 220
SECTION_RE = re.compile(r'<h2 id="([^"]+)">(.*?)</h2>', re.S)


class Tag(models.Model):
    name = models.CharField(max_length=40, unique=True)
    slug = models.SlugField(max_length=40, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("notes:tag", args=[self.slug])


class NoteQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=Note.Status.PUBLISHED, published_at__lte=timezone.now())

    def listed(self):
        """Published notes, newest first, then upcoming ones in their set order."""
        return self.filter(
            models.Q(status=Note.Status.UPCOMING)
            | models.Q(status=Note.Status.PUBLISHED, published_at__lte=timezone.now())
        ).order_by(
            models.Case(
                models.When(status=Note.Status.PUBLISHED, then=0),
                default=1,
            ),
            "-published_at",
            "position",
            "title",
        )


class Note(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft (hidden)"
        UPCOMING = "upcoming", "Upcoming (listed as Soon)"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=160, unique=True)
    summary = models.CharField(
        max_length=300, help_text="One line, used in lists and link previews."
    )
    site = models.CharField(
        max_length=60, blank=True, help_text="The project this note is about, e.g. XrefCodes."
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="notes")
    body = models.TextField(
        blank=True,
        help_text="Markdown. Raw HTML is allowed, so diagrams can be inline SVG.",
    )
    body_html = models.TextField(blank=True, editable=False)
    reading_minutes = models.PositiveSmallIntegerField(default=0, editable=False)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    position = models.PositiveSmallIntegerField(
        default=0, help_text="Order among upcoming notes (lower first)."
    )
    published_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Set by import_notes so a file only overwrites the note when the file itself changes.
    source_hash = models.CharField(max_length=64, blank=True, editable=False)

    objects = NoteQuerySet.as_manager()

    class Meta:
        ordering = ["-published_at", "position", "title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.body_html = render_markdown(self.body)
        words = len(re.sub(r"<[^>]+>", " ", self.body_html).split())
        self.reading_minutes = max(1, math.ceil(words / WORDS_PER_MINUTE)) if words else 0
        if self.status == self.Status.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("notes:detail", args=[self.slug])

    @property
    def sections(self):
        """(anchor, title) for each top-level section, in order, for the page's contents."""
        return [
            (anchor, unescape(strip_tags(title)).strip())
            for anchor, title in SECTION_RE.findall(self.body_html)
        ]

    @property
    def is_live(self):
        return (
            self.status == self.Status.PUBLISHED
            and self.published_at is not None
            and self.published_at <= timezone.now()
        )
