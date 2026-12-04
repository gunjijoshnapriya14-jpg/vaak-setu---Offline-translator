"""
Vaak Setu – Offline Language Translator
Department: CSE – Data Science
Year/Sem/Branch: 3-1 (CSD) | College Mini Project

Main GUI Application using Python Tkinter & TTK.
Features:
- 100% Offline Translation (No APIs, No Internet, No Keys)
- Windows Indic Font Support (Telugu, Hindi, Tamil, Kannada)
- Modern Card Layout & Polished Controls
- Bidirectional Translation & Quick Language Swapping
- SQLite-Powered Translation History with Search & Reuse
- Detailed About & Architecture Section
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import Optional

from translator import OfflineTranslator
from database import HistoryDatabase


class VaakSetuApp:
    """
    Main GUI Window and Application Logic for Vaak Setu.
    """

    BG_MAIN = "#f8fafc"
    BG_CARD = "#ffffff"
    BG_HEADER = "#1e293b"
    TEXT_MAIN = "#0f172a"
    TEXT_MUTED = "#64748b"
    COLOR_PRIMARY = "#2563eb"
    COLOR_SUCCESS = "#16a34a"
    COLOR_ACCENT = "#0284c7"
    COLOR_DANGER = "#dc2626"
    BORDER_COLOR = "#cbd5e1"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Vaak Setu – Offline Language Translator")
        self.root.geometry("1020x720")
        self.root.minsize(880, 620)
        self.root.configure(bg=self.BG_MAIN)

        self.font_family = "Nirmala UI" if sys.platform.startswith("win") else "DejaVu Sans"
        self.font_header = (self.font_family, 18, "bold")
        self.font_sub = (self.font_family, 10)
        self.font_label = (self.font_family, 10, "bold")
        self.font_body = (self.font_family, 11)
        self.font_btn = (self.font_family, 10, "bold")
        self.font_status = (self.font_family, 9)

        try:
            self.translator = OfflineTranslator()
            self.db = HistoryDatabase()
        except Exception as e:
            messagebox.showerror(
                "Initialization Error",
                f"Failed to load translation engine or database:\n{str(e)}"
            )
            sys.exit(1)

        self.setup_styles()
        self.build_header()
        self.build_notebook()
        self.build_statusbar()

        self.root.bind("<Control-Return>", lambda e: self.perform_translation())
        self.refresh_history_table()

    def setup_styles(self) -> None:
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("TNotebook", background=self.BG_MAIN, borderwidth=0)
        self.style.configure(
            "TNotebook.Tab",
            font=(self.font_family, 10, "bold"),
            padding=[16, 8],
            background="#e2e8f0",
            foreground=self.TEXT_MAIN
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", self.BG_CARD)],
            foreground=[("selected", self.COLOR_PRIMARY)]
        )

        self.style.configure("TCombobox", font=(self.font_family, 10), padding=5)

        self.style.configure(
            "Treeview",
            font=(self.font_family, 10),
            rowheight=28,
            background=self.BG_CARD,
            fieldbackground=self.BG_CARD,
            foreground=self.TEXT_MAIN
        )
        self.style.configure(
            "Treeview.Heading",
            font=(self.font_family, 10, "bold"),
            background="#e2e8f0",
            foreground=self.TEXT_MAIN,
            padding=6
        )
        self.style.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", self.TEXT_MAIN)]
        )

    def build_header(self) -> None:
        header_frame = tk.Frame(self.root, bg=self.BG_HEADER, height=72)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)

        title_box = tk.Frame(header_frame, bg=self.BG_HEADER)
        title_box.pack(side="left", padx=20, pady=10)

        title_label = tk.Label(
            title_box,
            text="🌉 Vaak Setu  |  వాక్ సేతు  •  वाक् सेतु",
            font=self.font_header,
            bg=self.BG_HEADER,
            fg="#ffffff"
        )
        title_label.pack(anchor="w")

        sub_label = tk.Label(
            title_box,
            text="Offline Multilingual Translator • B.Tech CSE (Data Science) Mini Project",
            font=self.font_sub,
            bg=self.BG_HEADER,
            fg="#94a3b8"
        )
        sub_label.pack(anchor="w")

        right_box = tk.Frame(header_frame, bg=self.BG_HEADER)
        right_box.pack(side="right", padx=20, pady=12)

        offline_badge = tk.Label(
            right_box,
            text="● OFFLINE MODE ACTIVE",
            font=(self.font_family, 9, "bold"),
            bg="#064e3b",
            fg="#6ee7b7",
            padx=10,
            pady=4,
            relief="solid",
            bd=1
        )
        offline_badge.pack(side="left", padx=10)

        exit_btn = tk.Button(
            right_box,
            text="Exit",
            font=self.font_btn,
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#b91c1c",
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2",
            command=self.confirm_exit
        )
        exit_btn.pack(side="left")

    def build_notebook(self) -> None:
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=12)

        self.tab_translate = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.notebook.add(self.tab_translate, text="  🔄  Translator  ")
        self.setup_translator_tab()

        self.tab_history = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.notebook.add(self.tab_history, text="  📜  History  ")
        self.setup_history_tab()

        self.tab_about = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.notebook.add(self.tab_about, text="  ℹ️  About Project  ")
        self.setup_about_tab()

    def setup_translator_tab(self) -> None:
        parent = self.tab_translate

        top_bar = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid")
        top_bar.pack(fill="x", padx=10, pady=(10, 8), ipady=6)

        inner_bar = tk.Frame(top_bar, bg=self.BG_CARD)
        inner_bar.pack(fill="x", padx=15, pady=4)

        lbl_src = tk.Label(
            inner_bar,
            text="Source Language:",
            font=self.font_label,
            bg=self.BG_CARD,
            fg=self.TEXT_MAIN
        )
        lbl_src.grid(row=0, column=0, sticky="w", padx=(0, 6))

        languages = list(self.translator.SUPPORTED_LANGUAGES.keys())
        self.src_lang_var = tk.StringVar(value="English")
        self.src_combo = ttk.Combobox(
            inner_bar,
            textvariable=self.src_lang_var,
            values=languages,
            state="readonly",
            width=14
        )
        self.src_combo.grid(row=0, column=1, padx=(0, 10))

        swap_btn = tk.Button(
            inner_bar,
            text="⇄ Swap",
            font=self.font_btn,
            bg="#f1f5f9",
            fg=self.COLOR_ACCENT,
            activebackground="#e2e8f0",
            relief="groove",
            bd=1,
            padx=10,
            pady=2,
            cursor="hand2",
            command=self.swap_languages
        )
        swap_btn.grid(row=0, column=2, padx=10)

        lbl_tgt = tk.Label(
            inner_bar,
            text="Target Language:",
            font=self.font_label,
            bg=self.BG_CARD,
            fg=self.TEXT_MAIN
        )
        lbl_tgt.grid(row=0, column=3, sticky="w", padx=(10, 6))

        self.tgt_lang_var = tk.StringVar(value="Telugu")
        self.tgt_combo = ttk.Combobox(
            inner_bar,
            textvariable=self.tgt_lang_var,
            values=languages,
            state="readonly",
            width=14
        )
        self.tgt_combo.grid(row=0, column=4, padx=(0, 20))

        lbl_sample = tk.Label(
            inner_bar,
            text="Sample Phrase:",
            font=(self.font_family, 9, "italic"),
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED
        )
        lbl_sample.grid(row=0, column=5, sticky="w", padx=(10, 4))

        self.sample_phrases = [
            "Select sample phrase...",
            "Hello",
            "Good morning",
            "How are you?",
            "What is your name?",
            "Where is the hospital?",
            "Where is the railway station?",
            "Please help me",
            "I want water",
            "Thank you very much",
            "How much does this cost?",
            "Doctor",
            "Medicine",
            "Book",
            "Today"
        ]
        self.sample_var = tk.StringVar(value=self.sample_phrases[0])
        self.sample_combo = ttk.Combobox(
            inner_bar,
            textvariable=self.sample_var,
            values=self.sample_phrases,
            state="readonly",
            width=22
        )
        self.sample_combo.grid(row=0, column=6, padx=(0, 5))
        self.sample_combo.bind("<<ComboboxSelected>>", self.on_sample_selected)

        workspace = tk.Frame(parent, bg=self.BG_MAIN)
        workspace.pack(fill="both", expand=True, padx=10, pady=5)
        workspace.columnconfigure(0, weight=1)
        workspace.columnconfigure(1, weight=1)
        workspace.rowconfigure(0, weight=1)

        src_card = tk.Frame(workspace, bg=self.BG_CARD, bd=1, relief="solid")
        src_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        src_header = tk.Frame(src_card, bg="#f8fafc")
        src_header.pack(fill="x", padx=8, pady=6)

        src_title = tk.Label(
            src_header,
            text="Enter Text to Translate:",
            font=self.font_label,
            bg="#f8fafc",
            fg=self.TEXT_MAIN
        )
        src_title.pack(side="left")

        self.lbl_src_count = tk.Label(
            src_header,
            text="Chars: 0 | Words: 0",
            font=self.font_status,
            bg="#f8fafc",
            fg=self.TEXT_MUTED
        )
        self.lbl_src_count.pack(side="right")

        self.txt_source = scrolledtext.ScrolledText(
            src_card,
            wrap=tk.WORD,
            font=self.font_body,
            bd=0,
            padx=10,
            pady=10,
            height=10
        )
        self.txt_source.pack(fill="both", expand=True, padx=8, pady=(0, 6))
        self.txt_source.bind("<KeyRelease>", self.update_char_count)

        src_actions = tk.Frame(src_card, bg=self.BG_CARD)
        src_actions.pack(fill="x", padx=8, pady=6)

        btn_paste = tk.Button(
            src_actions,
            text="📋 Paste",
            font=(self.font_family, 9),
            bg="#f1f5f9",
            fg=self.TEXT_MAIN,
            relief="groove",
            bd=1,
            cursor="hand2",
            command=self.paste_to_source
        )
        btn_paste.pack(side="left", padx=(0, 6))

        btn_clear_src = tk.Button(
            src_actions,
            text="Clear",
            font=(self.font_family, 9),
            bg="#f1f5f9",
            fg=self.COLOR_DANGER,
            relief="groove",
            bd=1,
            cursor="hand2",
            command=self.clear_source
        )
        btn_clear_src.pack(side="left")

        tgt_card = tk.Frame(workspace, bg=self.BG_CARD, bd=1, relief="solid")
        tgt_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        tgt_header = tk.Frame(tgt_card, bg="#f8fafc")
        tgt_header.pack(fill="x", padx=8, pady=6)

        tgt_title = tk.Label(
            tgt_header,
            text="Translated Text (Offline):",
            font=self.font_label,
            bg="#f8fafc",
            fg=self.COLOR_PRIMARY
        )
        tgt_title.pack(side="left")

        self.lbl_match_badge = tk.Label(
            tgt_header,
            text="Ready",
            font=self.font_status,
            bg="#f1f5f9",
            fg=self.TEXT_MUTED,
            padx=6,
            pady=1
        )
        self.lbl_match_badge.pack(side="right")

        self.txt_target = scrolledtext.ScrolledText(
            tgt_card,
            wrap=tk.WORD,
            font=self.font_body,
            bd=0,
            padx=10,
            pady=10,
            height=10,
            bg="#fafafa"
        )
        self.txt_target.pack(fill="both", expand=True, padx=8, pady=(0, 6))

        tgt_actions = tk.Frame(tgt_card, bg=self.BG_CARD)
        tgt_actions.pack(fill="x", padx=8, pady=6)

        self.btn_copy = tk.Button(
            tgt_actions,
            text="📋 Copy Translation",
            font=self.font_btn,
            bg=self.COLOR_SUCCESS,
            fg="#ffffff",
            activebackground="#15803d",
            activeforeground="#ffffff",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self.copy_translation
        )
        self.btn_copy.pack(side="left")

        self.lbl_copy_msg = tk.Label(
            tgt_actions,
            text="",
            font=self.font_status,
            bg=self.BG_CARD,
            fg=self.COLOR_SUCCESS
        )
        self.lbl_copy_msg.pack(side="left", padx=8)

        action_bar = tk.Frame(parent, bg=self.BG_MAIN)
        action_bar.pack(fill="x", padx=10, pady=(8, 10))

        self.btn_translate = tk.Button(
            action_bar,
            text="⚡ Translate  (Ctrl + Enter)",
            font=(self.font_family, 11, "bold"),
            bg=self.COLOR_PRIMARY,
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            relief="flat",
            padx=20,
            pady=7,
            cursor="hand2",
            command=self.perform_translation
        )
        self.btn_translate.pack(side="left", padx=(0, 10))

        btn_clear_all = tk.Button(
            action_bar,
            text="🗑️ Clear All",
            font=self.font_btn,
            bg="#f1f5f9",
            fg=self.COLOR_DANGER,
            activebackground="#e2e8f0",
            relief="groove",
            bd=1,
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.clear_all
        )
        btn_clear_all.pack(side="left")

        note_lbl = tk.Label(
            action_bar,
            text="* 100% Offline: Processed locally using indexed multi-lingual dictionary.",
            font=self.font_status,
            bg=self.BG_MAIN,
            fg=self.TEXT_MUTED
        )
        note_lbl.pack(side="right", pady=4)

    def setup_history_tab(self) -> None:
        parent = self.tab_history

        ctrl_bar = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid")
        ctrl_bar.pack(fill="x", padx=10, pady=(10, 8), ipady=5)

        lbl_search = tk.Label(
            ctrl_bar,
            text="🔍 Search History:",
            font=self.font_label,
            bg=self.BG_CARD,
            fg=self.TEXT_MAIN
        )
        lbl_search.pack(side="left", padx=(15, 6))

        self.history_search_var = tk.StringVar()
        self.history_search_var.trace_add("write", self.on_search_history)
        ent_search = tk.Entry(
            ctrl_bar,
            textvariable=self.history_search_var,
            font=self.font_body,
            width=28,
            bd=1,
            relief="solid"
        )
        ent_search.pack(side="left", padx=(0, 10), ipady=2)

        btn_reuse = tk.Button(
            ctrl_bar,
            text="🔄 Reuse Selected",
            font=self.font_btn,
            bg="#e0f2fe",
            fg=self.COLOR_ACCENT,
            activebackground="#bae6fd",
            relief="groove",
            bd=1,
            padx=10,
            pady=2,
            cursor="hand2",
            command=self.reuse_selected_history
        )
        btn_reuse.pack(side="left", padx=5)

        btn_copy_hist = tk.Button(
            ctrl_bar,
            text="📋 Copy Output",
            font=self.font_btn,
            bg="#f1f5f9",
            fg=self.TEXT_MAIN,
            activebackground="#e2e8f0",
            relief="groove",
            bd=1,
            padx=10,
            pady=2,
            cursor="hand2",
            command=self.copy_selected_history
        )
        btn_copy_hist.pack(side="left", padx=5)

        btn_del_selected = tk.Button(
            ctrl_bar,
            text="Delete Item",
            font=(self.font_family, 9),
            bg="#f1f5f9",
            fg=self.COLOR_DANGER,
            activebackground="#fee2e2",
            relief="groove",
            bd=1,
            padx=8,
            pady=2,
            cursor="hand2",
            command=self.delete_selected_history
        )
        btn_del_selected.pack(side="left", padx=5)

        btn_clear_hist = tk.Button(
            ctrl_bar,
            text="⚠️ Clear All History",
            font=self.font_btn,
            bg="#fee2e2",
            fg=self.COLOR_DANGER,
            activebackground="#fecaca",
            relief="groove",
            bd=1,
            padx=10,
            pady=2,
            cursor="hand2",
            command=self.clear_all_history
        )
        btn_clear_hist.pack(side="right", padx=15)

        table_frame = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid")
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        columns = ("id", "timestamp", "source_lang", "target_lang", "source_text", "translated_text", "method")
        self.tree_history = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.tree_history.heading("id", text="ID")
        self.tree_history.heading("timestamp", text="Date & Time")
        self.tree_history.heading("source_lang", text="From")
        self.tree_history.heading("target_lang", text="To")
        self.tree_history.heading("source_text", text="Source Text")
        self.tree_history.heading("translated_text", text="Translated Text")
        self.tree_history.heading("method", text="Type")

        self.tree_history.column("id", width=45, anchor="center")
        self.tree_history.column("timestamp", width=135, anchor="center")
        self.tree_history.column("source_lang", width=80, anchor="center")
        self.tree_history.column("target_lang", width=80, anchor="center")
        self.tree_history.column("source_text", width=260, anchor="w")
        self.tree_history.column("translated_text", width=280, anchor="w")
        self.tree_history.column("method", width=80, anchor="center")

        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_history.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree_history.xview)
        self.tree_history.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.tree_history.pack(side="top", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        self.tree_history.bind("<Double-1>", lambda e: self.reuse_selected_history())

    def setup_about_tab(self) -> None:
        parent = self.tab_about

        container = tk.Frame(parent, bg=self.BG_MAIN)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        card = tk.Frame(container, bg=self.BG_CARD, bd=1, relief="solid")
        card.pack(fill="both", expand=True, padx=10, pady=5)

        about_text = scrolledtext.ScrolledText(
            card,
            wrap=tk.WORD,
            font=self.font_body,
            bd=0,
            padx=20,
            pady=15
        )
        about_text.pack(fill="both", expand=True)

        content = """
