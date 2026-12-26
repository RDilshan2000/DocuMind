from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from pypdf import PdfReader


def read_sections(name, data):
    extension = Path(name).suffix.lower()

    if extension == ".pdf":
        pdf = PdfReader(BytesIO(data))
        for number, page in enumerate(pdf.pages, 1):
            yield f"Page {number}", page.extract_text()

    elif extension == ".docx":
        with ZipFile(BytesIO(data)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 40_000_000:
                raise ValueError("Word document too large")
        doc = Document(BytesIO(data))
        for number, paragraph in enumerate(doc.paragraphs, 1):
            yield f"Paragraph {number}", paragraph.text
        for number, table in enumerate(doc.tables, 1):
            for row in table.rows:
                yield f"Table {number}", " | ".join(cell.text for cell in row.cells)

    elif extension == ".txt":
        for number, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
            yield f"Line {number}", line
    else:
        raise ValueError("Unsupported format")


def make_chunks(name, data):
    chunks = []
    for location, text in read_sections(name, data):
        words = text.split()
        # Keep 20 words of overlap so a fact can cross a boundary.
        for start in range(0, len(words), 80):
            passage = " ".join(words[start:start + 100])
            chunks.append({"file": name, "location": location, "text": passage})
            if start + 100 >= len(words):
                break
    return chunks
