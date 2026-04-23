

import tkinter as tk
from tkinter import font as tkfont
import threading
import math
import socket
import time
import re

# ── Safe import for speech_recognition ──────────────────────────────────────
try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False

print("--- IoT HOME CONTROLLER STARTING ---", flush=True)

# ── Network config ───────────────────────────────────────────────────────────
ESP32_IP = "10.147.91.101"   # ← Change to your ESP32's IP
PORT     = 12345
sock     = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# ── Device state ─────────────────────────────────────────────────────────────
DEVICES = {
    "light":  False,
    "fan":    False,
    "tv":     False,
    "heater": False,
}

# ── Device metadata (icons, GPIO labels, colors) ─────────────────────────────
DEVICE_META = {
    "light":  {"icon": "💡", "gpio": "GPIO 18", "on_color": "#f9e2af", "off_color": "#45475a"},
    "fan":    {"icon": "🌀", "gpio": "GPIO 19", "on_color": "#94e2d5", "off_color": "#585b70"},
    "tv":     {"icon": "📺", "gpio": "GPIO 21", "on_color": "#89dceb", "off_color": "#181825"},
    "heater": {"icon": "🔥", "gpio": "GPIO 22", "on_color": "#f38ba8", "off_color": "#45475a"},
}

# ============================================================
#  COMMAND MAP  — (spoken phrase) → (device, state)
# ============================================================
COMMAND_MAP = {
    # LIGHT — ON
    "light on": ("light", True), "lights on": ("light", True),
    "turn on light": ("light", True), "turn on the light": ("light", True),
    "turn on lights": ("light", True), "switch on light": ("light", True),
    "light switch on": ("light", True), "bulb on": ("light", True),
    "lamp on": ("light", True), "tube on": ("light", True),
    "tube light on": ("light", True), "on karo light": ("light", True),
    "light on karo": ("light", True), "chalu karo light": ("light", True),
    "light chalu karo": ("light", True), "roshan karo": ("light", True),
    "please turn on the light": ("light", True), "turn light on": ("light", True),
    "switch the light on": ("light", True), "make the light on": ("light", True),

    # LIGHT — OFF
    "light off": ("light", False), "lights off": ("light", False),
    "turn off light": ("light", False), "turn off the light": ("light", False),
    "turn off lights": ("light", False), "switch off light": ("light", False),
    "light switch off": ("light", False), "bulb off": ("light", False),
    "lamp off": ("light", False), "tube off": ("light", False),
    "tube light off": ("light", False), "off karo light": ("light", False),
    "light off karo": ("light", False), "band karo light": ("light", False),
    "light band karo": ("light", False), "turn light off": ("light", False),
    "switch the light off": ("light", False), "make the light off": ("light", False),

    # FAN — ON
    "fan on": ("fan", True), "turn on fan": ("fan", True),
    "turn on the fan": ("fan", True), "switch on fan": ("fan", True),
    "start fan": ("fan", True), "start the fan": ("fan", True),
    "ceiling fan on": ("fan", True), "cooler on": ("fan", True),
    "fan chalu karo": ("fan", True), "fan on karo": ("fan", True),
    "chalu karo fan": ("fan", True), "turn fan on": ("fan", True),
    "switch the fan on": ("fan", True), "please turn on the fan": ("fan", True),

    # FAN — OFF
    "fan off": ("fan", False), "turn off fan": ("fan", False),
    "turn off the fan": ("fan", False), "switch off fan": ("fan", False),
    "stop fan": ("fan", False), "stop the fan": ("fan", False),
    "ceiling fan off": ("fan", False), "cooler off": ("fan", False),
    "fan band karo": ("fan", False), "fan off karo": ("fan", False),
    "band karo fan": ("fan", False), "turn fan off": ("fan", False),

    # TV — ON
    "tv on": ("tv", True), "turn on tv": ("tv", True),
    "turn on the tv": ("tv", True), "switch on tv": ("tv", True),
    "television on": ("tv", True), "start tv": ("tv", True),
    "open tv": ("tv", True), "tv chalu karo": ("tv", True),
    "tv on karo": ("tv", True), "turn tv on": ("tv", True),
    "switch the tv on": ("tv", True), "please turn on the tv": ("tv", True),
    "turn on television": ("tv", True),

    # TV — OFF
    "tv off": ("tv", False), "turn off tv": ("tv", False),
    "turn off the tv": ("tv", False), "switch off tv": ("tv", False),
    "television off": ("tv", False), "stop tv": ("tv", False),
    "close tv": ("tv", False), "tv band karo": ("tv", False),
    "tv off karo": ("tv", False), "turn tv off": ("tv", False),
    "turn off television": ("tv", False),

    # HEATER — ON
    "heater on": ("heater", True), "turn on heater": ("heater", True),
    "turn on the heater": ("heater", True), "switch on heater": ("heater", True),
    "start heater": ("heater", True), "geyser on": ("heater", True),
    "warmer on": ("heater", True), "heater chalu karo": ("heater", True),
    "heater on karo": ("heater", True), "turn heater on": ("heater", True),
    "please turn on the heater": ("heater", True),

    # HEATER — OFF
    "heater off": ("heater", False), "turn off heater": ("heater", False),
    "turn off the heater": ("heater", False), "switch off heater": ("heater", False),
    "stop heater": ("heater", False), "geyser off": ("heater", False),
    "warmer off": ("heater", False), "heater band karo": ("heater", False),
    "heater off karo": ("heater", False), "turn heater off": ("heater", False),

    # ALL — ON
    "all on": ("ALL", True), "everything on": ("ALL", True),
    "turn on all": ("ALL", True), "switch on all": ("ALL", True),
    "all devices on": ("ALL", True), "sab on karo": ("ALL", True),
    "sab chalu karo": ("ALL", True), "turn everything on": ("ALL", True),
    "turn on everything": ("ALL", True),

    # ALL — OFF
    "all off": ("ALL", False), "everything off": ("ALL", False),
    "turn off all": ("ALL", False), "switch off all": ("ALL", False),
    "all devices off": ("ALL", False), "sab off karo": ("ALL", False),
    "sab band karo": ("ALL", False), "shut everything": ("ALL", False),
    "shut everything off": ("ALL", False), "turn everything off": ("ALL", False),
    "turn off everything": ("ALL", False),
}

