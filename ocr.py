import re
import shutil
import threading
from pathlib import Path

LANG = "ces"
SCALE = 2  # Tesseract reads screen-sized text much better when upscaled

_ready = False
_lock = threading.Lock()


def boxes_to_text(res, join_lines=True):
    items = []
    for box, txt, _conf in res:
        txt = txt.strip()
        if not txt:
            continue
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        items.append({"x0": min(xs), "yc": (min(ys) + max(ys)) / 2,
                      "h": max(ys) - min(ys), "t": txt})
    if not items:
        return ""
    hs = sorted(it["h"] for it in items)
    H = max(hs[len(hs) // 2], 1)

    items.sort(key=lambda d: d["yc"])
    lines = []
    for it in items:
        if lines and abs(it["yc"] - lines[-1]["yc"]) <= 0.5 * H:
            ln = lines[-1]
            ln["items"].append(it)
            ln["yc"] = sum(x["yc"] for x in ln["items"]) / len(ln["items"])
        else:
            lines.append({"yc": it["yc"], "items": [it]})

    texts, ycs = [], []
    for ln in lines:
        its = sorted(ln["items"], key=lambda d: d["x0"])
        s = its[0]["t"]
        for a, b in zip(its, its[1:]):
            attach = b["t"][0] in ",.;:!?)»”" or a["t"][-1] in "(«„"
            s += ("" if attach else " ") + b["t"]
        texts.append(s)
        ycs.append(ln["yc"])

    out = texts[0]
    for k in range(1, len(texts)):
        if ycs[k] - ycs[k - 1] > 1.8 * H:
            out += "\n\n" + texts[k]
        elif join_lines:
            if out.endswith("-") and texts[k][:1].islower():
                out = out[:-1] + texts[k]
            else:
                out += " " + texts[k]
        else:
            out += "\n" + texts[k]
    return out


def load():
    """Import pytesseract and check the Tesseract binary and Czech data (once)."""
    global _ready
    with _lock:
        if not _ready:
            import pytesseract
            if not shutil.which("tesseract"):
                exe = Path("C:/Program Files/Tesseract-OCR/tesseract.exe")  # default Windows install
                if not exe.is_file():
                    raise RuntimeError("Tesseract není nainstalovaný nebo není v PATH (viz README).")
                pytesseract.pytesseract.tesseract_cmd = str(exe)
            if LANG not in pytesseract.get_languages(config=""):
                raise RuntimeError(f"Tesseract nemá jazykovou sadu '{LANG}' (viz README).")
            _ready = True


def _col(d, name):
    """Column by exact name, then name + '_num', then any key starting with name."""
    for k in (name, name + "_num"):
        if k in d:
            return d[k]
    return next((v for k, v in d.items() if k.startswith(name)), None)


def read_text(img, join_lines=True):
    load()
    import pytesseract
    from PIL import Image

    img = img.convert("L")
    img = img.resize((img.width * SCALE, img.height * SCALE), Image.Resampling.LANCZOS)
    d = pytesseract.image_to_data(img, lang=LANG, config="--psm 6",
                                  output_type=pytesseract.Output.DICT)

    text, left, top, width, height = (_col(d, n) for n in ("text", "left", "top", "width", "height"))
    if None in (text, left, top, width, height):
        raise RuntimeError("Neznámý výstup Tesseractu, sloupce: " + ", ".join(d))
    conf = _col(d, "conf")
    grp = [_col(d, n) for n in ("block", "par", "line")]
    grouped = None not in grp

    # one box per Tesseract line (or per word if line info is missing);
    # boxes_to_text then orders lines and paragraphs by position
    lines = {}
    for i, word in enumerate(text):
        word = word.strip()
        if not word or (conf is not None and float(conf[i]) < 0):  # -1 = not a word
            continue
        key = (grp[0][i], grp[1][i], grp[2][i]) if grouped else i
        l, t, w, h = left[i], top[i], width[i], height[i]
        ln = lines.setdefault(key, {"l": l, "t": t, "r": l + w, "b": t + h, "w": []})
        ln["l"], ln["t"] = min(ln["l"], l), min(ln["t"], t)
        ln["r"], ln["b"] = max(ln["r"], l + w), max(ln["b"], t + h)
        ln["w"].append(word)

    items = [([(v["l"], v["t"]), (v["r"], v["t"]), (v["r"], v["b"]), (v["l"], v["b"])],
              " ".join(v["w"]), 1.0) for v in lines.values()]
    return re.sub(r"[ \t]{2,}", " ", boxes_to_text(items, join_lines)).strip()