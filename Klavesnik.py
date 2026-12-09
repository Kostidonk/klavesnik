import ctypes
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
import mss
from PIL import Image, ImageDraw, ImageTk

import ocr
from psani import start_esc_listener, stop_flag, worker

if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def grab_screen():
    with mss.mss() as sct:
        shot = sct.grab(sct.monitors[1])
        return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")


def select_region(root):
    root.withdraw()
    root.update()
    time.sleep(0.4)
    img = grab_screen()

    top = tk.Toplevel(root)
    top.attributes("-fullscreen", True)
    top.attributes("-topmost", True)
    top.configure(cursor="crosshair")
    top.update_idletasks()
    sw, sh = top.winfo_screenwidth(), top.winfo_screenheight()

    canvas = tk.Canvas(top, width=sw, height=sh, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    top.photo = ImageTk.PhotoImage(img.resize((sw, sh)))
    canvas.create_image(0, 0, anchor="nw", image=top.photo)
    canvas.create_text(
        sw // 2, 30, fill="red", font=("Arial", 18, "bold"),
        text="Tažením myši označ oblast s textem (ESC = zrušit)",
    )

    st = {"x0": 0, "y0": 0, "rect": None, "box": None}

    def press_(e):
        st["x0"], st["y0"] = e.x, e.y
        st["rect"] = canvas.create_rectangle(e.x, e.y, e.x, e.y, outline="red", width=2)

    def drag(e):
        if st["rect"]:
            canvas.coords(st["rect"], st["x0"], st["y0"], e.x, e.y)

    def release(e):
        st["box"] = (min(st["x0"], e.x), min(st["y0"], e.y),
                     max(st["x0"], e.x), max(st["y0"], e.y))
        top.destroy()

    canvas.bind("<ButtonPress-1>", press_)
    canvas.bind("<B1-Motion>", drag)
    canvas.bind("<ButtonRelease-1>", release)
    top.bind("<Escape>", lambda e: top.destroy())
    top.focus_force()
    root.wait_window(top)
    root.deiconify()

    box = st["box"]
    if not box or box[2] - box[0] < 10 or box[3] - box[1] < 10:
        return None
    sx, sy = img.width / sw, img.height / sh
    return img.crop((int(box[0] * sx), int(box[1] * sy),
                     int(box[2] * sx), int(box[3] * sy)))



BG = "#FAFBFC"
SURFACE = "#FFFFFF"
TEXT = "#0F172A"
TEXT2 = "#64748B"
MUTED = "#94A3B8"
ERROR = "#DC2626"
ACCENT = "#4CA1F4"
ACCENT_HOVER = "#3B8DE0"
ACCENT_SOFT = "#E8F3FE"
ACCENT_SUBTLE = "#F0F7FF"
BORDER = "#E2E8F0"
BORDER_STRONG = "#CBD5E1"
FONT_FAMILY = "Segoe UI" if sys.platform == "win32" else None


def draw_arrow(size=112, color=None):
    color = color or ACCENT
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = int(size * 0.11)
    r = w // 2
    x0, y0 = int(size * 0.22), int(size * 0.14)
    y1, x1 = int(size * 0.72), int(size * 0.84)
    head = int(size * 0.22)
    d.line([(x0, y0), (x0, y1), (x1, y1)], fill=color, width=w, joint="curve")
    d.line([(x1 - head, y1 - head), (x1, y1), (x1 - head, y1 + head)], fill=color, width=w, joint="curve")
    for cx, cy in ((x0, y0), (x1, y1), (x1 - head, y1 - head), (x1 - head, y1 + head)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    return img


def main():
    start_esc_listener()
    ctk.set_appearance_mode("light")
    root = ctk.CTk(fg_color=BG)
    root.title("Klávesník")
    root.geometry("780x780")
    root.minsize(700, 720)
    root.grid_columnconfigure(0, weight=1)
    root.grid_rowconfigure(1, weight=1)

    def F(size, weight="normal"):
        return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)

    def card(row, **kw):
        c = ctk.CTkFrame(root, fg_color=SURFACE, border_color=BORDER, border_width=1, corner_radius=16)
        c.grid(row=row, column=0, padx=32, **kw)
        c.grid_columnconfigure(0, weight=1)
        return c

    def label(parent, text, size=13, weight="bold", color=TEXT2):
        return ctk.CTkLabel(parent, text=text, font=F(size, weight), text_color=color, anchor="w")

    def focus_ring(widget, inner):
        inner.bind("<FocusIn>", lambda e: widget.configure(border_color=ACCENT), add="+")
        inner.bind("<FocusOut>", lambda e: widget.configure(border_color=BORDER), add="+")

    def entry(parent, var, width=96):
        e = ctk.CTkEntry(parent, textvariable=var, width=width, height=36, corner_radius=6,
                         fg_color=SURFACE, border_color=BORDER, border_width=1,
                         text_color=TEXT, font=F(14), justify="center")
        focus_ring(e, e._entry)
        return e

    def check(parent, text, var):
        return ctk.CTkCheckBox(parent, text=text, variable=var, font=F(14), text_color=TEXT,
                               fg_color=ACCENT, hover_color=ACCENT_HOVER, border_color=BORDER_STRONG,
                               checkmark_color="#FFFFFF", corner_radius=6,
                               checkbox_width=20, checkbox_height=20)

    join_var = tk.BooleanVar(value=True)
    append_var = tk.BooleanVar(value=False)
    natural_var = tk.BooleanVar(value=True)
    mode_var = tk.StringVar(value="sec")
    dur_var = tk.StringVar(value="60")
    cpm_var = tk.StringVar(value="250")
    err_var = tk.StringVar(value="3")
    cnt_var = tk.StringVar(value="5")
    status = tk.StringVar(value="Připraveno.")

    head = ctk.CTkFrame(root, fg_color="transparent")
    head.grid(row=0, column=0, sticky="ew", padx=32, pady=(18, 10))
    logo = ctk.CTkFrame(head, fg_color="transparent")
    logo.pack(anchor="w")
    arrow = ctk.CTkImage(light_image=draw_arrow(), size=(30, 30))
    ctk.CTkLabel(logo, text="", image=arrow).pack(side="left", padx=(0, 10))
    ctk.CTkLabel(logo, text="Klávesník", font=F(28, "bold"), text_color=TEXT).pack(side="left")
    ctk.CTkLabel(logo, text=".", font=F(28, "bold"), text_color=ACCENT).pack(side="left")
    label(head, "Napíše text za tebe, v tempu a s překlepy, které si nastavíš.", 14, "normal", TEXT2).pack(anchor="w", pady=(6, 0))

    c1 = card(1, sticky="nsew", pady=(0, 10))
    c1.grid_rowconfigure(1, weight=1)
    top = ctk.CTkFrame(c1, fg_color="transparent")
    top.grid(row=0, column=0, sticky="ew", padx=24, pady=(14, 8))
    label(top, "Text k napsání", 15, "bold", TEXT).pack(side="left")
    OCR_LABEL = "Načíst z obrazovky (OCR)"
    ocr_btn = ctk.CTkButton(top, text=OCR_LABEL, height=34, corner_radius=10, font=F(13, "bold"),
                            fg_color="transparent", hover_color=ACCENT_SOFT, border_width=1,
                            border_color=BORDER_STRONG, text_color=TEXT, text_color_disabled=MUTED)
    ocr_btn.pack(side="right")

    box = ctk.CTkTextbox(c1, fg_color=BG, border_width=1, border_color=BORDER, corner_radius=10,
                         text_color=TEXT, font=F(14), wrap="word", height=300,
                         scrollbar_button_color=BORDER_STRONG, scrollbar_button_hover_color=MUTED)
    box.grid(row=1, column=0, sticky="nsew", padx=24)
    try:
        box._textbox.configure(padx=12, pady=10, insertbackground=TEXT,
                               selectbackground=ACCENT_SOFT, selectforeground=TEXT)
        focus_ring(box, box._textbox)
    except Exception:
        pass

    opt = ctk.CTkFrame(c1, fg_color="transparent")
    opt.grid(row=2, column=0, sticky="ew", padx=24, pady=(10, 14))
    check(opt, "Spojit zalomené řádky", join_var).grid(row=0, column=0, sticky="w")
    check(opt, "Připojit k existujícímu textu", append_var).grid(row=0, column=1, sticky="w", padx=(28, 0))

    c2 = card(2, sticky="ew", pady=(0, 10))
    label(c2, "Tempo", 13, "bold", TEXT2).grid(row=0, column=0, sticky="w", padx=24, pady=(14, 6))
    tempo = ctk.CTkFrame(c2, fg_color="transparent")
    tempo.grid(row=1, column=0, sticky="w", padx=24)

    def mode_button(text, m):
        return ctk.CTkButton(tempo, text=text, width=120, height=36, corner_radius=10,
                             font=F(14, "bold"), command=lambda: set_mode(m))

    btn_sec = mode_button("Doba psaní", "sec")
    btn_cpm = mode_button("Rychlost", "cpm")
    btn_sec.pack(side="left")
    btn_cpm.pack(side="left", padx=(8, 22))
    dur_entry = entry(tempo, dur_var)
    cpm_entry = entry(tempo, cpm_var)
    unit = label(tempo, "", 14, "normal", TEXT2)

    def style(btn, active):
        if active:
            btn.configure(fg_color=ACCENT_SOFT, hover_color=ACCENT_SOFT, text_color=TEXT,
                          border_width=1, border_color=ACCENT)
        else:
            btn.configure(fg_color="transparent", hover_color=ACCENT_SUBTLE, text_color=TEXT2,
                          border_width=1, border_color=BORDER)

    def set_mode(m):
        mode_var.set(m)
        style(btn_sec, m == "sec")
        style(btn_cpm, m == "cpm")
        for w in (dur_entry, cpm_entry, unit):
            w.pack_forget()
        if m == "sec":
            dur_entry.pack(side="left")
            unit.configure(text="sekund")
        else:
            cpm_entry.pack(side="left")
            unit.configure(text="úhozů za minutu")
        unit.pack(side="left", padx=(10, 0))

    more = ctk.CTkFrame(c2, fg_color="transparent")
    more.grid(row=2, column=0, sticky="w", padx=24, pady=(12, 0))
    label(more, "Počet chyb", 13, "bold", TEXT2).grid(row=0, column=0, sticky="w")
    label(more, "Odpočet před startem (s)", 13, "bold", TEXT2).grid(row=0, column=1, sticky="w", padx=(32, 0))
    entry(more, err_var).grid(row=1, column=0, sticky="w", pady=(6, 0))
    entry(more, cnt_var).grid(row=1, column=1, sticky="w", padx=(32, 0), pady=(6, 0))

    nat = ctk.CTkFrame(c2, fg_color="transparent")
    nat.grid(row=3, column=0, sticky="w", padx=24, pady=(12, 14))
    check(nat, "Přirozené psaní", natural_var).pack(anchor="w")
    label(nat, "Nepravidelný rytmus, pauzy po interpunkci a různé druhy překlepů.",
          13, "normal", TEXT2).pack(anchor="w", padx=(30, 0), pady=(4, 0))

    foot = ctk.CTkFrame(root, fg_color="transparent")
    foot.grid(row=3, column=0, sticky="ew", padx=32, pady=(0, 18))
    foot.grid_columnconfigure(0, weight=1)
    start_btn = ctk.CTkButton(foot, text="Start", height=48, corner_radius=10, font=F(16, "bold"),
                              fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#FFFFFF",
                              text_color_disabled=TEXT2)
    start_btn.grid(row=0, column=0, columnspan=2, sticky="ew")
    status_lbl = ctk.CTkLabel(foot, textvariable=status, font=F(13), text_color=TEXT2, anchor="w",
                              justify="left", wraplength=560)
    status_lbl.grid(row=1, column=0, sticky="w", pady=(12, 0))
    err_flag = {"on": False}

    def on_status(*_):
        # red + bold only for the message set by alert(); any later status resets it
        status_lbl.configure(text_color=ERROR if err_flag["on"] else TEXT2,
                             font=F(13, "bold" if err_flag["on"] else "normal"))
        err_flag["on"] = False

    status.trace_add("write", on_status)
    label(foot, "ESC zastaví psaní", 13, "normal", MUTED).grid(row=1, column=1, sticky="e", pady=(12, 0))

    set_mode("sec")

    def set_status(s):
        root.after(0, lambda: status.set(s))

    def set_start_idle():
        start_btn.configure(state="normal", text="Start", fg_color=ACCENT)

    def done():
        root.after(0, set_start_idle)

    def insert_text(txt):
        if append_var.get() and box.get("1.0", "end-1c").strip():
            box.insert("end", "\n" + txt)
        else:
            box.delete("1.0", "end")
            box.insert("1.0", txt)
        status.set(f"Načteno {len(txt)} znaků. Zkontroluj text a dej Start.")
        ocr_btn.configure(state="normal")

    def alert(msg):
        """Show an error where it can't be missed, even if the window is minimized."""
        err_flag["on"] = True
        status.set(msg)
        if root.state() == "iconic":
            root.deiconify()
        root.lift()
        root.attributes("-topmost", True)
        root.after(300, lambda: root.attributes("-topmost", False))
        root.bell()
        messagebox.showerror("Klávesník - chyba OCR", msg, parent=root)

    def ocr_error(msg, popup=True):
        ocr_btn.configure(state="normal")
        if popup:
            alert(msg)
        else:
            status.set(msg)

    def ocr_thread(img, join_lines):
        try:
            txt = ocr.read_text(img, join_lines)
            if not txt:
                root.after(0, lambda: ocr_error("Nic se nepodařilo přečíst - zkus označit větší oblast.", False))
            else:
                root.after(0, lambda: insert_text(txt))
        except Exception as e:
            msg = f"Chyba OCR: {e}"
            root.after(0, lambda: ocr_error(msg))

    def do_ocr():
        ocr_btn.configure(state="disabled")
        img = select_region(root)
        if img is None:
            status.set("Výběr zrušen.")
            ocr_btn.configure(state="normal")
            return
        status.set("Čtu text…")
        threading.Thread(target=ocr_thread, args=(img, join_var.get()), daemon=True).start()

    ocr_btn.configure(command=do_ocr)

    ocr_state = {"loading": True, "t0": time.time()}
    ocr_btn.configure(state="disabled", text="OCR se načítá…")

    def animate_loading():
        if ocr_state["loading"]:
            cur = status.get()
            if cur.startswith(("Načítám OCR", "Připraveno")):
                sec = int(time.time() - ocr_state["t0"])
                dots = "." * (1 + sec % 3)
                status.set(f"Načítám OCR{dots} ({sec} s) - psaní už můžeš používat.")
            root.after(500, animate_loading)

    def ocr_loaded(err):
        ocr_state["loading"] = False
        ocr_btn.configure(state="normal", text=OCR_LABEL)
        if err:
            alert(err)
        elif status.get().startswith("Načítám OCR"):
            status.set("OCR je připravené.")

    def preload_thread():
        err = None
        try:
            ocr.load()
        except ImportError:
            err = "OCR není nainstalované (pip install pytesseract)."
        except Exception as e:
            err = f"OCR se nepodařilo načíst: {e}"
        root.after(0, lambda: ocr_loaded(err))

    animate_loading()
    threading.Thread(target=preload_thread, daemon=True).start()

    def start():
        text = box.get("1.0", "end-1c")
        if not text.strip():
            status.set("Nejdřív vlož nebo načti nějaký text.")
            return
        try:
            mode = mode_var.get()
            value = float(cpm_var.get() if mode == "cpm" else dur_var.get())
            mistakes = int(err_var.get())
            countdown = int(cnt_var.get())
            if value <= 0 or mistakes < 0 or countdown < 0:
                raise ValueError
        except ValueError:
            status.set("Zkontroluj čísla v nastavení.")
            return
        stop_flag.clear()
        start_btn.configure(state="disabled", text="Píše se…", fg_color=BORDER_STRONG)
        threading.Thread(
            target=worker,
            args=(text, mode, value, mistakes, countdown, natural_var.get(), set_status, done),
            daemon=True,
        ).start()

    start_btn.configure(command=start)
    root.mainloop()


if __name__ == "__main__":
    main()