======================================================================
🎓 COLLEGE MINI PROJECT DETAILS
======================================================================
Project Title       : Vaak Setu – Offline Language Translator
Department          : Computer Science and Engineering – Data Science (CSE - DS)
Academic Year/Sem   : 3rd Year / 1st Semester (3-1 CSD)
Operating System    : Microsoft Windows (VS Code Compatible)
Execution Mode      : 100% Standalone Offline Desktop Application

----------------------------------------------------------------------
📌 1. PROBLEM STATEMENT
----------------------------------------------------------------------
In an increasingly connected world, language barriers continue to divide people,
particularly in regions with unstable or absent internet connectivity. Online
translation tools (e.g., Google Translate, cloud APIs) fail during field operations,
emergencies, travel in remote areas, or privacy-sensitive scenarios.

Vaak Setu ("Bridge of Speech") addresses this critical problem by providing an
offline, reliable, zero-latency translation system between English and prominent
Indian languages without relying on external web APIs, cloud dependencies, or internet.

----------------------------------------------------------------------
🎯 2. PROJECT OBJECTIVES
----------------------------------------------------------------------
1. Build a robust offline multilingual translation engine.
2. Enable seamless two-way translation across:
   • English
   • Telugu (తెలుగు)
   • Hindi (हिन्दी)
   • Tamil (தமிழ்)
   • Kannada (ಕನ್ನಡ)