# Words stripped from spoken text before matching
FILLERS = [
    "please", "can you", "could you", "would you", "will you",
    "i want to", "i want the", "i need to", "i need the",
    "hey", "okay", "ok", "um", "uh", "just", "kindly", "now",
    "immediately", "quickly", "the",
]


def normalize(text: str) -> str:
    """Lowercase, strip fillers, collapse whitespace."""
    text = text.lower().strip()
    # Remove punctuation
    text = re.sub(r"[^\w\s]", "", text)
    for f in sorted(FILLERS, key=len, reverse=True):  # longest first
        text = re.sub(r"\b" + re.escape(f) + r"\b", " ", text)
    return " ".join(text.split())


def match_command(raw_text: str):
    """
    Multi-stage matching — returns (device, state) or None.
    Stage 1:  Exact match on normalized text
    Stage 2:  Longest substring match (handles extra filler words)
    Stage 3:  Token overlap — find best key by shared word count
    """
    text = normalize(raw_text)
    if not text:
        return None

    # Stage 1 — exact
    if text in COMMAND_MAP:
        return COMMAND_MAP[text]

    # Stage 2 — longest key that appears as substring
    best_key, best_val = "", None
    for key, val in COMMAND_MAP.items():
        if key in text and len(key) > len(best_key):
            best_key, best_val = key, val
    if best_val is not None:
        return best_val

    # Stage 3 — token overlap scoring
    words = set(text.split())
    best_score, best_val = 0, None
    for key, val in COMMAND_MAP.items():
        key_words = set(key.split())
        overlap = len(words & key_words)
        if overlap == 0:
            continue
        # Score = overlap / key_words (recall) — prefer keys that are mostly covered
        score = overlap / len(key_words)
        if score > best_score and score >= 0.75:  # ≥75% of key words heard
            best_score, best_val = score, val
    return best_val  # None if nothing matched


# ============================================================
#  THEME COLOURS
# ============================================================
BG       = "#0f0f1a"
SURFACE  = "#1a1a2e"
CARD     = "#16213e"
CARD_ON  = "#1a2744"
ACCENT   = "#4f8ef7"
ACCENT2  = "#7c3aed"
SUCCESS  = "#22c55e"
DANGER   = "#ef4444"
WARNING  = "#f59e0b"
TEXT_PRI = "#e2e8f0"
TEXT_SEC = "#94a3b8"
TEXT_DIM = "#475569"
MIC_IDLE = "#1e293b"
MIC_LIVE = "#dc2626"
MIC_RING = "#4f8ef7"


