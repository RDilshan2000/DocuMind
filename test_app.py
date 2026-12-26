import unittest
from io import BytesIO
from unittest.mock import patch

from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfWriter

from app import app
from documents import make_chunks

client = TestClient(app)


def ask(question):
    return client.post("/ask", params={"question": question}).json()


class TestChat(unittest.TestCase):
    def setUp(self):
        client.post("/load?demo=true")

    def test_english(self):
        result = ask("annual leave")
        self.assertIn("14 days", result["answer"])
        self.assertEqual(result["sources"][0]["location"], "Line 1")


    def test_missing(self):
        self.assertFalse(ask("Parking regulations")["sources"])

    def test_docx(self):
        stream = BytesIO()
        doc = Document()
        doc.add_paragraph("Blue whales live in oceans.")
        doc.save(stream)
        client.post("/load", files={"files": ("ocean.docx", stream.getvalue())})
        self.assertIn("oceans", ask("whales")["answer"])
        self.assertFalse(ask("annual leave")["sources"])

    def test_empty_pdf(self):
        pdf = PdfWriter()
        pdf.add_blank_page(100, 100)
        data = BytesIO()
        pdf.write(data)
        result = client.post("/load", files={"files": ("empty.pdf", data.getvalue())})
        self.assertEqual(result.status_code, 400)

    def test_corrupt_file(self):
        result = client.post("/load", files={"files": ("bad.docx", b"bad")})
        self.assertEqual(result.status_code, 400)
        self.assertIn("14 days", ask("annual leave")["answer"])

    def test_overlap(self):
        data = " ".join(str(i) for i in range(120)).encode()
        chunks = make_chunks("test.txt", data)
        self.assertEqual(len(chunks), 2)
        self.assertTrue(chunks[1]["text"].startswith("80 "))

    @patch("local_ai.call_ollama")
    def test_ai_with_fake_responses(self, call):
        call.side_effect = [
            {"embeddings": [[1, 0]]},
            {"embeddings": [[1, 0]]},
            {"response": "Six."}
        ]
        client.post("/load?ai=true", files={"files": ("notes.txt", b"Six teams.")})
        self.assertEqual(ask("teams")["answer"], "Six.")
