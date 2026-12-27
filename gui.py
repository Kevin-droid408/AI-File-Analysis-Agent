
from pathlib import Path
import threading
import tkinter as tk

import customtkinter as ctk
from tkinter import filedialog, messagebox

import agent
import ollama


# CONFIGURATION

APP_TITLE = "RoninAI"
APP_SUBTITLE = "AI DOCUMENT INTELLIGENCE"

WINDOW_WIDTH = 1448
WINDOW_HEIGHT = 1000

MIN_WIDTH = 1050
MIN_HEIGHT = 700

MODEL_NAME = "llama3.2:3b"

# OBSIDIAN + NEON PURPLE COLOUR PALETTE

COLORS = {
    "background": "#0B0814",
    "sidebar": "#100C1B",
    "card": "#171124",
    "card_hover": "#211632",
    "input": "#20172D",
    "border": "#493071",
    "purple": "#8735F5",
    "purple_hover": "#A14BFF",
    "purple_light": "#C084FC",
    "purple_dark": "#5420A8",
    "white": "#FFFFFF",
    "text": "#F5F0FF",
    "muted": "#B8AFCB",
    "green": "#39E887",
    "red": "#FF657A",
    "yellow": "#F5C76A",
}

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")


# MAIN APPLICATION

class RoninAI(ctk.CTk):

    def __init__(self):

        super().__init__()

        # WINDOW CONFIGURATION

        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WIDTH, MIN_HEIGHT)

        self.configure(fg_color=COLORS["background"])

        self.protocol("WM_DELETE_WINDOW", self.close_application)

        # APPLICATION DATA

        self.document_path = None
        self.document_text = None

        self.document_a_path = None
        self.document_b_path = None

        self.conversation_history = []

        self.current_page = "Dashboard"

        self.appearance_mode = "Dark"

        self.processing = False
        self.chat_processing = False
        self.comparison_processing = False

        self.app_alive = True

        self.navigation_buttons = {}

        self.ollama_connected = False

        self.document_load_id = 0

        # MAIN WINDOW LAYOUT

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # BUILD INTERFACE

        self.create_sidebar()
        self.create_main_area()

        self.show_dashboard()

        # CHECK LOCAL AI CONNECTION

        self.check_ollama_connection()

    # APPLICATION SHUTDOWN

    def close_application(self):

        self.app_alive = False

        self.destroy()

    def safe_after(self, callback):

        if not self.app_alive:
            return

        try:
            self.after(0, callback)
        except tk.TclError:
            pass

    # SIDEBAR

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=255,
            corner_radius=0,
            fg_color=COLORS["sidebar"],
            border_width=1,
            border_color=COLORS["border"]
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        # BRANDING SECTION

        branding = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        branding.pack(
            fill="x",
            padx=15,
            pady=(25, 25)
        )

        # SAMURAI EMBLEM

        ctk.CTkLabel(
            branding,
            text="⚔",
            font=("Segoe UI Symbol", 76),
            text_color=COLORS["purple_light"]
        ).pack(pady=(0, 5))

        # APPLICATION NAME

        brand_name = ctk.CTkFrame(
            branding,
            fg_color="transparent"
        )

        brand_name.pack()

        ctk.CTkLabel(
            brand_name,
            text="RONIN",
            font=("Arial", 30, "bold"),
            text_color=COLORS["white"]
        ).pack(side="left")

        ctk.CTkLabel(
            brand_name,
            text="AI",
            font=("Arial", 30, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(side="left")

        ctk.CTkLabel(
            branding,
            text=APP_SUBTITLE,
            font=("Arial", 10, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(pady=(5, 0))

        ctk.CTkLabel(
            branding,
            text="Powered by Llama 3.2",
            font=("Arial", 12),
            text_color=COLORS["muted"]
        ).pack(pady=(7, 0))

        # DIVIDER

        self.create_divider(self.sidebar)

        # NAVIGATION HEADING

        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            font=("Arial", 11, "bold"),
            text_color=COLORS["muted"]
        ).pack(
            anchor="w",
            padx=22,
            pady=(20, 10)
        )

        # NAVIGATION ITEMS

        navigation = [
            ("Dashboard", "⌂", self.show_dashboard),
            ("Summarize Document", "▤", self.show_summarize),
            ("Extract Information", "✦", self.show_extract),
            ("Ask AI", "☏", self.show_chat),
            ("Compare Documents", "⇄", self.show_compare),
            ("Settings", "⚙", self.show_settings)
        ]

        for label, symbol, command in navigation:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {symbol}    {label}",
                height=48,
                corner_radius=10,
                anchor="w",
                font=("Arial", 13),
                fg_color="transparent",
                text_color=COLORS["text"],
                hover_color=COLORS["card_hover"],
                border_spacing=10,
                command=command
            )

            button.pack(
                fill="x",
                padx=13,
                pady=4
            )

            self.navigation_buttons[label] = button

        # LOCAL AI ENGINE STATUS

        self.engine_card = ctk.CTkFrame(
            self.sidebar,
            fg_color=COLORS["card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["purple_dark"]
        )

        self.engine_card.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=20
        )

        ctk.CTkLabel(
            self.engine_card,
            text="LOCAL AI ENGINE",
            font=("Arial", 11, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=15,
            pady=(13, 7)
        )

        self.engine_status_label = ctk.CTkLabel(
            self.engine_card,
            text="● Checking Ollama...",
            font=("Arial", 12, "bold"),
            text_color=COLORS["yellow"]
        )

        self.engine_status_label.pack(
            anchor="w",
            padx=15
        )

        ctk.CTkLabel(
            self.engine_card,
            text=MODEL_NAME,
            font=("Arial", 11),
            text_color=COLORS["muted"]
        ).pack(
            anchor="w",
            padx=15,
            pady=(3, 13)
        )

        # DECORATIVE FOOTER

        ctk.CTkLabel(
            self.sidebar,
            text="✿       ⛩       ✿",
            font=("Arial", 22),
            text_color=COLORS["purple_dark"]
        ).pack(
            side="bottom",
            pady=(0, 5)
        )

    # DIVIDER

    def create_divider(self, parent):

        divider = ctk.CTkFrame(
            parent,
            height=2,
            fg_color=COLORS["border"],
            corner_radius=0
        )

        divider.pack(
            fill="x",
            padx=18,
            pady=5
        )

    # MAIN CONTENT AREA

    def create_main_area(self):

        self.main_area = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=COLORS["background"]
        )

        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)

    # PAGE MANAGEMENT

    def clear_page(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

    def set_active_navigation(self, page):

        self.current_page = page

        for label, button in self.navigation_buttons.items():

            if label == page:

                button.configure(
                    fg_color=COLORS["purple_dark"],
                    hover_color=COLORS["purple"],
                    text_color=COLORS["white"]
                )

            else:

                button.configure(
                    fg_color="transparent",
                    hover_color=COLORS["card_hover"],
                    text_color=COLORS["text"]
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
            padx=25,
            pady=15
        )

        self.page_container.grid_columnconfigure(
            0,
            weight=1
        )

        return self.page_container

    # SHARED UI COMPONENTS

    def create_card(self, parent=None):

        if parent is None:
            parent = self.page_container

        return ctk.CTkFrame(
            parent,
            fg_color=COLORS["card"],
            corner_radius=15,
            border_width=1,
            border_color=COLORS["border"]
        )

    def create_heading(self, parent, title, description):

        ctk.CTkLabel(
            parent,
            text=title,
            font=("Arial", 27, "bold"),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            pady=(10, 5)
        )

        ctk.CTkLabel(
            parent,
            text=description,
            font=("Arial", 14),
            text_color=COLORS["muted"]
        ).pack(
            anchor="w",
            pady=(0, 18)
        )

    def create_primary_button(
        self,
        parent,
        text,
        command,
        width=200,
        height=43
    ):

        return ctk.CTkButton(
            parent,
            text=text,
            width=width,
            height=height,
            corner_radius=12,
            fg_color=COLORS["purple"],
            hover_color=COLORS["purple_hover"],
            text_color=COLORS["white"],
            font=("Arial", 13, "bold"),
            command=command
        )

    def create_textbox(self, parent, height=300):

        return ctk.CTkTextbox(
            parent,
            height=height,
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["input"],
            text_color=COLORS["text"],
            font=("Arial", 13),
            wrap="word"
        )

    # THEME CONTROL

    def create_theme_toggle(self, parent):

        toggle_frame = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card"],
            corner_radius=20,
            border_width=1,
            border_color=COLORS["border"]
        )

        toggle_frame.pack(
            side="right",
            padx=5,
            pady=5
        )

        self.theme_toggle = ctk.CTkSegmentedButton(
            toggle_frame,
            values=["☀ Light", "☾ Dark"],
            selected_color=COLORS["purple"],
            selected_hover_color=COLORS["purple_hover"],
            unselected_color=COLORS["card"],
            unselected_hover_color=COLORS["card_hover"],
            text_color=COLORS["text"],
            command=self.change_dashboard_theme
        )

        self.theme_toggle.pack(
            padx=5,
            pady=5
        )

        self.theme_toggle.set(
            "☾ Dark" if self.appearance_mode == "Dark" else "☀ Light"
        )

    def change_dashboard_theme(self, value):

        if value == "☀ Light":
            self.change_appearance("Light")
        else:
            self.change_appearance("Dark")

    def change_appearance(self, mode):

        if mode not in ["Dark", "Light", "System"]:
            return

        self.appearance_mode = mode

        ctk.set_appearance_mode(mode)

        if self.current_page == "Dashboard":
            self.show_dashboard()

    # OLLAMA CONNECTION

    def check_ollama_connection(self):

        def worker():

            try:

                ollama.list()

                connected = True

            except Exception:

                connected = False

            self.safe_after(
                lambda: self.update_ollama_status(connected)
            )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def update_ollama_status(self, connected):

        self.ollama_connected = connected

        if not hasattr(self, "engine_status_label"):
            return

        if connected:

            self.engine_status_label.configure(
                text="● Ollama Connected",
                text_color=COLORS["green"]
            )

        else:

            self.engine_status_label.configure(
                text="● Ollama Offline",
                text_color=COLORS["red"]
            )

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

                self.safe_after(
                    lambda: self.display_result(
                        result,
                        success_message
                    )
                )

            except Exception as error:

                self.safe_after(
                    lambda error=error: self.show_error(error)
                )

            finally:

                self.safe_after(
                    self.finish_processing
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def finish_processing(self):

        self.processing = False

        if hasattr(self, "status_label"):

            try:

                if self.document_path:

                    text = f"Active document: {self.document_path.name}"

                else:

                    text = "No document loaded"

                self.status_label.configure(text=text)

            except tk.TclError:
                pass

    # RESULT DISPLAY

    def display_result(self, result, heading):

        if not self.app_alive:
            return

        if not hasattr(self, "result_box"):
            return

        try:

            if not self.result_box.winfo_exists():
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

        except tk.TclError:
            pass

    def show_error(self, error):

        if self.app_alive:

            messagebox.showerror(
                "RoninAI Error",
                str(error)
            )

    # DOCUMENT SELECTION

    def select_document(self):

        selected_file = filedialog.askopenfilename(

            title="Choose a document",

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

        file_path = Path(selected_file).expanduser()

        try:

            agent.validate_file(file_path)

        except Exception as error:

            messagebox.showerror(
                "Invalid Document",
                str(error)
            )

            return

        self.document_load_id += 1

        current_id = self.document_load_id

        if hasattr(self, "document_label"):

            self.document_label.configure(
                text=f"Loading: {file_path.name}"
            )

        self.load_document(
            file_path,
            current_id
        )

    # LOAD DOCUMENT

    def load_document(self, file_path, request_id):

        def worker():

            try:

                document_text = agent.extract_document_text(
                    file_path
                )

                if not document_text.strip():

                    raise ValueError(
                        "No readable text was found in this document."
                    )

                self.safe_after(
                    lambda: self.document_loaded(
                        file_path,
                        document_text,
                        request_id
                    )
                )

            except Exception as error:

                self.safe_after(
                    lambda error=error: self.document_load_error(
                        error,
                        request_id
                    )
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # DOCUMENT LOADED SUCCESSFULLY

    def document_loaded(
        self,
        file_path,
        document_text,
        request_id
    ):

        if request_id != self.document_load_id:
            return

        self.document_path = file_path
        self.document_text = document_text

        self.conversation_history.clear()

        if hasattr(self, "document_label"):

            try:

                self.document_label.configure(
                    text=f"✓ Loaded: {file_path.name}"
                )

            except tk.TclError:
                pass

        if hasattr(self, "status_label"):

            try:

                self.status_label.configure(
                    text=f"Active document: {file_path.name}"
                )

            except tk.TclError:
                pass

        if hasattr(self, "chat_document_label"):

            try:

                self.chat_document_label.configure(
                    text=f"Active document: {file_path.name}"
                )

            except tk.TclError:
                pass

        messagebox.showinfo(
            "Document Loaded",
            f"Document loaded successfully!\n\n"
            f"File: {file_path.name}\n"
            f"Format: {file_path.suffix.upper()}\n"
            f"Characters extracted: {len(document_text)}"
        )

    def document_load_error(self, error, request_id):

        if request_id != self.document_load_id:
            return

        if hasattr(self, "document_label"):

            try:

                self.document_label.configure(
                    text="Document could not be loaded"
                )

            except tk.TclError:
                pass

        self.show_error(error)

    # DASHBOARD

    def show_dashboard(self):

        self.clear_page()

        self.set_active_navigation("Dashboard")

        self.create_page_container()

        # TOP HEADER

        header = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            pady=(0, 12)
        )

        # JAPANESE SCENIC BANNER

        self.create_scenic_banner()

        # WELCOME SECTION

        welcome = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        welcome.pack(
            fill="x",
            pady=(5, 20)
        )

        welcome_title = ctk.CTkFrame(
            welcome,
            fg_color="transparent"
        )

        welcome_title.pack(anchor="w")

        ctk.CTkLabel(
            welcome_title,
            text="Welcome to ",
            font=("Arial", 34, "bold"),
            text_color=COLORS["text"]
        ).pack(side="left")

        ctk.CTkLabel(
            welcome_title,
            text="RoninAI.",
            font=("Arial", 34, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(side="left")

        ctk.CTkLabel(
            welcome,
            text="Your intelligent workspace for document analysis.",
            font=("Arial", 17),
            text_color=COLORS["muted"]
        ).pack(anchor="w", pady=(5, 0))

        # DOCUMENT WORKSPACE CARD

        self.create_upload_workspace()

        # WORKSPACE HEADING

        workspace_heading = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        workspace_heading.pack(
            fill="x",
            pady=(20, 12)
        )

        ctk.CTkLabel(
            workspace_heading,
            text="Your Workspace",
            font=("Arial", 26, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w")

        ctk.CTkFrame(
            workspace_heading,
            width=85,
            height=3,
            fg_color=COLORS["purple"],
            corner_radius=5
        ).pack(
            anchor="w",
            pady=(5, 0)
        )

        # FEATURE CARDS

        self.create_feature_cards()

        # PRIVACY FOOTER

        self.create_privacy_banner()

    # SCENIC JAPANESE BANNER

    def create_scenic_banner(self):

        banner = ctk.CTkFrame(
            self.page_container,
            height=125,
            corner_radius=15,
            fg_color="#160D2C",
            border_width=1,
            border_color=COLORS["border"]
        )

        banner.pack(
            fill="x",
            pady=(0, 15)
        )

        banner.pack_propagate(False)

        scene = tk.Canvas(
            banner,
            height=125,
            background="#160D2C",
            highlightthickness=0
        )

        scene.pack(
            fill="both",
            expand=True
        )

        def draw_scene(event=None):

            scene.delete("all")

            width = scene.winfo_width()
            height = scene.winfo_height()

            if width <= 1:
                return

            # NIGHT SKY

            scene.create_rectangle(
                0, 0, width, height,
                fill="#160D2C",
                outline=""
            )

            # MOON

            scene.create_oval(
                width - 420, 10,
                width - 340, 90,
                fill="#B78BFF",
                outline="#DCC6FF",
                width=2
            )

            # MOUNTAINS

            scene.create_polygon(
                0, 100,
                width * 0.25, 48,
                width * 0.42, 105,
                width * 0.60, 55,
                width * 0.77, 108,
                width, 60,
                width, height,
                0, height,
                fill="#251345",
                outline=""
            )

            # DISTANT MOUNTAINS

            scene.create_polygon(
                0, 110,
                width * 0.18, 75,
                width * 0.35, 110,
                width * 0.58, 68,
                width * 0.80, 112,
                width, 80,
                width, height,
                0, height,
                fill="#100A21",
                outline=""
            )

            # TORII GATE

            gate_x = width - 180

            scene.create_rectangle(
                gate_x - 3, 40,
                gate_x + 3, 115,
                fill="#090611",
                outline=""
            )

            scene.create_rectangle(
                gate_x + 45, 40,
                gate_x + 51, 115,
                fill="#090611",
                outline=""
            )

            scene.create_rectangle(
                gate_x - 25, 36,
                gate_x + 70, 45,
                fill="#090611",
                outline=""
            )

            scene.create_rectangle(
                gate_x - 35, 26,
                gate_x + 80, 34,
                fill="#090611",
                outline=""
            )

            # CHERRY BLOSSOM DETAILS

            for x, y in [
                (width - 80, 25),
                (width - 55, 40),
                (width - 100, 48),
                (width - 25, 55),
                (width - 125, 18),
                (width - 60, 15)
            ]:

                scene.create_oval(
                    x - 5, y - 5,
                    x + 5, y + 5,
                    fill="#C77BFF",
                    outline=""
                )

            # STARS

            for x, y in [
                (width - 300, 25),
                (width - 260, 65),
                (width - 220, 18),
                (width - 130, 85),
                (width - 350, 95)
            ]:

                scene.create_oval(
                    x, y,
                    x + 3, y + 3,
                    fill="#E8C8FF",
                    outline=""
                )

        scene.bind(
            "<Configure>",
            draw_scene
        )

    # DOCUMENT UPLOAD WORKSPACE

    def create_upload_workspace(self):

        workspace = ctk.CTkFrame(
            self.page_container,
            fg_color=COLORS["card"],
            corner_radius=17,
            border_width=1,
            border_color=COLORS["purple"]
        )

        workspace.pack(
            fill="x",
            pady=5
        )

        workspace.grid_columnconfigure(0, weight=3)
        workspace.grid_columnconfigure(1, weight=2)

        # LEFT SIDE

        left = ctk.CTkFrame(
            workspace,
            fg_color="transparent"
        )

        left.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=25,
            pady=23
        )

        ctk.CTkLabel(
            left,
            text="▰  DOCUMENT WORKSPACE",
            font=("Arial", 12, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text="Bring your documents to life.",
            font=("Arial", 23, "bold"),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            pady=(13, 7)
        )

        ctk.CTkLabel(
            left,
            text=(
                "Upload a document and use local AI to summarize,\n"
                "extract information, ask questions and compare files."
            ),
            font=("Arial", 13),
            text_color=COLORS["muted"],
            justify="left"
        ).pack(
            anchor="w",
            pady=(0, 17)
        )

        self.create_primary_button(
            left,
            "☁  Choose Document",
            self.select_document,
            width=220,
            height=46
        ).pack(anchor="w")

        self.document_label = ctk.CTkLabel(
            left,
            text=(
                f"●  Loaded: {self.document_path.name}"
                if self.document_path
                else "●  No document selected"
            ),
            font=("Arial", 12),
            text_color=COLORS["muted"]
        )

        self.document_label.pack(
            anchor="w",
            pady=(12, 0)
        )

        # RIGHT SIDE - DOCUMENT ILLUSTRATION

        right = ctk.CTkFrame(
            workspace,
            fg_color="transparent"
        )

        right.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            right,
            text="▤",
            font=("Arial", 100, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(expand=True)

        ctk.CTkLabel(
            right,
            text="LOCAL DOCUMENT ANALYSIS",
            font=("Arial", 10, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(pady=(0, 12))

    # WORKSPACE FEATURE CARDS

    def create_feature_cards(self):

        features = [
            (
                "▤",
                "Document Summarization",
                "Generate clear summaries\nfrom lengthy documents.",
                self.show_summarize
            ),
            (
                "✦",
                "Key Information",
                "Extract important facts\nand relevant details.",
                self.show_extract
            ),
            (
                "●",
                "Ask AI",
                "Ask questions and explore\nyour document.",
                self.show_chat
            ),
            (
                "⇄",
                "Compare Documents",
                "Discover similarities and\ndifferences between files.",
                self.show_compare
            )
        ]

        grid = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        grid.pack(
            fill="x",
            pady=5
        )

        for column in range(4):
            grid.grid_columnconfigure(
                column,
                weight=1,
                uniform="feature"
            )

        for index, feature in enumerate(features):

            icon, title, description, command = feature

            card = self.create_card(grid)

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=icon,
                font=("Arial", 43, "bold"),
                text_color=COLORS["purple_light"]
            ).pack(
                anchor="w",
                padx=16,
                pady=(14, 5)
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 13, "bold"),
                text_color=COLORS["text"],
                wraplength=190,
                justify="left"
            ).pack(
                anchor="w",
                padx=16,
                pady=(0, 7)
            )

            ctk.CTkLabel(
                card,
                text=description,
                font=("Arial", 11),
                text_color=COLORS["muted"],
                justify="left"
            ).pack(
                anchor="w",
                padx=16,
                pady=(0, 13)
            )

            ctk.CTkButton(
                card,
                text="Open Feature  →",
                height=36,
                corner_radius=20,
                fg_color=COLORS["purple_dark"],
                hover_color=COLORS["purple"],
                font=("Arial", 11, "bold"),
                command=command
            ).pack(
                fill="x",
                padx=13,
                pady=(0, 13)
            )

    # PRIVACY BANNER

    def create_privacy_banner(self):

        banner = ctk.CTkFrame(
            self.page_container,
            fg_color="#1A1030",
            corner_radius=15,
            border_width=1,
            border_color=COLORS["purple_dark"]
        )

        banner.pack(
            fill="x",
            pady=(17, 20)
        )

        banner.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            banner,
            text="♙",
            font=("Arial", 42),
            text_color=COLORS["purple_light"]
        ).grid(
            row=0,
            column=0,
            padx=20,
            pady=15
        )

        ctk.CTkFrame(
            banner,
            width=2,
            height=55,
            fg_color=COLORS["purple"]
        ).grid(
            row=0,
            column=1,
            sticky="w",
            padx=(0, 17)
        )

        text_frame = ctk.CTkFrame(
            banner,
            fg_color="transparent"
        )

        text_frame.grid(
            row=0,
            column=2,
            sticky="w",
            pady=13
        )

        ctk.CTkLabel(
            text_frame,
            text="Your documents stay local.",
            font=("Arial", 16, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            text_frame,
            text=(
                "RoninAI uses Ollama to process your documents locally "
                "instead of relying on cloud AI APIs."
            ),
            font=("Arial", 11),
            text_color=COLORS["muted"],
            wraplength=650,
            justify="left"
        ).pack(
            anchor="w",
            pady=(4, 0)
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

        self.create_heading(
            self.page_container,
            title,
            description
        )

        # DOCUMENT STATUS

        status_card = self.create_card()

        status_card.pack(
            fill="x",
            pady=(0, 15)
        )

        ctk.CTkLabel(
            status_card,
            text="CURRENT DOCUMENT",
            font=("Arial", 11, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=18,
            pady=(15, 5)
        )

        document_name = (
            self.document_path.name
            if self.document_path
            else "No document loaded"
        )

        self.status_label = ctk.CTkLabel(
            status_card,
            text=document_name,
            font=("Arial", 13),
            text_color=COLORS["text"]
        )

        self.status_label.pack(
            anchor="w",
            padx=18,
            pady=(0, 15)
        )

        # RESULT CARD

        result_card = self.create_card()

        result_card.pack(
            fill="both",
            expand=True,
            pady=5
        )

        self.result_heading = ctk.CTkLabel(
            result_card,
            text="Results",
            font=("Arial", 18, "bold"),
            text_color=COLORS["purple_light"]
        )

        self.result_heading.pack(
            anchor="w",
            padx=18,
            pady=(18, 10)
        )

        self.result_box = self.create_textbox(
            result_card,
            height=350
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
            "✦  Generate Summary",
            self.generate_summary,
            width=220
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

        document_text = self.document_text

        self.run_background_task(
            lambda: agent.summarize_document(document_text),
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
            "✦  Extract Key Information",
            self.generate_key_information,
            width=250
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

        document_text = self.document_text

        self.run_background_task(
            lambda: agent.extract_key_information(document_text),
            "Extracted Information"
        )

    # INTERACTIVE DOCUMENT CHAT

    def show_chat(self):

        self.clear_page()

        self.set_active_navigation("Ask AI")

        self.create_page_container()

        self.create_heading(
            self.page_container,
            "Ask AI",
            "Ask questions and discuss the contents of your document."
        )

        # ACTIVE DOCUMENT STATUS

        self.chat_document_label = ctk.CTkLabel(
            self.page_container,
            text=(
                f"Active document: {self.document_path.name}"
                if self.document_path
                else "No document loaded"
            ),
            font=("Arial", 12),
            text_color=COLORS["muted"]
        )

        self.chat_document_label.pack(
            anchor="w",
            pady=(0, 10)
        )

        # CHAT CARD

        chat_card = self.create_card()

        chat_card.pack(
            fill="both",
            expand=True,
            pady=5
        )

        self.chat_box = self.create_textbox(
            chat_card,
            height=430
        )

        self.chat_box.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.chat_box.insert(
            "1.0",
            "RONINAI ASSISTANT\n\n"
            "Welcome! Upload a document and ask me anything about it.\n\n"
            "I can help explain concepts, identify information "
            "and answer questions about your document."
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
            height=46,
            corner_radius=12,
            fg_color=COLORS["input"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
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

        self.send_button = self.create_primary_button(
            input_frame,
            "Send  ➤",
            self.send_question,
            width=110,
            height=46
        )

        self.send_button.pack(side="right")

        ctk.CTkButton(
            self.page_container,
            text="Clear Conversation",
            height=35,
            fg_color="transparent",
            border_width=1,
            border_color=COLORS["border"],
            text_color=COLORS["muted"],
            hover_color=COLORS["card_hover"],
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

        self.chat_input.delete(0, "end")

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

        history = list(self.conversation_history)

        def worker():

            try:

                answer = agent.answer_document_question(
                    document_text,
                    question,
                    history
                )

                self.safe_after(
                    lambda: self.replace_thinking(answer)
                )

            except Exception as error:

                self.safe_after(
                    lambda error=error: self.chat_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # CHAT MESSAGE DISPLAY

    def add_chat_message(self, sender, message):

        if not self.chat_box.winfo_exists():
            return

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

        self.chat_processing = False

        try:

            if not self.chat_box.winfo_exists():
                return

            self.chat_box.configure(
                state="normal"
            )

            content = self.chat_box.get(
                "1.0",
                "end"
            )

            marker = "RoninAI\nThinking..."

            if marker in content:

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

        except tk.TclError:
            pass

        self.restore_chat_button()

    # CHAT ERROR

    def chat_error(self, error):

        self.chat_processing = False

        self.restore_chat_button()

        self.show_error(error)

    def restore_chat_button(self):

        try:

            if self.send_button.winfo_exists():

                self.send_button.configure(
                    state="normal",
                    text="Send  ➤"
                )

        except (tk.TclError, AttributeError):
            pass

    # CLEAR CONVERSATION

    def clear_conversation(self):

        if self.chat_processing:

            messagebox.showwarning(
                "Please Wait",
                "Wait for the current AI response before clearing the conversation."
            )

            return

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

        self.create_heading(
            self.page_container,
            "Compare Documents",
            "Analyze two documents and discover their similarities and differences."
        )

        # DOCUMENT SELECTORS

        selectors = ctk.CTkFrame(
            self.page_container,
            fg_color="transparent"
        )

        selectors.pack(
            fill="x",
            pady=5
        )

        selectors.grid_columnconfigure(0, weight=1)
        selectors.grid_columnconfigure(1, weight=1)

        self.document_a_label = self.create_document_selector(
            selectors,
            "Document A",
            "Choose the first document.",
            "A",
            0
        )

        self.document_b_label = self.create_document_selector(
            selectors,
            "Document B",
            "Choose the second document.",
            "B",
            1
        )

        # COMPARISON BUTTON

        self.compare_button = self.create_primary_button(
            self.page_container,
            "⇄  Compare Documents",
            self.start_comparison,
            width=230
        )

        self.compare_button.pack(
            anchor="w",
            pady=15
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
            text="COMPARISON REPORT",
            font=("Arial", 12, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=17,
            pady=(15, 8)
        )

        self.comparison_result = self.create_textbox(
            result_card,
            height=300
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

    # DOCUMENT SELECTOR

    def create_document_selector(
        self,
        parent,
        title,
        description,
        document,
        column
    ):

        card = self.create_card(parent)

        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=6,
            pady=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 18, "bold"),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            padx=17,
            pady=(16, 5)
        )

        ctk.CTkLabel(
            card,
            text=description,
            font=("Arial", 12),
            text_color=COLORS["muted"]
        ).pack(
            anchor="w",
            padx=17,
            pady=(0, 10)
        )

        current_path = (
            self.document_a_path
            if document == "A"
            else self.document_b_path
        )

        label = ctk.CTkLabel(
            card,
            text=(
                current_path.name
                if current_path
                else "No file selected"
            ),
            font=("Arial", 12),
            text_color=COLORS["muted"]
        )

        label.pack(
            anchor="w",
            padx=17,
            pady=5
        )

        ctk.CTkButton(
            card,
            text=f"Choose Document {document}",
            height=38,
            corner_radius=10,
            fg_color=COLORS["purple_dark"],
            hover_color=COLORS["purple"],
            command=lambda: self.select_comparison_document(document)
        ).pack(
            anchor="w",
            padx=17,
            pady=(7, 16)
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
                )
            ]
        )

        if not selected_file:
            return

        file_path = Path(selected_file).expanduser()

        try:

            agent.validate_file(file_path)

        except Exception as error:

            messagebox.showerror(
                "Invalid Document",
                str(error)
            )

            return

        if document == "A":

            self.document_a_path = file_path

            self.document_a_label.configure(
                text=file_path.name
            )

        else:

            self.document_b_path = file_path

            self.document_b_label.configure(
                text=file_path.name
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

        if self.document_a_path == self.document_b_path:

            messagebox.showwarning(
                "Same Document",
                "Please select two different documents."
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

                self.safe_after(
                    lambda: self.display_comparison(result)
                )

            except Exception as error:

                self.safe_after(
                    lambda error=error: self.comparison_error(error)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # DISPLAY COMPARISON

    def display_comparison(self, result):

        self.comparison_processing = False

        try:

            if not self.comparison_result.winfo_exists():
                return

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

        except tk.TclError:
            pass

        self.restore_comparison_button()

    # COMPARISON ERROR

    def comparison_error(self, error):

        self.comparison_processing = False

        self.restore_comparison_button()

        self.show_error(error)

    def restore_comparison_button(self):

        try:

            if self.compare_button.winfo_exists():

                self.compare_button.configure(
                    state="normal",
                    text="⇄  Compare Documents"
                )

        except (tk.TclError, AttributeError):
            pass

    # SETTINGS

    def show_settings(self):

        self.clear_page()

        self.set_active_navigation("Settings")

        self.create_page_container()

        self.create_heading(
            self.page_container,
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
            font=("Arial", 20, "bold"),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 7)
        )

        ctk.CTkLabel(
            appearance_card,
            text="Choose the appearance of the application.",
            font=("Arial", 12),
            text_color=COLORS["muted"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        appearance_menu = ctk.CTkOptionMenu(
            appearance_card,
            values=["Dark", "Light", "System"],
            fg_color=COLORS["purple_dark"],
            button_color=COLORS["purple"],
            button_hover_color=COLORS["purple_hover"],
            command=self.change_appearance
        )

        appearance_menu.set(
            self.appearance_mode
        )

        appearance_menu.pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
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
            font=("Arial", 20, "bold"),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 7)
        )

        ctk.CTkLabel(
            model_card,
            text=f"Model: {MODEL_NAME}",
            font=("Arial", 13),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=5
        )

        ctk.CTkLabel(
            model_card,
            text="AI engine: Ollama",
            font=("Arial", 13),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=5
        )

        self.settings_connection_label = ctk.CTkLabel(
            model_card,
            text=(
                "Connection: Connected"
                if self.ollama_connected
                else "Connection: Offline"
            ),
            font=("Arial", 12),
            text_color=(
                COLORS["green"]
                if self.ollama_connected
                else COLORS["red"]
            )
        )

        self.settings_connection_label.pack(
            anchor="w",
            padx=20,
            pady=5
        )

        ctk.CTkButton(
            model_card,
            text="Check Ollama Connection",
            height=38,
            fg_color=COLORS["purple_dark"],
            hover_color=COLORS["purple"],
            command=self.check_ollama_connection
        ).pack(
            anchor="w",
            padx=20,
            pady=(8, 20)
        )

        # SUPPORTED FILE FORMATS

        formats_card = self.create_card()

        formats_card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            formats_card,
            text="Supported Documents",
            font=("Arial", 20, "bold"),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        ctk.CTkLabel(
            formats_card,
            text="PDF     TXT     DOCX     CSV",
            font=("Arial", 14, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

        # ABOUT

        about_card = self.create_card()

        about_card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            about_card,
            text="About RoninAI",
            font=("Arial", 20, "bold"),
            text_color=COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        ctk.CTkLabel(
            about_card,
            text=(
                "RoninAI is a local AI-powered document analysis "
                "application built with Python, CustomTkinter "
                "and Ollama."
            ),
            font=("Arial", 12),
            text_color=COLORS["muted"],
            wraplength=650,
            justify="left"
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 10)
        )

        ctk.CTkLabel(
            about_card,
            text="Local AI. Powerful Analysis. Total Privacy.",
            font=("Arial", 12, "bold"),
            text_color=COLORS["purple_light"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )


# APPLICATION ENTRY POINT

if __name__ == "__main__":

    app = RoninAI()

    app.mainloop()