# ============================================================
#  VOICE WINDOW  — fully thread-safe
# ============================================================
class VoiceWindow(tk.Toplevel):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller     = controller
        if not SR_AVAILABLE:
            self._show_no_sr()
            return

        self.recognizer      = sr.Recognizer()
        self.is_listening    = False   # guard against double-click
        self.continuous_mode = False
        self.pulse_job       = None
        self.pulse_phase     = 0

        self._build_ui()
        # Warm up mic in background
        threading.Thread(target=self._warmup_mic, daemon=True).start()

    # ── NO SR fallback ──────────────────────────────────────────────────────
    def _show_no_sr(self):
        self.title("Voice Control — Unavailable")
        self.geometry("380x160")
        self.configure(bg=BG)
        tk.Label(self, text="⚠  speech_recognition not installed",
                 font=("Helvetica", 12, "bold"), bg=BG, fg=WARNING,
                 wraplength=340).pack(pady=30)
        tk.Label(self, text="Run:  pip install SpeechRecognition pyaudio",
                 font=("Courier", 10), bg=BG, fg=TEXT_SEC).pack()

    # ── Build UI ─────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.title("Voice Control")
        self.geometry("460x560")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Title bar
        hdr = tk.Frame(self, bg=SURFACE, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🎙  VOICE CONTROL",
                 font=("Helvetica", 15, "bold"),
                 bg=SURFACE, fg=TEXT_PRI).pack()
        tk.Label(hdr, text="Say a command clearly into your microphone",
                 font=("Helvetica", 9), bg=SURFACE, fg=TEXT_DIM).pack()

        # Mic canvas
        self.mic_canvas = tk.Canvas(self, width=200, height=200,
                                     bg=BG, highlightthickness=0)
        self.mic_canvas.pack(pady=(22, 4))

        # Outer ring (pulse animation target)
        self.ring3  = self.mic_canvas.create_oval(20,  20,  180, 180,
                                                   outline=MIC_RING, width=2, fill="")
        self.ring2  = self.mic_canvas.create_oval(32,  32,  168, 168,
                                                   outline=MIC_RING, width=2, fill="")
        self.ring1  = self.mic_canvas.create_oval(44,  44,  156, 156,
                                                   outline=MIC_RING, width=2, fill="")
        self.mic_bg = self.mic_canvas.create_oval(55,  55,  145, 145,
                                                   fill=MIC_IDLE, outline=ACCENT, width=2)
        self.mic_lbl = self.mic_canvas.create_text(100, 100, text="🎤",
                                                    font=("Helvetica", 30))
        self.mic_canvas.bind("<Button-1>", lambda e: self._on_mic_click())
        self.mic_canvas.config(cursor="hand2")
        # Hide rings initially
        for r in (self.ring1, self.ring2, self.ring3):
            self.mic_canvas.itemconfig(r, state="hidden")

        # Status label
        self.status_var = tk.StringVar(value="Warming up microphone…")
        tk.Label(self, textvariable=self.status_var,
                 font=("Helvetica", 11, "bold"),
                 bg=BG, fg=TEXT_PRI, wraplength=420).pack(pady=(2, 0))

        # Heard text
        self.heard_var = tk.StringVar(value="")
        tk.Label(self, textvariable=self.heard_var,
                 font=("Helvetica", 10, "italic"),
                 bg=BG, fg=ACCENT, wraplength=420).pack(pady=2)

        # Result label
        self.result_var = tk.StringVar(value="")
        self.result_lbl = tk.Label(self, textvariable=self.result_var,
                                   font=("Helvetica", 12, "bold"),
                                   bg=BG, fg=SUCCESS, wraplength=420)
        self.result_lbl.pack(pady=2)

        # Continuous mode toggle
        cont_frame = tk.Frame(self, bg=BG)
        cont_frame.pack(pady=6)
        self.cont_var = tk.BooleanVar(value=False)
        tk.Checkbutton(cont_frame, text="  Continuous Listening Mode",
                       variable=self.cont_var, command=self._toggle_continuous,
                       bg=BG, fg=TEXT_SEC, activebackground=BG,
                       selectcolor=SURFACE, font=("Helvetica", 9),
                       cursor="hand2").pack()

        # Hints
        hint_frame = tk.Frame(self, bg=SURFACE, padx=14, pady=10)
        hint_frame.pack(fill="x", side="bottom", padx=18, pady=14)
        hints = [
            ("💡", "turn on light / light off"),
            ("🌀", "fan on / stop fan"),
            ("📺", "turn on tv / tv off"),
            ("🔥", "turn on heater / heater off"),
            ("🏠", "all on / everything off"),
        ]
        tk.Label(hint_frame, text="Example Commands",
                 font=("Helvetica", 8, "bold"), bg=SURFACE,
                 fg=TEXT_DIM).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))
        for i, (icon, phrase) in enumerate(hints):
            tk.Label(hint_frame, text=icon, font=("Helvetica", 10),
                     bg=SURFACE, fg=TEXT_PRI).grid(row=i+1, column=0, sticky="w", padx=(0, 8))
            tk.Label(hint_frame, text=phrase, font=("Courier", 9),
                     bg=SURFACE, fg=TEXT_SEC).grid(row=i+1, column=1, sticky="w")

    # ── Thread-safe UI helpers ────────────────────────────────────────────────
    def _ui(self, fn, *args, **kwargs):
        """Schedule fn(*args, **kwargs) on the main thread safely."""
        try:
            self.after(0, lambda: fn(*args, **kwargs))
        except Exception:
            pass  # window may be destroyed

    def _set_status(self, msg, color=TEXT_PRI):
        self._ui(self.status_var.set, msg)
        self._ui(lambda: None)  # no-op flush
        try:
            self.after(0, lambda: self.status_var.set(msg))
        except Exception:
            pass

    def _set_heard(self, msg):
        try:
            self.after(0, lambda: self.heard_var.set(msg))
        except Exception:
            pass

    def _set_result(self, msg, success=True):
        color = SUCCESS if success else DANGER
        try:
            self.after(0, lambda: [self.result_var.set(msg),
                                    self.result_lbl.config(fg=color)])
        except Exception:
            pass

    # ── Mic warm-up ──────────────────────────────────────────────────────────
    def _warmup_mic(self):
        try:
            with sr.Microphone() as source:
                self.recognizer.energy_threshold = 300
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            self._ui(self.status_var.set, "Ready — click mic or speak")
            self._ui(self.mic_canvas.itemconfig, self.mic_bg,
                     fill=MIC_IDLE, outline=ACCENT)
        except Exception as e:
            self._ui(self.status_var.set, f"Mic error: {e}")
            print(f"[Mic Warmup Error] {e}", flush=True)

    # ── Clicking mic button ───────────────────────────────────────────────────
    def _on_mic_click(self):
        if not SR_AVAILABLE:
            return
        if self.is_listening:
            return  # already running — ignore click
        self._start_listening()

    def _start_listening(self):
        self.is_listening = True
        self._ui(self.status_var.set, "🎙  Listening…")
        self._ui(self.heard_var.set, "")
        self._ui(self.result_var.set, "")
        self._ui(self.mic_canvas.itemconfig, self.mic_bg,
                 fill=MIC_LIVE, outline=MIC_LIVE)
        self._start_pulse()
        threading.Thread(target=self._listen_thread, daemon=True).start()

    # ── Pulse animation ───────────────────────────────────────────────────────
    def _start_pulse(self):
        self.pulse_phase = 0
        self._animate_pulse()

    def _animate_pulse(self):
        if not self.is_listening:
            # hide rings when done
            try:
                for r in (self.ring1, self.ring2, self.ring3):
                    self.mic_canvas.itemconfig(r, state="hidden")
            except Exception:
                pass
            return

        self.pulse_phase = (self.pulse_phase + 1) % 30
        alpha_vals = [
            max(0, 1 - (self.pulse_phase       ) / 30),
            max(0, 1 - (self.pulse_phase + 10  ) / 30),
            max(0, 1 - (self.pulse_phase + 20  ) / 30),
        ]

        def _hex_alpha(base_color, alpha):
            # Blend base_color toward BG (#0f0f1a) by alpha
            def parse(c): return int(c, 16)
            r1,g1,b1 = parse(base_color[1:3]),parse(base_color[3:5]),parse(base_color[5:7])
            r2,g2,b2 = parse(BG[1:3]),       parse(BG[3:5]),       parse(BG[5:7])
            r = int(r1*alpha + r2*(1-alpha))
            g = int(g1*alpha + g2*(1-alpha))
            b = int(b1*alpha + b2*(1-alpha))
            return f"#{r:02x}{g:02x}{b:02x}"

        try:
            for ring, a in zip((self.ring1, self.ring2, self.ring3), alpha_vals):
                c = _hex_alpha(MIC_LIVE, a)
                self.mic_canvas.itemconfig(ring, outline=c,
                                           state="normal" if a > 0.05 else "hidden")
            self.pulse_job = self.after(50, self._animate_pulse)
        except Exception:
            pass  # window closed

    def _stop_pulse(self):
        if self.pulse_job:
            try:
                self.after_cancel(self.pulse_job)
            except Exception:
                pass
            self.pulse_job = None
        try:
            for r in (self.ring1, self.ring2, self.ring3):
                self.mic_canvas.itemconfig(r, state="hidden")
            self.mic_canvas.itemconfig(self.mic_bg,
                                        fill=MIC_IDLE, outline=ACCENT)
        except Exception:
            pass

    # ── Listen thread (background) ────────────────────────────────────────────
    def _listen_thread(self):
        audio = None
        try:
            # Fresh Microphone every time — avoids stale stream bugs
            with sr.Microphone() as source:
                # Brief re-calibration each cycle
                self.recognizer.dynamic_energy_threshold = True
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                try:
                    audio = self.recognizer.listen(
                        source,
                        timeout=6,           # wait up to 6 s for speech to start
                        phrase_time_limit=6, # capture up to 6 s of speech
                    )
                except sr.WaitTimeoutError:
                    self._ui(self.status_var.set, "⏱  No speech detected — try again")
                    return

        except Exception as e:
            self._ui(self.status_var.set, f"Mic error: {e}")
            print(f"[Mic Error] {e}", flush=True)
            return
        finally:
            # Always release the listening state so UI resets
            self.is_listening = False
            self._ui(self._stop_pulse)
            # If continuous mode is on and we got speech, _process_audio will
            # decide whether to restart; otherwise restart from here on timeout
            if audio is None and self.cont_var.get():
                self._ui(self._auto_restart)

        if audio is None:
            return

        # ── Recognition ──────────────────────────────────────────────────────
        self._ui(self.status_var.set, "🔍  Recognising…")
        text = ""
        try:
            text = self.recognizer.recognize_google(
                audio, language="en-IN", show_all=False)
        except sr.UnknownValueError:
            self._ui(self.status_var.set, "😕  Couldn't understand — speak clearly")
            if self.cont_var.get():
                self._ui(self.after, 1200, self._auto_restart)
            return
        except sr.RequestError:
            # No internet — try offline Vosk
            try:
                text = self.recognizer.recognize_vosk(audio)
            except Exception:
                self._ui(self.status_var.set,
                         "🌐  No internet & no offline engine found")
                return
        except Exception as e:
            self._ui(self.status_var.set, f"Error: {e}")
            print(f"[Recognize Error] {e}", flush=True)
            return

        print(f"[Voice] Heard: {text}", flush=True)
        self._ui(self.heard_var.set, f'🗣  Heard: "{text}"')

        # ── Match & dispatch (schedule on main thread) ────────────────────────
        self._ui(self._dispatch_command, text)

    def _dispatch_command(self, text):
        """Called ON the main thread — safe to update all UI."""
        result = match_command(text)
        if result is None:
            self.status_var.set("❌  Command not recognised")
            self.result_var.set("")
            self.result_lbl.config(fg=DANGER)
            self.controller.set_status(f'Not recognised: "{text}"', error=True)
        else:
            device, state = result
            self.controller.process_voice_command(device, state, self)
        # Auto-continue listening?
        if self.cont_var.get():
            self.after(800, self._auto_restart)

    def _auto_restart(self):
        if not self.winfo_exists():
            return
        if not self.is_listening and self.cont_var.get():
            self._start_listening()

    def _toggle_continuous(self):
        if self.cont_var.get() and not self.is_listening:
            self._start_listening()

    # ── Window close ─────────────────────────────────────────────────────────
    def _on_close(self):
        self.continuous_mode = False
        self.cont_var.set(False)
        if self.pulse_job:
            try:
                self.after_cancel(self.pulse_job)
            except Exception:
                pass
        self.destroy()


