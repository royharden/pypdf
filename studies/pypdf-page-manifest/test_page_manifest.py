"""Bounded offline integration checks against real pypdf; no package mocks."""

from io import BytesIO, StringIO
import json
import socket
import unittest

from page_manifest import MAX_BYTES, emit, manifest, synthetic_pdf


def assert_geometry(case, result):
    case.assertEqual(result, {
        "pages": [{"page": 1, "width": 100, "height": 200},
                  {"page": 2, "width": 300, "height": 400}],
        "status": "ok",
    })


class ManifestTests(unittest.TestCase):
    def test_ordered_geometry_and_schema(self):
        result, code = manifest(synthetic_pdf())
        self.assertEqual(code, 0)
        assert_geometry(self, result)

    def test_empty_pdf_exact_output(self):
        output = StringIO()
        self.assertEqual(emit(synthetic_pdf(()), output), 0)
        self.assertEqual(output.getvalue(), '{"pages":[],"status":"ok"}\n')

    def test_invalid_bytes_no_partial_output(self):
        output = StringIO()
        self.assertNotEqual(emit(BytesIO(b"not a pdf"), output), 0)
        self.assertEqual(output.getvalue(),
                         '{"status":"error","error":"invalid_pdf"}\n')

    def test_types_rejected(self):
        for value in (b"not a pdf", "example.pdf", None, object()):
            with self.subTest(value=type(value).__name__):
                self.assertEqual(manifest(value),
                                 ({"status": "error", "error": "invalid_input_type"}, 1))

    def test_byte_boundary(self):
        original = synthetic_pdf().getvalue()
        padded = BytesIO(original + b" " * (MAX_BYTES - len(original)))
        self.assertEqual(manifest(padded)[1], 0)
        self.assertEqual(manifest(BytesIO(padded.getvalue() + b" ")),
                         ({"status": "error", "error": "size_limit"}, 1))

    def test_page_boundary(self):
        self.assertEqual(len(manifest(synthetic_pdf(((10, 20),) * 10))[0]["pages"]), 10)
        self.assertEqual(manifest(synthetic_pdf(((10, 20),) * 11)),
                         ({"status": "error", "error": "page_limit"}, 1))

    def test_stream_position_preserved(self):
        stream = synthetic_pdf()
        stream.seek(17)
        assert_geometry(self, manifest(stream)[0])
        self.assertEqual(stream.tell(), 17)

    def test_emission_schema(self):
        output = StringIO()
        self.assertEqual(emit(synthetic_pdf(), output), 0)
        assert_geometry(self, json.loads(output.getvalue()))
        self.assertEqual(len(output.getvalue().splitlines()), 1)


if __name__ == "__main__":
    def deny_network(*args, **kwargs):
        raise AssertionError("Network is forbidden during offline tests")

    socket.socket = deny_network
    socket.create_connection = deny_network
    unittest.main(verbosity=2)
