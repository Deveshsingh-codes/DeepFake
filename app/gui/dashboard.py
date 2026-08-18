from __future__ import annotations

import tkinter as tk
from pathlib import Path
from threading import Event, Thread
from tkinter import filedialog, messagebox, ttk

from app.analysis.document_analyzer import analyze_document
from app.analysis.image_analyzer import analyze_image
from app.analysis.video_analyzer import analyze_video
from app.models.model_manager import ModelManager
from app.gui.widgets import COLORS, FONT, badge, card, clear_children, label, make_button, risk_tone, section_header


class Dashboard:
    def __init__(self, app):
        self.app = app
        self.frame = app.content
        self.selected_path: Path | None = None
        self.selected_kind = "image"
        self.cancel_event = Event()
        self.render()

    def render(self):
        clear_children(self.frame)
        self.frame.columnconfigure(0, weight=1)
        self.frame.rowconfigure(3, weight=1)

        self._render_heading()
        self._render_metrics()
        self._render_workspace()
        self._render_recent()

    def _render_heading(self):
        top = tk.Frame(self.frame, bg=COLORS["canvas"])
        top.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        top.columnconfigure(0, weight=1)
        label(top, "OPERATIONS CENTER", "eyebrow", bg=COLORS["canvas"]).grid(row=0, column=0, sticky="w")
        label(top, "Digital media & document forensics", "title", bg=COLORS["canvas"]).grid(row=1, column=0, sticky="w", pady=(4, 0))
        label(top, "Run local, explainable screening across images, video, and document-like files.", "body", bg=COLORS["canvas"]).grid(row=2, column=0, sticky="w", pady=(5, 0))
        badge(top, "Local processing", "good").grid(row=1, column=1, rowspan=2, sticky="e")

    def _render_metrics(self):
        rows = self.app.database.list()
        latest = rows[0] if rows else None
        model = ModelManager(self.app.settings.model_directory).status()
        metrics = tk.Frame(self.frame, bg=COLORS["canvas"])
        metrics.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        for column in range(4):
            metrics.columnconfigure(column, weight=1, uniform="metric")
        self._metric(metrics, 0, "FILES ANALYZED", str(len(rows)), "Local history", "info")
        risk = f"{latest[6]}/100" if latest and latest[6] is not None else "--"
        self._metric(metrics, 1, "CURRENT RISK", risk, latest[5] if latest else "Awaiting analysis", risk_tone(latest[5]) if latest else "neutral")
        model_tone = "good" if model["status"] == "available" else "warn" if model["status"] == "unavailable" else "bad"
        self._metric(metrics, 2, "AI MODEL", "READY" if model["status"] == "available" else "OFFLINE", model["detail"], model_tone)
        self._metric(metrics, 3, "ASSESSMENT", latest[5] if latest else "NO RESULT", latest[1][:10] if latest else "Select a file to begin", risk_tone(latest[5]) if latest else "neutral")

    def _metric(self, parent, column, eyebrow, value, detail, tone):
        tile = card(parent, padding=14)
        tile.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 6, 6 if column < 3 else 0))
        label(tile, eyebrow, "eyebrow", bg=COLORS["surface"]).pack(anchor="w")
        value_label = label(tile, value, "metric", bg=COLORS["surface"])
        value_label.pack(anchor="w", pady=(8, 2))
        label(tile, detail, "small", bg=COLORS["surface"]).pack(anchor="w")
        badge(tile, tone.upper(), tone).pack(anchor="w", pady=(10, 0))

    def _render_workspace(self):
        workspace = tk.Frame(self.frame, bg=COLORS["canvas"])
        workspace.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        workspace.columnconfigure(0, weight=3)
        workspace.columnconfigure(1, weight=2)

        upload = card(workspace, padding=20)
        upload.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        upload.columnconfigure(0, weight=1)
        section_header(upload, "NEW ANALYSIS", "Select evidence", "Files remain on this device and are never uploaded.").grid(row=0, column=0, columnspan=2, sticky="w")
        actions = tk.Frame(upload, bg=COLORS["surface"])
        actions.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(16, 12))
        for index, (text, kind) in enumerate((("Image", "image"), ("Video", "video"), ("Document", "document"))):
            make_button(actions, text, lambda selected=kind: self.choose(selected), "ghost").pack(side="left", padx=(0, 7))
        self.file_summary = tk.Frame(upload, bg=COLORS["surface_alt"], padx=14, pady=14, highlightbackground=COLORS["border"], highlightthickness=1)
        self.file_summary.grid(row=2, column=0, columnspan=2, sticky="ew")
        self.file_summary.columnconfigure(0, weight=1)
        self._render_file_summary()
        controls = tk.Frame(upload, bg=COLORS["surface"])
        controls.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        self.analyze_button = make_button(controls, "Analyze selected file", self.start_analysis, "primary")
        self.analyze_button.pack(side="left")
        make_button(controls, "Clear", self.clear_selection, "ghost").pack(side="left", padx=(9, 0))
        self.progress = ttk.Progressbar(upload, mode="determinate", maximum=100, style="TLProgress.Horizontal.TProgressbar")
        self.progress.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(14, 3))
        self.progress_label = label(upload, "Ready for a local analysis", "small", bg=COLORS["surface"])
        self.progress_label.grid(row=5, column=0, sticky="w")
        self.cancel_button = make_button(upload, "Cancel", self.cancel, "ghost")
        self.cancel_button.grid(row=5, column=1, sticky="e")
        self.cancel_button.state(["disabled"])

        guidance = card(workspace, padding=20)
        guidance.grid(row=0, column=1, sticky="nsew")
        section_header(guidance, "SCREENING SCOPE", "What TruthLens checks", "Evidence is combined without claiming certainty.").pack(anchor="w")
        for title, detail in (("Visual integrity", "Noise, detail, compression, and image properties"), ("AI detector", "Local ONNX inference when the verified model is available"), ("Document consistency", "OCR, metadata, layout, and visual consistency checks"), ("Explainable output", "Signals, limitations, and a heuristic risk level")):
            row = tk.Frame(guidance, bg=COLORS["surface"])
            row.pack(fill="x", pady=(15, 0))
            tk.Frame(row, bg=COLORS["cyan"], width=3, height=31).pack(side="left", fill="y", padx=(0, 10))
            label(row, title, "heading", bg=COLORS["surface"]).pack(anchor="w")
            label(row, detail, "small", bg=COLORS["surface"], wraplength=260, justify="left").pack(anchor="w", pady=(2, 0))

    def _render_file_summary(self):
        clear_children(self.file_summary)
        if self.selected_path is None:
            label(self.file_summary, "No evidence selected", "heading", bg=COLORS["surface_alt"]).grid(row=0, column=0, sticky="w")
            label(self.file_summary, "Choose an image, video, or document to begin.", "small", bg=COLORS["surface_alt"]).grid(row=1, column=0, sticky="w", pady=(4, 0))
            badge(self.file_summary, "Awaiting file", "neutral").grid(row=0, column=1, rowspan=2, sticky="e")
            return
        path = self.selected_path
        label(self.file_summary, path.name, "heading", bg=COLORS["surface_alt"], wraplength=430, justify="left").grid(row=0, column=0, sticky="w")
        label(self.file_summary, f"{self.selected_kind.upper()}  |  {self._file_size(path)}  |  {path.suffix.upper().lstrip('.')}", "small", bg=COLORS["surface_alt"]).grid(row=1, column=0, sticky="w", pady=(4, 0))
        badge(self.file_summary, "Selected", "info").grid(row=0, column=1, rowspan=2, sticky="e")

    @staticmethod
    def _file_size(path: Path) -> str:
        size = path.stat().st_size
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024 or unit == "GB":
                return f"{size:.1f} {unit}" if unit != "B" else f"{size} B"
            size /= 1024
        return "0 B"

    def _render_recent(self):
        recent = card(self.frame, padding=18)
        recent.grid(row=3, column=0, sticky="nsew")
        recent.columnconfigure(0, weight=1)
        header = tk.Frame(recent, bg=COLORS["surface"])
        header.grid(row=0, column=0, sticky="ew", pady=(0, 11))
        label(header, "RECENT ACTIVITY", "eyebrow", bg=COLORS["surface"]).pack(anchor="w")
        label(header, "Analysis history", "heading", bg=COLORS["surface"]).pack(side="left", pady=(3, 0))
        make_button(header, "View all", self.app.show_history, "ghost").pack(side="right")
        columns = ("TYPE", "ASSESSMENT", "RISK", "MODEL", "DATE")
        row = tk.Frame(recent, bg=COLORS["surface_alt"], padx=10, pady=8)
        row.grid(row=1, column=0, sticky="ew")
        for index, title in enumerate(columns):
            row.columnconfigure(index, weight=1)
            label(row, title, "small", bg=COLORS["surface_alt"]).grid(row=0, column=index, sticky="w")
        rows = self.app.database.list()[:6]
        if not rows:
            label(recent, "No analyses yet. Your completed screenings will appear here.", "body", bg=COLORS["surface"]).grid(row=2, column=0, sticky="w", pady=18)
            return
        for index, item in enumerate(rows, start=2):
            line = tk.Frame(recent, bg=COLORS["surface"])
            line.grid(row=index, column=0, sticky="ew", pady=(7, 0))
            for column in range(5):
                line.columnconfigure(column, weight=1)
            label(line, item[3].upper(), "small", bg=COLORS["surface"]).grid(row=0, column=0, sticky="w")
            badge(line, item[5], risk_tone(item[5])).grid(row=0, column=1, sticky="w")
            label(line, f"{item[6] if item[6] is not None else '--'}/100", "body", bg=COLORS["surface"]).grid(row=0, column=2, sticky="w")
            model_tone = "good" if "available" in item[7].lower() else "warn"
            badge(line, "AI ready" if model_tone == "good" else "Unavailable", model_tone).grid(row=0, column=3, sticky="w")
            label(line, item[1][:10], "small", bg=COLORS["surface"]).grid(row=0, column=4, sticky="w")

    def choose(self, kind):
        if kind == "video":
            extensions = "*.mp4 *.mov *.avi *.mkv *.webm"
        elif kind == "document":
            extensions = "*.pdf *.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff"
        else:
            extensions = "*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff"
        path = filedialog.askopenfilename(filetypes=[("Supported files", extensions), ("All files", "*")])
        if path:
            self.selected_path = Path(path)
            self.selected_kind = kind
            self._render_file_summary()
            self.app.set_status("Evidence selected. Ready to analyze.")

    def clear_selection(self):
        self.selected_path = None
        self._render_file_summary()
        self.progress.configure(value=0)
        self.progress_label.configure(text="Ready for a local analysis")
        self.app.set_status("Ready")

    def start_analysis(self):
        if self.selected_path is None:
            messagebox.showinfo("Select evidence", "Choose an image, video, or document first.")
            return
        self.cancel_event = Event()
        self.analyze_button.state(["disabled"])
        self.cancel_button.state(["!disabled"])
        self.progress.configure(value=0)
        self.progress_label.configure(text="Preparing local analysis...")
        self.app.set_status("Analyzing locally...")
        self.run(self.selected_path, self.selected_kind)

    def run(self, path, kind):
        Thread(target=self._worker, args=(path, kind), daemon=True).start()

    def cancel(self):
        self.cancel_event.set()
        self.app.set_status("Cancellation requested...")
        self.progress_label.configure(text="Cancellation requested...")

    def _worker(self, path, kind):
        try:
            if kind == "image":
                result = analyze_image(path, self.app.settings.model_directory)
            elif kind == "video":
                result = analyze_video(path, self.app.settings.model_directory, self.app.settings.frame_sampling_rate, self.app.settings.max_video_frames, self.progress_update, self.cancel_event)
            else:
                result = analyze_document(path, self.app.settings.model_directory)
            self.app.after(0, lambda: self._complete(result))
        except (OSError, ValueError, RuntimeError) as error:
            self.app.after(0, lambda: self._failed(str(error)))

    def _complete(self, result):
        self.analyze_button.state(["!disabled"])
        self.cancel_button.state(["disabled"])
        self.progress.configure(value=100)
        self.progress_label.configure(text="Analysis complete")
        if self.app.settings.history_enabled:
            self.app.database.save(result)
        self.app.show_result(result)

    def _failed(self, message):
        self.analyze_button.state(["!disabled"])
        self.cancel_button.state(["disabled"])
        self.progress_label.configure(text="Analysis stopped")
        messagebox.showerror("Analysis failed", message)
        self.app.set_status("Ready")

    def progress_update(self, value, completed, total):
        self.app.after(0, lambda: self.progress.configure(value=value))
        self.app.after(0, lambda: self.progress_label.configure(text=f"Analyzing frame {completed} of {total}..."))
        self.app.after(0, lambda: self.app.set_status(f"Analyzing frame {completed}/{total}..."))
