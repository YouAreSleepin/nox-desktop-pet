# -*- coding: utf-8 -*-
"""
НОКС (Nox) — контекстный питомец на рабочем столе Windows.
Реагирует на: шахматы (победа/поражение/игра), YouTube, программирование,
Steam и игры. Прозрачный фон, перетаскивание, гравитация, частицы, без лагов.
"""

import ctypes
from ctypes import wintypes
import json
import math
import os
import random
import re
import sys
import time
import tkinter as tk
from pathlib import Path

try:
    import winsound
except Exception:
    winsound = None

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent

SAVE_FILE = BASE_DIR / "nox_save.json"

KEY_COLOR = "#010101"
WIN_W = 320
WIN_H = 280
CX = 160
GROUND_Y = 235

EYE_THEMES = {
    "sage":   ("#8fae9a", "#d6f5e3", "Шалфей"),
    "amber":  ("#ffb454", "#ffe4b8", "Янтарь"),
    "neon":   ("#48f0be", "#c8fff0", "Неон"),
    "blood":  ("#ff5c5c", "#ffc4c4", "Кровь"),
    "violet": ("#b388ff", "#e8d8ff", "Фиолет"),
}

BROWSER_PROCS = {
    "chrome.exe", "msedge.exe", "firefox.exe", "opera.exe",
    "brave.exe", "yandex.exe", "vivaldi.exe", "browser.exe"
}

IDE_PROCS = {
    "code.exe", "pycharm64.exe", "pycharm.exe", "idea64.exe", "idea.exe",
    "devenv.exe", "sublime_text.exe", "notepad++.exe", "windowsterminal.exe",
    "powershell.exe", "pwsh.exe", "cmd.exe", "python.exe", "pythonw.exe",
    "wsl.exe", "goland64.exe", "clion64.exe", "rider64.exe", "studio64.exe",
    "cursor.exe", "zed.exe", "neovim.exe", "nvim-qt.exe", "atom.exe"
}

GAME_PROCS = {
    "cs2.exe", "csgo.exe", "dota2.exe", "valorant.exe", "valorant-win64-shipping.exe",
    "minecraft.exe", "javaw.exe", "genshinimpact.exe", "eldenring.exe",
    "witcher3.exe", "cyberpunk2077.exe", "gta5.exe", "r5apex.exe",
    "overwatch.exe", "league of legends.exe", "rustclient.exe", "pubg.exe",
    "brawlhalla.exe", "terraria.exe", "hades.exe", "hollow_knight.exe"
}

PHRASES_IDLE = [
    "Я не лагаю. Это ты медленно кликаешь.",
    "Не трогай, я собираюсь с мыслями.",
    "Ctrl+S — не заклинание, но работает.",
    "Я живу над панелью задач. Тут тихо.",
    "Где моя рыбка?",
    "Если я замолчу — я уснул, а не сломался.",
]

PHRASES_PET = [
    "Мур-р... то есть р-р-рык!",
    "Ладно, это было приятно.",
    "Ещё раз погладь, и я стану добрым.",
    "Не забывай: я всё ещё опасен.",
]

PHRASES_FEED = [
    "Ням. Ещё!",
    "Вкусно. Почти как код, который с первого раза.",
    "Спасибо. Теперь я могу творить мелкие пакости.",
]

PHRASES_CHASE = [
    "Стой, курсор!",
    "Я за тобой!",
    "Ты не убежишь от Нокса!",
]

PHRASES_SLEEP = [
    "Ушёл в сон. Не буди без причины.",
    "Тишина. Тьма. Zzz...",
]

PHRASES_CHESS_PLAY = [
    "Смотри на вилку, а не на пешку.",
    "Доктор Вольф наблюдает за тобой.",
    "Не зевай ферзя. Я предупредил.",
    "Рокирнись уже, спокойнее будет.",
]

PHRASES_CHESS_WIN = [
    "Красивый мат! Доктор Вольф доволен.",
    "Готем снова плачет в углу.",
    "Точность как у терминатора!",
    "1-0. Индейка отправлена в духовку.",
    "Вот это комбинация! Даже я зааплодировал.",
]

PHRASES_CHESS_LOSS = [
    "Ничего, реванш есть реванш.",
    "Бот читерил, я видел. Точно тебе говорю.",
    "Одна пешка на a5 всё сломала, да?",
    "Бывает. В следующий раз порвёшь его.",
    "Поражение — это тоже опыт. Немного горький.",
]

PHRASES_CHESS_DRAW = [
    "Ничья. Никто не ушёл обиженным.",
    "Равная партия. Уважаю.",
]

PHRASES_YT = [
    "Опять видосы? Ладно, я тоже посмотрю.",
    "Перемотай, тут скучно.",
    "Звук сделай тише, я слышу всё.",
    "Ещё один ролик про котов? Одобряю.",
    "Ты завис на ютубе уже 20 минут. Я считаю.",
]

