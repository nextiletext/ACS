<div align="center">

# ⚡ Auto Clicker

**Lightweight • Low-Overhead • Release-Triggered Hotkeys**

A crisp, fast desktop auto clicker powered by **Python**, **pywebview**, and **pynput** — built to stay snappy while running, clean on exit, and easy to package into a standalone `.exe` with your own icon.

![Python](https://img.shields.io/badge/Python-3.9%2B-38bdf8?style=for-the-badge&logo=python&logoColor=white)
![pywebview](https://img.shields.io/badge/GUI-pywebview-2563eb?style=for-the-badge)
![pynput](https://img.shields.io/badge/Input-pynput-10b981?style=for-the-badge)
![PyInstaller](https://img.shields.io/badge/Build-PyInstaller-f59e0b?style=for-the-badge)

</div>

---

## ✨ Highlights

* **🎯 Precision CPS Control (`1–100 CPS`):** Dial in your click rate smoothly with the slider or type an exact value directly.
* **🎹 Single Keys & Multi-Key Combos:** Bind a solo key or hold down a combination of keys to set your custom trigger.
* **🕊️ Release-to-Toggle:** Arms while held and starts or stops the instant you let go — no accidental triggers mid-press.
* **🧹 Clean Lifecycle & Teardown:** Background threads and keyboard listeners stop cleanly on close so nothing hangs behind.
* **🖼️ Custom `.ico` Ready:** Embeds your icon into the packaged executable and passes it cleanly into the window launcher.

---

## 🛠️ Quick Setup

### 1. Install Dependencies

```bash
pip install pywebview pynput pyinstaller
```

### 2. Configure Your Icon

Drop your `.ico` file next to `app.py` and set `ICON_FILENAME` near the top of `app.py`:

```python
ICON_FILENAME = "your_logo.ico"
```

### 3. Run or Build

| Mode | Command |
| :--- | :--- |
| **Run from source** | `python app.py` |
| **Build `.exe` with icon** | `pyinstaller --clean --collect-all webview --collect-all pynput --icon=your_logo.ico --add-data "your_logo.ico;." app.py` |

> Find your compiled executable inside the `dist/` folder once the build finishes.

---

## 🎮 How to Use

1. **Set Speed:** Adjust the CPS slider or number box (`1` to `100`).
2. **Bind Hotkey:** Click the hotkey button, press & hold your key or combo, then **release** to save.
3. **Toggle Clicking:** Click **Start / Stop** in the UI or **press and release** your bound key/combo anywhere.
4. **Exit Cleanly:** Close the window when done — active clicking and listeners shut down automatically.

---

## 💡 Good to Know

* **OS Input Permissions:** Depending on your OS or security software, simulated mouse clicks or global key listeners may require input/accessibility permission.
* **Windows Icon Cache:** If File Explorer still displays a previous icon after rebuilding, refresh the folder or rename the `.exe` to force an update.
