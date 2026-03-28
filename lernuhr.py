import tkinter as tk
import math
from datetime import datetime
import random

# DPI-Bewusstsein auf Windows
try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass


# ══════════════════════════════════════════════
# MODEL
# ══════════════════════════════════════════════

class TimeModel:
    def __init__(self):
        self.live_mode = True
        self.total_minutes = 0   # 0..1439
        self.second = 0
        self.update()

    def update(self):
        if self.live_mode:
            now = datetime.now()
            self.total_minutes = now.hour * 60 + now.minute
            self.second = now.second

    def set_time(self, hour, minute):
        self.total_minutes = (hour * 60 + minute) % 1440
        self.second = 0

    def get_24(self):
        return int(self.total_minutes // 60), int(self.total_minutes % 60)

    def get_hour(self):
        return int(self.total_minutes // 60)

    def get_minute(self):
        return int(self.total_minutes % 60)


# ══════════════════════════════════════════════
# VERBALISIERUNG
# ══════════════════════════════════════════════

def verbalize_all(h, m):
    h12 = h % 12 or 12
    next_h12 = ((h + 1) % 12) or 12
    lines = []

    if m == 0:
        lines.append(f"{h12} Uhr")
    elif m == 15:
        lines.append(f"Viertel nach {h12}")
    elif m == 30:
        lines.append(f"Halb {next_h12}")
    elif m == 45:
        lines.append(f"Viertel vor {next_h12}")
    elif m == 25:
        lines.append(f"Fünf vor halb {next_h12}")
    elif m == 35:
        lines.append(f"Fünf nach halb {next_h12}")
    elif m < 30:
        lines.append(f"{m} nach {h12}")
    else:
        lines.append(f"{60 - m} vor {next_h12}")

    if m == 45:
        lines.append(f"Dreiviertel {next_h12}")

    lines.append(f"{h} Uhr {m:02d}")

    if 6 <= h < 12:
        t = "morgens"
    elif h == 12 and m == 0:
        t = "mittags"
    elif 12 <= h < 18:
        t = "nachmittags"
    elif 18 <= h < 22:
        t = "abends"
    else:
        t = "nachts"
    lines.append(f"{h12} Uhr {m:02d} {t}")

    return "\n".join(lines)


def verbalize_short(h, m):
    h12 = h % 12 or 12
    next_h12 = ((h + 1) % 12) or 12
    if m == 0:
        return f"{h12} Uhr"
    elif m == 15:
        return f"Viertel nach {h12}"
    elif m == 30:
        return f"Halb {next_h12}"
    elif m == 45:
        return f"Viertel vor {next_h12}"
    elif m == 25:
        return f"Fünf vor halb {next_h12}"
    elif m == 35:
        return f"Fünf nach halb {next_h12}"
    elif m < 30:
        return f"{m} nach {h12}"
    else:
        return f"{60 - m} vor {next_h12}"


def verbalize_hint(h, m):
    h12 = h % 12 or 12
    next_h12 = (h12 % 12) + 1
    if m == 0:
        h_hint = f"genau auf die {h12}"
    elif m <= 15:
        h_hint = f"kurz nach der {h12}"
    elif m <= 30:
        h_hint = f"zwischen {h12} und {next_h12}"
    else:
        h_hint = f"kurz vor der {next_h12}"

    if m == 0:
        m_hint = "auf die 12"
    elif m == 15:
        m_hint = "auf die 3"
    elif m == 30:
        m_hint = "auf die 6"
    elif m == 45:
        m_hint = "auf die 9"
    else:
        m_hint = f"auf den {m}-Minuten-Strich"

    return f"Tipp: Stundenzeiger {h_hint}  |  Minutenzeiger {m_hint}"


def time_qualifier(h, m=0):
    """Tageszeit-Kontext für Aufgabentext wenn 24h-Ring aktiv."""
    if 6 <= h < 12:
        return "(vormittags)"
    elif h == 12 and m == 0:
        return "(mittags)"
    elif 12 < h < 18:
        return "(nachmittags)"
    elif 18 <= h < 22:
        return "(abends)"
    else:
        return "(nachts)"


# ══════════════════════════════════════════════
# LEVEL-SYSTEM
# ══════════════════════════════════════════════

LEVEL_DESCRIPTIONS = {
    1: "Volle Stunden (1–12)",
    2: "Volle Stunden (0–23)",
    3: "Halbe Stunden",
    4: "Viertelstunden",
    5: "5-Minuten-Schritte",
    6: "Beliebige Zeiten",
}

LEVEL_MINUTES = {
    1: [0],              # volle Stunden 1–12
    2: [0],              # volle Stunden 0–23
    3: [30],             # NUR halbe Stunden (:30)
    4: [15, 45],         # NUR Viertelstunden (:15 und :45)
    5: list(range(0, 60, 5)),   # alle 5-Minuten-Schritte
    6: list(range(0, 60)),       # beliebige Minuten
}

STREAK_TO_UNLOCK = 5   # Richtige in Folge um nächstes Level zu öffnen


class TaskEngine:
    def __init__(self):
        self.max_unlocked = 1
        self.current_level = 1
        self.target = (0, 0)
        self.active = False
        self.total_correct = 0
        self.total_wrong = 0
        self._streak = 0
        self.wrong_attempts = 0

    def new_task(self):
        # Genau das aktuelle Level verwenden – kein Zufalls-Downgrade
        level = self.current_level
        minutes_pool = LEVEL_MINUTES[level]
        h = random.randint(1, 12) if level == 1 else random.randint(0, 23)
        m = random.choice(minutes_pool)
        self.target = (h, m)
        self.active = True
        self.wrong_attempts = 0

    def check(self, h, m):
        if not self.active:
            return None
        if (h, m) == self.target:
            self.active = False
            self.total_correct += 1
            if self.current_level == self.max_unlocked:
                self._streak += 1
                if self._streak >= STREAK_TO_UNLOCK and self.max_unlocked < 6:
                    self.max_unlocked += 1
                    self._streak = 0
                    return "levelup"
            return True
        else:
            self.total_wrong += 1
            self.wrong_attempts += 1
            self._streak = 0
            return False

    def streak_display(self):
        if self.max_unlocked >= 6:
            return "Alle Level freigeschaltet!"
        filled = min(self._streak, STREAK_TO_UNLOCK)
        return f"Nächstes Level: {'★' * filled}{'☆' * (STREAK_TO_UNLOCK - filled)}"


# ══════════════════════════════════════════════
# ZIFFERBLATT
# ══════════════════════════════════════════════

class ClockFace:
    DAY_START = 6
    DAY_END = 18

    def __init__(self, canvas, cx, cy, radius):
        self.canvas = canvas
        self.cx = cx
        self.cy = cy
        self.r = radius

    def draw(self, model, show_min_nums, show_24h, hint_h=None, hint_m=None):
        """Zeichnet das Zifferblatt. Sonne/Mond und Digitalanzeige
        werden extern (außerhalb des Canvas) angezeigt."""
        self.canvas.delete("all")
        self._draw_face(show_min_nums, show_24h)
        if hint_h is not None:
            self._draw_hint_hands(hint_h, hint_m)
        self._draw_hands(model)

    def _draw_face(self, show_min_nums, show_24h):
        self.canvas.create_oval(
            self.cx - self.r, self.cy - self.r,
            self.cx + self.r, self.cy + self.r,
            width=4, outline="#222"
        )
        for i in range(60):
            a = math.radians(i * 6)
            sa, ca = math.sin(a), math.cos(a)
            if i % 5 == 0:
                x1 = self.cx + (self.r - 18) * sa
                y1 = self.cy - (self.r - 18) * ca
                x2 = self.cx + self.r * sa
                y2 = self.cy - self.r * ca
                self.canvas.create_line(x1, y1, x2, y2, width=3)
            else:
                x1 = self.cx + (self.r - 9) * sa
                y1 = self.cy - (self.r - 9) * ca
                x2 = self.cx + self.r * sa
                y2 = self.cy - self.r * ca
                self.canvas.create_line(x1, y1, x2, y2, width=1, fill="#555")
                if show_min_nums:
                    tx = self.cx + (self.r + 18) * sa
                    ty = self.cy - (self.r + 18) * ca
                    self.canvas.create_text(tx, ty, text=str(i),
                                            font=("Arial", 8), fill="#444")

        for i in range(12):
            a = math.radians(i * 30)
            num = i if i != 0 else 12
            tx = self.cx + (self.r - 48) * math.sin(a)
            ty = self.cy - (self.r - 48) * math.cos(a)
            self.canvas.create_text(tx, ty, text=str(num),
                                    font=("Arial", 20, "bold"))

        if show_24h:
            for i in range(12):
                a = math.radians(i * 30)
                num = (i + 12) % 24
                tx = self.cx + (self.r - 82) * math.sin(a)
                ty = self.cy - (self.r - 82) * math.cos(a)
                self.canvas.create_text(tx, ty, text=str(num),
                                        font=("Arial", 12), fill="#999")

    def _draw_hint_hands(self, h, m):
        h12 = h % 12
        self._draw_hand((h12 + m / 60) * 30, self.r * 0.52, 10, "#bbb")
        self._draw_hand(m * 6, self.r * 0.78, 6, "#bbb")

    def _draw_hands(self, model):
        h = model.get_hour()
        m = model.get_minute()
        s = model.second
        h12 = h % 12

        self._draw_hand((h12 + m / 60) * 30, self.r * 0.52, 11, "#111")
        self._draw_hand(m * 6, self.r * 0.78, 7, "#111")

        if model.live_mode:
            self._draw_hand(s * 6, self.r * 0.88, 2, "#cc0000")
            self._draw_hand((s * 6 + 180) % 360, self.r * 0.15, 2, "#cc0000")

        self.canvas.create_oval(
            self.cx - 7, self.cy - 7, self.cx + 7, self.cy + 7,
            fill="#111", outline=""
        )

    def _draw_hand(self, angle_deg, length, width, color):
        a = math.radians(angle_deg)
        x = self.cx + length * math.sin(a)
        y = self.cy - length * math.cos(a)
        self.canvas.create_line(self.cx, self.cy, x, y,
                                width=width, capstyle=tk.ROUND, fill=color)

    def hour_angle_deg(self, model):
        h12 = model.get_hour() % 12
        return (h12 + model.get_minute() / 60) * 30 % 360

    def min_angle_deg(self, model):
        return (model.get_minute() * 6) % 360

    def nearest_hand(self, cursor_angle, model):
        ha = self.hour_angle_deg(model)
        ma = self.min_angle_deg(model)
        def dist(a, b):
            d = abs(a - b) % 360
            return d if d <= 180 else 360 - d
        return "hour" if dist(cursor_angle, ha) <= dist(cursor_angle, ma) else "minute"


# ══════════════════════════════════════════════
# APP
# ══════════════════════════════════════════════

class LernuhrApp:
    def __init__(self, root):
        self.root = root
        root.title("Lernuhr")

        self.model = TimeModel()
        self.tasks = TaskEngine()

        self._drag_hand = None
        self._show_hint = False

        self.opt_min_nums = tk.BooleanVar(value=False)
        self.opt_24h      = tk.BooleanVar(value=True)
        self.opt_digital  = tk.BooleanVar(value=True)

        self._compute_sizes()
        inner = self._build_scrollable_root()
        self._build_ui(inner)
        self._tick()

    def _compute_sizes(self):
        """Berechnet Canvas-Größe und setzt initiale Fenstergröße."""
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        # Uhr: passt bequem auf den Bildschirm, maximal 480px
        self.CW = max(320, min(480, sw - 120))
        self.CH = self.CW
        self._cx = self.CW // 2
        self._cy = self.CH // 2
        self._radius = int(self.CW * 0.425)

        # Initiale Fenstergröße: Breite = Canvas + Rand, Höhe = 90% des Bildschirms
        win_w = self.CW + 60
        win_h = min(sh - 80, 900)
        self.root.geometry(f"{win_w}x{win_h}")
        self.root.resizable(True, True)

    def _build_scrollable_root(self):
        """Baut scrollbaren Container. Gibt den inneren Frame zurück."""
        outer = tk.Frame(self.root)
        outer.pack(fill=tk.BOTH, expand=True)

        vscroll = tk.Scrollbar(outer, orient=tk.VERTICAL)
        vscroll.pack(side=tk.RIGHT, fill=tk.Y)

        scroll_cv = tk.Canvas(outer, yscrollcommand=vscroll.set, bg="#f0f0f0")
        scroll_cv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vscroll.config(command=scroll_cv.yview)

        inner = tk.Frame(scroll_cv, bg="#f0f0f0")
        win_id = scroll_cv.create_window((0, 0), window=inner, anchor="nw")

        def on_frame_configure(e):
            scroll_cv.configure(scrollregion=scroll_cv.bbox("all"))
        inner.bind("<Configure>", on_frame_configure)

        def on_canvas_configure(e):
            scroll_cv.itemconfig(win_id, width=e.width)
        scroll_cv.bind("<Configure>", on_canvas_configure)

        # Mausrad (Windows + Linux)
        def on_mousewheel(e):
            scroll_cv.yview_scroll(int(-1 * (e.delta / 120)), "units")
        self.root.bind_all("<MouseWheel>", on_mousewheel)

        return inner

    def _build_ui(self, root):
        """Baut alle Widgets in den übergebenen Frame (scrollbarer innerer Frame)."""

        # ── Titel ──────────────────────────────────────────
        tk.Label(root, text="Lernuhr", font=("Arial", 22, "bold"),
                 fg="#333", bg="#f0f0f0").pack(pady=(10, 0))

        # ── Kopfzeile: Sonne | Digitalanzeige | Mond ───────
        hdr = tk.Frame(root, bg="#f0f0f0")
        hdr.pack(pady=(6, 2))

        self.lbl_sun = tk.Label(hdr, text="☀", font=("Arial", 26),
                                fg="#ddd", bg="#f0f0f0")
        self.lbl_sun.pack(side=tk.LEFT, padx=18)

        self.lbl_digital = tk.Label(hdr, text="--:--",
                                    font=("Courier", 20, "bold"),
                                    fg="#111", bg="#f0f0e8",
                                    relief=tk.GROOVE, padx=12, pady=3, width=5)
        self.lbl_digital.pack(side=tk.LEFT, padx=18)

        self.lbl_moon = tk.Label(hdr, text="☽", font=("Arial", 26),
                                 fg="#ddd", bg="#f0f0f0")
        self.lbl_moon.pack(side=tk.LEFT, padx=18)

        # ── Zifferblatt ────────────────────────────────────
        self.canvas = tk.Canvas(root, width=self.CW, height=self.CH,
                                bg="#f5f5f0", highlightthickness=0)
        self.canvas.pack()
        self.face = ClockFace(self.canvas, self._cx, self._cy, self._radius)

        self.canvas.bind("<ButtonPress-1>",   self._drag_start)
        self.canvas.bind("<B1-Motion>",        self._drag_move)
        self.canvas.bind("<ButtonRelease-1>",  self._drag_end)
        self.canvas.bind("<Double-Button-1>",  self._toggle_ampm)

        # ── Optionen ───────────────────────────────────────
        opt = tk.Frame(root, bg="#f0f0f0")
        opt.pack(pady=2)
        tk.Checkbutton(opt, text="Minutenzahlen", variable=self.opt_min_nums,
                       command=self._redraw, bg="#f0f0f0").pack(side=tk.LEFT, padx=6)
        tk.Checkbutton(opt, text="24h-Ring", variable=self.opt_24h,
                       command=self._on_24h_toggle, bg="#f0f0f0").pack(side=tk.LEFT, padx=6)
        tk.Checkbutton(opt, text="Digitalanzeige", variable=self.opt_digital,
                       command=self._redraw, bg="#f0f0f0").pack(side=tk.LEFT, padx=6)
        tk.Button(opt, text="Jetzt", command=self._go_live,
                  width=6).pack(side=tk.LEFT, padx=6)
        tk.Label(opt, text="(Doppelklick = AM/PM)",
                 font=("Arial", 8), fg="#999", bg="#f0f0f0").pack(side=tk.LEFT)

        # ── Verbalisierung ─────────────────────────────────
        self.lbl_verbal = tk.Label(root, font=("Arial", 11), fg="#333",
                                   justify=tk.CENTER, bg="#f0f0f0")
        self.lbl_verbal.pack(pady=(2, 4))

        # ── Aufgabenmodus ──────────────────────────────────
        tk.Frame(root, height=2, bg="#ccc").pack(fill=tk.X, padx=20)
        tk.Label(root, text="Aufgabenmodus",
                 font=("Arial", 12, "bold"), fg="#555", bg="#f0f0f0").pack(pady=(5, 0))

        lvl_frame = tk.Frame(root, bg="#f0f0f0")
        lvl_frame.pack()
        tk.Label(lvl_frame, text="Level:", font=("Arial", 11),
                 bg="#f0f0f0").pack(side=tk.LEFT, padx=(0, 4))
        self.level_buttons = {}
        for lvl in range(1, 7):
            b = tk.Button(lvl_frame, text=str(lvl), font=("Arial", 11),
                          command=lambda l=lvl: self._select_level(l),
                          width=3, relief=tk.RAISED, bd=2)
            b.pack(side=tk.LEFT, padx=2)
            self.level_buttons[lvl] = b

        self.lbl_level_desc = tk.Label(root, font=("Arial", 9), fg="#777", bg="#f0f0f0")
        self.lbl_level_desc.pack()
        self.lbl_streak = tk.Label(root, font=("Arial", 10), fg="#555", bg="#f0f0f0")
        self.lbl_streak.pack()

        self.lbl_task = tk.Label(root, text="", font=("Arial", 14, "bold"),
                                 fg="#222", wraplength=self.CW, bg="#f0f0f0")
        self.lbl_task.pack(pady=(4, 0))

        self.lbl_hint = tk.Label(root, text="", font=("Arial", 10, "italic"),
                                 fg="#888", wraplength=self.CW, bg="#f0f0f0")
        self.lbl_hint.pack()

        btn_frame = tk.Frame(root, bg="#f0f0f0")
        btn_frame.pack(pady=4)
        tk.Button(btn_frame, text="Neue Aufgabe", width=13,
                  command=self._new_task).pack(side=tk.LEFT, padx=4)
        self.btn_check = tk.Button(btn_frame, text="Einloggen", width=13,
                                   command=self._check, state=tk.DISABLED)
        self.btn_check.pack(side=tk.LEFT, padx=4)
        self.btn_solution = tk.Button(btn_frame, text="Lösung zeigen", width=13,
                                      command=self._show_solution, state=tk.DISABLED)
        self.btn_solution.pack(side=tk.LEFT, padx=4)

        self.lbl_result = tk.Label(root, text="", font=("Arial", 13, "bold"), bg="#f0f0f0")
        self.lbl_result.pack()
        self.lbl_stats = tk.Label(root, text="", font=("Arial", 10), fg="#555", bg="#f0f0f0")
        self.lbl_stats.pack(pady=(0, 12))

        self._update_level_ui()
        self._update_streak_ui()

    # ── 24h-Toggle ────────────────────────────────────────

    def _on_24h_toggle(self):
        """24h-Ring-Toggle: steuert nur noch den Zahlenring auf dem Zifferblatt.
        Sonne/Mond und Digital sind jetzt level-gesteuert."""
        self._redraw()

    def _task_text(self, h, m):
        """Aufgabentext: ab Level 2 immer mit Tageszeit-Qualifier (Sonne/Mond aktiv)."""
        base = verbalize_short(h, m)
        if self.tasks.current_level >= 2:
            return f"Stelle ein:   {base}  {time_qualifier(h, m)}"
        return f"Stelle ein:   {base}"

    # ── Sonne / Mond (extern, level-gesteuert) ───────────────

    def _update_sun_moon(self):
        """Level 1: kein Tag/Nacht (AM/PM gleichwertig).
        Level 2+: immer aktiv, unabhängig vom 24h-Ring-Toggle."""
        if self.tasks.current_level < 2:
            self.lbl_sun.config(fg="#ddd")
            self.lbl_moon.config(fg="#ddd")
            return
        h = self.model.get_hour()
        is_day = ClockFace.DAY_START <= h < ClockFace.DAY_END
        self.lbl_sun.config(fg="#f0b800" if is_day else "#ddd")
        self.lbl_moon.config(fg="#7788bb" if not is_day else "#ddd")

    # ── Digitalanzeige (extern, level-gesteuert) ─────────────

    def _update_digital(self):
        """Level 1: 12h-Format (Kind kennt nur 1–12).
        Level 2+: 24h-Format."""
        h, m = self.model.get_24()
        if self.opt_digital.get():
            if self.tasks.current_level == 1:
                h12 = h % 12 or 12
                self.lbl_digital.config(text=f"{h12}:{m:02d}", fg="#111")
            else:
                self.lbl_digital.config(text=f"{h:02d}:{m:02d}", fg="#111")
        else:
            self.lbl_digital.config(text="--:--", fg="#bbb")

    # ── Level ─────────────────────────────────────────────

    def _update_level_ui(self):
        mu = self.tasks.max_unlocked
        cl = self.tasks.current_level
        for lvl, btn in self.level_buttons.items():
            if lvl > mu:
                btn.config(state=tk.DISABLED, bg="#e8e8e8", fg="#bbb", relief=tk.FLAT)
            elif lvl == cl:
                btn.config(state=tk.NORMAL, bg="#2266cc", fg="white", relief=tk.SUNKEN)
            else:
                btn.config(state=tk.NORMAL, bg="#ddeeff", fg="#333", relief=tk.RAISED)
        self.lbl_level_desc.config(text=LEVEL_DESCRIPTIONS.get(cl, ""))

    def _select_level(self, lvl):
        if lvl <= self.tasks.max_unlocked:
            self.tasks.current_level = lvl
            self._update_level_ui()
            self._redraw()   # Sonne/Mond + Digital sofort anpassen
            if self.tasks.active:
                h, m = self.tasks.target
                self.lbl_task.config(text=self._task_text(h, m))

    def _update_streak_ui(self):
        self.lbl_streak.config(text=self.tasks.streak_display())

    # ── Uhrsteuerung ──────────────────────────────────────

    def _go_live(self):
        self.model.live_mode = True

    def _get_angle(self, x, y):
        return math.degrees(math.atan2(x - self._cx, -(y - self._cy))) % 360

    def _toggle_ampm(self, event=None):
        self.model.total_minutes = (self.model.total_minutes + 720) % 1440
        self.model.live_mode = False
        self._redraw()

    def _drag_start(self, event):
        angle = self._get_angle(event.x, event.y)
        self._drag_hand = self.face.nearest_hand(angle, self.model)
        self.model.live_mode = False

    def _drag_move(self, event):
        if self._drag_hand is None:
            return
        angle = self._get_angle(event.x, event.y)

        if self._drag_hand == "minute":
            new_m = int(round(angle / 6)) % 60
            old_m = self.model.get_minute()
            delta = new_m - old_m
            if delta > 30:
                delta -= 60
            elif delta < -30:
                delta += 60
            self.model.total_minutes = (self.model.total_minutes + delta) % 1440
            self.model.second = 0
        else:
            raw_h12 = (angle / 30) % 12
            snapped_h12 = int(round(raw_h12)) % 12
            cur_h12_cont = (self.model.total_minutes / 60) % 12
            delta_h12 = snapped_h12 - cur_h12_cont
            if delta_h12 > 6:
                delta_h12 -= 12
            elif delta_h12 < -6:
                delta_h12 += 12
            delta_minutes = round(delta_h12 * 60)
            new_total = (self.model.total_minutes + delta_minutes) % 1440
            new_h = int(new_total // 60)
            cur_m = self.model.get_minute()
            self.model.set_time(new_h, cur_m)

        self._redraw()

    def _drag_end(self, event):
        self._drag_hand = None

    # ── Aufgabenmodus ─────────────────────────────────────

    def _new_task(self):
        self.tasks.new_task()
        self._show_hint = False
        h, m = self.tasks.target
        self.lbl_task.config(text=self._task_text(h, m), fg="#222")
        self.lbl_hint.config(text="")
        self.lbl_result.config(text="")
        self.btn_check.config(state=tk.NORMAL)
        self.btn_solution.config(state=tk.DISABLED)
        self._update_streak_ui()
        self._redraw()

    def _check(self):
        h, m = self.model.get_24()
        th, tm = self.tasks.target

        # Level 1: AM/PM immer gleichwertig (12h-Uhr unterscheidet nicht;
        # Sonne/Mond sind auf L1 ausgeblendet, also kein Hinweis auf Tag/Nacht)
        if self.tasks.current_level == 1 and h % 12 == th % 12 and m == tm:
            h = th

        result = self.tasks.check(h, m)
        self._update_streak_ui()
        self.lbl_stats.config(
            text=f"Richtig: {self.tasks.total_correct}     Falsch: {self.tasks.total_wrong}"
        )

        if result is None:
            self.lbl_result.config(text="Zuerst eine Aufgabe starten!", fg="#cc6600")
        elif result == "levelup":
            self.lbl_result.config(
                text=f"Richtig! Level {self.tasks.max_unlocked} freigeschaltet! 🎉",
                fg="#006600"
            )
            self.lbl_hint.config(text="")
            self.btn_check.config(state=tk.DISABLED)
            self.btn_solution.config(state=tk.DISABLED)
            self._update_level_ui()
        elif result is True:
            self.lbl_result.config(text="Richtig! ✓", fg="#006600")
            self.lbl_hint.config(text="")
            self.btn_check.config(state=tk.DISABLED)
            self.btn_solution.config(state=tk.DISABLED)
        else:
            self.lbl_result.config(
                text="Noch nicht ganz – versuch es nochmal!", fg="#cc4400"
            )
            self.lbl_hint.config(text=verbalize_hint(*self.tasks.target))
            self._show_hint = True
            self.btn_solution.config(state=tk.NORMAL)
        self._redraw()

    def _show_solution(self):
        th, tm = self.tasks.target
        self.model.set_time(th, tm)
        self.model.live_mode = False
        self.tasks.active = False
        self._show_hint = False
        self.lbl_hint.config(text="")
        self.lbl_result.config(
            text=f"Lösung: {verbalize_short(th, tm)}  ({th:02d}:{tm:02d})",
            fg="#666"
        )
        self.btn_check.config(state=tk.DISABLED)
        self.btn_solution.config(state=tk.DISABLED)
        self._redraw()

    # ── Tick & Redraw ─────────────────────────────────────

    def _redraw(self):
        hint_h, hint_m = None, None
        if self._show_hint and self.tasks.active:
            hint_h, hint_m = self.tasks.target
        self.face.draw(
            self.model,
            show_min_nums=self.opt_min_nums.get(),
            show_24h=self.opt_24h.get(),
            hint_h=hint_h,
            hint_m=hint_m,
        )
        h, m = self.model.get_24()
        self.lbl_verbal.config(text=verbalize_all(h, m))
        self._update_digital()
        self._update_sun_moon()

    def _tick(self):
        self.model.update()
        self._redraw()
        self.root.after(1000, self._tick)


# ══════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════

if __name__ == "__main__":
    root = tk.Tk()
    LernuhrApp(root)
    root.mainloop()
