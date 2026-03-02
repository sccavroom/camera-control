"""Camera Control – Sony SRG-120GH
Run with: python main.py
Requires: pip install pyserial
"""

import json
import os
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

import serial
import serial.tools.list_ports

import visca

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json')
DEFAULT_PRESET_NAMES = ["全景", "讲台+投影", "讲台", "讲台+翻译", "圣餐", "浸池"]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Camera Control – SRG-120GH")
        self.resizable(False, False)

        self.ser = None
        self._ptz_pressed = set()   # tracks held pan/tilt keys to suppress repeat
        self._zoom_pressed = set()  # tracks held zoom keys

        self.cfg = self._load_config()
        self._build_ui()
        self._bind_keys()
        self.refresh_ports()

    # ── Config ────────────────────────────────────────────────────────────────

    def _load_config(self) -> dict:
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {'preset_names': DEFAULT_PRESET_NAMES[:], 'last_port': '', 'speed': 12}

    def _save_config(self):
        self.cfg['preset_names'] = [v.get() for v in self._preset_vars]
        self.cfg['last_port'] = self._port_var.get()
        self.cfg['speed'] = self._speed_var.get()
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.cfg, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self._set_status(f"Config save failed: {e}")

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        p = dict(padx=8, pady=5)

        # Connection
        cf = ttk.LabelFrame(self, text="Connection", padding=8)
        cf.grid(row=0, column=0, sticky='ew', **p)

        self._port_var = tk.StringVar(value=self.cfg.get('last_port', ''))
        ttk.Label(cf, text="COM Port:").grid(row=0, column=0, sticky='w')
        self._port_cb = ttk.Combobox(cf, textvariable=self._port_var, width=10, state='readonly')
        self._port_cb.grid(row=0, column=1, padx=6)
        ttk.Button(cf, text="Refresh", command=self.refresh_ports, width=8).grid(row=0, column=2)
        self._conn_btn = ttk.Button(cf, text="Connect", command=self.toggle_connect, width=14)
        self._conn_btn.grid(row=1, column=0, columnspan=3, pady=(8, 0))

        # PTZ control
        pf = ttk.LabelFrame(self, text="PTZ Control", padding=10)
        pf.grid(row=1, column=0, sticky='ew', **p)

        W = 9
        for text, row, col, direction in [
            ("▲",      0, 1, 'up'),
            ("◀",      1, 0, 'left'),
            ("▶",      1, 2, 'right'),
            ("▼",      2, 1, 'down'),
        ]:
            btn = tk.Button(pf, text=text, width=W, font=('Arial', 13))
            btn.grid(row=row, column=col, padx=3, pady=3)
            btn.bind('<ButtonPress-1>',   lambda e, d=direction: self._ptz_start(d))
            btn.bind('<ButtonRelease-1>', lambda e: self._ptz_stop())

        home_btn = tk.Button(pf, text="⌂ Home", width=W,
                             command=self._home)
        home_btn.grid(row=0, column=0, padx=3, pady=3)

        stop_btn = tk.Button(pf, text="■ Stop", width=W,
                             bg='#c0392b', fg='white',
                             activebackground='#922b21', activeforeground='white',
                             font=('Arial', 10, 'bold'),
                             command=self._ptz_stop)
        stop_btn.grid(row=1, column=1, padx=3, pady=3)

        # Zoom
        zf = ttk.Frame(pf)
        zf.grid(row=3, column=0, columnspan=3, pady=(10, 0))
        for text, direction in [("Zoom In  +", 'in'), ("Zoom Out  −", 'out')]:
            btn = tk.Button(zf, text=text, width=12, font=('Arial', 10))
            btn.pack(side='left', padx=6)
            btn.bind('<ButtonPress-1>',   lambda e, d=direction: self._zoom_start(d))
            btn.bind('<ButtonRelease-1>', lambda e: self._zoom_stop())

        # Speed
        sf = ttk.Frame(pf)
        sf.grid(row=4, column=0, columnspan=3, pady=(10, 0))
        ttk.Label(sf, text="Speed:").pack(side='left')
        self._speed_var = tk.IntVar(value=self.cfg.get('speed', 12))
        ttk.Scale(sf, from_=1, to=24, orient='horizontal',
                  variable=self._speed_var, length=170).pack(side='left', padx=6)
        ttk.Label(sf, text="Slow → Fast", foreground='gray').pack(side='left')

        # Presets
        prf = ttk.LabelFrame(
            self,
            text="Presets  ( click = recall  |  right-click = save  |  double-click = rename )",
            padding=8,
        )
        prf.grid(row=2, column=0, sticky='ew', **p)

        names = self.cfg.get('preset_names', DEFAULT_PRESET_NAMES[:])
        self._preset_vars = []
        self._preset_btns = []
        for i in range(6):
            var = tk.StringVar(value=names[i] if i < len(names) else f"Preset {i+1}")
            self._preset_vars.append(var)
            row, col = divmod(i, 3)
            btn = tk.Button(
                prf, textvariable=var, width=15,
                bg='#2980b9', fg='white',
                activebackground='#1a5276', activeforeground='white',
                font=('Arial', 9, 'bold'), relief='raised', bd=2,
                command=lambda n=i: self._recall_preset(n),
            )
            btn.grid(row=row, column=col, padx=5, pady=5)
            btn.bind('<Button-3>',        lambda e, n=i: self._save_preset(n))
            btn.bind('<Double-Button-1>', lambda e, n=i: self._rename_preset(n))
            self._preset_btns.append(btn)

        # Status bar
        self._status_var = tk.StringVar(value="Not connected")
        ttk.Label(self, textvariable=self._status_var,
                  relief='sunken', anchor='w').grid(
            row=3, column=0, sticky='ew', padx=8, pady=(2, 0))

        ttk.Label(
            self,
            text="← ↑ → ↓  pan  |  W / S  zoom  |  Space  stop  |  1–6  recall preset",
            foreground='gray', font=('Arial', 8),
        ).grid(row=4, column=0, pady=(2, 6))

    def _bind_keys(self):
        pan_keys = {'Up': 'up', 'Down': 'down', 'Left': 'left', 'Right': 'right'}
        for sym, direction in pan_keys.items():
            self.bind(f'<KeyPress-{sym}>',   lambda e, d=direction: self._ptz_key_press(d))
            self.bind(f'<KeyRelease-{sym}>', lambda e, d=direction: self._ptz_key_release(d))

        zoom_keys = {'w': 'in', 'W': 'in', 's': 'out', 'S': 'out'}
        for key, direction in zoom_keys.items():
            self.bind(f'<KeyPress-{key}>',   lambda e, d=direction: self._zoom_key_press(d))
            self.bind(f'<KeyRelease-{key}>', lambda e, d=direction: self._zoom_key_release(d))

        self.bind('<space>', lambda e: self._ptz_stop())

        for i in range(6):
            self.bind(str(i + 1), lambda e, n=i: self._recall_preset(n))

    # ── Serial ────────────────────────────────────────────────────────────────

    def refresh_ports(self):
        ports = [p.device for p in serial.tools.list_ports.comports()]
        self._port_cb['values'] = ports
        if ports and self._port_var.get() not in ports:
            self._port_var.set(ports[0])

    def toggle_connect(self):
        if self.ser:
            self.ser.close()
            self.ser = None
            self._conn_btn.config(text="Connect")
            self._set_status("Disconnected")
        else:
            port = self._port_var.get()
            if not port:
                self._set_status("Select a COM port first.")
                return
            try:
                self.ser = serial.Serial(port, baudrate=9600, timeout=1)
                self._conn_btn.config(text="Disconnect")
                self._set_status(f"Connected to {port}")
                self._save_config()
            except Exception as e:
                self.ser = None
                self._set_status(f"Failed to connect: {e}")

    def _send(self, cmd: bytes):
        if not self.ser:
            self._set_status("Not connected — connect first.")
            return
        try:
            self.ser.write(cmd)
        except Exception as e:
            self._set_status(f"Send error: {e}")

    # ── Camera actions ────────────────────────────────────────────────────────

    def _pan_speed(self) -> int:
        return self._speed_var.get()

    def _tilt_speed(self) -> int:
        return max(1, self._speed_var.get() * 23 // 24)

    def _zoom_speed(self) -> int:
        return max(1, min(7, self._speed_var.get() // 4))

    def _ptz_start(self, direction: str):
        self._send(visca.pan_tilt(direction, self._pan_speed(), self._tilt_speed()))

    def _ptz_stop(self):
        self._ptz_pressed.clear()
        self._send(visca.pan_tilt('stop'))

    def _zoom_start(self, direction: str):
        self._send(visca.zoom(direction, self._zoom_speed()))

    def _zoom_stop(self):
        self._zoom_pressed.clear()
        self._send(visca.zoom('stop'))

    def _home(self):
        self._send(visca.home())
        self._set_status("Moving to home position")

    def _recall_preset(self, index: int):
        self._send(visca.preset_recall(index))
        self._set_status(f"Recalled preset {index + 1}: {self._preset_vars[index].get()}")

    def _save_preset(self, index: int):
        name = self._preset_vars[index].get()
        if messagebox.askyesno(
            "Save Preset",
            f"Overwrite preset {index + 1} ({name}) with the current camera position?",
            parent=self,
        ):
            self._send(visca.preset_save(index))
            self._set_status(f"Saved preset {index + 1}: {name}")

    def _rename_preset(self, index: int):
        new_name = simpledialog.askstring(
            "Rename Preset",
            f"New name for preset {index + 1}:",
            initialvalue=self._preset_vars[index].get(),
            parent=self,
        )
        if new_name and new_name.strip():
            self._preset_vars[index].set(new_name.strip())
            self._save_config()
            self._set_status(f"Preset {index + 1} renamed to '{new_name.strip()}'")

    # ── Keyboard helpers (suppress OS key-repeat) ─────────────────────────────

    def _ptz_key_press(self, direction: str):
        if direction in self._ptz_pressed:
            return  # repeated event — ignore
        self._ptz_pressed.add(direction)
        self._ptz_start(direction)

    def _ptz_key_release(self, direction: str):
        self._ptz_pressed.discard(direction)
        if not self._ptz_pressed:
            self._send(visca.pan_tilt('stop'))

    def _zoom_key_press(self, direction: str):
        if direction in self._zoom_pressed:
            return
        self._zoom_pressed.add(direction)
        self._zoom_start(direction)

    def _zoom_key_release(self, direction: str):
        self._zoom_pressed.discard(direction)
        if not self._zoom_pressed:
            self._send(visca.zoom('stop'))

    # ── Status / lifecycle ────────────────────────────────────────────────────

    def _set_status(self, msg: str):
        self._status_var.set(msg)

    def on_close(self):
        if self.ser:
            try:
                self.ser.close()
            except Exception:
                pass
        self._save_config()
        self.destroy()


if __name__ == '__main__':
    app = App()
    app.protocol('WM_DELETE_WINDOW', app.on_close)
    app.mainloop()
