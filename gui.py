from pathlib import Path
import threading

import customtkinter as ctk
from tkinter import filedialog, messagebox

import agent


# CONFIGURATION

APP_TITLE = "RoninAI"
APP_SUBTITLE = "Local AI Document Intelligence"

WINDOW_WIDTH = 1250
WINDOW_HEIGHT = 800

MIN_WIDTH = 1000
MIN_HEIGHT = 680

MODEL_NAME = "llama3.2:3b"

# OBSIDIAN + PURPLE COLOR PALETTE

COLORS = {
    # Dark theme
    "dark_bg": "#111019",
    "dark_sidebar": "#171521",
    "dark_card": "#1B1825",
    "dark_card_hover": "#252033",
    "dark_input": "#211D2B",
    "dark_border": "#30283F",

    # Light theme
    "light_bg": "#F5F3FA",
    "light_sidebar": "#FFFFFF",
    "light_card": "#FFFFFF",
    "light_card_hover": "#F0EBFA",
    "light_input": "#F4F0FA",
    "light_border": "#E5DDF0",

    # Purple accents
    "purple": "#7545D6",
    "purple_hover": "#6235BD",
    "purple_light": "#A78BFA",
    "purple_dark": "#5731A5",

    # Text
    "dark_text": "#F5F3FA",
    "dark_muted": "#A9A2B8",
    "light_text": "#211B2D",
    "light_muted": "#766D84",

    # Status
    "success": "#34C78A",
    "warning": "#E6AE50",
    "danger": "#E56B75",
}

# CustomTkinter color pairs: (light mode, dark mode)

BG_COLOR = (
    COLORS["light_bg"],
    COLORS["dark_bg"]
)

SIDEBAR_COLOR = (
    COLORS["light_sidebar"],
    COLORS["dark_sidebar"]
)

CARD_COLOR = (
    COLORS["light_card"],
    COLORS["dark_card"]
)

CARD_HOVER = (
    COLORS["light_card_hover"],
    COLORS["dark_card_hover"]
)

INPUT_COLOR = (
    COLORS["light_input"],
    COLORS["dark_input"]
)

BORDER_COLOR = (
    COLORS["light_border"],
    COLORS["dark_border"]
)

TEXT_COLOR = (
    COLORS["light_text"],
    COLORS["dark_text"]
)

MUTED_COLOR = (
    COLORS["light_muted"],
    COLORS["dark_muted"]
)

PURPLE_COLOR = COLORS["purple"]
PURPLE_HOVER = COLORS["purple_hover"]


# CUSTOMTKINTER CONFIGURATION

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


# MAIN APPLICATION

