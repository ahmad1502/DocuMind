"""Document text extraction module."""
import fitz  # PyMuPDF
from docx import Document
from pathlib import Path


class DocumentExtractor:
    SUPPORTED_TYPES = {'.pdf', '.docx', '.txt'}
    
    def extract(self, file_path: str) -> str:
        path = Path(file_path)
        if path.suffix.lower() not in self.SUPPORTED_TYPES:
            raise ValueError(f"Unsupported file type: {path.suffix}")
        
        if path.suffix.lower() == '.pdf':
            return self._extract_pdf(path)
        elif path.suffix.lower() == '.docx':
            return self._extract_docx(path)
        elif path.suffix.lower() == '.txt':
            return self._extract_txt(path)
    
    def _extract_pdf(self, path: Path) -> str:
        text = ""
        with fitz.open(path) as doc:
            for page in doc:
                text += page.get_text()
        return text.strip()
    
    def _extract_docx(self, path: Path) -> str:
        doc = Document(path)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        return "\n".join(paragraphs)
    
    def _extract_txt(self, path: Path) -> str:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def get_metadata(self, file_path: str) -> dict:
        path = Path(file_path)
        return {
            'filename': path.name,
            'size': path.stat().st_size,
            'type': path.suffix.lower(),
            'path': str(path.absolute())
        }