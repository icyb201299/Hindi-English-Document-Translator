import io
import unittest

from docx import Document
from pypdf import PdfWriter

from hindi_translator.document_io import extract_text


class DocumentIoTests(unittest.TestCase):
    def test_extracts_utf8_text_from_txt_file(self):
        content = "Hello world\nनमस्ते दुनिया"

        result = extract_text(io.BytesIO(content.encode("utf-8")), "sample.txt")

        self.assertEqual(result, content)

    def test_extracts_paragraph_text_from_docx_file(self):
        document = Document()
        document.add_paragraph("First paragraph")
        document.add_paragraph("दूसरा पैराग्राफ")
        buffer = io.BytesIO()
        document.save(buffer)
        buffer.seek(0)

        result = extract_text(buffer, "sample.docx")

        self.assertEqual(result, "First paragraph\n\nदूसरा पैराग्राफ")

    def test_accepts_pdf_files_for_text_extraction(self):
        writer = PdfWriter()
        writer.add_blank_page(width=72, height=72)
        buffer = io.BytesIO()
        writer.write(buffer)
        buffer.seek(0)

        result = extract_text(buffer, "sample.pdf")

        self.assertEqual(result, "")

    def test_rejects_unsupported_file_type(self):
        with self.assertRaisesRegex(ValueError, "Unsupported file type"):
            extract_text(io.BytesIO(b"content"), "sample.md")


if __name__ == "__main__":
    unittest.main()