class RoninAI(ctk.CTk):

    # INITIALIZATION

    def __init__(self):

        super().__init__()

        self.title(APP_TITLE)

        self.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        )

        self.minsize(
            MIN_WIDTH,
            MIN_HEIGHT
        )

        self.configure(
            fg_color=BG_COLOR
        )

        # DOCUMENT DATA

        self.document_path = None
        self.document_text = None

        self.document_a_path = None
        self.document_b_path = None

        # CHAT DATA

        self.conversation_history = []

        # APPLICATION STATE

        self.current_page = "Dashboard"

        self.processing = False
        self.chat_processing = False
        self.comparison_processing = False

        self.appearance_mode = "Dark"

        # NAVIGATION

        self.navigation_buttons = {}

        # BUILD INTERFACE

        self.grid_columnconfigure(
            1,
            weight=1
        )

        self.grid_rowconfigure(
            0,
            weight=1
        )

        self.create_sidebar()
        self.create_main_area()

        self.show_dashboard()

    # SIDEBAR

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color=SIDEBAR_COLOR,
            border_width=0
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        # BRANDING

        branding = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        branding.pack(
            fill="x",
            padx=22,
            pady=(32, 38)
        )

        logo_frame = ctk.CTkFrame(
            branding,
            width=43,
            height=43,
            corner_radius=12,
            fg_color=PURPLE_COLOR
        )

        logo_frame.pack(
            anchor="w",
            pady=(0, 13)
        )

        logo_frame.pack_propagate(False)

        ctk.CTkLabel(
            logo_frame,
            text="R",
            font=("Arial", 25, "bold"),
            text_color="#FFFFFF"
        ).pack(expand=True)

        ctk.CTkLabel(
            branding,
            text="RONINAI",
            font=("Arial", 25, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="w")

        ctk.CTkLabel(
            branding,
            text="AI DOCUMENT INTELLIGENCE",
            font=("Arial", 9, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

        ctk.CTkLabel(
            branding,
            text="Powered by Llama 3.2",
            font=("Arial", 11),
            text_color=MUTED_COLOR
        ).pack(
            anchor="w",
            pady=(12, 0)
        )

        # NAVIGATION TITLE

        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            font=("Arial", 10, "bold"),
            text_color=MUTED_COLOR
        ).pack(
            anchor="w",
            padx=22,
            pady=(0, 12)
        )

        # NAVIGATION ITEMS

        navigation = [
            ("Dashboard", self.show_dashboard, "⌂"),
            ("Summarize Document", self.show_summarize, "▤"),
            ("Extract Information", self.show_extract, "✧"),
            ("Ask AI", self.show_chat, "◈"),
            ("Compare Documents", self.show_compare, "⇄"),
            ("Settings", self.show_settings, "⚙")
        ]

        for label, command, symbol in navigation:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {symbol}     {label}",
                height=46,
                corner_radius=10,
                anchor="w",
                font=("Arial", 12, "bold"),
                fg_color="transparent",
                text_color=MUTED_COLOR,
                hover_color=CARD_HOVER,
                command=command
            )

            button.pack(
                fill="x",
                padx=13,
                pady=4
            )

            self.navigation_buttons[label] = button

        # SIDEBAR BOTTOM

        bottom_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR
        )

        bottom_frame.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=20
        )

        ctk.CTkLabel(
            bottom_frame,
            text="LOCAL AI ENGINE",
            font=("Arial", 9, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=14,
            pady=(13, 5)
        )

        ctk.CTkLabel(
            bottom_frame,
            text="●  Ollama Connected",
            font=("Arial", 11, "bold"),
            text_color=COLORS["success"]
        ).pack(
            anchor="w",
            padx=14
        )

        ctk.CTkLabel(
            bottom_frame,
            text=MODEL_NAME,
            font=("Arial", 10),
            text_color=MUTED_COLOR
        ).pack(
            anchor="w",
            padx=14,
            pady=(4, 13)
        )

    # MAIN CONTENT AREA

    def create_main_area(self):

        self.main_area = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=BG_COLOR
        )

        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=0,
            pady=0
        )

        self.main_area.grid_columnconfigure(
            0,
            weight=1
        )

        self.main_area.grid_rowconfigure(
            0,
            weight=1
        )

    # PAGE MANAGEMENT

    def clear_page(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

    def set_active_navigation(self, page):

        self.current_page = page

        for label, button in self.navigation_buttons.items():

            if label == page:

                button.configure(
                    fg_color=PURPLE_COLOR,
                    text_color="#FFFFFF",
                    hover_color=PURPLE_HOVER
                )

            else:

                button.configure(
                    fg_color="transparent",
                    text_color=MUTED_COLOR,
                    hover_color=CARD_HOVER
                )

    def create_page_container(self):

        self.page_container = ctk.CTkScrollableFrame(
            self.main_area,
            corner_radius=0,
            fg_color="transparent"
        )

        self.page_container.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=30,
            pady=20
        )

        self.page_container.grid_columnconfigure(
            0,
            weight=1
        )

        return self.page_container

    # PAGE HEADER

    def create_page_header(self, title, description):

        header = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            pady=(8, 25)
        )

        ctk.CTkLabel(
            header,
            text=title,
            font=("Arial", 28, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=description,
            font=("Arial", 13),
            text_color=MUTED_COLOR
        ).pack(
            anchor="w",
            pady=(7, 0)
        )

    # CARD COMPONENT

    def create_card(self, parent=None):

        if parent is None:
            parent = self.page_container

        card = ctk.CTkFrame(
            parent,
            corner_radius=15,
            fg_color=CARD_COLOR,
            border_width=1,
            border_color=BORDER_COLOR
        )

        return card

    # BUTTON COMPONENT

    def create_primary_button(
        self,
        parent,
        text,
        command,
        width=190
    ):

        button = ctk.CTkButton(
            parent,
            text=text,
            width=width,
            height=43,
            corner_radius=9,
            font=("Arial", 12, "bold"),
            fg_color=PURPLE_COLOR,
            hover_color=PURPLE_HOVER,
            text_color="#FFFFFF",
            command=command
        )

        return button

    # BACKGROUND TASK HANDLING

    def run_background_task(self, task, success_message):

        if self.processing:
            return

        self.processing = True

        if hasattr(self, "status_label"):

            self.status_label.configure(
                text="Processing with local AI..."
            )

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

            finally:

                self.after(
                    0,
                    self.finish_processing
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def finish_processing(self):

        self.processing = False

        if hasattr(self, "status_label"):

            if self.document_text:

                self.status_label.configure(
                    text=f"Active document: {self.document_path.name}"
                )

            else:

                self.status_label.configure(
                    text="No document loaded"
                )

    # RESULT DISPLAY

    def display_result(self, result, heading):

        if not hasattr(self, "result_box"):
            return

        self.result_heading.configure(
            text=heading
        )

        self.result_box.configure(
            state="normal"
        )

        self.result_box.delete(
            "1.0",
            "end"
        )

        self.result_box.insert(
            "1.0",
            str(result)
        )

        self.result_box.configure(
            state="disabled"
        )

    def show_error(self, error):

        messagebox.showerror(
            "RoninAI Error",
            str(error)
        )

    # DOCUMENT SELECTION

    def select_document(self):

        selected_file = filedialog.askopenfilename(

            title="Select a document",

            filetypes=[
                (
                    "Supported Documents",
                    "*.pdf *.txt *.docx *.csv"
                ),
                ("PDF Files", "*.pdf"),
                ("Text Files", "*.txt"),
                ("Word Documents", "*.docx"),
                ("CSV Files", "*.csv")
            ]
        )

        if not selected_file:
            return

        file_path = Path(
            selected_file
        ).expanduser()

        try:

            agent.validate_file(file_path)

        except (FileNotFoundError, ValueError) as error:

            messagebox.showerror(
                "Invalid Document",
                str(error)
            )

            return

        if hasattr(self, "document_label"):

            self.document_label.configure(
                text=f"Loading: {file_path.name}",
                text_color=COLORS["warning"]
            )

        self.load_document(file_path)

    # LOAD DOCUMENT

    def load_document(self, file_path):

        def worker():

            try:

                document_text = agent.extract_document_text(
                    file_path
                )

                if not document_text.strip():

                    raise ValueError(
                        "No readable text was found in this document."
                    )

                self.after(
                    0,
                    lambda: self.document_loaded(
                        file_path,
                        document_text
                    )
                )

            except Exception as error:

                self.after(
                    0,
                    lambda error=error: self.document_load_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # DOCUMENT LOADED SUCCESSFULLY

    def document_loaded(self, file_path, document_text):

        self.document_path = file_path
        self.document_text = document_text

        # RESET CHAT HISTORY

        self.conversation_history.clear()

        # UPDATE DASHBOARD LABEL

        if hasattr(self, "document_label"):

            self.document_label.configure(
                text=f"✓ Loaded: {file_path.name}",
                text_color=COLORS["success"]
            )

        # UPDATE ANALYSIS STATUS

        if hasattr(self, "status_label"):

            self.status_label.configure(
                text=f"Active document: {file_path.name}"
            )

        messagebox.showinfo(
            "Document Loaded",
            f"Document loaded successfully!\n\n"
            f"File: {file_path.name}\n"
            f"Format: {file_path.suffix.upper()}\n"
            f"Characters extracted: {len(document_text)}"
        )

    def document_load_error(self, error):

        if hasattr(self, "document_label"):

            self.document_label.configure(
                text="Document could not be loaded",
                text_color=COLORS["danger"]
            )

        self.show_error(error)

    # DASHBOARD

    def show_dashboard(self):

        self.clear_page()

        self.set_active_navigation("Dashboard")

        self.create_page_container()

        # WELCOME SECTION

        welcome = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        welcome.pack(
            fill="x",
            pady=(10, 25)
        )

        ctk.CTkLabel(
            welcome,
            text="Welcome to RoninAI.",
            font=("Arial", 31, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="w")

        ctk.CTkLabel(
            welcome,
            text="Your intelligent workspace for document analysis.",
            font=("Arial", 14),
            text_color=MUTED_COLOR
        ).pack(
            anchor="w",
            pady=(8, 0)
        )

        # UPLOAD CARD

        upload_card = self.create_card()

        upload_card.pack(
            fill="x",
            pady=(0, 20)
        )

        upload_content = ctk.CTkFrame(
            upload_card,
            fg_color="transparent"
        )

        upload_content.pack(
            fill="x",
            padx=24,
            pady=24
        )

        ctk.CTkLabel(
            upload_content,
            text="DOCUMENT WORKSPACE",
            font=("Arial", 10, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            upload_content,
            text="Bring your documents to life.",
            font=("Arial", 22, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            pady=(8, 5)
        )

        ctk.CTkLabel(
            upload_content,
            text=(
                "Upload a document and use local AI to summarize, "
                "extract information, ask questions and compare files."
            ),
            font=("Arial", 12),
            text_color=MUTED_COLOR,
            wraplength=700,
            justify="left"
        ).pack(
            anchor="w",
            pady=(0, 18)
        )

        self.create_primary_button(
            upload_content,
            "＋   Choose Document",
            self.select_document,
            width=200
        ).pack(anchor="w")

        self.document_label = ctk.CTkLabel(
            upload_content,
            text=(
                f"✓ Loaded: {self.document_path.name}"
                if self.document_path
                else "No document selected"
            ),
            font=("Arial", 11),
            text_color=(
                COLORS["success"]
                if self.document_path
                else MUTED_COLOR
            )
        )

        self.document_label.pack(
            anchor="w",
            pady=(15, 0)
        )

        # WORKSPACE SECTION

        ctk.CTkLabel(
            self.page_container,
            text="Your Workspace",
            font=("Arial", 21, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            pady=(15, 13)
        )

        features = [
            (
                "Document Summarization",
                "Generate clear summaries from lengthy documents.",
                "▤",
                self.show_summarize
            ),
            (
                "Key Information",
                "Extract important facts and relevant details.",
                "✧",
                self.show_extract
            ),
            (
                "Ask AI",
                "Ask questions and explore your document.",
                "◈",
                self.show_chat
            ),
            (
                "Compare Documents",
                "Discover similarities and differences between files.",
                "⇄",
                self.show_compare
            )
        ]

        feature_grid = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        feature_grid.pack(
            fill="x",
            pady=5
        )

        feature_grid.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        for index, (
            title,
            description,
            symbol,
            command
        ) in enumerate(features):

            row = index // 2
            column = index % 2

            card = self.create_card(feature_grid)

            card.grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=6,
                pady=6
            )

            ctk.CTkLabel(
                card,
                text=symbol,
                font=("Arial", 25, "bold"),
                text_color=COLORS["purple_light"]
            ).pack(
                anchor="w",
                padx=18,
                pady=(18, 8)
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 15, "bold"),
                text_color=TEXT_COLOR
            ).pack(
                anchor="w",
                padx=18,
                pady=(0, 6)
            )

            ctk.CTkLabel(
                card,
                text=description,
                font=("Arial", 11),
                text_color=MUTED_COLOR,
                wraplength=300,
                justify="left"
            ).pack(
                anchor="w",
                padx=18,
                pady=(0, 15)
            )

            ctk.CTkButton(
                card,
                text="Open Feature   →",
                height=35,
                corner_radius=8,
                font=("Arial", 11, "bold"),
                fg_color=INPUT_COLOR,
                text_color=TEXT_COLOR,
                hover_color=CARD_HOVER,
                command=command
            ).pack(
                anchor="w",
                padx=18,
                pady=(0, 18)
            )

        # PRIVACY INFORMATION

        privacy_card = ctk.CTkFrame(
            self.page_container,
            fg_color=(
                "#F0EAFB",
                "#211B30"
            ),
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR
        )

        privacy_card.pack(
            fill="x",
            pady=(18, 10)
        )

        ctk.CTkLabel(
            privacy_card,
            text="◈   Your documents stay local.",
            font=("Arial", 12, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=18,
            pady=(14, 5)
        )

        ctk.CTkLabel(
            privacy_card,
            text=(
                "RoninAI uses Ollama to process your documents "
                "locally instead of relying on cloud AI APIs."
            ),
            font=("Arial", 11),
            text_color=MUTED_COLOR
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 14)
        )

    # SHARED ANALYSIS PAGE

    def create_analysis_page(
        self,
        page_name,
        title,
        description
    ):

        self.clear_page()

        self.set_active_navigation(page_name)

        self.create_page_container()

        self.create_page_header(
            title,
            description
        )

        # DOCUMENT STATUS CARD

        status_card = self.create_card()

        status_card.pack(
            fill="x",
            pady=(0, 15)
        )

        ctk.CTkLabel(
            status_card,
            text="CURRENT DOCUMENT",
            font=("Arial", 10, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=18,
            pady=(16, 6)
        )

        document_name = (
            self.document_path.name
            if self.document_path
            else "No document loaded"
        )

        self.status_label = ctk.CTkLabel(
            status_card,
            text=document_name,
            font=("Arial", 12),
            text_color=TEXT_COLOR
        )

        self.status_label.pack(
            anchor="w",
            padx=18,
            pady=(0, 16)
        )

        # RESULT CARD

        result_card = self.create_card()

        result_card.pack(
            fill="both",
            expand=True,
            pady=5
        )

        ctk.CTkLabel(
            result_card,
            text="ANALYSIS OUTPUT",
            font=("Arial", 10, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=18,
            pady=(17, 5)
        )

        self.result_heading = ctk.CTkLabel(
            result_card,
            text="Results",
            font=("Arial", 18, "bold"),
            text_color=TEXT_COLOR
        )

        self.result_heading.pack(
            anchor="w",
            padx=18,
            pady=(0, 12)
        )

        self.result_box = ctk.CTkTextbox(
            result_card,
            wrap="word",
            font=("Arial", 13),
            height=320,
            corner_radius=10,
            fg_color=INPUT_COLOR,
            text_color=TEXT_COLOR,
            border_width=1,
            border_color=BORDER_COLOR
        )

        self.result_box.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.result_box.insert(
            "1.0",
            "Your analysis results will appear here."
        )

        self.result_box.configure(
            state="disabled"
        )

    # DOCUMENT SUMMARIZATION

    def show_summarize(self):

        self.create_analysis_page(
            "Summarize Document",
            "Document Summarization",
            "Generate an AI-powered summary of your document."
        )

        self.create_primary_button(
            self.page_container,
            "✧   Generate Summary",
            self.generate_summary,
            width=210
        ).pack(
            anchor="w",
            pady=15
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
            "Extract Information",
            "Key Information Extraction",
            "Identify important information and key details."
        )

        self.create_primary_button(
            self.page_container,
            "✧   Extract Key Information",
            self.generate_key_information,
            width=235
        ).pack(
            anchor="w",
            pady=15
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

        self.set_active_navigation("Ask AI")

        self.create_page_container()

        self.create_page_header(
            "Ask AI",
            "Have a conversation with your document using local AI."
        )

        # DOCUMENT STATUS

        self.chat_document_label = ctk.CTkLabel(
            self.page_container,
            text=(
                f"◈  Active document: {self.document_path.name}"
                if self.document_path
                else "◈  No document loaded"
            ),
            text_color=COLORS["purple_light"],
            font=("Arial", 12, "bold")
        )

        self.chat_document_label.pack(
            anchor="w",
            pady=(0, 12)
        )

        # CHAT CARD

        chat_card = self.create_card()

        chat_card.pack(
            fill="both",
            expand=True,
            pady=5
        )

        ctk.CTkLabel(
            chat_card,
            text="RONINAI ASSISTANT",
            font=("Arial", 10, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=17,
            pady=(15, 8)
        )

        self.chat_box = ctk.CTkTextbox(
            chat_card,
            wrap="word",
            font=("Arial", 13),
            corner_radius=10,
            fg_color=INPUT_COLOR,
            text_color=TEXT_COLOR,
            border_width=1,
            border_color=BORDER_COLOR
        )

        self.chat_box.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.chat_box.insert(
            "1.0",
            "RONINAI ASSISTANT\n\n"
            "Hello! Upload a document and ask me anything about it.\n\n"
            "I can answer questions using the contents of your document.\n\n"
            "Your conversation history is maintained while you work "
            "with the current document."
        )

        self.chat_box.configure(
            state="disabled"
        )

        # CHAT INPUT

        input_frame = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        input_frame.pack(
            fill="x",
            pady=12
        )

        self.chat_input = ctk.CTkEntry(
            input_frame,
            height=48,
            corner_radius=10,
            border_width=1,
            border_color=BORDER_COLOR,
            fg_color=INPUT_COLOR,
            text_color=TEXT_COLOR,
            placeholder_text="Ask something about your document..."
        )

        self.chat_input.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        self.chat_input.bind(
            "<Return>",
            lambda event: self.send_question()
        )

        self.send_button = ctk.CTkButton(
            input_frame,
            text="Send   ↑",
            width=105,
            height=48,
            corner_radius=10,
            font=("Arial", 12, "bold"),
            fg_color=PURPLE_COLOR,
            hover_color=PURPLE_HOVER,
            command=self.send_question
        )

        self.send_button.pack(
            side="right"
        )

        ctk.CTkButton(
            self.page_container,
            text="Clear Conversation",
            height=35,
            corner_radius=8,
            fg_color="transparent",
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=MUTED_COLOR,
            hover_color=CARD_HOVER,
            command=self.clear_conversation
        ).pack(
            anchor="e",
            pady=5
        )

    # SEND CHAT QUESTION

    def send_question(self):

        if self.document_text is None:

            messagebox.showwarning(
                "No Document",
                "Please upload a document first."
            )

            return

        if self.chat_processing:
            return

        question = self.chat_input.get().strip()

        if not question:
            return

        self.chat_input.delete(
            0,
            "end"
        )

        self.chat_processing = True

        self.send_button.configure(
            state="disabled",
            text="Thinking..."
        )

        self.add_chat_message(
            "You",
            question
        )

        self.add_chat_message(
            "RoninAI",
            "Thinking..."
        )

        document_text = self.document_text

        def worker():

            try:

                answer = agent.answer_document_question(
                    document_text,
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
                    lambda error=error: self.chat_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # ADD CHAT MESSAGE

    def add_chat_message(self, sender, message):

        self.chat_box.configure(
            state="normal"
        )

        self.chat_box.insert(
            "end",
            f"\n{sender}\n{message}\n\n"
        )

        self.chat_box.see("end")

        self.chat_box.configure(
            state="disabled"
        )

    # REPLACE THINKING MESSAGE

    def replace_thinking(self, answer):

        self.chat_box.configure(
            state="normal"
        )

        content = self.chat_box.get(
            "1.0",
            "end"
        )

        marker = "RoninAI\nThinking..."

        content = content.rsplit(
            marker,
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
            f"RoninAI\n{answer}\n\n"
        )

        self.chat_box.see("end")

        self.chat_box.configure(
            state="disabled"
        )

        self.chat_processing = False

        self.send_button.configure(
            state="normal",
            text="Send   ↑"
        )

    # CHAT ERROR

    def chat_error(self, error):

        self.chat_processing = False

        self.send_button.configure(
            state="normal",
            text="Send   ↑"
        )

        self.show_error(error)

    # CLEAR CONVERSATION

    def clear_conversation(self):

        self.conversation_history.clear()

        self.chat_box.configure(
            state="normal"
        )

        self.chat_box.delete(
            "1.0",
            "end"
        )

        self.chat_box.insert(
            "1.0",
            "Conversation cleared.\n\n"
            "Ask a new question about your document."
        )

        self.chat_box.configure(
            state="disabled"
        )

    # DOCUMENT COMPARISON

    def show_compare(self):

        self.clear_page()

        self.set_active_navigation("Compare Documents")

        self.create_page_container()

        self.create_page_header(
            "Compare Documents",
            "Analyze two documents and discover their similarities and differences."
        )

        # DOCUMENT A

        self.document_a_label = self.create_document_selector(
            "Document A",
            "Select the first document.",
            "A"
        )

        # DOCUMENT B

        self.document_b_label = self.create_document_selector(
            "Document B",
            "Select the second document.",
            "B"
        )

        # COMPARISON RESULT CARD

        result_card = self.create_card()

        result_card.pack(
            fill="both",
            expand=True,
            pady=(15, 10)
        )

        ctk.CTkLabel(
            result_card,
            text="COMPARISON REPORT",
            font=("Arial", 10, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=17,
            pady=(15, 8)
        )

        self.comparison_result = ctk.CTkTextbox(
            result_card,
            wrap="word",
            height=260,
            font=("Arial", 13),
            corner_radius=10,
            fg_color=INPUT_COLOR,
            text_color=TEXT_COLOR,
            border_width=1,
            border_color=BORDER_COLOR
        )

        self.comparison_result.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.comparison_result.insert(
            "1.0",
            "Your comparison report will appear here."
        )

        self.comparison_result.configure(
            state="disabled"
        )

        self.compare_button = self.create_primary_button(
            self.page_container,
            "⇄   Compare Documents",
            self.start_comparison,
            width=220
        )

        self.compare_button.pack(
            anchor="w",
            pady=15
        )

    # DOCUMENT SELECTOR

    def create_document_selector(
        self,
        title,
        description,
        document
    ):

        card = self.create_card()

        card.pack(
            fill="x",
            pady=7
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 16, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=17,
            pady=(15, 5)
        )

        ctk.CTkLabel(
            card,
            text=description,
            text_color=MUTED_COLOR,
            font=("Arial", 11)
        ).pack(
            anchor="w",
            padx=17,
            pady=(0, 10)
        )

        if document == "A":

            current_path = self.document_a_path

        else:

            current_path = self.document_b_path

        label = ctk.CTkLabel(
            card,
            text=(
                current_path.name
                if current_path
                else "No file selected"
            ),
            text_color=(
                COLORS["success"]
                if current_path
                else MUTED_COLOR
            ),
            font=("Arial", 11)
        )

        label.pack(
            anchor="w",
            padx=17,
            pady=5
        )

        ctk.CTkButton(
            card,
            text=f"Choose Document {document}",
            height=37,
            width=180,
            corner_radius=8,
            fg_color=INPUT_COLOR,
            text_color=TEXT_COLOR,
            hover_color=CARD_HOVER,
            command=lambda: self.select_comparison_document(document)
        ).pack(
            anchor="w",
            padx=17,
            pady=(5, 15)
        )

        return label

    # SELECT COMPARISON DOCUMENT

    def select_comparison_document(self, document):

        selected_file = filedialog.askopenfilename(

            title=f"Select Document {document}",

            filetypes=[
                (
                    "Supported Documents",
                    "*.pdf *.txt *.docx *.csv"
                ),
                ("PDF Files", "*.pdf"),
                ("Text Files", "*.txt"),
                ("Word Documents", "*.docx"),
                ("CSV Files", "*.csv")
            ]
        )

        if not selected_file:
            return

        file_path = Path(
            selected_file
        ).expanduser()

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
                text=file_path.name,
                text_color=COLORS["success"]
            )

        else:

            self.document_b_path = file_path

            self.document_b_label.configure(
                text=file_path.name,
                text_color=COLORS["success"]
            )

    # START DOCUMENT COMPARISON

    def start_comparison(self):

        if self.comparison_processing:
            return

        if not self.document_a_path or not self.document_b_path:

            messagebox.showwarning(
                "Missing Documents",
                "Please select both documents before comparing."
            )

            return

        self.comparison_processing = True

        self.compare_button.configure(
            state="disabled",
            text="Comparing..."
        )

        document_a_path = self.document_a_path
        document_b_path = self.document_b_path

        def worker():

            try:

                document_a = agent.extract_document_text(
                    document_a_path
                )

                document_b = agent.extract_document_text(
                    document_b_path
                )

                if not document_a.strip() or not document_b.strip():

                    raise ValueError(
                        "One or both documents contain no readable text."
                    )

                result = agent.compare_documents(
                    document_a,
                    document_b
                )

                self.after(
                    0,
                    lambda: self.display_comparison(result)
                )

            except Exception as error:

                self.after(
                    0,
                    lambda error=error: self.comparison_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # DISPLAY COMPARISON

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
            str(result)
        )

        self.comparison_result.configure(
            state="disabled"
        )

        self.comparison_processing = False

        self.compare_button.configure(
            state="normal",
            text="⇄   Compare Documents"
        )

    # COMPARISON ERROR

    def comparison_error(self, error):

        self.comparison_processing = False

        self.compare_button.configure(
            state="normal",
            text="⇄   Compare Documents"
        )

        self.show_error(error)

    # SETTINGS

    def show_settings(self):

        self.clear_page()

        self.set_active_navigation("Settings")

        self.create_page_container()

        self.create_page_header(
            "Settings",
            "Customize your RoninAI experience."
        )

        # APPEARANCE SETTINGS

        appearance_card = self.create_card()

        appearance_card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            appearance_card,
            text="Appearance",
            font=("Arial", 19, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 7)
        )

        ctk.CTkLabel(
            appearance_card,
            text="Choose how RoninAI looks on your device.",
            text_color=MUTED_COLOR,
            font=("Arial", 12)
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        appearance_menu = ctk.CTkOptionMenu(
            appearance_card,
            values=["Dark", "Light", "System"],
            command=self.change_appearance,
            width=180,
            height=38,
            corner_radius=8,
            fg_color=PURPLE_COLOR,
            button_color=PURPLE_COLOR,
            button_hover_color=PURPLE_HOVER,
            dropdown_fg_color=CARD_COLOR,
            dropdown_text_color=TEXT_COLOR
        )

        appearance_menu.set(
            self.appearance_mode
        )

        appearance_menu.pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

        # COLOR THEME INFORMATION

        theme_card = self.create_card()

        theme_card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            theme_card,
            text="Color Theme",
            font=("Arial", 18, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 10)
        )

        color_frame = ctk.CTkFrame(
            theme_card,
            fg_color="transparent"
        )

        color_frame.pack(
            anchor="w",
            padx=20,
            pady=(0, 18)
        )

        color_samples = [
            ("Obsidian", COLORS["dark_bg"]),
            ("Purple", COLORS["purple"]),
            ("Lavender", COLORS["purple_light"])
        ]

        for name, color in color_samples:

            sample = ctk.CTkFrame(
                color_frame,
                fg_color="transparent"
            )

            sample.pack(
                side="left",
                padx=(0, 20)
            )

            ctk.CTkFrame(
                sample,
                width=32,
                height=32,
                corner_radius=8,
                fg_color=color
            ).pack()

            ctk.CTkLabel(
                sample,
                text=name,
                font=("Arial", 10),
                text_color=MUTED_COLOR
            ).pack(
                pady=(5, 0)
            )

        # AI MODEL SETTINGS

        model_card = self.create_card()

        model_card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            model_card,
            text="AI Model",
            font=("Arial", 19, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 7)
        )

        ctk.CTkLabel(
            model_card,
            text=f"Model: {MODEL_NAME}",
            font=("Arial", 13),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=20,
            pady=5
        )

        ctk.CTkLabel(
            model_card,
            text="AI engine: Ollama",
            font=("Arial", 13),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=20,
            pady=5
        )

        ctk.CTkLabel(
            model_card,
            text="All document processing takes place locally.",
            text_color=COLORS["success"],
            font=("Arial", 12)
        ).pack(
            anchor="w",
            padx=20,
            pady=(5, 20)
        )

        # APPLICATION INFORMATION

        about_card = self.create_card()

        about_card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            about_card,
            text="About RoninAI",
            font=("Arial", 19, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        ctk.CTkLabel(
            about_card,
            text=(
                "RoninAI is a local AI-powered document analysis "
                "application designed to help you understand, "
                "explore and compare documents."
            ),
            text_color=MUTED_COLOR,
            font=("Arial", 12),
            wraplength=650,
            justify="left"
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        ctk.CTkLabel(
            about_card,
            text="Supported formats: PDF, TXT, DOCX and CSV",
            text_color=MUTED_COLOR,
            font=("Arial", 12)
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

    # CHANGE APPEARANCE


    def change_appearance(self, mode):

        self.appearance_mode = mode

        ctk.set_appearance_mode(mode)

    # APPLICATION ENTRY POINT

# RUN APPLICATION

if __name__ == "__main__":

    app = RoninAI()

    app.mainloop()