PHRASES_CODE = [
    "Ты опять забыл двоеточие?",
    "IndentationError — классика жанра.",
    "Ctrl+S! Я же просил!",
    "Тут точно нужен try/except.",
    "Компилируется? Не верю глазам.",
    "Ещё один рефакторинг? Смело.",
    "Ошибка не в коде. Ошибка в жизни.",
]

PHRASES_STEAM = [
    "Стим открыт — значит, дедлайн отменяется.",
    "Запускай ещё одну катку.",
    "Только не говори, что это последний матч.",
    "Стим жив. Библиотека ждёт.",
]

PHRASES_GAME = [
    "Не фокусируйся на мне, там враг!",
    "Ещё разок — и спать, да?",
    "Я болею за тебя. И за твой K/D.",
    "Катка идёт. Я молчу.",
]


def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def get_work_area():
    try:
        class RECT(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long),
            ]
        rect = RECT()
        ok = ctypes.windll.user32.SystemParametersInfoW(
            0x0030, 0, ctypes.byref(rect), 0
        )
        if ok:
            return rect.left, rect.top, rect.right, rect.bottom
    except Exception:
        pass
    return 0, 0, 1920, 1040


# ---------------------------------------------------------------------------
# Определение активного окна и процесса (чистый ctypes)
# ---------------------------------------------------------------------------
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


def get_foreground_info():
    try:
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return "", "", 0

        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()

        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        pid_val = pid.value

        exe_name = ""
        exe_path = ""
        hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid_val)
        if hproc:
            try:
                path_buf = ctypes.create_unicode_buffer(1024)
                size = wintypes.DWORD(1024)
                if kernel32.QueryFullProcessImageNameW(hproc, 0, path_buf, ctypes.byref(size)):
                    exe_path = path_buf.value
                    exe_name = os.path.basename(exe_path).lower()
            finally:
                kernel32.CloseHandle(hproc)

        return title, exe_name, pid_val
    except Exception:
        return "", "", 0