3. Maintain zero dependency on external network requests or paid APIs.
4. Provide a persistent translation audit trail using embedded SQLite.
5. Create a clean, responsive, beginner-friendly desktop interface using Tkinter.

----------------------------------------------------------------------
⚙️ 3. SYSTEM ARCHITECTURE & DATA SCIENCE WORKFLOW
----------------------------------------------------------------------
[User Input Text] 
       │
       ▼
[Text Preprocessing & Normalization]
   • Unicode NFC Normalization (handles Indian complex scripts)
   • Lowercasing & Punctuation Extraction
       │
       ▼
[Multi-Tiered Translation Pipeline]
   ┌─────────────────────────────────────────────────────────┐
   │ Tier 1: Full-Sentence Exact Phrase Lookup               │
   │         Matches high-frequency questions, greetings,    │
   │         and emergency phrases in O(1) time.             │
   ├─────────────────────────────────────────────────────────┤
   │ Tier 2: Greedy Multi-Word Chunking (N-grams)            │
   │         Scans for 3-word and 2-word idioms/phrases.     │
   ├─────────────────────────────────────────────────────────┤
   │ Tier 3: Tokenized Word-Level Vocabulary Matching        │
   │         Translates core nouns, verbs, and essentials.   │
   │         Preserves punctuation and numbers accurately.   │
   └─────────────────────────────────────────────────────────┘
       │
       ▼
