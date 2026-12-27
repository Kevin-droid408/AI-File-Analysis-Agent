from pathlib import Path
import threading

import customtkinter as ctk

from tkinter import filedialog, messagebox

import agent


# CONFIGURATION


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

APP_TITLE = "AI File Analysis Agent"

WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700


# MAIN APPLICATION

class FileAnalysisGUI(ctk.CTk):

    def __init__(self):

        super().__init__()

        # WINDOW CONFIGURATION

        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(900, 600)

        # APPLICATION DATA

        self.document_path = None
        self.document_text = None

        self.document_a_path = None
        self.document_b_path = None

        self.conversation_history = []

        self.current_page = None

        # MAIN LAYOUT

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_area()

        self.show_dashboard()


    # SIDEBAR

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        # APPLICATION TITLE

        ctk.CTkLabel(
            self.sidebar,
            text="AI FILE ANALYSIS",
            font=("Arial", 20, "bold")
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="Powered by Llama 3.2",
            text_color="gray"
        ).pack(pady=(0, 30))

        # NAVIGATION BUTTONS

        navigation = [
            ("Dashboard", self.show_dashboard),
            ("Summarize Document", self.show_summarize),
            ("Extract Information", self.show_extract),
            ("Ask AI", self.show_chat),
            ("Compare Documents", self.show_compare),
            ("Settings", self.show_settings)
        ]

        for label, command in navigation:

            ctk.CTkButton(
                self.sidebar,
                text=label,
                height=42,
                anchor="w",
                command=command
            ).pack(
                fill="x",
                padx=15,
                pady=6
            )

        # BOTTOM INFORMATION

        ctk.CTkLabel(
            self.sidebar,
            text="Local AI Processing",
            text_color="gray"
        ).pack(
            side="bottom",
            pady=20
        )


    # MAIN CONTENT AREA

    def create_main_area(self):

        self.main_area = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )

        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=20,
            pady=20
        )

        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)


    # CLEAR CURRENT PAGE

    def clear_page(self):

        for widget in self.main_area.winfo_children():

            widget.destroy()


    # BACKGROUND TASK HANDLING

    def run_background_task(self, task, success_message):

        def worker():

            try:

                result = task()

                self.after(
                    0,
                    lambda: self.display_result(
                        result,
                        success_message
                    )
                )

            except Exception as error:

                self.after(
                    0,
                    lambda error=error: self.show_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()


    # DISPLAY RESULTS

    def display_result(self, result, heading):

        self.result_heading.configure(
            text=heading
        )

        self.result_box.configure(
            state="normal"
        )

        self.result_box.delete("1.0", "end")

        self.result_box.insert(
            "1.0",
            result
        )

        self.result_box.configure(
            state="disabled"
        )


    # ERROR HANDLING

    def show_error(self, error):

        messagebox.showerror(
            "Application Error",
            str(error)
        )


    # DASHBOARD

    def show_dashboard(self):

        self.clear_page()

        self.current_page = "Dashboard"

        ctk.CTkLabel(
            self.main_area,
            text="Welcome to AI File Analysis Agent",
            font=("Arial", 28, "bold")
        ).pack(
            anchor="w",
            pady=(20, 10)
        )

        ctk.CTkLabel(
            self.main_area,
            text="Analyze your documents using locally running AI.",
            font=("Arial", 15),
            text_color="gray"
        ).pack(
            anchor="w",
            pady=(0, 30)
        )

        # DOCUMENT UPLOAD CARD

        upload_card = ctk.CTkFrame(
            self.main_area,
            corner_radius=15
        )

        upload_card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            upload_card,
            text="Upload a document",
            font=("Arial", 20, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        ctk.CTkLabel(
            upload_card,
            text="Supported formats: PDF, TXT, DOCX and CSV",
            text_color="gray"
        ).pack(
            anchor="w",
            padx=20,
            pady=5
        )

        ctk.CTkButton(
            upload_card,
            text="Choose Document",
            command=self.select_document
        ).pack(
            anchor="w",
            padx=20,
            pady=20
        )

        self.document_label = ctk.CTkLabel(
            upload_card,
            text="No document selected",
            text_color="gray"
        )

        self.document_label.pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

        # QUICK ACTIONS

        ctk.CTkLabel(
            self.main_area,
            text="Available Features",
            font=("Arial", 20, "bold")
        ).pack(
            anchor="w",
            pady=(30, 15)
        )

        actions = [
            ("Summarize Document", self.show_summarize),
            ("Extract Key Information", self.show_extract),
            ("Ask AI Questions", self.show_chat),
            ("Compare Documents", self.show_compare)
        ]

        for label, command in actions:

            ctk.CTkButton(
                self.main_area,
                text=label,
                height=45,
                command=command
            ).pack(
                fill="x",
                pady=5
            )


    # DOCUMENT SELECTION


    def select_document(self):

        selected_file = filedialog.askopenfilename(

            title="Select a document",

            filetypes=[
                ("Supported Documents", "*.pdf *.txt *.docx *.csv"),
                ("PDF Files", "*.pdf"),
                ("Text Files", "*.txt"),
                ("Word Documents", "*.docx"),
                ("CSV Files", "*.csv")
            ]

        )

        if not selected_file:

            return

        file_path = Path(selected_file).expanduser()

        try:

            agent.validate_file(file_path)

        except (FileNotFoundError, ValueError) as error:

            messagebox.showerror(
                "Invalid Document",
                str(error)
            )

            return

        self.document_label.configure(
            text=f"Selected: {file_path.name}"
        )

        self.load_document(file_path)


    # LOAD DOCUMENT

    def load_document(self, file_path):

        self.status_label.configure(
            text="Extracting document text..."
        )

        def task():

            document_text = agent.extract_document_text(
                file_path
            )

            if not document_text.strip():

                raise ValueError(
                    "No readable text was found in this document."
                )

            return document_text

        def worker():

            try:

                result = task()

                self.after(
                    0,
                    lambda: self.document_loaded(
                        file_path,
                        result
                    )
                )

            except Exception as error:

                self.after(
                    0,
                    lambda error=error: self.show_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()


    def document_loaded(self, file_path, document_text):

        self.document_path = file_path
        self.document_text = document_text

        self.conversation_history.clear()

        self.status_label.configure(
            text=f"Loaded: {file_path.name}"
        )

        messagebox.showinfo(
            "Document Loaded",
            f"Document extracted successfully!\n\n"
            f"File: {file_path.name}\n"
            f"Characters: {len(document_text)}"
        )


    # DOCUMENT ANALYSIS PAGE

    def create_analysis_page(self, title, description):

        self.clear_page()

        self.current_page = title

        ctk.CTkLabel(
            self.main_area,
            text=title,
            font=("Arial", 26, "bold")
        ).pack(
            anchor="w",
            pady=(10, 5)
        )

        ctk.CTkLabel(
            self.main_area,
            text=description,
            text_color="gray"
        ).pack(
            anchor="w",
            pady=(0, 20)
        )

        self.status_label = ctk.CTkLabel(
            self.main_area,
            text="No document loaded",
            text_color="gray"
        )

        self.status_label.pack(
            anchor="w",
            pady=5
        )

        self.result_heading = ctk.CTkLabel(
            self.main_area,
            text="Results",
            font=("Arial", 18, "bold")
        )

        self.result_heading.pack(
            anchor="w",
            pady=(20, 10)
        )

        self.result_box = ctk.CTkTextbox(
            self.main_area,
            wrap="word",
            font=("Arial", 14)
        )

        self.result_box.pack(
            fill="both",
            expand=True,
            pady=5
        )

        self.result_box.configure(
            state="disabled"
        )


    # SUMMARIZATION

    def show_summarize(self):

        self.create_analysis_page(
            "Document Summarization",
            "Generate an AI-powered summary of your document."
        )

        ctk.CTkButton(
            self.main_area,
            text="Generate Summary",
            command=self.generate_summary
        ).pack(
            anchor="w",
            pady=10
        )


    def generate_summary(self):

        if self.document_text is None:

            messagebox.showwarning(
                "No Document",
                "Please upload a document first."
            )

            return

        self.run_background_task(
            lambda: agent.summarize_document(
                self.document_text
            ),
            "Document Summary"
        )


    # KEY INFORMATION EXTRACTION

    def show_extract(self):

        self.create_analysis_page(
            "Key Information Extraction",
            "Extract important information from your document."
        )

        ctk.CTkButton(
            self.main_area,
            text="Extract Information",
            command=self.generate_key_information
        ).pack(
            anchor="w",
            pady=10
        )


    def generate_key_information(self):

        if self.document_text is None:

            messagebox.showwarning(
                "No Document",
                "Please upload a document first."
            )

            return

        self.run_background_task(
            lambda: agent.extract_key_information(
                self.document_text
            ),
            "Extracted Information"
        )


    # INTERACTIVE DOCUMENT CHAT

    def show_chat(self):

        self.clear_page()

        self.current_page = "Ask AI"

        ctk.CTkLabel(
            self.main_area,
            text="Ask AI About Your Document",
            font=("Arial", 26, "bold")
        ).pack(
            anchor="w",
            pady=(10, 5)
        )

        ctk.CTkLabel(
            self.main_area,
            text="Ask questions and discuss the contents of your document.",
            text_color="gray"
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        self.chat_box = ctk.CTkTextbox(
            self.main_area,
            wrap="word",
            font=("Arial", 14)
        )

        self.chat_box.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.chat_box.configure(
            state="disabled"
        )

        self.chat_input = ctk.CTkEntry(
            self.main_area,
            placeholder_text="Type your question here..."
        )

        self.chat_input.pack(
            fill="x",
            pady=10
        )

        ctk.CTkButton(
            self.main_area,
            text="Send Question",
            command=self.send_question
        ).pack(
            anchor="e",
            pady=5
        )

        ctk.CTkButton(
            self.main_area,
            text="Clear Conversation",
            command=self.clear_conversation
        ).pack(
            anchor="e",
            pady=5
        )


    def send_question(self):

        if self.document_text is None:

            messagebox.showwarning(
                "No Document",
                "Please upload a document first."
            )

            return

        question = self.chat_input.get().strip()

        if not question:

            return

        self.chat_input.delete(0, "end")

        self.add_chat_message(
            "You",
            question
        )

        self.add_chat_message(
            "AI",
            "Thinking..."
        )

        def worker():

            try:

                answer = agent.answer_document_question(
                    self.document_text,
                    question,
                    self.conversation_history
                )

                self.after(
                    0,
                    lambda: self.replace_thinking(answer)
                )

            except Exception as error:

                self.after(
                    0,
                    lambda error=error: self.show_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()


    def add_chat_message(self, sender, message):

        self.chat_box.configure(
            state="normal"
        )

        self.chat_box.insert(
            "end",
            f"\n{sender}:\n{message}\n\n"
        )

        self.chat_box.see("end")

        self.chat_box.configure(
            state="disabled"
        )


    def replace_thinking(self, answer):

        self.chat_box.configure(
            state="normal"
        )

        content = self.chat_box.get(
            "1.0",
            "end"
        )

        content = content.rsplit(
            "AI:\nThinking...",
            1
        )[0]

        self.chat_box.delete(
            "1.0",
            "end"
        )

        self.chat_box.insert(
            "end",
            content
        )

        self.chat_box.insert(
            "end",
            f"AI:\n{answer}\n\n"
        )

        self.chat_box.see("end")

        self.chat_box.configure(
            state="disabled"
        )


    def clear_conversation(self):

        self.conversation_history.clear()

        self.chat_box.configure(
            state="normal"
        )

        self.chat_box.delete(
            "1.0",
            "end"
        )

        self.chat_box.configure(
            state="disabled"
        )


    # DOCUMENT COMPARISON

    def show_compare(self):

        self.clear_page()

        self.current_page = "Compare Documents"

        ctk.CTkLabel(
            self.main_area,
            text="Compare Documents",
            font=("Arial", 26, "bold")
        ).pack(
            anchor="w",
            pady=(10, 5)
        )

        ctk.CTkLabel(
            self.main_area,
            text="Select two documents to identify their similarities and differences.",
            text_color="gray"
        ).pack(
            anchor="w",
            pady=(0, 20)
        )

        self.document_a_label = ctk.CTkLabel(
            self.main_area,
            text="Document A: No file selected"
        )

        self.document_a_label.pack(
            anchor="w",
            pady=10
        )

        ctk.CTkButton(
            self.main_area,
            text="Choose Document A",
            command=lambda: self.select_comparison_document("A")
        ).pack(
            anchor="w",
            pady=5
        )

        self.document_b_label = ctk.CTkLabel(
            self.main_area,
            text="Document B: No file selected"
        )

        self.document_b_label.pack(
            anchor="w",
            pady=10
        )

        ctk.CTkButton(
            self.main_area,
            text="Choose Document B",
            command=lambda: self.select_comparison_document("B")
        ).pack(
            anchor="w",
            pady=5
        )

        self.comparison_result = ctk.CTkTextbox(
            self.main_area,
            wrap="word"
        )

        self.comparison_result.pack(
            fill="both",
            expand=True,
            pady=15
        )

        self.comparison_result.configure(
            state="disabled"
        )

        ctk.CTkButton(
            self.main_area,
            text="Compare Documents",
            command=self.start_comparison
        ).pack(
            anchor="e",
            pady=10
        )


    def select_comparison_document(self, document):

        selected_file = filedialog.askopenfilename(

            title=f"Select Document {document}",

            filetypes=[
                ("Supported Documents", "*.pdf *.txt *.docx *.csv")
            ]

        )

        if not selected_file:

            return

        file_path = Path(selected_file).expanduser()

        try:

            agent.validate_file(file_path)

        except (FileNotFoundError, ValueError) as error:

            messagebox.showerror(
                "Invalid Document",
                str(error)
            )

            return

        if document == "A":

            self.document_a_path = file_path

            self.document_a_label.configure(
                text=f"Document A: {file_path.name}"
            )

        else:

            self.document_b_path = file_path

            self.document_b_label.configure(
                text=f"Document B: {file_path.name}"
            )


    def start_comparison(self):

        if not self.document_a_path or not self.document_b_path:

            messagebox.showwarning(
                "Missing Documents",
                "Please select both documents."
            )

            return

        def task():

            # EXTRACT DOCUMENT A

            document_a = agent.extract_document_text(
                self.document_a_path
            )

            # EXTRACT DOCUMENT B

            document_b = agent.extract_document_text(
                self.document_b_path
            )

            if not document_a.strip() or not document_b.strip():

                raise ValueError(
                    "One or both documents contain no readable text."
                )

            # COMPARE DOCUMENTS

            return agent.compare_documents(
                document_a,
                document_b
            )

        def worker():

            try:

                result = task()

                self.after(
                    0,
                    lambda: self.display_comparison(result)
                )

            except Exception as error:

                self.after(
                    0,
                    lambda error=error: self.show_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()


    def display_comparison(self, result):

        self.comparison_result.configure(
            state="normal"
        )

        self.comparison_result.delete(
            "1.0",
            "end"
        )

        self.comparison_result.insert(
            "1.0",
            result
        )

        self.comparison_result.configure(
            state="disabled"
        )


    # SETTINGS
    

    def show_settings(self):

        self.clear_page()

        self.current_page = "Settings"

        ctk.CTkLabel(
            self.main_area,
            text="Settings",
            font=("Arial", 26, "bold")
        ).pack(
            anchor="w",
            pady=20
        )

        ctk.CTkLabel(
            self.main_area,
            text="Appearance Mode",
            font=("Arial", 16, "bold")
        ).pack(
            anchor="w",
            pady=10
        )

        appearance_menu = ctk.CTkOptionMenu(
            self.main_area,
            values=["Dark", "Light", "System"],
            command=ctk.set_appearance_mode
        )

        appearance_menu.set("Dark")

        appearance_menu.pack(
            anchor="w",
            pady=10
        )

        ctk.CTkLabel(
            self.main_area,
            text="AI Model: llama3.2:3b",
            text_color="gray"
        ).pack(
            anchor="w",
            pady=20
        )

        ctk.CTkLabel(
            self.main_area,
            text="AI processing is performed locally using Ollama.",
            text_color="gray"
        ).pack(
            anchor="w"
        )


# APPLICATION ENTRY POINT


if __name__ == "__main__":

    app = FileAnalysisGUI()

    app.mainloop()
