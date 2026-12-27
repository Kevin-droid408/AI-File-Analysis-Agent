"""Run this instead of app.py:  python neon_app.py"""
from pathlib import Path
import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
import gui as base

ASSETS = Path(__file__).parent / "assets"
C = base.COLORS
# (light, dark) pairs make the Light / Dark switch actually work
for key, light in {"background": "#F3EEFC", "card": "#FFFFFF", "card_hover": "#EADDFF",
                   "input": "#FAF7FF", "border": "#C9AEF2", "text": "#1E1233",
                   "muted": "#64597A", "purple_light": "#7427D9"}.items():
    C[key] = (light, C[key])
SIDE = "#100C1B"

def art(name):
    return Image.open(ASSETS / name).convert("RGBA")

def pic(name, w, h):
    return ctk.CTkImage(art(name), size=(w, h))

def label(parent, text="", size=13, color=None, bold=False, image=None, **pack):
    item = ctk.CTkLabel(parent, text=text, image=image, justify="left",
                        font=("Segoe UI", size, "bold" if bold else "normal"),
                        text_color=color or C["text"])
    item.pack(**pack)
    return item

class NeonRonin(base.RoninAI):
    def __init__(self):
        super().__init__()
        # delayed so it overrides CustomTkinter's default icon
        if self.tk.call("tk", "windowingsystem") == "win32":
            self.after(300, lambda: self.iconbitmap(str(ASSETS / "helmet.ico")))

    def create_sidebar(self):
        side = self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=SIDE,
                                           border_width=1, border_color="#8735F5")
        side.grid(row=0, column=0, sticky="nsew")
        side.pack_propagate(False)
        w, h = art("helmet.png").size
        label(side, image=pic("helmet.png", int(150 * w / h), 150), pady=(18, 4))
        label(side, "RONINAI", 32, "#FFFFFF", True)
        label(side, base.APP_SUBTITLE, 11, "#C084FC", True)
        label(side, "Powered by Llama 3.2", 12, "#B8AFCB", pady=(0, 6))
        self.create_divider(side)
        label(side, "WORKSPACE", 11, "#B8AFCB", True, anchor="w", padx=22, pady=(8, 4))
        pages = [("Dashboard", self.show_dashboard), ("Summarize Document", self.show_summarize),
                 ("Extract Information", self.show_extract), ("Ask AI", self.show_chat),
                 ("Compare Documents", self.show_compare), ("Settings", self.show_settings)]
        for i, (name, command) in enumerate(pages):
            button = ctk.CTkButton(side, text="  " + name, image=pic(f"nav{i}.png", 24, 24),
                                   height=44, corner_radius=10, anchor="w",
                                   font=("Segoe UI", 13), command=command)
            button.pack(fill="x", padx=16, pady=3)
            self.navigation_buttons[name] = button
        if self.winfo_screenheight() >= 1000:
            label(side, image=pic("pagoda.png", 252, 160), side="bottom", pady=(0, 2))
        card = self.engine_card = ctk.CTkFrame(side, fg_color="#171124", corner_radius=12,
                                               border_width=1, border_color="#8735F5")
        card.pack(side="bottom", fill="x", padx=16, pady=6)
        label(card, "LOCAL AI ENGINE", 11, "#C084FC", True, anchor="w", padx=15, pady=(8, 0))
        self.engine_status_label = label(card, "● Checking Ollama...", 12, C["yellow"], True,
                                         anchor="w", padx=15)
        label(card, base.MODEL_NAME, 11, "#B8AFCB", anchor="w", padx=30, pady=(0, 8))

    def set_active_navigation(self, page):
        super().set_active_navigation(page)
        for name, button in self.navigation_buttons.items():
            button.configure(text_color="#FFFFFF",
                             fg_color="#8735F5" if name == page else "#171124",
                             hover_color="#A14BFF" if name == page else "#2A1C40")

    def create_hero(self):
        scale = ctk.ScalingTracker.get_widget_scaling(self)
        px = lambda v: int(v * scale)
        hero = tk.Canvas(self.page_container, height=px(230), bg="#140D26", highlightthickness=0)
        hero.pack(fill="x", pady=(0, 10))
        source = art("hero.png")
        hero.photo = ImageTk.PhotoImage(source.resize((px(522), px(246)), Image.LANCZOS))

        def draw(event):
            hero.delete("all")
            hero.create_image(event.width, 0, image=hero.photo, anchor="ne")
            font = ("Segoe UI", -px(44), "bold")
            first = hero.create_text(px(28), px(125), text="Welcome to ", font=font,
                                     fill="white", anchor="w")
            hero.create_text(hero.bbox(first)[2], px(125), text="RoninAI.", font=font,
                             fill="#9D4EFF", anchor="w")
            hero.create_text(px(30), px(178), anchor="w", fill="#D9CFEF",
                             font=("Segoe UI", -px(20)),
                             text="Your intelligent workspace for document analysis.")

        hero.bind("<Configure>", draw)
        toggle = ctk.CTkSegmentedButton(hero, values=["☀ Light", "☾ Dark"],
                                        selected_color="#8735F5", unselected_color="#171124",
                                        fg_color="#171124", text_color="#FFFFFF",
                                        command=self.change_dashboard_theme)
        toggle.set("☀ Light" if self.appearance_mode == "Light" else "☾ Dark")
        toggle.place(relx=1, x=-12, y=12, anchor="ne")

    def show_dashboard(self):
        self.clear_page()
        self.set_active_navigation("Dashboard")
        self.create_page_container()
        self.create_hero()
        self.create_upload_workspace()
        label(self.page_container, "Your Workspace", 26, bold=True, anchor="w", pady=(14, 0))
        ctk.CTkFrame(self.page_container, width=80, height=3,
                     fg_color=C["purple"]).pack(anchor="w", pady=(0, 6))
        self.create_feature_cards()
        self.create_privacy_banner()

    def create_upload_workspace(self):
        box = self.create_card()
        box.configure(border_color=C["purple"])
        box.pack(fill="x")
        left = ctk.CTkFrame(box, fg_color="transparent")
        left.pack(side="left", padx=30, pady=18)
        label(left, "▰  DOCUMENT WORKSPACE", 12, C["purple_light"], True, anchor="w")
        label(left, "Bring your documents to life.", 23, bold=True, anchor="w", pady=6)
        label(left, "Upload a document and use local AI to summarize,\n"
              "extract information, ask questions and compare files.", 14, C["muted"], anchor="w")
        self.create_primary_button(left, "☁  Choose Document", self.select_document,
                                   260, 48).pack(anchor="w", pady=12)
        self.document_label = label(
            left, f"✓ Loaded: {self.document_path.name}" if self.document_path
            else "●  No document selected", 12, C["muted"], anchor="w")
        label(box, image=pic("docs.png", 380, 226), side="right", padx=12, pady=8)

    def create_feature_cards(self):
        grid = ctk.CTkFrame(self.page_container, fg_color="transparent")
        grid.pack(fill="x")
        items = [("Document Summarization", "Generate clear summaries\nfrom lengthy documents.", self.show_summarize),
                 ("Key Information", "Extract important facts\nand relevant details.", self.show_extract),
                 ("Ask AI", "Ask questions and explore\nyour document.", self.show_chat),
                 ("Compare Documents", "Discover similarities and\ndifferences between files.", self.show_compare)]
        for i, (title, text, command) in enumerate(items):
            grid.grid_columnconfigure(i, weight=1, uniform="card")
            card = self.create_card(grid)
            card.grid(row=0, column=i, sticky="nsew", padx=6)
            label(card, image=pic(f"card{i}.png", 58, 55), anchor="w", padx=18, pady=(12, 0))
            label(card, title, 15, bold=True, anchor="w", padx=18)
            label(card, text, 12, C["muted"], anchor="w", padx=18)
            ctk.CTkButton(card, text="Open Feature  →", height=36, corner_radius=18,
                          fg_color="#2B1650", hover_color=C["purple"], border_width=1,
                          border_color=C["purple_dark"], text_color="#FFFFFF",
                          command=command).pack(fill="x", padx=28, pady=12)

    def create_privacy_banner(self):
        box = self.create_card()
        box.pack(fill="x", pady=14)
        label(box, "🔒", 36, C["purple_light"], side="left", padx=28, pady=14)
        words = ctk.CTkFrame(box, fg_color="transparent")
        words.pack(side="left")
        label(words, "Your documents stay local.", 17, C["purple_light"], True, anchor="w")
        label(words, "RoninAI uses Ollama to process your documents locally "
              "instead of relying on cloud AI APIs.", 12, C["muted"], anchor="w")
        label(box, image=pic("mountain.png", 220, 79), side="right", padx=4, pady=2)

if __name__ == "__main__":
    NeonRonin().mainloop()
