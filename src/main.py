"""DocuMind - Main entry point."""
import flet as ft
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from extractor import DocumentExtractor
from indexer import DocumentIndexer
from engine import AIEngine
from ui import DocuMindUI


def main(page: ft.Page):
    # Initialize components
    extractor = DocumentExtractor()
    indexer = DocumentIndexer()
    engine = AIEngine(model="llama3.2")
    
    # Build UI
    app = DocuMindUI(extractor, indexer, engine)
    app.build(page)


if __name__ == "__main__":
    ft.app(target=main)