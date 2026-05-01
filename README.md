# DocuMind - Local AI Document Processor

A standalone desktop application that lets you chat with your documents using AI - completely offline and private.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

## Features

- **Upload Documents** - Support for PDF, DOCX, and TXT files
- **AI-Powered Chat** - Ask questions about your documents in natural language
- **Smart Summarization** - Generate summaries of any length
- **Local Processing** - All AI runs on your CPU/GPU, no data leaves your machine
- **Vector Search** - Semantic search finds relevant content automatically
- **Export Results** - Save answers and summaries

## Download

Get the latest release: [DocuMind.exe](../../releases)

## System Requirements

- Windows 10/11 (64-bit)
- 8 GB RAM minimum (16 GB recommended)
- 10 GB free disk space
- [Ollama](https://ollama.com) installed

## Quick Start

1. Download and install [Ollama](https://ollama.com/download)
2. Download `DocuMind.exe` from Releases
3. Run `ollama pull llama3.2` in Command Prompt
4. Double-click `DocuMind.exe`
5. Add documents and start chatting!

## Screenshots

*(Add screenshots here)*

## Build from Source

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/DocuMind.git
cd DocuMind

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download AI model
ollama pull llama3.2

# Run application
python src/main.py

# Build executable
pyinstaller --name=DocuMind --onefile --windowed src/main.py
```

## How It Works

1. **Document Ingestion** - Extracts text from PDF, DOCX, and TXT files
2. **Chunking & Indexing** - Breaks documents into searchable pieces using vector embeddings
3. **RAG Pipeline** - Retrieves relevant context and generates answers using local LLM
4. **Local AI** - Uses Ollama to run Llama 3.2 entirely on your hardware

## Architecture

```
User Uploads File
      |
      v
[Document Extractor] --> Text
      |
      v
[Text Chunker] --> Chunks
      |
      v
[Embedding Model] --> Vectors
      |
      v
[ChromaDB] --> Indexed Storage
      |
      v
[User Asks Question] --> Vector Search --> Relevant Chunks
      |
      v
[Ollama LLM] --> Generated Answer
```

## Tech Stack

- **UI**: [Flet](https://flet.dev) (Python + Flutter)
- **LLM**: [Ollama](https://ollama.com) + Llama 3.2
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector DB**: [ChromaDB](https://www.trychroma.com)
- **PDF Parsing**: PyMuPDF
- **DOCX Parsing**: python-docx
- **Build**: PyInstaller

## Contributing

Contributions welcome! Please open an issue or pull request.

## License

MIT License - see [LICENSE](LICENSE) file.

## Acknowledgments

- [Ollama](https://ollama.com) for making local LLMs accessible
- [Meta](https://ai.meta.com) for Llama models
- [Sentence Transformers](https://www.sbert.net) for embeddings
