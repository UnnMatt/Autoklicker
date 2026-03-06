import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

from pynput import keyboard, mouse

# -----------------------------
# Auto Clicker State
# -----------------------------
clicking = False
listener = None
click_thread = None

mouse_controller = mouse.Controller()

# Default settings
start_stop_hotkey = keyboard.Key.f6
cps = 10.0
mouse_button = mouse.Button.left


# -----------------------------
# Helpers
# -----------------------------
def parse_hotkey(value: str):
    value = value.strip().lower()

    special_keys = {
        "f1": keyboard.Key.f1,
        "f2": keyboard.Key.f2,
        "f3": keyboard.Key.f3,
        "f4": keyboard.Key.f4,
        "f5": keyboard.Key.f5,
        "f6": keyboard.Key.f6,
        "f7": keyboard.Key.f7,
        "f8": keyboard.Key.f8,
        "f9": keyboard.Key.f9,
        "f10": keyboard.Key.f10,
        "f11": keyboard.Key.f11,
        "f12": keyboard.Key.f12,
        "esc": keyboard.Key.esc,
        "space": keyboard.Key.space,
        "enter": keyboard.Key.enter,
        "tab": keyboard.Key.tab,
        "shift": keyboard.Key.shift,
        "ctrl": keyboard.Key.ctrl,
        "alt": keyboard.Key.alt,
    }

    if value in special_keys:
        return special_keys[value]

    if len(value) == 1:
        return keyboard.KeyCode.from_char(value)

    raise ValueError("Invalid hotkey. Use a single key like 'q' or a key like 'f6'.")


def get_selected_button():
    val = button_var.get().lower()
    if val == "left":
        return mouse.Button.left
    if val == "right":
        return mouse.Button.right
    if val == "middle":
        return mouse.Button.middle
    return mouse.Button.left


def click_loop():
    global clicking
    while clicking:
        interval = 1.0 / max(cps, 0.1)
        mouse_controller.click(mouse_button)
        time.sleep(interval)


def start_clicking():
    global clicking, click_thread

    if clicking:
        return

    clicking = True
    status_var.set("Status: Running")
    click_thread = threading.Thread(target=click_loop, daemon=True)
    click_thread.start()


def stop_clicking():
    global clicking
    clicking = False
    status_var.set("Status: Stopped")


def toggle_clicking():
    if clicking:
        stop_clicking()
    else:
        start_clicking()


def on_press(key):
    try:
        if key == start_stop_hotkey:
            toggle_clicking()
    except Exception:
        pass


def restart_hotkey_listener():
    global listener

    if listener is not None:
        listener.stop()

    listener = keyboard.Listener(on_press=on_press)
    listener.daemon = True
    listener.start()


def apply_settings():
    global start_stop_hotkey, cps, mouse_button

    try:
        new_hotkey = parse_hotkey(hotkey_entry.get())
        new_cps = float(cps_entry.get())

        if new_cps <= 0:
            raise ValueError("CPS must be greater than 0.")

        start_stop_hotkey = new_hotkey
        cps = new_cps
        mouse_button = get_selected_button()

        restart_hotkey_listener()
        info_var.set(f"Hotkey set to: {hotkey_entry.get().strip()} | CPS: {cps}")
        messagebox.showinfo("Saved", "Settings applied successfully.")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def on_close():
    stop_clicking()
    if listener is not None:
        listener.stop()
    root.destroy()


# -----------------------------
# UI
# -----------------------------
root = tk.Tk()
root.title("Simple Auto Clicker")
root.geometry("320x240")
root.resizable(False, False)

main = ttk.Frame(root, padding=12)
main.pack(fill="both", expand=True)

ttk.Label(main, text="Start/Stop Hotkey").pack(anchor="w")
hotkey_entry = ttk.Entry(main)
hotkey_entry.insert(0, "f6")
hotkey_entry.pack(fill="x", pady=(0, 10))

ttk.Label(main, text="Clicks Per Second").pack(anchor="w")
cps_entry = ttk.Entry(main)
cps_entry.insert(0, "10")
cps_entry.pack(fill="x", pady=(0, 10))

ttk.Label(main, text="Mouse Button").pack(anchor="w")
button_var = tk.StringVar(value="left")
button_menu = ttk.Combobox(main, textvariable=button_var, values=["left", "right", "middle"], state="readonly")
button_menu.pack(fill="x", pady=(0, 10))

button_frame = ttk.Frame(main)
button_frame.pack(fill="x", pady=(4, 8))

ttk.Button(button_frame, text="Apply Settings", command=apply_settings).pack(side="left", padx=(0, 8))
ttk.Button(button_frame, text="Start / Stop", command=toggle_clicking).pack(side="left")

status_var = tk.StringVar(value="Status: Stopped")
info_var = tk.StringVar(value="Hotkey set to: f6 | CPS: 10")

ttk.Label(main, textvariable=status_var).pack(anchor="w", pady=(10, 4))
ttk.Label(main, textvariable=info_var, wraplength=290).pack(anchor="w")

restart_hotkey_listener()
root.protocol("WM_DELETE_WINDOW", on_close)
root.mainloop()