import markdown

EXTENSIONS = ["extra", "toc", "sane_lists", "smarty"]
EXTENSION_CONFIGS = {"toc": {"permalink": False, "toc_depth": "2-3"}}


def render_markdown(text: str) -> str:
    """Render a note body to HTML.

    Raw HTML passes through untouched (diagrams are inline SVG). That is safe only because
    notes are written by staff in the admin or by files in this repository, never by visitors.
    """
    if not text.strip():
        return ""
    return markdown.markdown(text, extensions=EXTENSIONS, extension_configs=EXTENSION_CONFIGS)
