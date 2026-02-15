"""
File parsing utilities for PDF and DOCX resume files.
"""
import os
import logging
from typing import Optional
import pdfplumber
from docx import Document
from app.config import settings
from app.utils.exceptions import (
    FileParsingError,
    InvalidFileTypeError,
    FileTooLargeError,
)

logger = logging.getLogger(__name__)


def validate_file(filename: str, file_size: int) -> None:
    """
    Validate uploaded file type and size.
    
    Args:
        filename: Name of the uploaded file
        file_size: Size of the file in bytes
        
    Raises:
        InvalidFileTypeError: If file type is not allowed
        FileTooLargeError: If file exceeds size limit
    """
    # Check file extension
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in settings.allowed_extensions:
        raise InvalidFileTypeError(
            f"File type '.{ext}' not allowed. Supported types: {', '.join(settings.allowed_extensions)}"
        )
    
    # Check file size
    if file_size > settings.max_file_size_bytes:
        raise FileTooLargeError(
            f"File size {file_size} bytes exceeds maximum {settings.max_file_size_bytes} bytes"
        )


def parse_pdf(file_path: str) -> str:
    """
    Extract text from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text content
        
    Raises:
        FileParsingError: If PDF parsing fails
    """
    try:
        text_content = []
        
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_content.append(text)
        
        if not text_content:
            raise FileParsingError("No text could be extracted from PDF")
        
        # Join pages with double newline
        full_text = "\n\n".join(text_content)
        
        # Clean up text
        full_text = clean_text(full_text)
        
        logger.info(f"Successfully extracted {len(full_text)} characters from PDF")
        return full_text
        
    except Exception as e:
        logger.error(f"Error parsing PDF: {str(e)}")
        raise FileParsingError(f"Failed to parse PDF: {str(e)}")


def parse_docx(file_path: str) -> str:
    """
    Extract text from a DOCX file.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text content
        
    Raises:
        FileParsingError: If DOCX parsing fails
    """
    try:
        doc = Document(file_path)
        
        # Extract text from all paragraphs
        text_content = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_content.append(cell.text)
        
        if not text_content:
            raise FileParsingError("No text could be extracted from DOCX")
        
        # Join with newlines
        full_text = "\n".join(text_content)
        
        # Clean up text
        full_text = clean_text(full_text)
        
        logger.info(f"Successfully extracted {len(full_text)} characters from DOCX")
        return full_text
        
    except Exception as e:
        logger.error(f"Error parsing DOCX: {str(e)}")
        raise FileParsingError(f"Failed to parse DOCX: {str(e)}")


def parse_file(file_path: str) -> str:
    """
    Parse a file based on its extension.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Extracted text content
        
    Raises:
        InvalidFileTypeError: If file type is not supported
        FileParsingError: If parsing fails
    """
    ext = file_path.rsplit(".", 1)[-1].lower() if "." in file_path else ""
    
    if ext == "pdf":
        return parse_pdf(file_path)
    elif ext == "docx":
        return parse_docx(file_path)
    else:
        raise InvalidFileTypeError(f"Unsupported file type: {ext}")


def clean_text(text: str) -> str:
    """
    Clean extracted text by removing extra whitespace and special characters.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    # Replace multiple spaces with single space
    text = " ".join(text.split())
    
    # Remove non-printable characters but keep newlines
    text = "".join(char for char in text if char.isprintable() or char == "\n")
    
    # Normalize newlines (max 2 consecutive)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    
    return text.strip()
