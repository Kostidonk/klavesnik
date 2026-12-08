import re
import threading

import numpy as np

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


_engine = None
_lock = threading.Lock()


def load():
    global _engine
    with _lock:
        if _engine is None:
            import logging
            logging.getLogger("RapidOCR").setLevel(logging.ERROR)
            from rapidocr import ModelType, OCRVersion, RapidOCR
            engine = RapidOCR(params={
                "Det.ocr_version": OCRVersion.PPOCRV6,
                "Det.model_type": ModelType.SMALL,
                "Rec.ocr_version": OCRVersion.PPOCRV6,
                "Rec.model_type": ModelType.SMALL,
                "Rec.lang_type": "cs",
                "Global.use_cls": False,
                "Det.unclip_ratio": 2.0,
                "Det.limit_type": "min",
                "Det.limit_side_len": 400,
            })
            engine(np.full((64, 256, 3), 255, dtype=np.uint8))
            _engine = engine
        return _engine


def _read(img, join_lines):
    engine = load()
    res = engine(np.array(img.convert("RGB")), use_det=True, use_cls=False, use_rec=True)
    if res is None or res.boxes is None or res.txts is None:
        return ""
    items = [(b, t, sc) for b, t, sc in zip(res.boxes, res.txts, res.scores)
             if sc >= 0.3]
    return boxes_to_text(items, join_lines)


def clean(txt, join_lines):
    txt = txt.replace("\x0c", "").strip()
    txt = re.sub(r"[ \t]{2,}", " ", txt)
    if join_lines:
        paras = re.split(r"\n\s*\n", txt)
        paras = [re.sub(r"\s*\n\s*", " ", p).strip() for p in paras]
        txt = "\n\n".join(p for p in paras if p)
    return txt


def read_text(img, join_lines=True):
    return clean(_read(img, join_lines), join_lines)
