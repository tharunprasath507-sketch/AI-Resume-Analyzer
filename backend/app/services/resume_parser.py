from io import BytesIO
import logging
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from pypdf.errors import PdfReadError

logger = logging.getLogger(__name__)


class ResumeParseError(ValueError):
    pass


def extract_resume_text(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower()
    if extension == ".pdf":
        return _extract_pdf_text(content)
    if extension == ".docx":
        return _extract_docx_text(content)
    raise ResumeParseError("Only PDF and DOCX resumes are supported.")


def _extract_pdf_text(content: bytes) -> str:
    if not content.startswith(b"%PDF-"):
        raise ResumeParseError("The uploaded file is not a valid PDF.")
    try:
        import fitz
    except (ImportError, OSError) as fitz_error:
        logger.warning("PyMuPDF is unavailable; using the pure-Python PDF parser: %s", fitz_error)
        try:
            from pypdf import PdfReader

            reader = PdfReader(BytesIO(content))
            if reader.is_encrypted:
                raise ResumeParseError("Password-protected PDFs are not supported.")
            if len(reader.pages) > 50:
                raise ResumeParseError("The PDF has too many pages. Limit it to 50 pages.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except ResumeParseError:
            raise
        except (ImportError, OSError, ValueError, PdfReadError) as error:
            raise ResumeParseError("The PDF could not be read. Please export it again and retry.") from error
    else:
        try:
            with fitz.open(stream=content, filetype="pdf") as document:
                if document.is_encrypted:
                    raise ResumeParseError("Password-protected PDFs are not supported.")
                if document.page_count > 50:
                    raise ResumeParseError("The PDF has too many pages. Limit it to 50 pages.")
                text = "\n".join(page.get_text("text") for page in document)
        except ResumeParseError:
            raise
        except (fitz.FileDataError, RuntimeError) as error:
            raise ResumeParseError("The PDF could not be read. Please export it again and retry.") from error
    return _validate_extracted_text(text)


def _extract_docx_text(content: bytes) -> str:
    try:
        with ZipFile(BytesIO(content)) as archive:
            if "word/document.xml" not in archive.namelist():
                raise ResumeParseError("The uploaded file is not a valid DOCX document.")
            if sum(item.file_size for item in archive.infolist()) > 20 * 1024 * 1024:
                raise ResumeParseError("The DOCX expands beyond the supported document size.")
            document_xml = archive.read("word/document.xml")
    except ResumeParseError:
        raise
    except (BadZipFile, KeyError, ValueError) as error:
        raise ResumeParseError("The DOCX file could not be read. Please save it again and retry.") from error
    try:
        from docx import Document
        from docx.opc.exceptions import PackageNotFoundError
    except (ImportError, OSError) as error:
        logger.warning("python-docx is unavailable; using the standard-library DOCX reader: %s", error)
        try:
            root = ElementTree.fromstring(document_xml)
        except ElementTree.ParseError as parse_error:
            raise ResumeParseError("The DOCX file contains invalid document content.") from parse_error
        namespace = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        paragraphs = ["".join(node.text or "" for node in paragraph.iter(f"{namespace}t")) for paragraph in root.iter(f"{namespace}p")]
    else:
        try:
            document = Document(BytesIO(content))
        except PackageNotFoundError as error:
            raise ResumeParseError("The DOCX file could not be read. Please save it again and retry.") from error
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            paragraphs.extend(cell.text for row in table.rows for cell in row.cells)
    return _validate_extracted_text("\n".join(paragraphs))


def _validate_extracted_text(text: str) -> str:
    normalized = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    if len(normalized) < 40:
        raise ResumeParseError("No readable resume text was found. Scanned image-only resumes are not supported yet.")
    return normalized
