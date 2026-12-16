import os
import sys
import time
import threading
import webview
from pynput.mouse import Button, Controller
from pynput.keyboard import Listener as KeyboardListener, Key, KeyCode


ICON_FILENAME = "your_logo.ico"


def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


def normalize_key(key):
    if isinstance(key, Key):
        special = {
            Key.space: "SPACE",
            Key.ctrl: "CTRL",
            Key.ctrl_l: "CTRL",
            Key.ctrl_r: "CTRL",
            Key.shift: "SHIFT",
            Key.shift_l: "SHIFT",
            Key.shift_r: "SHIFT",
            Key.alt: "ALT",
            Key.alt_l: "ALT",
            Key.alt_r: "ALT",
            Key.alt_gr: "ALT",
            Key.cmd: "CMD",
            Key.cmd_l: "CMD",
            Key.cmd_r: "CMD",
            Key.enter: "ENTER",
            Key.tab: "TAB",
            Key.esc: "ESC",
            Key.backspace: "BACKSPACE",
            Key.delete: "DELETE",
            Key.up: "UP",
            Key.down: "DOWN",
            Key.left: "LEFT",
            Key.right: "RIGHT",
            Key.caps_lock: "CAPSLOCK",
        }
        if key in special:
            return special[key]
        return key.name.upper() if getattr(key, "name", None) else None

    if isinstance(key, KeyCode):
        if getattr(key, "char", None):
            ch = key.char
            if len(ch) == 1 and 1 <= ord(ch) <= 26:
                return chr(ord("A") + ord(ch) - 1)
            return "SPACE" if ch == " " else ch.upper()
        if getattr(key, "vk", None) is not None:
            return f"VK_{key.vk}"

    return None


class ClickerEngine:
    def __init__(self):
        self.mouse = Controller()
        self.window = None
        self.lock = threading.Lock()

        self.active = False
        self.alive = True
        self.cps = 15
        self.combo = ["SPACE"]

        self._held = set()
        self._armed = False

        self._click_thread = threading.Thread(target=self._loop, daemon=True)
        self._key_listener = KeyboardListener(
            on_press=self._on_key_press,
            on_release=self._on_key_release,
        )

        self._click_thread.start()

    def start_listener(self):
        try:
            self._key_listener.start()
        except Exception:
            pass

    def _run_js(self, code):
        win = self.window
        if not win or not self.alive:
            return
        try:
            win.evaluate_js(code)
        except Exception:
            pass

    def _loop(self):
        next_time = None
        while self.alive:
            with self.lock:
                clicking = self.active
                rate = max(1, min(100, int(self.cps)))

            if not clicking:
                next_time = None
                time.sleep(0.05)
                continue

            now = time.perf_counter()
            step = 1.0 / rate
            if next_time is None:
                next_time = now

            if now >= next_time:
                try:
                    self.mouse.click(Button.left)
                except Exception:
                    pass
                next_time += step
                after = time.perf_counter()
                if after - next_time > step * 2:
                    next_time = after + step
            else:
                wait = next_time - now
                if wait > 0.002:
                    time.sleep(wait * 0.75)

    def _on_key_press(self, key):
        if not self.alive:
            return False
        token = normalize_key(key)
        if not token:
            return
        with self.lock:
            self._held.add(token)
            needed = set(self.combo)
            if needed and needed.issubset(self._held):
                self._armed = True

    def _on_key_release(self, key):
        if not self.alive:
            return False
        token = normalize_key(key)
        if not token:
            return
        with self.lock:
            was_armed = self._armed
            needed = set(self.combo)
            complete = needed.issubset(self._held) if needed else False
            self._held.discard(token)

            if was_armed and (complete or token in needed):
                self._armed = False
                self.active = not self.active
                flag = "true" if self.active else "false"
                self._run_js(f"if(window.setClickerState)window.setClickerState({flag});")
            elif not needed.issubset(self._held):
                self._armed = False

    def start(self, cps=None):
        with self.lock:
            if cps is not None:
                self.cps = max(1, min(100, int(cps)))
            self.active = True
        return True

    def stop(self):
        with self.lock:
            self.active = False
        return False

    def set_cps(self, cps):
        with self.lock:
            self.cps = max(1, min(100, int(cps)))
        return self.cps

    def set_combo(self, keys):
        if isinstance(keys, str):
            raw = [k.strip().upper() for k in keys.split("+") if k.strip()]
        elif isinstance(keys, (list, tuple)):
            raw = [str(k).strip().upper() for k in keys if str(k).strip()]
        else:
            raw = []

        deduped = []
        seen = set()
        for k in raw:
            if k not in seen:
                seen.add(k)
                deduped.append(k)

        with self.lock:
            self.combo = deduped or ["SPACE"]
            self._armed = False
        return self.combo

    def close(self):
        with self.lock:
            self.active = False
            self.alive = False
        self.window = None
        try:
            self._key_listener.stop()
        except Exception:
            pass


