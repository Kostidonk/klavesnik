import math
import random
import threading
import time

from pynput.keyboard import Controller, Key, Listener

kb = Controller()
stop_flag = threading.Event()

ROWS = ("qwertzuiop", "asdfghjkl", "yxcvbnm")  # Czech QWERTZ
ROW_OFFSET = (0.0, 0.25, 0.75)
DIAKRITIKA = frozenset("áéíóúůýčďěňřšťžÁÉÍÓÚŮÝČĎĚŇŘŠŤŽ")

# key -> (x, row, index in row); built once instead of scanning rows per character
KEYS = {ch: (i + ROW_OFFSET[r], r, i) for r, row in enumerate(ROWS) for i, ch in enumerate(row)}


def neighbor(ch):
    k = KEYS.get(ch.lower())
    if not k:
        return None
    row, i = ROWS[k[1]], k[2]
    w = random.choice(row[max(i - 1, 0):i] + row[i + 1:i + 2])  # every row has >= 2 keys
    return w.upper() if ch.isupper() else w


def key_pos(ch):
    k = KEYS.get(ch.lower())
    return k[:2] if k else None


def pick_error(text, i, natural, positions):
    c = text[i]
    options = []
    nb = neighbor(c)
    if nb:
        options.append(("near", 6 if natural else 1))
    if natural and c.isalpha():
        if (i + 1 < len(text) and (i + 1) not in positions
                and text[i + 1].isalpha()
                and text[i + 1].lower() != c.lower()):
            options.append(("swap", 2))
        options.append(("double", 2))
    if not options:
        return None
    kind = random.choices([o[0] for o in options], [o[1] for o in options])[0]
    if kind == "near":
        return [nb], 1
    if kind == "swap":
        return [text[i + 1], c], 2
    return [c, c], 1


def build_plan(text, mistakes, natural=True):
    if natural:
        candidates = [i for i, c in enumerate(text) if c.isalpha()]
    else:
        candidates = [i for i, c in enumerate(text) if neighbor(c)]
    positions = set(random.sample(candidates, min(mistakes, len(candidates))))
    plan = []
    i = 0
    while i < len(text):
        err = pick_error(text, i, natural, positions) if i in positions else None
        if err:
            wrong, span = err
            plan.extend(wrong)
            i += span
        else:
            plan.append(text[i])
            i += 1
    return plan


def char_weight(prev, a):
    w = 1.0
    if a in DIAKRITIKA:
        w *= 1.35
    elif a.isupper():
        w *= 1.25
    elif a.isdigit() or not (a.isalpha() or a in " \n"):
        w *= 1.25
    p1 = key_pos(prev) if prev else None
    p2 = key_pos(a)
    if p1 and p2:
        if prev.lower() == a.lower():
            w *= 0.85
        else:
            d = math.hypot(p1[0] - p2[0], p1[1] - p2[1])
            w *= min(1.35, 0.85 + 0.08 * d)
    return w


def build_delays(plan, duration, natural=True):
    weights = []
    speed = 1.0
    prev = None
    for a in plan:
        if natural:
            speed = 1.0 + (speed * random.lognormvariate(0, 0.07) - 1.0) * 0.95
            speed = min(1.3, max(0.75, speed))
            w = random.lognormvariate(0, 0.33) * speed * char_weight(prev, a)
            if a == "\n":
                w += random.uniform(2.0, 6.0)
            elif a == " ":
                if prev in (".", "!", "?"):
                    w += random.uniform(2.0, 5.0)
                elif prev in (",", ";", ":"):
                    w += random.uniform(0.8, 2.0)
            elif prev == " " and random.random() < 0.10:
                w += random.uniform(2.0, 6.0)
        else:
            w = random.uniform(0.8, 1.2)
            if a in " \n.,;:!?":
                w *= 2.2
        prev = a
        weights.append(w)
    total = sum(weights)
    return [w / total * duration for w in weights]


def press(a):
    if a == "\n":
        kb.press(Key.enter)
        kb.release(Key.enter)
    else:
        kb.type(a)


def worker(text, mode, value, mistakes, countdown, natural, set_status, done):
    try:
        for s in range(countdown, 0, -1):
            set_status(f"Začínám za {s} s - klikni do cílového okna…")
            if stop_flag.wait(1):
                set_status("Přerušeno.")
                return

        plan = build_plan(text, mistakes, natural)
        duration = len(plan) / value * 60.0 if mode == "cpm" else value
        delays = build_delays(plan, duration, natural)
        start = time.perf_counter()
        t = 0.0
        for n, (a, d) in enumerate(zip(plan, delays), 1):
            t += d
            # Event.wait instead of sleep: ESC also interrupts the long pauses
            if stop_flag.wait(max(start + t - time.perf_counter(), 0)):
                set_status("Přerušeno (ESC).")
                return
            press(a)
            if n % 20 == 0:
                set_status(f"Píšu… {n}/{len(plan)} (celkem asi {duration:.0f} s)")
        set_status("Hotovo.")
    finally:
        done()


def start_esc_listener():
    """Start the global ESC hook (called from main, not at import time)."""
    Listener(on_press=lambda key: stop_flag.set() if key == Key.esc else None,
             daemon=True).start()