# ============================================================
#  DEVICE CARD WIDGET
# ============================================================
class DeviceCard(tk.Frame):
    def __init__(self, parent, device, on_toggle, **kwargs):
        super().__init__(parent, bg=CARD, bd=0, relief="flat", **kwargs)
        self.device     = device
        self.on_toggle  = on_toggle
        meta            = DEVICE_META[device]
        self.on_color   = meta["on_color"]
        self.off_color  = meta["off_color"]

        self.config(cursor="hand2")
        self.bind("<Button-1>", self._clicked)

        # Card top gradient bar
        self.accent_bar = tk.Frame(self, height=4, bg=TEXT_DIM)
        self.accent_bar.pack(fill="x")
        self.accent_bar.bind("<Button-1>", self._clicked)

        body = tk.Frame(self, bg=CARD, padx=16, pady=12)
        body.pack(fill="both", expand=True)
        body.bind("<Button-1>", self._clicked)

        # Icon + label row
        top = tk.Frame(body, bg=CARD)
        top.pack(fill="x")
        top.bind("<Button-1>", self._clicked)

        self.icon_lbl = tk.Label(top, text=meta["icon"],
                                  font=("Helvetica", 22), bg=CARD, fg=TEXT_PRI)
        self.icon_lbl.pack(side="left")
        self.icon_lbl.bind("<Button-1>", self._clicked)

        info = tk.Frame(top, bg=CARD)
        info.pack(side="left", padx=(10, 0))
        info.bind("<Button-1>", self._clicked)

        self.name_lbl = tk.Label(info, text=device.upper(),
                                  font=("Helvetica", 11, "bold"),
                                  bg=CARD, fg=TEXT_PRI)
        self.name_lbl.pack(anchor="w")
        self.name_lbl.bind("<Button-1>", self._clicked)

        tk.Label(info, text=meta["gpio"], font=("Helvetica", 8),
                 bg=CARD, fg=TEXT_DIM).pack(anchor="w")

        # Toggle switch (right side)
        self.toggle_canvas = tk.Canvas(top, width=52, height=26,
                                        bg=CARD, highlightthickness=0)
        self.toggle_canvas.pack(side="right")
        self.toggle_canvas.bind("<Button-1>", self._clicked)
        self.track = self.toggle_canvas.create_rounded_rectangle = None
        self._build_toggle()

        # State label
        self.state_var = tk.StringVar(value="OFF")
        self.state_lbl = tk.Label(body, textvariable=self.state_var,
                                   font=("Helvetica", 9, "bold"),
                                   bg=CARD, fg=DANGER)
        self.state_lbl.pack(anchor="e", pady=(4, 0))
        self.state_lbl.bind("<Button-1>", self._clicked)

        self.refresh()

    def _build_toggle(self):
        c = self.toggle_canvas
        # Track
        self.t_track  = c.create_rectangle(2, 6, 50, 20,
                                            fill=TEXT_DIM, outline="", width=0)
        # Knob
        self.t_knob   = c.create_oval(2, 3, 23, 23,
                                       fill=TEXT_SEC, outline="")

    def _clicked(self, event=None):
        self.on_toggle(self.device, not DEVICES[self.device])

    def refresh(self):
        state = DEVICES[self.device]
        meta  = DEVICE_META[self.device]

        # Accent bar
        self.accent_bar.config(bg=meta["on_color"] if state else TEXT_DIM)

        # Toggle animation
        c = self.toggle_canvas
        if state:
            c.itemconfig(self.t_track, fill=ACCENT)
            c.coords(self.t_knob, 29, 3, 50, 23)
            c.itemconfig(self.t_knob, fill="#ffffff")
        else:
            c.itemconfig(self.t_track, fill=TEXT_DIM)
            c.coords(self.t_knob, 2, 3, 23, 23)
            c.itemconfig(self.t_knob, fill=TEXT_SEC)

        # State text
        self.state_var.set("ON ●" if state else "OFF ●")
        self.state_lbl.config(fg=SUCCESS if state else DANGER)

        # Card background
        self.config(bg=CARD_ON if state else CARD)
        for child in self.winfo_children():
            try:
                if isinstance(child, tk.Frame):
                    child.config(bg=CARD_ON if state else CARD)
                    for c2 in child.winfo_children():
                        try:
                            c2.config(bg=CARD_ON if state else CARD)
                            for c3 in c2.winfo_children():
                                try:
                                    c3.config(bg=CARD_ON if state else CARD)
                                except Exception:
                                    pass
                        except Exception:
                            pass
            except Exception:
                pass


