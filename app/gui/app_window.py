from __future__ import annotations

import json
import tkinter as tk
from tkinter import filedialog, messagebox

from app.analysis.result import AnalysisResult
from app.config import load_settings, save_settings
from app.database.database import Database
from app.gui.dashboard import Dashboard
from app.gui.widgets import COLORS, FONT, badge, card, clear_children, configure_styles, label, make_button, risk_tone, section_header
from app.reports.csv_report import export_csv
from app.reports.excel_report import export_excel
from app.reports.json_report import export_json
from app.reports.pdf_report import export_pdf


class TruthLensApp(tk.Tk):
    def __init__(self, database: Database):
        super().__init__()
        configure_styles(self)
        self.database = database
        self.settings = load_settings()
        self.title("TruthLens AI | Deepfake Detection & Document Forensics")
        self.geometry("1280x800")
        self.minsize(980, 680)
        self.configure(bg=COLORS["canvas"])
        self._build_shell()
        self.show_dashboard()

    def _build_shell(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.sidebar = tk.Frame(self, bg=COLORS["sidebar"], width=245)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.content = tk.Frame(self, bg=COLORS["canvas"], padx=30, pady=28)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

        brand = tk.Frame(self.sidebar, bg=COLORS["sidebar"], padx=22, pady=25)
        brand.pack(fill="x")
        emblem = tk.Frame(brand, bg=COLORS["cyan"], width=38, height=38)
        emblem.pack(side="left")
        emblem.pack_propagate(False)
        tk.Label(emblem, text="TL", font=(FONT, 11, "bold"), fg="#07131f", bg=COLORS["cyan"]).pack(expand=True)
        brand_text = tk.Frame(brand, bg=COLORS["sidebar"])
        brand_text.pack(side="left", padx=(11, 0))
        label(brand_text, "TruthLens AI", "heading", bg=COLORS["sidebar"]).pack(anchor="w")
        label(brand_text, "FORENSIC SCREENING", "small", bg=COLORS["sidebar"]).pack(anchor="w", pady=(3, 0))
        tk.Frame(self.sidebar, bg=COLORS["border"], height=1).pack(fill="x", padx=22, pady=(0, 22))
        label(self.sidebar, "WORKSPACE", "eyebrow", bg=COLORS["sidebar"]).pack(anchor="w", padx=22, pady=(0, 8))
        self.nav_buttons = {}
        for text, callback in (("Dashboard", self.show_dashboard), ("Analysis history", self.show_history), ("Settings", self.show_settings), ("About / privacy", self.show_about)):
            button = make_button(self.sidebar, f"  {text}", callback, "nav")
            button.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[text] = button
        bottom = tk.Frame(self.sidebar, bg=COLORS["sidebar"], padx=22, pady=22)
        bottom.pack(side="bottom", fill="x")
        tk.Frame(bottom, bg=COLORS["border"], height=1).pack(fill="x", pady=(0, 15))
        badge(bottom, "Local only", "good").pack(anchor="w")
        label(bottom, "Files stay on this device.\nNo cloud upload is used.", "small", bg=COLORS["sidebar"], justify="left").pack(anchor="w", pady=(9, 0))
        self.status = tk.StringVar(value="Ready")
        status_bar = tk.Frame(self, bg=COLORS["surface_alt"], padx=14, pady=7)
        status_bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        tk.Frame(status_bar, bg=COLORS["green"], width=7, height=7).pack(side="left", padx=(0, 8))
        tk.Label(status_bar, textvariable=self.status, font=(FONT, 9), fg=COLORS["muted"], bg=COLORS["surface_alt"]).pack(side="left")
        tk.Label(status_bar, text="Forensic screening only - not legal or official verification.", font=(FONT, 9), fg=COLORS["faint"], bg=COLORS["surface_alt"]).pack(side="right")

    def _activate(self, name):
        for key, button in self.nav_buttons.items():
            button.configure(style="TLNav.TButton")
        if name in self.nav_buttons:
            self.nav_buttons[name].configure(style="TLNav.TButton")

    def set_status(self, text):
        self.status.set(text)

    def show_dashboard(self):
        self._activate("Dashboard")
        Dashboard(self)
        self.set_status("Ready")

    def show_result(self, result: AnalysisResult):
        clear_children(self.content)
        self.content.columnconfigure(0, weight=3)
        self.content.columnconfigure(1, weight=2)
        self.content.rowconfigure(0, weight=0)
        self.content.rowconfigure(1, weight=0)
        self.content.rowconfigure(2, weight=1)
        top = tk.Frame(self.content, bg=COLORS["canvas"])
        top.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        label(top, "ANALYSIS COMPLETE", "eyebrow", bg=COLORS["canvas"]).pack(anchor="w")
        label(top, "Forensic screening result", "title", bg=COLORS["canvas"]).pack(anchor="w", pady=(4, 0))
        label(top, f"{result.file_type.upper()}  /  {result.file_hash[:16]}...", "small", bg=COLORS["canvas"]).pack(anchor="w", pady=(4, 0))

        assessment_card = card(self.content, padding=22)
        assessment_card.grid(row=1, column=0, sticky="nsew", padx=(0, 9), pady=(0, 18))
        tone = risk_tone(result.assessment)
        badge(assessment_card, result.assessment, tone).pack(anchor="w")
        label(assessment_card, result.assessment, "title", bg=COLORS["surface"]).pack(anchor="w", pady=(13, 2))
        label(assessment_card, "Overall assessment", "body", bg=COLORS["surface"]).pack(anchor="w")
        risk_line = tk.Frame(assessment_card, bg=COLORS["surface"])
        risk_line.pack(fill="x", pady=(18, 0))
        score = result.risk_score if result.risk_score is not None else "--"
        label(risk_line, f"{score}/100", "metric", bg=COLORS["surface"]).pack(side="left")
        badge(risk_line, result.risk_level, tone).pack(side="left", padx=(14, 0), pady=(8, 0))
        label(assessment_card, "Heuristic risk level - not a probability of fraud.", "small", bg=COLORS["surface"]).pack(anchor="w", pady=(5, 0))

        model_card = card(self.content, padding=22)
        model_card.grid(row=1, column=1, sticky="nsew", pady=(0, 18))
        label(model_card, "AI MODEL", "eyebrow", bg=COLORS["surface"]).pack(anchor="w")
        model_row = tk.Frame(model_card, bg=COLORS["surface"])
        model_row.pack(fill="x", pady=(10, 0))
        model_available = "available" in result.model_status.lower()
        badge(model_row, "Online" if model_available else "Unavailable", "good" if model_available else "warn").pack(side="left")
        label(model_row, result.model_status, "small", bg=COLORS["surface"], wraplength=260, justify="left").pack(side="left", padx=(10, 0))
        model_score = result.evidence.get("model_score")
        score_text = f"{model_score * 100:.3f}%" if isinstance(model_score, (int, float)) else "Unavailable"
        label(model_card, score_text, "metric", bg=COLORS["surface"]).pack(anchor="w", pady=(15, 0))
        label(model_card, "Fake-class score", "body", bg=COLORS["surface"]).pack(anchor="w")
        label(model_card, "Actual inference value is preserved in exported reports.", "small", bg=COLORS["surface"], wraplength=300, justify="left").pack(anchor="w", pady=(6, 0))

        details = tk.Frame(self.content, bg=COLORS["canvas"])
        details.grid(row=2, column=0, columnspan=2, sticky="nsew")
        details.columnconfigure(0, weight=1)
        details.columnconfigure(1, weight=1)
        details.rowconfigure(0, weight=1)
        evidence_card = card(details, padding=18)
        evidence_card.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
        label(evidence_card, "FORENSIC EVIDENCE", "eyebrow", bg=COLORS["surface"]).pack(anchor="w")
        label(evidence_card, "Signals and evidence", "heading", bg=COLORS["surface"]).pack(anchor="w", pady=(3, 12))
        if result.signals:
            for signal in result.signals:
                row = tk.Frame(evidence_card, bg=COLORS["surface_alt"], padx=10, pady=8)
                row.pack(fill="x", pady=3)
                tk.Frame(row, bg=COLORS["amber"], width=3).pack(side="left", fill="y", padx=(0, 8))
                label(row, signal, "body", bg=COLORS["surface_alt"], wraplength=380, justify="left").pack(anchor="w")
        else:
            label(evidence_card, "No elevated signals detected.", "body", bg=COLORS["surface"]).pack(anchor="w", pady=8)
        facts = {key: value for key, value in result.evidence.items() if key not in {"ocr", "timeline", "metadata", "forensics", "document_forensics"}}
        for key, value in facts.items():
            self._fact_row(evidence_card, key.replace("_", " ").title(), value)

        right = tk.Frame(details, bg=COLORS["canvas"])
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.rowconfigure(2, weight=1)
        report_card = card(right, padding=18)
        report_card.grid(row=0, column=0, sticky="ew", pady=(0, 9))
        label(report_card, "REPORT ACTIONS", "eyebrow", bg=COLORS["surface"]).pack(anchor="w")
        label(report_card, "Export this result", "heading", bg=COLORS["surface"]).pack(anchor="w", pady=(3, 11))
        report_buttons = tk.Frame(report_card, bg=COLORS["surface"])
        report_buttons.pack(anchor="w")
        for text, kind in (("PDF", "pdf"), ("JSON", "json"), ("CSV", "csv"), ("Excel", "xlsx")):
            make_button(report_buttons, text, lambda selected=kind: self.export_result(result, selected), "ghost").pack(side="left", padx=(0, 6))
        ocr = result.evidence.get("ocr")
        doc_forensics = result.evidence.get("document_forensics")
        if ocr or doc_forensics:
            document_card = card(right, padding=18)
            document_card.grid(row=1, column=0, sticky="nsew", pady=(0, 9))
            label(document_card, "DOCUMENT / OCR", "eyebrow", bg=COLORS["surface"]).pack(anchor="w")
            label(document_card, "Consistency review", "heading", bg=COLORS["surface"]).pack(anchor="w", pady=(3, 8))
            if ocr:
                ocr_status = "OCR available" if ocr.get("available") else "OCR component unavailable"
                badge(document_card, ocr_status, "good" if ocr.get("available") else "warn").pack(anchor="w")
                if ocr.get("text"):
                    label(document_card, ocr["text"][:500], "small", bg=COLORS["surface"], justify="left", anchor="w", wraplength=420).pack(fill="x", pady=(9, 0))
            if doc_forensics:
                self._fact_row(document_card, "Document checks", doc_forensics.get("checks", []))
                self._fact_row(document_card, "Edge density", doc_forensics.get("edge_density", "--"))
        limitations_card = card(right, padding=18)
        limitations_card.grid(row=2, column=0, sticky="nsew")
        label(limitations_card, "LIMITATIONS", "eyebrow", bg=COLORS["surface"]).pack(anchor="w")
        for item in result.limitations:
            label(limitations_card, f"- {item}", "small", bg=COLORS["surface"], wraplength=430, justify="left").pack(anchor="w", pady=(7, 0))
        make_button(self.content, "Back to dashboard", self.show_dashboard, "ghost").grid(row=3, column=0, columnspan=2, sticky="w", pady=(18, 0))
        self.set_status("Analysis complete")

    def _fact_row(self, parent, title, value):
        row = tk.Frame(parent, bg=COLORS["surface"])
        row.pack(fill="x", pady=(7, 0))
        label(row, title, "small", bg=COLORS["surface"]).pack(anchor="w")
        if isinstance(value, (dict, list)):
            text = json.dumps(value, default=str)[:500]
        else:
            text = str(value)
        label(row, text, "body", bg=COLORS["surface"], wraplength=430, justify="left").pack(anchor="w")

    def export_result(self, result: AnalysisResult, kind: str):
        path = filedialog.asksaveasfilename(defaultextension=f".{kind}", filetypes=[(kind.upper(), f"*.{kind}")])
        if not path:
            return
        try:
            {"json": export_json, "csv": export_csv, "xlsx": export_excel, "pdf": export_pdf}[kind](result, path)
            messagebox.showinfo("Report exported", path)
        except (ImportError, OSError, RuntimeError) as error:
            messagebox.showwarning("Component unavailable", f"The {kind.upper()} exporter is unavailable: {error}")

    def show_history(self):
        self._activate("Analysis history")
        clear_children(self.content)
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(1, weight=1)
        header = section_header(self.content, "AUDIT TRAIL", "Analysis history", "Search and remove locally stored result summaries.")
        header.grid(row=0, column=0, sticky="w", pady=(0, 18))
        shell = card(self.content, padding=18)
        shell.grid(row=1, column=0, sticky="nsew")
        search = tk.StringVar()
        entry = tk.Entry(shell, textvariable=search, font=(FONT, 10), fg=COLORS["text"], bg=COLORS["surface_alt"], insertbackground=COLORS["text"], relief="flat")
        entry.pack(fill="x", pady=(0, 14), ipady=7)
        rows_frame = tk.Frame(shell, bg=COLORS["surface"])
        rows_frame.pack(fill="both", expand=True)

        def refresh(*_):
            clear_children(rows_frame)
            rows = self.database.list(search.get())
            if not rows:
                label(rows_frame, "No matching analyses.", "body", bg=COLORS["surface"]).pack(anchor="w", pady=18)
                return
            for row in rows:
                line = tk.Frame(rows_frame, bg=COLORS["surface_alt"], padx=12, pady=10)
                line.pack(fill="x", pady=3)
                label(line, row[1][:19], "small", bg=COLORS["surface_alt"]).pack(side="left", padx=(0, 16))
                label(line, row[3].upper(), "small", bg=COLORS["surface_alt"]).pack(side="left", padx=(0, 16))
                badge(line, row[5], risk_tone(row[5])).pack(side="left")
                label(line, f"Risk {row[6] if row[6] is not None else '--'}/100", "body", bg=COLORS["surface_alt"]).pack(side="left", padx=16)
                make_button(line, "Delete", lambda analysis_id=row[0]: (self.database.delete(analysis_id), refresh()), "ghost").pack(side="right")
        search.trace_add("write", refresh)
        refresh()

    def show_settings(self):
        self._activate("Settings")
        clear_children(self.content)
        self.content.columnconfigure(0, weight=1)
        header = section_header(self.content, "CONTROL PLANE", "Settings", "Tune local processing and retention behavior.")
        header.grid(row=0, column=0, sticky="w", pady=(0, 18))
        form = card(self.content, padding=22)
        form.grid(row=1, column=0, sticky="ew")
        form.columnconfigure(1, weight=1)
        model_var = tk.StringVar(value=self.settings.model_directory)
        frame_var = tk.IntVar(value=self.settings.max_video_frames)
        rate_var = tk.DoubleVar(value=self.settings.frame_sampling_rate)
        history_var = tk.BooleanVar(value=self.settings.history_enabled)
        self._setting_row(form, 0, "Model directory", model_var, "Path used for local model discovery")
        self._setting_row(form, 1, "Maximum video frames", frame_var, "Upper bound for sampled frames")
        self._setting_row(form, 2, "Sampling rate", rate_var, "Frames sampled per second")
        tk.Checkbutton(form, text="Enable analysis history", variable=history_var, font=(FONT, 10), fg=COLORS["muted"], selectcolor=COLORS["surface_alt"], activebackground=COLORS["surface"], activeforeground=COLORS["text"], bg=COLORS["surface"]).grid(row=3, column=1, sticky="w", padx=(15, 0), pady=14)
        def save():
            self.settings.model_directory = model_var.get()
            self.settings.max_video_frames = max(1, frame_var.get())
            self.settings.frame_sampling_rate = max(0.1, rate_var.get())
            self.settings.history_enabled = history_var.get()
            save_settings(self.settings)
            messagebox.showinfo("Settings saved", "Local processing settings updated.")
        make_button(form, "Save settings", save, "primary").grid(row=4, column=1, sticky="w", padx=(15, 0), pady=(4, 0))
        make_button(self.content, "Delete analysis data", self.delete_data, "ghost").grid(row=2, column=0, sticky="w", pady=(18, 0))

    def _setting_row(self, parent, row, title, variable, detail):
        label(parent, title, "heading", bg=COLORS["surface"]).grid(row=row, column=0, sticky="w", pady=8)
        entry = tk.Entry(parent, textvariable=variable, font=(FONT, 10), fg=COLORS["text"], bg=COLORS["surface_alt"], insertbackground=COLORS["text"], relief="flat")
        entry.grid(row=row, column=1, sticky="ew", padx=(15, 0), pady=5, ipady=7)
        label(parent, detail, "small", bg=COLORS["surface"]).grid(row=row, column=2, sticky="w", padx=(12, 0))

    def delete_data(self):
        self.database.clear()
        self.show_dashboard()
        messagebox.showinfo("Privacy", "Analysis history deleted. Uploaded files are never retained by TruthLens AI.")

    def show_about(self):
        self._activate("About / privacy")
        clear_children(self.content)
        self.content.columnconfigure(0, weight=1)
        header = section_header(self.content, "TRUST & PRIVACY", "About TruthLens AI", "Local-first digital media and document forensics.")
        header.grid(row=0, column=0, sticky="w", pady=(0, 18))
        info = card(self.content, padding=24)
        info.grid(row=1, column=0, sticky="nsew")
        label(info, "AI-powered forensic screening", "heading", bg=COLORS["surface"]).pack(anchor="w")
        label(info, "TruthLens AI combines local visual checks, metadata, OCR, face detection, and a locally executed deepfake model when available.", "body", bg=COLORS["surface"], wraplength=760, justify="left").pack(anchor="w", pady=(8, 20))
        for title, text in (("Privacy by default", "Files are processed locally. Uploaded content is not sent to external services or stored in the database."), ("Responsible interpretation", "Risk scores are heuristic screening indicators. Face detection is not identity verification."), ("Document boundary", "This tool does not verify documents against government databases and does not establish legal authenticity.")):
            row = tk.Frame(info, bg=COLORS["surface_alt"], padx=14, pady=12)
            row.pack(fill="x", pady=4)
            label(row, title, "heading", bg=COLORS["surface_alt"]).pack(anchor="w")
            label(row, text, "small", bg=COLORS["surface_alt"], wraplength=760, justify="left").pack(anchor="w", pady=(4, 0))
