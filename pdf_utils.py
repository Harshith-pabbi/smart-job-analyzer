"""Resume text extraction helpers with in-memory file handling."""
from pathlib import Path
from typing import BinaryIO

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {"pdf", "docx"}


def validate_resume_upload(filename: str, size_bytes: int) -> str:
    """Validate upload name and size, and return a normalized extension."""
    extension = Path(filename or "").suffix.lower().lstrip(".")
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Invalid file type. Upload a PDF or DOCX resume.")
    if size_bytes <= 0:
        raise ValueError("The uploaded resume is empty.")
    if size_bytes > MAX_UPLOAD_BYTES:
        raise ValueError("Resume is too large. Maximum upload size is 5 MB.")
    return extension


def extract_text_from_pdf(file: BinaryIO) -> str:
    """Extract plain text from an in-memory PDF file-like object."""
    from pypdf import PdfReader

    try:
        reader = PdfReader(file)
    except Exception as e:
        raise ValueError(f"Could not open PDF: {e}")

    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception:
            raise ValueError("PDF is password-protected and cannot be read.")

    pages_text = []
    for page in reader.pages:
        try:
            pages_text.append(page.extract_text() or "")
        except Exception:
            pages_text.append("")

    text = "\n".join(pages_text).strip()
    if not text:
        raise ValueError(
            "No extractable text found. The file may be scanned/image-based."
        )
    return text


def extract_text_from_docx(file: BinaryIO) -> str:
    """Extract text from DOCX XML using only Python standard libraries."""
    import xml.etree.ElementTree as ET
    import zipfile

    try:
        with zipfile.ZipFile(file) as archive:
            if "word/document.xml" not in archive.namelist():
                raise ValueError("Could not open DOCX: missing document XML.")
            root = ET.fromstring(archive.read("word/document.xml"))
    except (zipfile.BadZipFile, ET.ParseError) as e:
        raise ValueError(f"Could not open DOCX: {e}")
    except KeyError as e:
        raise ValueError(f"Could not open DOCX: {e}")

    namespace = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    chunks = []
    for paragraph in root.iter(namespace + "p"):
        text_parts = [
            node.text
            for node in paragraph.iter(namespace + "t")
            if node.text
        ]
        paragraph_text = "".join(text_parts).strip()
        if paragraph_text:
            chunks.append(paragraph_text)

    text = "\n".join(chunks).strip()
    if not text:
        raise ValueError("No extractable text found in the DOCX resume.")
    return text


def extract_resume_text(file: BinaryIO, filename: str) -> str:
    """Validate and extract text from a PDF or DOCX resume."""
    extension = validate_resume_upload(filename, getattr(file, "size", MAX_UPLOAD_BYTES))
    if extension == "pdf":
        return extract_text_from_pdf(file)
    return extract_text_from_docx(file)