# ============================================================
#  MAIN DASHBOARD
# ============================================================
class SmartHomeDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Home — IoT Controller")
        self.root.geometry("860x680")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.minsize(700, 580)

        self.voice_win  = None
        self.fan_angle  = 0
        self.fan_job    = None
        self.log_items  = []          # command history

        self._build_ui()
        self._start_clock()

    # ── Build UI ─────────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Top header ──────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg=SURFACE, pady=0)
        header.pack(fill="x")

        header_inner = tk.Frame(header, bg=SURFACE, pady=14, padx=24)
        header_inner.pack(fill="x")

        left = tk.Frame(header_inner, bg=SURFACE)
        left.pack(side="left")

        tk.Label(left, text="🏠  Smart Home Controller",
                 font=("Helvetica", 17, "bold"), bg=SURFACE, fg=TEXT_PRI).pack(anchor="w")

        self.esp_lbl = tk.Label(
            left, text=f"ESP32  {ESP32_IP}:{PORT}  |  UDP",
            font=("Helvetica", 9), bg=SURFACE, fg=TEXT_DIM)
        self.esp_lbl.pack(anchor="w")

        right = tk.Frame(header_inner, bg=SURFACE)
        right.pack(side="right")

        self.clock_var = tk.StringVar()
        tk.Label(right, textvariable=self.clock_var,
                 font=("Helvetica", 10), bg=SURFACE, fg=TEXT_DIM).pack(anchor="e")

        # ── Status bar ──────────────────────────────────────────────────────
        status_frame = tk.Frame(self.root, bg=CARD, pady=0)
        status_frame.pack(fill="x", padx=0)

        self.status_icon = tk.Label(status_frame, text="●",
                                     font=("Helvetica", 14), bg=CARD, fg=TEXT_DIM)
        self.status_icon.pack(side="left", padx=(16, 6), pady=8)

        self.status_var = tk.StringVar(value="System ready.  Use buttons or voice to control devices.")
        self.status_lbl = tk.Label(status_frame, textvariable=self.status_var,
                                    font=("Helvetica", 10), bg=CARD, fg=TEXT_SEC)
        self.status_lbl.pack(side="left", pady=8)

        # ── Control buttons ──────────────────────────────────────────────────
        ctrl_outer = tk.Frame(self.root, bg=BG)
        ctrl_outer.pack(fill="x", padx=24, pady=(14, 8))

        btn_cfg = dict(font=("Helvetica", 10, "bold"), relief="flat",
                       padx=18, pady=10, cursor="hand2", bd=0)

        self.mic_btn = tk.Button(
            ctrl_outer, text="🎤  Voice Control",
            command=self.open_voice_window,
            bg=ACCENT, fg="#ffffff",
            activebackground=ACCENT2,
            activeforeground="#ffffff",
            **btn_cfg)
        self.mic_btn.pack(side="left", padx=(0, 8))

        tk.Button(ctrl_outer, text="⚡ All ON",
                  command=self.all_on,
                  bg=SUCCESS, fg="#0f1a0f",
                  activebackground="#16a34a",
                  **btn_cfg).pack(side="left", padx=4)

        tk.Button(ctrl_outer, text="⏻  All OFF",
                  command=self.all_off,
                  bg=DANGER, fg="#1a0000",
                  activebackground="#b91c1c",
                  **btn_cfg).pack(side="left", padx=4)

        # Device count badge (right)
        self.active_cnt = tk.Label(ctrl_outer, text="0 / 4  active",
                                    font=("Helvetica", 9, "bold"),
                                    bg=BG, fg=TEXT_DIM)
        self.active_cnt.pack(side="right")

        # ── Device grid ──────────────────────────────────────────────────────
        grid_outer = tk.Frame(self.root, bg=BG)
        grid_outer.pack(fill="both", expand=True, padx=24, pady=(4, 8))

        grid_outer.columnconfigure(0, weight=1)
        grid_outer.columnconfigure(1, weight=1)
        grid_outer.rowconfigure(0, weight=1)
        grid_outer.rowconfigure(1, weight=1)

        self.cards = {}
        devices_list = list(DEVICES.keys())
        positions    = [(0, 0), (0, 1), (1, 0), (1, 1)]
        for dev, (row, col) in zip(devices_list, positions):
            card = DeviceCard(grid_outer, dev, self.toggle_device)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            self.cards[dev] = card

        # ── Command history log ───────────────────────────────────────────────
        log_frame = tk.Frame(self.root, bg=SURFACE, pady=0)
        log_frame.pack(fill="x", padx=0, side="bottom")

        log_top = tk.Frame(log_frame, bg=SURFACE, padx=16, pady=6)
        log_top.pack(fill="x")
        tk.Label(log_top, text="📋  Command Log",
                 font=("Helvetica", 9, "bold"), bg=SURFACE, fg=TEXT_DIM).pack(side="left")

        tk.Button(log_top, text="Clear",
                  command=self._clear_log,
                  font=("Helvetica", 8), bg=SURFACE, fg=TEXT_DIM,
                  relief="flat", cursor="hand2",
                  activebackground=CARD).pack(side="right")

        self.log_text = tk.Text(log_frame, height=4, bg=SURFACE,
                                 fg=TEXT_SEC, font=("Courier", 9),
                                 relief="flat", bd=0, padx=14, pady=6,
                                 state="disabled", wrap="word",
                                 insertbackground=TEXT_SEC)
        self.log_text.pack(fill="x")

        # Tag colours for log
        self.log_text.tag_config("success", foreground=SUCCESS)
        self.log_text.tag_config("error",   foreground=DANGER)
        self.log_text.tag_config("info",    foreground=ACCENT)
        self.log_text.tag_config("time",    foreground=TEXT_DIM)

    # ── Utility ──────────────────────────────────────────────────────────────
    def _start_clock(self):
        def tick():
            self.clock_var.set(time.strftime("%A  %H:%M:%S"))
            self.root.after(1000, tick)
        tick()

    def _log(self, msg, tag="info"):
        ts = time.strftime("%H:%M:%S")
        self.log_text.config(state="normal")
        self.log_text.insert("end", f"[{ts}]  ", "time")
        self.log_text.insert("end", msg + "\n", tag)
        self.log_text.config(state="disabled")
        self.log_text.see("end")

    def _clear_log(self):
        self.log_text.config(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.config(state="disabled")

    def set_status(self, msg, error=False, success=False):
        """Thread-safe status bar update."""
        self.root.after(0, self._do_set_status, msg, error, success)

    def _do_set_status(self, msg, error, success):
        self.status_var.set(msg)
        if error:
            self.status_icon.config(fg=DANGER)
            self.status_lbl.config(fg=WARNING)
        elif success:
            self.status_icon.config(fg=SUCCESS)
            self.status_lbl.config(fg=SUCCESS)
        else:
            self.status_icon.config(fg=TEXT_DIM)
            self.status_lbl.config(fg=TEXT_SEC)

    # ── Device control ────────────────────────────────────────────────────────
    def toggle_device(self, name, state, source="Button"):
        """Toggle a device and send UDP command to ESP32."""
        DEVICES[name] = state
        command = f"{name}_{'on' if state else 'off'}"

        # ── UDP send with retry (up to 3 attempts) ───────────────────────────
        udp_ok = False
        last_err = None
        for attempt in range(1, 4):
            try:
                sock.sendto(command.encode(), (ESP32_IP, PORT))
                print(f"[UDP] Sent: {command}  →  {ESP32_IP}:{PORT}  (attempt {attempt})", flush=True)
                udp_ok = True
                break
            except Exception as e:
                last_err = e
                print(f"[UDP Error] attempt {attempt}: {e}", flush=True)

        if not udp_ok:
            msg = f"❌ UDP failed after 3 tries: {last_err}"
            self._do_set_status(msg, error=True, success=False)
            self._log(msg, "error")
        else:
            # Show UDP confirmation in status bar
            udp_msg = f"📡 Sent → {ESP32_IP}:{PORT}  [{command}]"
            print(udp_msg, flush=True)

        # Refresh card
        if name in self.cards:
            self.cards[name].refresh()

        lbl = f"{name.upper()} → {'ON' if state else 'OFF'}"
        icon = "✅" if udp_ok else "❌"
        status_msg = f"{icon} {lbl}  |  📡 {command} → {ESP32_IP}:{PORT}"
        self._do_set_status(status_msg, success=(state and udp_ok), error=(not udp_ok))
        self._log(f"[{source}] {lbl}  {'✓ UDP sent' if udp_ok else '✗ UDP failed'}",
                  "success" if (state and udp_ok) else "error")

        # Fan animation
        if name == "fan":
            if state:
                self._spin_fan()
            elif self.fan_job:
                self.root.after_cancel(self.fan_job)
                self.fan_job = None

        # Update active device count
        n = sum(1 for v in DEVICES.values() if v)
        self.active_cnt.config(text=f"{n} / {len(DEVICES)}  active",
                                fg=SUCCESS if n > 0 else TEXT_DIM)

        return udp_ok

    def _spin_fan(self):
        if not DEVICES["fan"]:
            return
        self.fan_angle = (self.fan_angle + 18) % 360
        if "fan" in self.cards:
            icons = ["🌀", "💨"]
            idx   = (self.fan_angle // 90) % 2
            try:
                self.cards["fan"].icon_lbl.config(text=icons[idx])
            except Exception:
                pass
        self.fan_job = self.root.after(80, self._spin_fan)

    def all_on(self, source="Button"):
        for dev in list(DEVICES.keys()):
            self.toggle_device(dev, True, source=source)
        self._log(f"[{source}] ALL ON — 4 UDP packets sent", "success")

    def all_off(self, source="Button"):
        for dev in list(DEVICES.keys()):
            self.toggle_device(dev, False, source=source)
        self._log(f"[{source}] ALL OFF — 4 UDP packets sent", "error")

    def process_voice_command(self, device, state, voice_win=None):
        """Called ON main thread from VoiceWindow._dispatch_command."""
        udp_ok = True
        if device == "ALL":
            if state:
                self.all_on(source="Voice")
            else:
                self.all_off(source="Voice")
            label = "All ON  (4 devices)" if state else "All OFF  (4 devices)"
        else:
            udp_ok = self.toggle_device(device, state, source="Voice")
            label = f"{device.upper()} → {'ON' if state else 'OFF'}"

        if voice_win and voice_win.winfo_exists():
            if udp_ok is not False:
                voice_win.status_var.set(f"✅  Sent to ESP32 @ {ESP32_IP}:{PORT}")
                voice_win.result_var.set(label)
                voice_win.result_lbl.config(fg=SUCCESS if state else DANGER)
            else:
                voice_win.status_var.set(f"⚠  Command matched but UDP failed!")
                voice_win.result_var.set(label + "  (UDP error)")
                voice_win.result_lbl.config(fg=WARNING)

    def open_voice_window(self):
        if not SR_AVAILABLE:
            self._log("speech_recognition not installed — pip install SpeechRecognition pyaudio", "error")
            self._do_set_status("speech_recognition not installed!", error=True, success=False)
            return
        if self.voice_win and self.voice_win.winfo_exists():
            self.voice_win.lift()
            self.voice_win.focus_force()
            return
        self.voice_win = VoiceWindow(self.root, self)
        self._log("Voice window opened", "info")


if __name__ == "__main__":
    print("[Boot] Initializing Smart Home GUI…", flush=True)
    root = tk.Tk()

    # Window icon / styling tweaks
    try:
        root.iconbitmap(default="")
    except Exception:
        pass

    app = SmartHomeDashboard(root)
    print("[Boot] Dashboard ready!", flush=True)
    root.mainloop()
