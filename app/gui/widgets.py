from __future__ import annotations

import tkinter as tk
from tkinter import ttk
COLORS = {
    "canvas": "#0b1220",
    "sidebar": "#080e19",
    "surface": "#111c2e",
    "surface_alt": "#16243a",
    "surface_bright": "#1b2d46",
    "border": "#263953",
    "text": "#edf4ff",
    "muted": "#91a4bd",
    "faint": "#62758e",
    "cyan": "#4dd7e8",
    "blue": "#6e9cff",
    "green": "#45d19a",
    "amber": "#f5b84b",
    "red": "#ff6f83",
    "white": "#ffffff",
}

FONT = "Helvetica Neue"

def configure_styles(root: tk.Misc) -> None:
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TLButton", font=(FONT, 10, "bold"), padding=(13, 9), foreground=COLORS["text"], background=COLORS["surface_bright"], borderwidth=0, relief="flat")
    style.map("TLButton", background=[("active", COLORS["blue"]), ("disabled", COLORS["surface"])], foreground=[("disabled", COLORS["faint"])])
    style.configure("TLPrimary.TButton", font=(FONT, 10, "bold"), padding=(16, 10), foreground="#07131f", background=COLORS["cyan"], borderwidth=0, relief="flat")
    style.map("TLPrimary.TButton", background=[("active", "#86eaf3"), ("disabled", COLORS["surface"])], foreground=[("disabled", COLORS["faint"])])
    style.configure("TLGhost.TButton", font=(FONT, 10, "bold"), padding=(11, 8), foreground=COLORS["muted"], background=COLORS["surface"], borderwidth=1, relief="solid")
    style.map("TLGhost.TButton", background=[("active", COLORS["surface_bright"])], foreground=[("active", COLORS["text"])])
    style.configure("TLNav.TButton", anchor="w", font=(FONT, 10, "bold"), padding=(16, 11), foreground=COLORS["muted"], background=COLORS["sidebar"], borderwidth=0, relief="flat")
    style.map("TLNav.TButton", background=[("active", COLORS["surface_alt"])], foreground=[("active", COLORS["text"])])
    style.configure("TLProgress.Horizontal.TProgressbar", troughcolor=COLORS["surface"], background=COLORS["cyan"], bordercolor=COLORS["surface"], lightcolor=COLORS["cyan"], darkcolor=COLORS["cyan"], thickness=7)
    style.configure("TL.TEntry", fieldbackground=COLORS["surface_alt"], foreground=COLORS["text"], insertcolor=COLORS["text"], bordercolor=COLORS["border"], padding=8)
    style.configure("TL.TCheckbutton", foreground=COLORS["muted"], background=COLORS["surface"], font=(FONT, 10))
    style.map("TL.TCheckbutton", foreground=[("active", COLORS["text"])])

def make_button(parent, text, command, variant="default"):
    styles = {"default": "TLButton", "primary": "TLPrimary.TButton", "ghost": "TLGhost.TButton", "nav": "TLNav.TButton"}
    return ttk.Button(parent, text=text, command=command, style=styles.get(variant, styles["default"]))

def clear_children(parent) -> None:
    for child in parent.winfo_children():
        child.destroy()

def card(parent, padding=18, **kwargs):
    frame = tk.Frame(parent, bg=COLORS["surface"], highlightbackground=COLORS["border"], highlightthickness=1, padx=padding, pady=padding, **kwargs)
    return frame

def label(parent, text="", style="body", **kwargs):
    styles = {
        "title": (26, "bold", COLORS["text"]),
        "heading": (15, "bold", COLORS["text"]),
        "body": (10, "normal", COLORS["muted"]),
        "small": (9, "normal", COLORS["faint"]),
        "eyebrow": (9, "bold", COLORS["cyan"]),
        "metric": (25, "bold", COLORS["text"]),
    }
    size, weight, foreground = styles.get(style, styles["body"])
    return tk.Label(parent, text=text, font=(FONT, size, weight), fg=foreground, bg=kwargs.pop("bg", parent.cget("bg")), **kwargs)

def badge(parent, text, tone="neutral"):
    tones = {"neutral": (COLORS["surface_bright"], COLORS["muted"]), "good": ("#12362f", COLORS["green"]), "warn": ("#3b2d13", COLORS["amber"]), "bad": ("#3b1824", COLORS["red"]), "info": ("#152b49", COLORS["blue"])}
    background, foreground = tones.get(tone, tones["neutral"])
    return tk.Label(parent, text=text.upper(), font=(FONT, 8, "bold"), fg=foreground, bg=background, padx=8, pady=4)

def section_header(parent, eyebrow, title, detail=None):
    wrapper = tk.Frame(parent, bg=parent.cget("bg"))
    label(wrapper, eyebrow.upper(), "eyebrow", bg=wrapper.cget("bg")).pack(anchor="w")
    label(wrapper, title, "heading", bg=wrapper.cget("bg")).pack(anchor="w", pady=(3, 0))
    if detail:
        label(wrapper, detail, "small", bg=wrapper.cget("bg")).pack(anchor="w", pady=(3, 0))
    return wrapper

def risk_tone(assessment: str) -> str:
    return {"LIKELY AUTHENTIC": "good", "SUSPICIOUS": "warn", "LIKELY MANIPULATED": "bad", "INCONCLUSIVE": "neutral"}.get(assessment, "neutral")