# Synthetic PDF page manifest

This example uses pypdf to write blank pages to an in-memory stream and read
their page numbers and media-box dimensions. It reports dimensions in the
document's default PDF user-space units and emits a single JSON object.

```json
{"pages":[{"page":1,"width":100.0,"height":200.0},{"page":2,"width":300.0,"height":400.0}],"status":"ok"}
```

## Run the example

With Python 3.11 and an active virtual environment, run from this directory:

```sh
python -m pip install -r requirements.txt
python -B page_manifest.py
python -B test_page_manifest.py
```

Installation downloads the pinned pypdf release. The tests use generated blank
pages and a plain non-PDF string for error handling. The test process rejects
network socket creation.

## Input and output

The demo accepts only trusted, locally generated PDF streams up to 1 MiB and
10 pages. The caller is responsible for their provenance. Its command-line
example generates its own document. Output contains page numbers, dimensions,
and a result status. On failure it emits a single error object and returns a
nonzero exit code.

## Provenance

The study uses [pypdf 6.21.4](https://pypi.org/project/pypdf/6.21.4/). Its installed
Python files and license were checked against the upstream
[6.21.4 commit](https://github.com/py-pdf/pypdf/tree/b2c3fa2ee689f582a0de256a45e30bd96c68f807).
The upstream [license](../../LICENSE) and [contributors](../../CONTRIBUTORS.md)
are preserved.
