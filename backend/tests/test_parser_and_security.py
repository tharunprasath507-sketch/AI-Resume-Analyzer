from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from app.services.resume_parser import ResumeParseError, extract_resume_text
from app.services.security import create_access_token, decode_access_token, hash_password, verify_password


def make_docx(text: str) -> bytes:
    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    relationships = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body></w:document>"
    )
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", relationships)
        archive.writestr("word/document.xml", document_xml)
    return buffer.getvalue()


def test_docx_text_is_extracted_from_document_xml():
    text = "Experienced software engineer with Python and cloud delivery skills."

    extracted = extract_resume_text("resume.docx", make_docx(text))

    assert extracted == text


def test_parser_rejects_mismatched_file_content():
    with pytest.raises(ResumeParseError, match="valid PDF"):
        extract_resume_text("resume.pdf", b"not a PDF file")

    with pytest.raises(ResumeParseError, match="could not be read"):
        extract_resume_text("resume.pdf", b"%PDF-1.4 malformed document")


def test_password_hash_and_signed_session_are_verified():
    stored_hash = hash_password("Valid-Passphrase-23")
    token = create_access_token(27)

    assert stored_hash != "Valid-Passphrase-23"
    assert verify_password("Valid-Passphrase-23", stored_hash)
    assert not verify_password("another-password", stored_hash)
    assert decode_access_token(token) == 27
    with pytest.raises(ValueError):
        decode_access_token(token + "bad")
