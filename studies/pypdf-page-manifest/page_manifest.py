"""Geometry-only manifest for trusted, writer-generated in-memory PDFs."""

from io import BytesIO
import json
import sys

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

MAX_BYTES = 1024 * 1024
MAX_PAGES = 10


def manifest(stream: BytesIO) -> tuple[dict, int]:
    """Return a complete result and exit code; caller guarantees trusted origin.

    BytesIO is a type restriction, not proof of trust. Never supply external PDF
    contents. The only malformed input supported by this demo is its test fixture.
    """
    if type(stream) is not BytesIO:
        return {"status": "error", "error": "invalid_input_type"}, 1
    if stream.getbuffer().nbytes > MAX_BYTES:
        return {"status": "error", "error": "size_limit"}, 1
    try:
        reader = PdfReader(BytesIO(stream.getvalue()), strict=True)
        if len(reader.pages) > MAX_PAGES:
            return {"status": "error", "error": "page_limit"}, 1
        pages = [
            {"page": number, "width": float(page.mediabox.width),
             "height": float(page.mediabox.height)}
            for number, page in enumerate(reader.pages, start=1)
        ]
    except PdfReadError:
        return {"status": "error", "error": "invalid_pdf"}, 1
    return {"pages": pages, "status": "ok"}, 0


def synthetic_pdf(dimensions=((100, 200), (300, 400))) -> BytesIO:
    """Generate blank pages locally, without files, metadata input or network."""
    writer = PdfWriter()
    for width, height in dimensions:
        writer.add_blank_page(width=width, height=height)
    stream = BytesIO()
    writer.write(stream)
    stream.seek(0)
    return stream


def emit(stream: BytesIO, output) -> int:
    """Write exactly one JSON result, after the entire manifest is ready."""
    result, code = manifest(stream)
    output.write(json.dumps(result, separators=(",", ":")) + "\n")
    return code


if __name__ == "__main__":
    # No path, stdin, URL or arbitrary-PDF ingestion interface.
    sys.exit(emit(synthetic_pdf(), sys.stdout))
