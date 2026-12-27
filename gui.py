from pathlib import Path
import threading

import customtkinter as ctk

from tkinter import filedialog, messagebox

import agent


#CONFIGURATION

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


APP_TITLE = "RoninAI"

WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700


#MAIN APPLICATION


class FileAnalysisGUI(ctk.CTk):

    def __init__(self):

        super().__init__()

        #WINDOW CONFIGURATION

        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(900, 600)

        #APPLICATION DATA

        self.document_path = None
        self.document_text = None

        self.document_a_path = None
        self.document_b_path = None

        self.conversation_history = []

        self.current_page = None


        #MAIN LAYOUT


        self.grid_columncofigure(1, weight=1)
        self.grid_rowconfigure(0, weoght=1)

        self.create_sidebar()
        self.create_main_area()

        self.show_dashboard()


    #SIDEBAR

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
        ).pack(pady=(30,5))

        ctk.CTkLabel(
            self.sidebar,
            text="Powered by Llama 3.2",
            text_color="gray"
        ).pack(pady=(0, 30))

        #NAVIGATION BUTTONS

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

        #BOTTM INFORMATION

        ctk.CTkLabel(
            self.sidebar,
            text="Local AI Processing",
            text_color="gray"
        ).pack(
            side="bottom",
            pady=20
        )


    #MAIN CONTENT AREA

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

    def clear_ppage(self):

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


        