from tempfile import NamedTemporaryFile
from unittest import TestCase

from pypdf import PdfWriter

from core.services.documents import extract_text


class DocumentExtractionTests(TestCase):
    def test_extracts_pdf_from_open_temporary_file(self):
        writer = PdfWriter()
        writer.add_blank_page(width=72, height=72)

        with NamedTemporaryFile(suffix='.pdf') as temporary_file:
            writer.write(temporary_file)
            temporary_file.flush()
            temporary_file.seek(0)

            self.assertEqual(extract_text(temporary_file, 'upload.pdf'), '')