class NoxApp:
    def __init__(self):
        enable_dpi_awareness()

        self.root = tk.Tk()
        self.root.title("Нокс")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=KEY_COLOR)
        try:
            self.root.attributes("-transparentcolor", KEY_COLOR)
        except Exception:
            pass

        self.canvas = tk.Canvas(
            self.root, width=WIN_W, height=WIN_H,
            bg=KEY_COLOR, highlightthickness=0, bd=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.work_l, self.work_t, self.work_r, self.work_b = get_work_area()

        # Сохранение
        self.data = self._load_data()
        self.theme_key = self.data.get("theme", "sage")
        if self.theme_key not in EYE_THEMES:
            self.theme_key = "sage"
        self.name = self.data.get("name", "Нокс")
        self.xp = int(self.data.get("xp", 0))
        self.feeds = int(self.data.get("feeds", 0))
        self.pets = int(self.data.get("pets", 0))
        self.chess_wins = int(self.data.get("chess_wins", 0))
        self.chess_losses = int(self.data.get("chess_losses", 0))
        self.sound_on = bool(self.data.get("sound", False))
        self.auto_context = bool(self.data.get("auto_context", True))
        self.show_badge = bool(self.data.get("show_badge", True))

        # Позиция и физика
        self.x = float(self.work_r - 190)
        self.y = float(self.work_b - 6)
        self.vx = 0.0
        self.vy = 0.0
        self.facing = -1

        # Состояние
        self.state = "idle"
        self.docked = False
        self.frame = 0
        self.tick_ms = 35

        self.blink_until = 0.0
        self.next_blink = time.time() + random.uniform(2, 5)
        self.next_action = time.time() + random.uniform(2, 5)
        self.happy_until = 0.0
        self.sleep_until = 0.0

        self.bubble_text = ""
        self.bubble_until = 0.0
        self.particles = []

        self.dragging = False
        self.drag_offset = (0, 0)
        self.win_x = 0
        self.win_y = 0
        self._place_window()

        # Контекст
        self.current_context = "idle"  # idle, chess, chess_win, chess_loss, chess_draw, youtube, coding, steam, game
        self.context_label = ""
        self.last_poll = 0.0
        self.poll_interval = 1.1
        self.context_since = time.time()
        self.last_phrase_time = 0.0
        self.last_chess_result = ""    # "", "win", "loss", "draw"
        self.chess_result_time = 0.0

        # События
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Double-Button-1>", self._on_double)
        self.canvas.bind("<Button-3>", self._on_menu)

        self.menu = tk.Menu(
            self.root, tearoff=0,
            bg="#11161c", fg="#d6d0c4",
            activebackground="#24332c", activeforeground="#ffffff",
            bd=0, relief="flat", font=("Consolas", 10)
        )

        self._loop()
        self._say("Нокс на связи. Я слежу за контекстом. Только не дёргай резко.", 3.6)

    # ------------------------------------------------------------------
    # Сохранение
    # ------------------------------------------------------------------
    def _load_data(self):
        if SAVE_FILE.exists():
            try:
                return json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def _save_data(self):
        try:
            SAVE_FILE.write_text(
                json.dumps({
                    "name": self.name,
                    "theme": self.theme_key,
                    "xp": self.xp,
                    "feeds": self.feeds,
                    "pets": self.pets,
                    "chess_wins": self.chess_wins,
                    "chess_losses": self.chess_losses,
                    "sound": self.sound_on,
                    "auto_context": self.auto_context,
                    "show_badge": self.show_badge,
                }, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Геометрия / звук / реплики
    # ------------------------------------------------------------------
    def _place_window(self):
        self.win_x = int(self.x - CX)
        self.win_y = int(self.y - GROUND_Y)
        self.root.geometry(f"{WIN_W}x{WIN_H}+{self.win_x}+{self.win_y}")

    def _clamp(self):
        self.x = min(max(self.x, self.work_l + 50), self.work_r - 50)
        self.y = min(max(self.y, self.work_t + 75), self.work_b - 4)

    def _beep(self, freq=600, dur=55):
        if self.sound_on and winsound:
            try:
                winsound.Beep(freq, dur)
            except Exception:
                pass

    def _say(self, text, duration=3.2):
        self.bubble_text = text
        self.bubble_until = time.time() + duration
        self.last_phrase_time = time.time()

    # ------------------------------------------------------------------
    # Частицы
    # ------------------------------------------------------------------
    def _add_particle(self, x, y, vx, vy, kind="heart", color="#ff7b8a", life=1.0):
        if len(self.particles) > 48:
            return
        self.particles.append({
            "x": x, "y": y, "vx": vx, "vy": vy,
            "life": life, "max": life, "kind": kind, "color": color
        })

    def _spawn_hearts(self, count=4):
        for _ in range(count):
            self._add_particle(
                CX + random.uniform(-16, 16),
                GROUND_Y - random.uniform(80, 105),
                random.uniform(-0.7, 0.7),
                random.uniform(-1.5, -0.8),
                "heart", "#ff7b8a", random.uniform(0.8, 1.3)
            )

    def _spawn_crumbs(self):
        for _ in range(5):
            self._add_particle(
                CX + random.uniform(-14, 14),
                GROUND_Y - 45,
                random.uniform(-1.1, 1.1),
                random.uniform(-1.4, -0.4),
                "dot", "#c9a96e", random.uniform(0.5, 0.9)
            )

    def _spawn_zzz(self):
        self._add_particle(CX + 28, GROUND_Y - 95, 0.5, -0.6, "text", "#8fae9a", 1.6)

    def _spawn_win_sparks(self, count=10):
        colors = ["#ffd166", "#ffb454", "#fff3b0", "#8fae9a"]
        for _ in range(count):
            self._add_particle(
                CX + random.uniform(-30, 30),
                GROUND_Y - random.uniform(60, 120),
                random.uniform(-2.0, 2.0),
                random.uniform(-2.4, -0.5),
                "spark", random.choice(colors), random.uniform(0.7, 1.3)
            )

    def _spawn_loss_rain(self, count=8):
        for _ in range(count):
            self._add_particle(
                CX + random.uniform(-45, 45),
                GROUND_Y - random.uniform(110, 140),
                random.uniform(-0.2, 0.2),
                random.uniform(1.2, 2.2),
                "drop", "#5ec8ff", random.uniform(0.7, 1.2)
            )

    def _spawn_code_syms(self, count=4):
        syms = ["{", "}", ";", "()", "=>", "??", "def", "try"]
        for _ in range(count):
            self._add_particle(
                CX + random.uniform(-35, 35),
                GROUND_Y - random.uniform(75, 115),
                random.uniform(-0.5, 0.5),
                random.uniform(-1.2, -0.6),
                "sym", "#8fae9a", random.uniform(0.8, 1.4),
            )
            self.particles[-1]["text"] = random.choice(syms)

    def _spawn_yt_pop(self, count=4):
        for _ in range(count):
            self._add_particle(
                CX + random.uniform(-30, 30),
                GROUND_Y - random.uniform(70, 100),
                random.uniform(-0.8, 0.8),
                random.uniform(-1.3, -0.6),
                "play", "#ff5c5c", random.uniform(0.7, 1.2)
            )

    def _spawn_steam_sparks(self, count=5):
        for _ in range(count):
            self._add_particle(
                CX + random.uniform(-28, 28),
                GROUND_Y - random.uniform(65, 100),
                random.uniform(-0.6, 0.6),
                random.uniform(-1.6, -0.8),
                "spark", "#7aa2c4", random.uniform(0.7, 1.2)
            )

    # ------------------------------------------------------------------
    # Мышь
    # ------------------------------------------------------------------
    def _hit(self, lx, ly):
        if self.docked:
            return (lx - CX) ** 2 + (ly - (GROUND_Y - 26)) ** 2 <= 42 ** 2
        return (lx - CX) ** 2 + (ly - (GROUND_Y - 62)) ** 2 <= 66 ** 2

    def _on_press(self, e):
        if self._hit(e.x, e.y):
            self.dragging = True
            self.state = "drag"
            self.docked = False
            self.drag_offset = (e.x - CX, e.y - (GROUND_Y - 60))
            self.vx = 0
            self.vy = 0
            self._say(random.choice(["Эй! Осторожнее!", "Куда понёс?!", "Я не игрушка!"]), 2.0)

    def _on_drag(self, e):
        if not self.dragging:
            return
        px = self.root.winfo_pointerx()
        py = self.root.winfo_pointery()
        self.x = px - self.drag_offset[0]
        self.y = py - self.drag_offset[1] + 60
        self._clamp()
        self._place_window()

    def _on_release(self, _e):
        if self.dragging:
            self.dragging = False
            self.state = "fall"
            self.vy = 1.5
            self.vx = random.uniform(-1.0, 1.0)

    def _on_double(self, e):
        if self._hit(e.x, e.y):
            self._pet()

    def _on_menu(self, e):
        self.menu.delete(0, tk.END)

        self.menu.add_command(label="Погладить", command=self._pet)
        self.menu.add_command(label="Покормить", command=self._feed)
        self.menu.add_command(label="Сказать фразу", command=self._random_phrase)
        self.menu.add_separator()

        self.menu.add_command(label="Шахматы: Победа!", command=self._manual_chess_win)
        self.menu.add_command(label="Шахматы: Поражение", command=self._manual_chess_loss)
        self.menu.add_separator()

        self.menu.add_command(
            label=f"Авто-контекст: {'ВКЛ' if self.auto_context else 'ВЫКЛ'}",
            command=self._toggle_auto_context
        )
        self.menu.add_command(
            label=f"Плашка контекста: {'ВКЛ' if self.show_badge else 'ВЫКЛ'}",
            command=self._toggle_badge
        )
        self.menu.add_separator()

        if self.docked:
            self.menu.add_command(label="Развернуть", command=self._undock)
        else:
            self.menu.add_command(label="Свернуть в угол", command=self._dock)

        if self.state == "sleep":
            self.menu.add_command(label="Разбудить", command=self._wake)
        else:
            self.menu.add_command(label="Спать", command=self._sleep)

        if self.state == "chase":
            self.menu.add_command(label="Прекратить охоту", command=self._stop_chase)
        else:
            self.menu.add_command(label="Охота за курсором", command=self._start_chase)

        self.menu.add_separator()

        theme_menu = tk.Menu(
            self.menu, tearoff=0,
            bg="#11161c", fg="#d6d0c4",
            activebackground="#24332c", activeforeground="#ffffff",
            font=("Consolas", 10)
        )
        for key, (_c1, _c2, title) in EYE_THEMES.items():
            mark = "● " if key == self.theme_key else "○ "
            theme_menu.add_command(label=mark + title, command=lambda k=key: self._set_theme(k))
        self.menu.add_cascade(label="Цвет глаз", menu=theme_menu)

        self.menu.add_command(
            label=f"Звук: {'ВКЛ' if self.sound_on else 'ВЫКЛ'}",
            command=self._toggle_sound
        )
        self.menu.add_separator()
        self.menu.add_command(
            label=f"Опыт: {self.xp} | Победы: {self.chess_wins} | Поражения: {self.chess_losses}",
            state=tk.DISABLED
        )
        self.menu.add_command(label="Выход", command=self._quit)

        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    # ------------------------------------------------------------------
    # Действия
    # ------------------------------------------------------------------
    def _pet(self):
        self.pets += 1
        self.xp += 1
        self.happy_until = time.time() + 1.6
        self.state = "happy"
        self._spawn_hearts(5)
        self._say(random.choice(PHRASES_PET), 2.4)
        self._beep(760, 45)
        self._save_data()

    def _feed(self):
        self.feeds += 1
        self.xp += 2
        self.happy_until = time.time() + 1.4
        self.state = "eat"
        self._spawn_crumbs()
        self._say(random.choice(PHRASES_FEED), 2.5)
        self._beep(520, 55)
        self._save_data()

    def _random_phrase(self):
        self._say(random.choice(PHRASES_IDLE), 3.2)

    def _sleep(self):
        self.state = "sleep"
        self.vx = 0
        self.sleep_until = time.time() + 30
        self._say(random.choice(PHRASES_SLEEP), 2.2)

    def _wake(self):
        self.state = "idle"
        self.next_action = time.time() + random.uniform(2, 4)
        self._say("Я не спал. Я размышлял.", 2.2)

    def _start_chase(self):
        if self.docked:
            self._undock()
        self.state = "chase"
        self._say(random.choice(PHRASES_CHASE), 2.2)

    def _stop_chase(self):
        self.state = "idle"
        self._say("Ладно, передохну.", 2.0)

    def _set_theme(self, key):
        self.theme_key = key
        self._save_data()
        self._say(f"Глаза: {EYE_THEMES[key][2]}.", 2.0)

    def _toggle_sound(self):
        self.sound_on = not self.sound_on
        self._save_data()
        self._say("Звук включён." if self.sound_on else "Звук выключен.", 2.0)

    def _toggle_auto_context(self):
        self.auto_context = not self.auto_context
        self._save_data()
        self._say("Слежу за окнами." if self.auto_context else "Контекст отключён.", 2.0)

    def _toggle_badge(self):
        self.show_badge = not self.show_badge
        self._save_data()

    def _dock(self):
        self.docked = True
        self.state = "docked"
        self.vx = 0
        self.vy = 0
        self.x = self.work_r - 54
        self.y = self.work_b - 6
        self._place_window()
        self._say("Свернулся в угол. Кликни, когда надо.", 2.2)

    def _undock(self):
        self.docked = False
        self.state = "idle"
        self.x = self.work_r - 180
        self.y = self.work_b - 6
        self._place_window()

    def _manual_chess_win(self):
        self._trigger_chess_result("win")

    def _manual_chess_loss(self):
        self._trigger_chess_result("loss")

    def _trigger_chess_result(self, result):
        if result == "win":
            self.chess_wins += 1
            self.xp += 5
            self._spawn_win_sparks(12)
            self.happy_until = time.time() + 2.2
            self.state = "happy"
            self._say(random.choice(PHRASES_CHESS_WIN), 3.4)
            self._beep(880, 60)
        elif result == "loss":
            self.chess_losses += 1
            self.xp += 1
            self._spawn_loss_rain(10)
            self.state = "idle"
            self._say(random.choice(PHRASES_CHESS_LOSS), 3.4)
            self._beep(260, 80)
        else:
            self._say(random.choice(PHRASES_CHESS_DRAW), 3.0)
        self._save_data()

    def _quit(self):
        self._save_data()
        self.root.destroy()

    # ------------------------------------------------------------------
    # Контекстный анализ
    # ------------------------------------------------------------------
    def _poll_context(self):
        if not self.auto_context:
            self.current_context = "idle"
            self.context_label = ""
            return

        title, exe, pid = get_foreground_info()

        # Игнорируем собственное окно, чтобы не сбивать контекст
        if pid == os.getpid():
            return

        low_title = title.lower()
        is_browser = exe in BROWSER_PROCS

        # 1. Шахматы
        is_chess = (
            "chess.com" in low_title
            or "lichess" in low_title
            or "шахмат" in low_title
            or ("chess" in low_title and is_browser)
        )
        if is_chess:
            result = self._detect_chess_result(low_title)
            if result:
                if result != self.last_chess_result or (time.time() - self.chess_result_time > 25):
                    self.last_chess_result = result
                    self.chess_result_time = time.time()
                    self._trigger_chess_result(result)
                self.current_context = f"chess_{result}"
                self.context_label = {
                    "win": "ШАХМАТЫ: ПОБЕДА",
                    "loss": "ШАХМАТЫ: ПОРАЖЕНИЕ",
                    "draw": "ШАХМАТЫ: НИЧЬЯ",
                }[result]
            else:
                if self.last_chess_result and "play" not in low_title and time.time() - self.chess_result_time > 8:
                    self.last_chess_result = ""
                self.current_context = "chess"
                self.context_label = "ШАХМАТЫ"
            return

        # Если ушли из шахмат — сбрасываем результат
        if "chess" not in low_title and "шахмат" not in low_title:
            self.last_chess_result = ""

        # 2. YouTube
        if is_browser and "youtube" in low_title:
            self._set_context("youtube", "YOUTUBE")
            return

        # 3. Программирование
        if exe in IDE_PROCS or any(k in low_title for k in (
            "visual studio code", "pycharm", "powershell", "windows terminal",
            ".py", "main.py", "cmd.exe", "sublime", "notepad++", "cursor"
        )):
            self._set_context("coding", "КОД")
            return

        # 4. Steam
        if exe in ("steam.exe", "steamwebhelper.exe") or "steam" in low_title:
            self._set_context("steam", "STEAM")
            return

        # 5. Игры
        is_game_path = "\\steamapps\\common\\" in exe.lower()
        if exe in GAME_PROCS or is_game_path or any(
            k in low_title for k in ("counter-strike", "dota 2", "minecraft", "valorant", "genshin")
        ):
            self._set_context("game", "ИГРА")
            return

        self._set_context("idle", "")

    def _detect_chess_result(self, low_title):
        # Проверка победы/поражения в заголовке
        if re.search(r"(победа|вы победили|victory|you won|1-0|мат\b|checkmate)", low_title):
            if not re.search(r"(поражение|defeat|you lost|0-1)", low_title):
                return "win"
        if re.search(r"(поражение|вы проиграли|defeat|you lost|0-1|проигрыш)", low_title):
            return "loss"
        if re.search(r"(ничья|draw|1/2)", low_title):
            return "draw"
        return ""

    def _set_context(self, ctx, label):
        now = time.time()
        if ctx != self.current_context:
            self.current_context = ctx
            self.context_since = now

        self.context_label = label

        # Реакции по контексту с кулдауном
        cooldown_ok = now - self.last_phrase_time > 12.0
        if not cooldown_ok or self.state == "sleep":
            return

        if ctx == "youtube" and random.random() < 0.45:
            self._say(random.choice(PHRASES_YT), 3.2)
            self._spawn_yt_pop(4)
        elif ctx == "coding" and random.random() < 0.45:
            self._say(random.choice(PHRASES_CODE), 3.2)
            self._spawn_code_syms(4)
        elif ctx == "steam" and random.random() < 0.45:
            self._say(random.choice(PHRASES_STEAM), 3.2)
            self._spawn_steam_sparks(4)
        elif ctx == "game" and random.random() < 0.45:
            self._say(random.choice(PHRASES_GAME), 3.2)
            self._spawn_steam_sparks(4)
        elif ctx == "chess" and random.random() < 0.35:
            self._say(random.choice(PHRASES_CHESS_PLAY), 3.2)

    # ------------------------------------------------------------------
    # Главный цикл
    # ------------------------------------------------------------------
    def _loop(self):
        now = time.time()
        self.frame += 1

        # Опрос контекста раз в ~1.1 сек
        if now - self.last_poll >= self.poll_interval:
            self.last_poll = now
            self._poll_context()

        if not self.docked:
            if now >= self.next_blink:
                self.blink_until = now + 0.13
                self.next_blink = now + random.uniform(2.0, 5.5)

            if self.state == "fall":
                self.vy += 0.75
                self.x += self.vx
                self.y += self.vy
                self._clamp()
                floor_y = self.work_b - 6
                if self.y >= floor_y:
                    self.y = floor_y
                    if abs(self.vy) > 3.0:
                        self.vy = -self.vy * 0.4
                        self.vx *= 0.7
                        self._beep(240, 30)
                    else:
                        self.vy = 0
                        self.vx = 0
                        self.state = "idle"
                        self.next_action = now + random.uniform(1.0, 2.5)
                self._place_window()

            elif self.state == "chase":
                gx = self.root.winfo_pointerx()
                gy = self.root.winfo_pointery()
                dx = gx - self.x
                dy = gy - (self.y - 55)
                dist = math.hypot(dx, dy) or 1
                if dist > 34:
                    speed = 4.0
                    self.x += (dx / dist) * speed
                    self.y += (dy / dist) * speed * 0.7
                    self.facing = 1 if dx >= 0 else -1
                    self._clamp()
                    self._place_window()
                else:
                    self.state = "happy"
                    self.happy_until = now + 1.1
                    self._spawn_hearts(3)
                    self._say("Поймал!", 1.6)

            elif self.state == "sleep":
                self.vx = 0
                if self.frame % 45 == 0:
                    self._spawn_zzz()
                if now >= self.sleep_until:
                    self._wake()

            else:
                floor_y = self.work_b - 6
                self.y += (floor_y - self.y) * 0.25

                if self.state in ("happy", "eat") and now >= self.happy_until:
                    self.state = "idle"

                if self.state in ("idle", "walk") and now >= self.next_action:
                    r = random.random()
                    if r < 0.36:
                        self.state = "walk"
                        self.facing = random.choice([-1, 1])
                        self.vx = self.facing * random.uniform(1.2, 2.6)
                        self.next_action = now + random.uniform(1.4, 3.2)
                    elif r < 0.60:
                        self.state = "idle"
                        self.vx = 0
                        if random.random() < 0.45:
                            self._say(random.choice(PHRASES_IDLE), 3.0)
                        self.next_action = now + random.uniform(2.5, 6.0)
                    elif r < 0.76:
                        gx = self.root.winfo_pointerx()
                        self.facing = 1 if gx >= self.x else -1
                        self.state = "idle"
                        self.vx = 0
                        self.next_action = now + random.uniform(2.0, 4.0)
                    else:
                        self.state = "idle"
                        self.vx = 0
                        self.next_action = now + random.uniform(2.0, 5.0)

                if self.state == "walk":
                    self.x += self.vx
                    if self.x <= self.work_l + 50:
                        self.x = self.work_l + 50
                        self.facing = 1
                        self.vx = abs(self.vx)
                    if self.x >= self.work_r - 50:
                        self.x = self.work_r - 50
                        self.facing = -1
                        self.vx = -abs(self.vx)
                    self._place_window()

        # Частицы
        alive = []
        for p in self.particles:
            p["life"] -= 0.035
            if p["life"] <= 0:
                continue
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["kind"] == "heart":
                p["vy"] += 0.015
            elif p["kind"] == "dot":
                p["vy"] += 0.08
            elif p["kind"] == "drop":
                p["vy"] += 0.05
            elif p["kind"] == "spark":
                p["vy"] += 0.02
            alive.append(p)
        self.particles = alive

        self._draw()
        self.root.after(self.tick_ms, self._loop)

    # ------------------------------------------------------------------
    # Отрисовка
    # ------------------------------------------------------------------
    def _draw(self):
        c = self.canvas
        c.delete("all")
        now = time.time()
        eye_main, eye_glow, _ = EYE_THEMES[self.theme_key]

        if self.docked:
            self._draw_docked(eye_main)
        else:
            self._draw_nox(eye_main, eye_glow, now)

        self._draw_particles()
        if self.show_badge and self.context_label and not self.docked:
            self._draw_badge()
        self._draw_bubble(now)

    def _draw_docked(self, eye_main):
        c = self.canvas
        cx, cy = CX, GROUND_Y - 24

        c.create_oval(cx - 34, cy - 22, cx + 34, cy + 24, fill="#10141a", outline="#2b3743", width=2)
        c.create_oval(cx - 22, cy - 12, cx + 22, cy + 14, fill="#151b23", outline="")

        c.create_arc(cx - 16, cy - 6, cx - 4, cy + 4, start=200, extent=140,
                     style="arc", outline=eye_main, width=2)
        c.create_arc(cx + 4, cy - 6, cx + 16, cy + 4, start=200, extent=140,
                     style="arc", outline=eye_main, width=2)

        c.create_text(cx + 26, cy - 26, text="z", fill="#6b7f75", font=("Consolas", 10, "bold"))
        c.create_text(cx + 34, cy - 36, text="Z", fill="#8fae9a", font=("Consolas", 12, "bold"))

    def _draw_nox(self, eye_main, eye_glow, now):
        c = self.canvas
        cx = CX

        bob = 0.0
        if self.state == "walk":
            bob = math.sin(self.frame * 0.35) * 2.2
        elif self.state == "happy":
            bob = abs(math.sin(self.frame * 0.5)) * 4.5
        elif self.state == "eat":
            bob = math.sin(self.frame * 0.7) * 2.0
        elif self.state == "sleep":
            bob = math.sin(self.frame * 0.08) * 2.0

        base = GROUND_Y + bob
        fx = self.facing * 3

        # Тень
        c.create_oval(cx - 38, GROUND_Y - 8, cx + 38, GROUND_Y + 8,
                      fill="#040506", outline="")

        # Хвост
        wag = math.sin(self.frame * 0.18) * 7
        tx1, ty1 = cx + 24, base - 48
        tx2, ty2 = cx + 48 + wag * 0.4, base - 76
        tx3, ty3 = cx + 54 + wag, base - 98
        c.create_line(tx1, ty1, tx2, ty2, tx3, ty3,
                      smooth=True, width=7, fill="#10141a", capstyle=tk.ROUND)
        c.create_line(tx1, ty1, tx2, ty2, tx3, ty3,
                      smooth=True, width=3, fill="#26313c", capstyle=tk.ROUND)

        # Лапы
        step = 0
        if self.state == "walk":
            step = math.sin(self.frame * 0.35) * 5
        elif self.state == "drag":
            step = math.sin(self.frame * 0.3) * 4

        c.create_oval(cx - 28 + step, base - 18, cx - 6 + step, base + 2,
                      fill="#10141a", outline="")
        c.create_oval(cx + 6 - step, base - 18, cx + 28 - step, base + 2,
                      fill="#10141a", outline="")

        # Тело
        c.create_oval(cx - 32, base - 64, cx + 32, base - 8,
                      fill="#121820", outline="#2b3743", width=2)

        # Голова
        hx = cx + fx
        hy = base - 76

        # Уши
        c.create_polygon(hx - 24, hy - 14, hx - 30, hy - 36, hx - 10, hy - 22,
                         fill="#10141a", outline="#2b3743", width=1)
        c.create_polygon(hx + 24, hy - 14, hx + 30, hy - 36, hx + 10, hy - 22,
                         fill="#10141a", outline="#2b3743", width=1)

        # Морда
        c.create_oval(hx - 26, hy - 22, hx + 26, hy + 20,
                      fill="#151c25", outline="#2b3743", width=2)

        # Шарфик
        c.create_arc(hx - 24, hy + 6, hx + 24, hy + 28, start=0, extent=180,
                     style="arc", outline="#6f8f7b", width=3)

        # Аксессуары по контексту
        if self.current_context == "coding":
            # Очки
            c.create_rectangle(hx - 20, hy - 12, hx - 2, hy + 4,
                               outline=eye_glow, width=1)
            c.create_rectangle(hx + 2, hy - 12, hx + 20, hy + 4,
                               outline=eye_glow, width=1)
            c.create_line(hx - 2, hy - 4, hx + 2, hy - 4, fill=eye_glow, width=1)
        elif self.current_context == "chess_win":
            # Корона
            c.create_polygon(
                hx - 16, hy - 26, hx - 10, hy - 40, hx - 4, hy - 30,
                hx, hy - 42, hx + 4, hy - 30, hx + 10, hy - 40, hx + 16, hy - 26,
                fill="#ffd166", outline="#b8860b"
            )
        elif self.current_context in ("youtube", "game", "steam"):
            # Наушники
            c.create_arc(hx - 28, hy - 30, hx + 28, hy + 20, start=0, extent=180,
                         style="arc", outline="#7aa2c4", width=3)
            c.create_oval(hx - 32, hy - 10, hx - 24, hy + 6, fill="#7aa2c4", outline="")
            c.create_oval(hx + 24, hy - 10, hx + 32, hy + 6, fill="#7aa2c4", outline="")

        # Глаза
        blink = now < self.blink_until
        if self.state == "sleep" or blink:
            c.create_arc(hx - 16, hy - 8, hx - 4, hy + 2, start=200, extent=140,
                         style="arc", outline=eye_main, width=2)
            c.create_arc(hx + 4, hy - 8, hx + 16, hy + 2, start=200, extent=140,
                         style="arc", outline=eye_main, width=2)
        else:
            c.create_oval(hx - 15, hy - 10, hx - 5, hy + 2,
                          fill=eye_main, outline=eye_glow, width=1)
            c.create_oval(hx - 12, hy - 8, hx - 8, hy - 2,
                          fill="#0b0f13", outline="")
            c.create_oval(hx + 5, hy - 10, hx + 15, hy + 2,
                          fill=eye_main, outline=eye_glow, width=1)
            c.create_oval(hx + 8, hy - 8, hx + 12, hy - 2,
                          fill="#0b0f13", outline="")

        # Нос
        c.create_polygon(hx - 3, hy + 6, hx + 3, hy + 6, hx, hy + 10,
                         fill="#8fae9a", outline="")

        if self.state == "sleep":
            c.create_text(hx + 28, hy - 28, text="Z", fill="#8fae9a",
                          font=("Consolas", 11, "bold"))

    def _draw_badge(self):
        c = self.canvas
        text = self.context_label
        if not text:
            return
        bw = max(76, 14 + len(text) * 6)
        bx = CX - bw // 2
        by = GROUND_Y + 12
        c.create_rectangle(bx, by, bx + bw, by + 18,
                           fill="#0d1217", outline="#2c3945", width=1)
        c.create_text(CX, by + 9, text=text, fill="#8fae9a", font=("Consolas", 8, "bold"))

    def _draw_particles(self):
        c = self.canvas
        for p in self.particles:
            ratio = max(0.0, p["life"] / p["max"])
            x, y = p["x"], p["y"]
            kind = p["kind"]
            if kind == "heart":
                s = 5 * ratio + 2
                c.create_oval(x - s, y - s, x, y + s * 0.5, fill=p["color"], outline="")
                c.create_oval(x, y - s, x + s, y + s * 0.5, fill=p["color"], outline="")
                c.create_polygon(x - s, y, x, y + s * 1.4, x + s, y, fill=p["color"], outline="")
            elif kind == "dot":
                s = max(1, 3 * ratio)
                c.create_oval(x - s, y - s, x + s, y + s, fill=p["color"], outline="")
            elif kind == "drop":
                c.create_oval(x - 2, y - 4, x + 2, y + 3, fill=p["color"], outline="")
            elif kind == "spark":
                s = max(1, 4 * ratio)
                c.create_polygon(x, y - s, x + s * 0.4, y, x, y + s, x - s * 0.4, y,
                                 fill=p["color"], outline="")
            elif kind == "play":
                s = 6 * ratio + 2
                c.create_polygon(x - s, y - s, x + s, y, x - s, y + s,
                                 fill=p["color"], outline="")
            elif kind == "sym":
                c.create_text(x, y, text=p.get("text", "{}"), fill=p["color"],
                              font=("Consolas", int(9 + 3 * ratio), "bold"))
            elif kind == "text":
                c.create_text(x, y, text="Z", fill=p["color"],
                              font=("Consolas", int(10 + 4 * (1 - ratio))))

    def _draw_bubble(self, now):
        if now >= self.bubble_until or not self.bubble_text:
            return

        c = self.canvas
        text = self.bubble_text

        lines = []
        current = ""
        for word in text.split():
            if len(current) + len(word) + 1 <= 24:
                current = (current + " " + word).strip()
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

        line_h = 16
        box_w = max(130, min(260, 12 + max(len(l) for l in lines) * 7))
        box_h = 16 + len(lines) * line_h

        bx = CX - box_w // 2
        by = GROUND_Y - 155 - box_h

        bx = max(6, min(bx, WIN_W - box_w - 6))
        if by < 6:
            by = 6

        c.create_rectangle(bx, by, bx + box_w, by + box_h,
                           fill="#0d1217", outline="#2c3945", width=1)
        c.create_polygon(
            CX - 7, by + box_h,
            CX + 7, by + box_h,
            CX, by + box_h + 9,
            fill="#0d1217", outline="#2c3945", width=1
        )
        c.create_line(CX - 6, by + box_h, CX + 6, by + box_h,
                      fill="#0d1217", width=2)

        ty = by + 8
        for line in lines:
            c.create_text(bx + box_w // 2, ty + line_h // 2,
                          text=line, fill="#d6d0c4",
                          font=("Georgia", 10))
            ty += line_h


def main():
    app = NoxApp()
    app.root.mainloop()


if __name__ == "__main__":
    main()