[Output Generator & SQLite Audit Logger]
   • Formats target Indic glyphs using Windows Nirmala UI fonts
   • Stores (Timestamp, Source, Target, Query, Result) into SQLite

----------------------------------------------------------------------
🚀 4. KEY ADVANTAGES
----------------------------------------------------------------------
• Privacy Preserving: No user text is ever transmitted outside the computer.
• Zero Latency: Immediate local in-memory lookup.
• Cost Free: Does not require paid Google Cloud or OpenAI API keys.
• Persistent History: Stores previous translations for subsequent reference.
• Robust Unicode: Perfectly renders Telugu, Hindi, Tamil, and Kannada scripts.
======================================================================
"""
        about_text.insert(tk.END, content.strip())
        about_text.configure(state="disabled")

    def build_statusbar(self) -> None:
        self.status_bar = tk.Frame(self.root, bg="#e2e8f0", height=24)
        self.status_bar.pack(fill="x", side="bottom")

        stats = self.translator.get_stats()
        status_text = (
            f" 🟢 System Ready  |  "
            f"Phrases: {stats['phrases_count']}  |  "
            f"Vocabulary: {stats['vocabulary_count']} Words  |  "
            f"Languages: {stats['languages_count']}  |  "
            f"Offline Storage: SQLite Active"
        )

        self.lbl_status = tk.Label(
            self.status_bar,
            text=status_text,
            font=self.font_status,
            bg="#e2e8f0",
            fg=self.TEXT_MAIN
        )
        self.lbl_status.pack(side="left", padx=10)

        author_label = tk.Label(
            self.status_bar,
            text="CSE-DS Mini Project 3-1 ",
            font=self.font_status,
            bg="#e2e8f0",
            fg=self.TEXT_MUTED
        )
        author_label.pack(side="right", padx=10)

    def perform_translation(self) -> None:
        source_text = self.txt_source.get("1.0", tk.END).strip()
        source_lang = self.src_lang_var.get()
        target_lang = self.tgt_lang_var.get()

        if not source_text:
            messagebox.showwarning("Input Required", "Please enter or paste text to translate.")
            self.txt_source.focus_set()
            return

        try:
            result = self.translator.translate(source_text, source_lang, target_lang)
            translated = result["translated_text"]

            self.txt_target.delete("1.0", tk.END)
            self.txt_target.insert(tk.END, translated)

            method = result.get("method", "offline")
            ratio = result.get("match_ratio", 0.0)
            if method == "exact_phrase":
                self.lbl_match_badge.config(
                    text=f"✓ Exact Phrase ({ratio:.0f}%)",
                    bg="#dcfce7",
                    fg="#15803d"
                )
            elif method == "identity":
                self.lbl_match_badge.config(
                    text="Same Language",
                    bg="#f1f5f9",
                    fg=self.TEXT_MUTED
                )
            else:
                self.lbl_match_badge.config(
                    text=f"✓ Token Match ({ratio:.0f}%)",
                    bg="#e0f2fe",
                    fg="#0369a1"
                )

            self.db.add_history(
                source_lang=source_lang,
                target_lang=target_lang,
                source_text=source_text,
                translated_text=translated,
                method=method
            )

            self.refresh_history_table()
            self.lbl_copy_msg.config(text="")

        except Exception as e:
            messagebox.showerror("Translation Error", f"An unexpected error occurred:\n{str(e)}")

    def swap_languages(self) -> None:
        src = self.src_lang_var.get()
        tgt = self.tgt_lang_var.get()

        self.src_lang_var.set(tgt)
        self.tgt_lang_var.set(src)

        src_text = self.txt_source.get("1.0", tk.END).strip()
        tgt_text = self.txt_target.get("1.0", tk.END).strip()

        if tgt_text:
            self.txt_source.delete("1.0", tk.END)
            self.txt_source.insert(tk.END, tgt_text)
            self.txt_target.delete("1.0", tk.END)
            self.txt_target.insert(tk.END, src_text)
            self.update_char_count()

    def on_sample_selected(self, event=None) -> None:
        selection = self.sample_var.get()
        if selection and selection != self.sample_phrases[0]:
            self.txt_source.delete("1.0", tk.END)
            self.txt_source.insert(tk.END, selection)
            self.src_lang_var.set("English")
            self.update_char_count()
            self.perform_translation()

    def update_char_count(self, event=None) -> None:
        text = self.txt_source.get("1.0", tk.END).strip()
        chars = len(text)
        words = len(text.split()) if text else 0
        self.lbl_src_count.config(text=f"Chars: {chars} | Words: {words}")

    def copy_translation(self) -> None:
        translated = self.txt_target.get("1.0", tk.END).strip()
        if not translated:
            messagebox.showinfo("Nothing to Copy", "No translation output available to copy.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(translated)
        self.root.update()

        self.lbl_copy_msg.config(text="✓ Copied to clipboard!")
        self.root.after(2500, lambda: self.lbl_copy_msg.config(text=""))

    def paste_to_source(self) -> None:
        try:
            content = self.root.clipboard_get()
            self.txt_source.insert(tk.INSERT, content)
            self.update_char_count()
        except Exception:
            messagebox.showinfo("Clipboard", "Clipboard is empty or contains non-text content.")

    def clear_source(self) -> None:
        self.txt_source.delete("1.0", tk.END)
        self.update_char_count()

    def clear_all(self) -> None:
        self.txt_source.delete("1.0", tk.END)
        self.txt_target.delete("1.0", tk.END)
        self.lbl_match_badge.config(text="Ready", bg="#f1f5f9", fg=self.TEXT_MUTED)
        self.lbl_copy_msg.config(text="")
        self.update_char_count()

    def refresh_history_table(self, records=None) -> None:
        for item in self.tree_history.get_children():
            self.tree_history.delete(item)

        if records is None:
            records = self.db.get_history(limit=100)

        for r in records:
            self.tree_history.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["timestamp"],
                    r["source_lang"],
                    r["target_lang"],
                    r["source_text"],
                    r["translated_text"],
                    r["method"]
                )
            )

    def on_search_history(self, *args) -> None:
        query = self.history_search_var.get().strip()
        if query:
            filtered = self.db.search_history(query)
            self.refresh_history_table(filtered)
        else:
            self.refresh_history_table()

    def get_selected_history_item(self) -> Optional[tuple]:
        selected = self.tree_history.selection()
        if not selected:
            messagebox.showinfo("Select Record", "Please select a record from the history table.")
            return None
        return self.tree_history.item(selected[0], "values")

    def reuse_selected_history(self) -> None:
        item = self.get_selected_history_item()
        if not item:
            return

        _, _, src_lang, tgt_lang, src_text, tgt_text, _ = item

        self.notebook.select(self.tab_translate)

        self.src_lang_var.set(src_lang)
        self.tgt_lang_var.set(tgt_lang)

        self.txt_source.delete("1.0", tk.END)
        self.txt_source.insert(tk.END, src_text)

        self.txt_target.delete("1.0", tk.END)
        self.txt_target.insert(tk.END, tgt_text)

        self.update_char_count()

    def copy_selected_history(self) -> None:
        item = self.get_selected_history_item()
        if not item:
            return
        tgt_text = item[5]
        self.root.clipboard_clear()
        self.root.clipboard_append(tgt_text)
        self.root.update()
        messagebox.showinfo("Copied", f"Copied translation to clipboard:\n\n{tgt_text}")

    def delete_selected_history(self) -> None:
        item = self.get_selected_history_item()
        if not item:
            return
        rec_id = int(item[0])
        confirm = messagebox.askyesno("Confirm Delete", f"Delete history record #{rec_id}?")
        if confirm:
            self.db.delete_record(rec_id)
            self.refresh_history_table()

    def clear_all_history(self) -> None:
        confirm = messagebox.askyesno(
            "Clear History",
            "Are you sure you want to permanently clear all translation history?"
        )
        if confirm:
            self.db.clear_history()
            self.refresh_history_table()
            messagebox.showinfo("History Cleared", "All translation history has been deleted.")

    def confirm_exit(self) -> None:
        if messagebox.askokcancel("Exit Vaak Setu", "Do you want to exit Vaak Setu?"):
            self.root.destroy()


def main():
    root = tk.Tk()
    app = VaakSetuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()