engine = ClickerEngine()

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Auto Clicker</title>
<style>
  * { box-sizing: border-box; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
  body {
    margin: 0; min-height: 100vh; padding: 24px;
    background: #0b0e14; color: #f1f5f9;
    display: flex; align-items: center; justify-content: center;
    user-select: none;
  }
  .box {
    width: 100%; max-width: 460px;
    background: #121824; border: 1px solid #222c3e;
    border-radius: 16px; padding: 20px;
    display: flex; flex-direction: column; gap: 16px;
  }
  h1 { margin: 0; font-size: 20px; font-weight: 800; }
  .muted { color: #94a3b8; font-size: 12px; }
  .row { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
  input[type="range"] { width: 100%; accent-color: #38bdf8; }
  input[type="number"] {
    width: 72px; background: #0b0e14; color: #fff; border: 1px solid #2a364d;
    border-radius: 8px; padding: 6px 8px; text-align: center;
    font-family: ui-monospace, monospace; font-weight: 700;
  }
  .combo-btn {
    background: #182030; color: #7dd3fc; border: 1px solid #2a364d;
    border-radius: 10px; padding: 7px 12px; font-weight: 700; cursor: pointer;
    font-family: ui-monospace, monospace; font-size: 12px;
  }
  .combo-btn:hover { background: #222d42; }
  .toggle-btn {
    width: 100%; padding: 13px; border: none; border-radius: 12px;
    font-size: 15px; font-weight: 800; color: #fff; cursor: pointer;
    background: linear-gradient(90deg, #2563eb, #0891b2);
  }
  .toggle-btn.on { background: linear-gradient(90deg, #e11d48, #ea580c); }
  .status { font-family: ui-monospace, monospace; font-size: 13px; font-weight: 700; color: #94a3b8; }
  .status.on { color: #34d399; }
</style>
</head>
<body>
<div class="box">
  <div class="row">
    <div>
      <h1>Auto Clicker</h1>
      <div class="muted">Lightweight pywebview + pynput</div>
    </div>
    <div id="status" class="status">IDLE</div>
  </div>

  <div>
    <div class="row">
      <span class="muted">CLICK SPEED</span>
      <span id="speed-lbl" style="font-family:ui-monospace,monospace;font-weight:700;color:#38bdf8;">15 CPS</span>
    </div>
    <div class="row" style="margin-top:8px;">
      <input id="slider" type="range" min="1" max="100" value="15" />
      <input id="num" type="number" min="1" max="100" value="15" />
    </div>
  </div>

  <div class="row">
    <div>
      <div style="font-size:13px;font-weight:600;">Key / Combo Hotkey</div>
      <div class="muted">Starts/stops when you let go</div>
    </div>
    <button id="combo-btn" type="button" class="combo-btn">SPACE</button>
  </div>

  <button id="toggle" type="button" class="toggle-btn">Start Auto Clicker (SPACE)</button>
</div>

<script>
document.addEventListener("DOMContentLoaded", () => {
  let running = false;
  let cps = 15;
  let combo = ["SPACE"];
  let recording = false;
  let recorded = [];
  let held = new Set();
  let ready = false;
  const $ = (id) => document.getElementById(id);
  const fmt = (arr) => (arr && arr.length ? arr : ["SPACE"]).join(" + ");

  window.addEventListener("pywebviewready", () => {
    ready = true;
    window.pywebview?.api?.set_cps?.(cps);
    window.pywebview?.api?.set_combo?.(combo);
  });

  function setCps(v) {
    cps = Math.max(1, Math.min(100, parseInt(v, 10) || 1));
    $("slider").value = cps;
    $("num").value = cps;
    $("speed-lbl").textContent = `${cps} CPS`;
    if (ready) window.pywebview?.api?.set_cps?.(cps);
  }

  function syncLabels() {
    const lbl = fmt(combo);
    $("combo-btn").textContent = lbl;
    $("toggle").textContent = `${running ? "Stop" : "Start"} Auto Clicker (${lbl})`;
  }

  function render() {
    $("status").textContent = running ? "RUNNING" : "IDLE";
    $("status").classList.toggle("on", running);
    $("toggle").textContent = running ? "Stop Auto Clicker" : "Start Auto Clicker";
    $("toggle").classList.toggle("on", running);
    syncLabels();
  }

  window.setClickerState = (flag) => {
    running = Boolean(flag);
    render();
  };

  function keyToken(e) {
    if (e.key === " " || e.code === "Space") return "SPACE";
    const map = {
      Control: "CTRL", Shift: "SHIFT", Alt: "ALT", Meta: "CMD",
      Enter: "ENTER", Tab: "TAB", Escape: "ESC", Backspace: "BACKSPACE",
      Delete: "DELETE", ArrowUp: "UP", ArrowDown: "DOWN",
      ArrowLeft: "LEFT", ArrowRight: "RIGHT", CapsLock: "CAPSLOCK"
    };
    if (map[e.key]) return map[e.key];
    return typeof e.key === "string" && e.key.length ? e.key.toUpperCase() : null;
  }

  $("slider").addEventListener("input", e => setCps(e.target.value));
  $("num").addEventListener("input", e => { if (e.target.value !== "") setCps(e.target.value); });
  $("num").addEventListener("blur", e => setCps(e.target.value || 15));

  $("combo-btn").addEventListener("click", () => {
    recording = true;
    recorded = [];
    held.clear();
    $("combo-btn").textContent = "Press keys...";
  });

  window.addEventListener("keydown", (e) => {
    if (!recording) return;
    e.preventDefault();
    const k = keyToken(e);
    if (!k) return;
    held.add(k);
    if (!recorded.includes(k)) recorded.push(k);
    $("combo-btn").textContent = fmt(recorded);
  });

  window.addEventListener("keyup", (e) => {
    if (!recording) return;
    const k = keyToken(e);
    if (k) held.delete(k);
    if (recorded.length > 0 && held.size === 0) {
      recording = false;
      combo = [...recorded];
      recorded = [];
      syncLabels();
      if (ready) window.pywebview?.api?.set_combo?.(combo);
    }
  });

  $("toggle").addEventListener("click", () => {
    running = !running;
    render();
    if (ready) {
      if (running) window.pywebview.api.start(cps);
      else window.pywebview.api.stop();
    }
  });

  setCps(15);
  render();
});
</script>
</body>
</html>
"""

if __name__ == "__main__":
    win = webview.create_window("Auto Clicker", html=HTML, js_api=engine, width=480, height=320)
    engine.window = win
    win.events.closing += engine.close
    win.events.shown += engine.start_listener

    icon_path = resource_path(ICON_FILENAME)
    start_kwargs = {"icon": icon_path} if os.path.exists(icon_path) else {}

    try:
        webview.start(**start_kwargs)
    finally:
        engine.close()
        os._exit(0)