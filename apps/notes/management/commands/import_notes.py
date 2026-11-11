import hashlib
from datetime import UTC, datetime, time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from django.utils.text import slugify

from apps.notes.models import Note, Tag

KEYS = {"title", "summary", "slug", "site", "tags", "status", "position", "published"}


def parse_file(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise CommandError(f"{path.name}: missing front matter (first line must be ---)")
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        raise CommandError(f"{path.name}: front matter is not closed with ---") from None

    meta = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        key = key.strip()
        if not sep:
            raise CommandError(f"{path.name}: front matter line has no colon: {line!r}")
        if key not in KEYS:
            raise CommandError(f"{path.name}: unknown front matter key {key!r}")
        meta[key] = value.strip()
    for key in ("title", "summary"):
        if not meta.get(key):
            raise CommandError(f"{path.name}: {key} is required")
    body = "\n".join(lines[end + 1 :]).removeprefix("\n")
    return meta, body


def parse_published(value: str, name: str) -> datetime:
    moment = parse_datetime(value)
    if moment is None:
        day = parse_date(value)
        if day is None:
            raise CommandError(f"{name}: published must be YYYY-MM-DD or an ISO datetime")
        moment = datetime.combine(day, time.min)
    if timezone.is_naive(moment):
        moment = moment.replace(tzinfo=UTC)
    return moment


class Command(BaseCommand):
    """Load notes from Markdown files in content/notes/.

    The files in the repository are the source. A note is only overwritten when its file
    changes, so a quick fix made in the admin stays until the file is edited (or --force).
    """

    help = "Create or update notes from Markdown files with front matter."

    def add_arguments(self, parser):
        parser.add_argument("paths", nargs="*", help="Files or folders (default: content/notes)")
        parser.add_argument("--force", action="store_true", help="Re-import unchanged files.")
        parser.add_argument("--dry-run", action="store_true", help="Report without saving.")
        parser.add_argument(
            "--prune",
            action="store_true",
            help="Delete notes imported from a file that no longer exists (admin-only notes stay).",
        )

    def handle(self, *args, **options):
        if options["prune"] and options["paths"]:
            raise CommandError("--prune only works on the whole content/notes folder.")
        files = self.collect(options["paths"] or [settings.BASE_DIR / "content" / "notes"])
        counts = {"created": 0, "updated": 0, "unchanged": 0}
        with transaction.atomic():
            seen = set()
            for path in files:
                result, slug = self.import_file(path, options["force"])
                seen.add(slug)
                counts[result] += 1
                self.stdout.write(f"{result} {slug}")
            if options["prune"]:
                # Only notes that came from a file carry a source_hash.
                gone = Note.objects.exclude(source_hash="").exclude(slug__in=seen)
                for slug in gone.values_list("slug", flat=True):
                    self.stdout.write(f"deleted {slug}")
                counts["deleted"] = gone.delete()[1].get("notes.Note", 0)
            if options["dry_run"]:
                transaction.set_rollback(True)
        summary = ", ".join(f"{n} {k}" for k, n in counts.items())
        self.stdout.write(
            self.style.SUCCESS(summary + (" (dry run)" if options["dry_run"] else ""))
        )

    def collect(self, paths) -> list[Path]:
        files = []
        for raw in paths:
            path = Path(raw)
            if path.is_dir():
                files.extend(sorted(p for p in path.glob("*.md") if not p.name.startswith("_")))
            elif path.is_file():
                files.append(path)
            else:
                raise CommandError(f"Not found: {path}")
        return files

    def import_file(self, path: Path, force: bool) -> tuple[str, str]:
        meta, body = parse_file(path)
        slug = meta.get("slug") or path.stem
        digest = hashlib.sha256(path.read_bytes()).hexdigest()

        note = Note.objects.filter(slug=slug).first()
        if note and note.source_hash == digest and not force:
            return "unchanged", slug
        result = "updated" if note else "created"
        note = note or Note(slug=slug)

        status = meta.get("status", Note.Status.DRAFT)
        if status not in Note.Status.values:
            raise CommandError(
                f"{path.name}: status must be one of {', '.join(Note.Status.values)}"
            )
        try:
            position = int(meta.get("position", 0))
        except ValueError:
            raise CommandError(f"{path.name}: position must be a whole number") from None

        note.title = meta["title"]
        note.summary = meta["summary"]
        note.site = meta.get("site", "")
        note.body = body
        note.status = status
        note.position = position
        if meta.get("published"):
            note.published_at = parse_published(meta["published"], path.name)
        note.source_hash = digest
        note.save()

        names = [n.strip() for n in meta.get("tags", "").split(",") if n.strip()]
        tags = [Tag.objects.get_or_create(slug=slugify(n), defaults={"name": n})[0] for n in names]
        note.tags.set(tags)
        return result, slug
