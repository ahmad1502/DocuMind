"""Flet-based user interface - Compatible with Flet 0.84.0 (NO ICONS)"""
import flet as ft
from pathlib import Path
import threading
from tkinter import filedialog, Tk


class DocuMindUI:
    def __init__(self, extractor, indexer, engine):
        self.extractor = extractor
        self.indexer = indexer
        self.engine = engine
        self.current_files = {}

    def build(self, page: ft.Page):
        self.page = page
        page.title = "DocuMind - AI Document Processor"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.padding = 20
        page.window_width = 1200
        page.window_height = 800

        # Status bar
        self.status_text = ft.Text("Ready", size=12, color="green")
        self.ollama_status = ft.Text("Checking Ollama...", size=12)

        # File list
        self.file_list = ft.ListView(expand=True, spacing=10)

        # Chat area
        self.chat_output = ft.ListView(
            expand=True, spacing=10, auto_scroll=True)
        self.chat_input = ft.TextField(
            hint_text="Ask a question about your documents...",
            expand=True,
            multiline=True,
            min_lines=1,
            max_lines=4,
            on_submit=self._on_send
        )

        # Summary output
        self.summary_output = ft.TextField(
            multiline=True,
            read_only=True,
            expand=True,
            hint_text="Document summary will appear here..."
        )

        # Build layout - NO ICONS ANYWHERE
        page.add(
            ft.Row([
                ft.Text("DocuMind", size=30, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                self.ollama_status,
            ]),
            ft.Divider(),
            ft.Row([
                # Left panel - Files
                ft.Column([
                    ft.Row([
                        ft.ElevatedButton(
                            "Add Files",
                            on_click=self._pick_files
                        ),
                        ft.ElevatedButton(
                            "Clear All",
                            on_click=self._clear_all
                        ),
                    ]),
                    ft.Text("Documents", weight=ft.FontWeight.BOLD),
                    ft.Container(
                        content=self.file_list,
                        border=ft.border.all(1, "grey"),
                        border_radius=10,
                        padding=10,
                        expand=True,
                        width=300
                    ),
                    ft.ElevatedButton(
                        "Summarize Selected",
                        on_click=self._summarize_selected,
                        expand=True
                    ),
                ], width=320),

                ft.VerticalDivider(),

                # Right panel - Chat and Summary
                ft.Column([
                    ft.Text("Chat", weight=ft.FontWeight.BOLD, size=16),
                    ft.Container(
                        content=self.chat_output,
                        border=ft.border.all(1, "grey"),
                        border_radius=10,
                        padding=10,
                        expand=True,
                        height=300
                    ),
                    ft.Row([
                        self.chat_input,
                        ft.ElevatedButton(
                            "Send",
                            on_click=self._on_send
                        )
                    ]),
                    ft.Divider(),
                    ft.Text("Summary", weight=ft.FontWeight.BOLD, size=16),
                    ft.Container(
                        content=self.summary_output,
                        border=ft.border.all(1, "grey"),
                        border_radius=10,
                        padding=10,
                        height=200,
                        width=600
                    ),
                ], expand=True),
            ], expand=True),
            ft.Divider(),
            self.status_text,
        )

        # Check Ollama status
        self._check_ollama()

    def _check_ollama(self):
        if self.engine.is_available():
            models = self.engine.get_installed_models()
            self.ollama_status.value = f"Ollama: Connected ({', '.join(models[:2])})"
            self.ollama_status.color = "green"
        else:
            self.ollama_status.value = "Ollama: Not Running"
            self.ollama_status.color = "red"
        self.page.update()

    def _pick_files(self, e):
        """Open file dialog to select documents (using tkinter since Flet 0.84 lacks FilePicker)"""
        # Hide Flet window temporarily to show tkinter dialog in front
        root = Tk()
        root.withdraw()  # Hide the tkinter window

        file_paths = filedialog.askopenfilenames(
            title="Select documents to analyze",
            filetypes=[
                ("All Documents", "*.pdf *.docx *.txt"),
                ("PDF Files", "*.pdf"),
                ("Word Documents", "*.docx"),
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )

        root.destroy()  # Close the tkinter window

        # Process each selected file
        if file_paths:
            for file_path in file_paths:
                self._process_file(file_path)

        self.page.update()

    def _process_file(self, file_path):
        try:
            self.status_text.value = f"Processing {Path(file_path).name}..."
            self.page.update()

            # Extract text
            text = self.extractor.extract(file_path)
            metadata = self.extractor.get_metadata(file_path)

            # Index document
            doc_id = Path(file_path).stem
            chunk_count = self.indexer.index_document(doc_id, text, metadata)

            # Add to file list
            self.current_files[doc_id] = {
                'path': file_path,
                'text': text,
                'metadata': metadata
            }

            # NO ICONS - just text buttons for delete
            self.file_list.controls.append(
                ft.Row([
                    ft.Text(metadata['filename'], expand=True),
                    ft.Text(f"({chunk_count} chunks)", size=12, color="grey"),
                    ft.ElevatedButton(
                        "X",
                        on_click=lambda e, id=doc_id: self._remove_file(id),
                        width=40
                    )
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            )

            self.status_text.value = f"Processed {metadata['filename']} ({chunk_count} chunks)"
            self.status_text.color = "green"

        except Exception as ex:
            self.status_text.value = f"Error: {str(ex)}"
            self.status_text.color = "red"

        self.page.update()

    def _remove_file(self, doc_id):
        if doc_id in self.current_files:
            del self.current_files[doc_id]
            self.indexer.delete_document(doc_id)
            self._refresh_file_list()
            self.status_text.value = f"Removed {doc_id}"
            self.page.update()

    def _refresh_file_list(self):
        self.file_list.controls.clear()
        for doc_id, info in self.current_files.items():
            self.file_list.controls.append(
                ft.Row([
                    ft.Text(info['metadata']['filename'], expand=True),
                    ft.ElevatedButton(
                        "X",
                        on_click=lambda e, id=doc_id: self._remove_file(id),
                        width=40
                    )
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            )
        self.page.update()

    def _clear_all(self, e):
        self.current_files.clear()
        self.indexer.clear_all()
        self.file_list.controls.clear()
        self.chat_output.controls.clear()
        self.summary_output.value = ""
        self.status_text.value = "All documents cleared"
        self.page.update()

    def _on_send(self, e):
        question = self.chat_input.value.strip()
        if not question:
            return
        if not self.current_files:
            self._add_chat_message(
                "System", "Please add documents first.", is_user=False)
            return

        self.chat_input.value = ""
        self._add_chat_message("You", question, is_user=True)
        self.page.update()

        # Run in thread to not block UI
        thread = threading.Thread(target=self._get_answer, args=(question,))
        thread.start()

    def _get_answer(self, question):
        try:
            # Search relevant chunks
            results = self.indexer.search(question, n_results=5)

            if not results['documents'][0]:
                self._add_chat_message(
                    "DocuMind", "No relevant information found.", is_user=False)
                return

            # Build context from search results
            context = "\n\n".join(results['documents'][0])

            # Generate answer
            answer = self.engine.generate(question, context)

            self._add_chat_message("DocuMind", answer, is_user=False)

        except Exception as e:
            self._add_chat_message("Error", str(e), is_user=False)

    def _add_chat_message(self, sender, message, is_user=True):
        self.chat_output.controls.append(
            ft.Container(
                content=ft.Column([
                    ft.Text(sender, weight=ft.FontWeight.BOLD, size=12),
                    ft.Text(message, selectable=True)
                ]),
                border_radius=10,
                padding=10,
                width=600
            )
        )
        self.page.update()

    def _summarize_selected(self, e):
        if not self.current_files:
            self.status_text.value = "No documents to summarize"
            self.status_text.color = "red"
            self.page.update()
            return

        self.status_text.value = "Generating summary..."
        self.page.update()

        # Use first document's text
        first_doc = list(self.current_files.values())[0]
        text = first_doc['text'][:5000]

        thread = threading.Thread(target=self._generate_summary, args=(text,))
        thread.start()

    def _generate_summary(self, text):
        try:
            summary = self.engine.summarize(text, "medium")
            self.summary_output.value = summary
            self.status_text.value = "Summary generated"
            self.status_text.color = "green"
        except Exception as e:
            self.summary_output.value = f"Error: {str(e)}"
            self.status_text.value = "Summary failed"
            self.status_text.color = "red"
        self.page.update()
