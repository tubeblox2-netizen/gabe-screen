import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading, time, os
import numpy as np
import cv2
import mss

try:
    import sounddevice as sd
    import soundfile as sf
    HAS_AUDIO = True
except Exception:
    HAS_AUDIO = False

# GABE SCREEN - gravador de area da tela
# Criado por Eliseu Gabriel Antunes da Silva

class App:
    def __init__(self, root):
        self.root = root
        root.title("GABE SCREEN")
        root.geometry("1280x420")
        root.minsize(640, 280)
        root.configure(bg="#063a40")
        self.region = None
        self.mic_on = False
        self.recording = False
        self.paused = False
        self.frames_thread = None
        self.audio_frames = []
        self.start_time = None
        self.elapsed = 0

        self.mic_device = None
        self.quality = "Alta (30 fps)"
        self.theme = "dark"
        self.scale = 1.0
        self.canvas = tk.Canvas(root, width=1280, height=420, highlightthickness=0, bg="#063a40")
        self.canvas.pack(fill="both", expand=True)
        root.bind("<Configure>", self.on_resize)
        gear = tk.Button(root, text="⚙", command=self.open_settings, font=("Arial", 16, "bold"),
                         fg="white", bg="#0a4a52", activebackground="#0a4a52", relief="flat", cursor="hand2")
        gear.place(relx=1.0, x=-52, y=10, width=42, height=42)
        self.theme_btn = tk.Button(root, text="☀ Claro", command=self.toggle_theme, font=("Arial", 11, "bold"),
                         fg="white", bg="#0a4a52", activebackground="#0a4a52", relief="flat", cursor="hand2")
        self.theme_btn.place(relx=1.0, x=-150, y=10, width=90, height=42)
        self.draw_bg()
        self.canvas.create_text(640, 42, text="GABE SCREEN", font=("Arial", 34, "bold"), fill="#eafffb")
        self.status_id = self.canvas.create_text(640, 84, text="Aperte em SELECIONAR AREA para escolher a area",
                                                 font=("Arial", 14), fill="#bfeee6")
        self.timer_id = self.canvas.create_text(640, 118, text="00:00", font=("Arial", 24, "bold"), fill="white")
        self.buttons = {}
        specs = [
            ("play", 250, "#16a34a", "#86efac", "play", self.play),
            ("pause", 450, "#d97706", "#fde68a", "pause", self.pause),
            ("stop", 650, "#dc2626", "#fecaca", "stop", self.stop),
            ("mic", 850, "#2563eb", "#bfdbfe", "mic", self.toggle_mic),
            ("area", 1050, "#ef4444", "#fecaca", "area", self.select_area),
        ]
        for name, cx, color, light, icon, cmd in specs:
            self.draw_button(name, cx, 255, color, light, icon, cmd)
        self.canvas.create_text(640, 398, text="Criado por Eliseu Gabriel Antunes da Silva",
                                font=("Arial", 10), fill="#7fb8b2")
        self.tick()

    def colors(self):
        if self.theme == "light":
            return {"title":"#10222b","sub":"#40565f","timer":"#10222b","foot":"#5a6d74","label":"#10222b"}
        return {"title":"#eafffb","sub":"#bfeee6","timer":"white","foot":"#7fb8b2","label":"white"}

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.theme_btn.config(text="🌙 Escuro" if self.theme == "light" else "☀ Claro")
        self.redraw_all()

    def redraw_all(self):
        sc = self.scale
        self.canvas.delete("all")
        self.draw_bg()
        col = self.colors()
        self.canvas.create_text(640*sc, 64*sc, text="GABE SCREEN", font=("Arial", max(14,int(36*sc)), "bold"), fill=col["title"])
        self.status_id = self.canvas.create_text(640*sc, 100*sc, text="Aperte em SELECIONAR AREA para escolher a area", font=("Arial", max(9,int(13*sc))), fill=col["sub"])
        self.timer_id = self.canvas.create_text(640*sc, 140*sc, text="00:00", font=("Arial", max(14,int(30*sc)), "bold"), fill=col["timer"])
        for name, b in list(self.buttons.items()):
            self.draw_button(name, b["cx"], b["cy"], b["color"], b["light"], b["icon"], b["cmd"])
        self.canvas.create_text(640*sc, 404*sc, text="Criado por Eliseu Gabriel Antunes da Silva", font=("Arial", max(8,int(10*sc))), fill=col["foot"])

    def draw_bg(self):
        c = self.canvas
        for y in range(int(420*self.scale)+1):
            t = y / max(1,(420*self.scale))
            if self.theme == "light":
                r = int(248 - 14*t); g = int(250 - 12*t); b = int(252 - 8*t)
            else:
                r = int(6 + 8*t); g = int(26 + 30*t); b = int(38 + 34*t)
            c.create_line(0, y, 1280*self.scale, y, fill=f"#{r:02x}{g:02x}{b:02x}")

    def draw_button(self, name, cx0, cy0, color, light, icon, cmd):
        c = self.canvas
        cx, cy = cx0 * self.scale, cy0 * self.scale
        tag = f"btn_{name}"
        c.delete(tag)
        r = int(78 * self.scale)
        c.create_oval(cx-r-int(14*self.scale), cy-r-int(14*self.scale), cx+r+int(14*self.scale), cy+r+int(14*self.scale), outline=color, width=2, stipple="gray50", tags=tag)
        c.create_oval(cx-r-8, cy-r-8, cx+r+8, cy+r+8, outline=color, width=3, tags=tag)
        c.create_oval(cx-r, cy-r+10, cx+r, cy+r+10, fill="#02181c", outline="", tags=tag)
        inner = "#ffffff" if self.theme == "light" else "#0b2233"
        c.create_oval(cx-r, cy-r, cx+r, cy+r, fill=inner, outline="", tags=tag)
        c.create_oval(cx-r, cy-r, cx+r, cy+r, outline=color, width=max(3,int(5*self.scale)), tags=tag)
        c.create_oval(cx-int(52*self.scale), cy-int(64*self.scale), cx+int(14*self.scale), cy-int(30*self.scale), fill="#ffffff", stipple="gray12", outline="", tags=tag)
        self._icon_color = color
        self.draw_icon(cx, cy, icon, tag)
        labels = {"play":"GRAVAR","pause":"PAUSAR","stop":"PARAR","mic":"MICROFONE","area":"SELECIONAR\nAREA"}
        c.create_text(cx, cy + r + int(24*self.scale), text=labels.get(name,""), font=("Arial", max(8,int(12*self.scale)), "bold"), fill=self.colors()["label"], tags=tag, justify="center")
        self.buttons[name] = {"cx": cx0, "cy": cy0, "color": color, "light": light, "icon": icon, "cmd": cmd}
        c.tag_bind(tag, "<Button-1>", lambda e, f=cmd: f())
        c.tag_bind(tag, "<Enter>", lambda e: c.config(cursor="hand2"))
        c.tag_bind(tag, "<Leave>", lambda e: c.config(cursor=""))

    def shade(self, hexcolor, f):
        h = hexcolor.lstrip("#")
        r, g, b = (min(255, int(int(h[i:i+2], 16) * f)) for i in (0, 2, 4))
        return f"#{r:02x}{g:02x}{b:02x}"

    def draw_icon(self, cx, cy, icon, tag):
        c = self.canvas
        k = self.scale
        def X(v): return cx + v * k
        def Y(v): return cy + v * k
        w = max(2, int(8 * k))
        if icon == "play":
            c.create_polygon(X(-24), Y(-36), X(-24), Y(36), X(40), Y(0), fill=self._icon_color, tags=tag)
        elif icon == "pause":
            c.create_rectangle(X(-32), Y(-36), X(-9), Y(36), fill="white", outline="", tags=tag)
            c.create_rectangle(X(9), Y(-36), X(32), Y(36), fill="white", outline="", tags=tag)
        elif icon == "stop":
            c.create_rectangle(X(-32), Y(-32), X(32), Y(32), fill="white", outline="", tags=tag)
        elif icon == "mic":
            c.create_oval(X(-21), Y(-50), X(21), Y(16), fill="white", outline="", tags=tag)
            c.create_arc(X(-38), Y(-26), X(38), Y(38), start=180, extent=180, outline=self._icon_color, width=w, tags=tag)
            c.create_line(X(0), Y(38), X(0), Y(56), fill=self._icon_color, width=w, tags=tag)
            c.create_line(X(-24), Y(56), X(24), Y(56), fill=self._icon_color, width=w, tags=tag)
        elif icon == "area":
            for dx, dy in [(-1,-1),(1,-1),(-1,1),(1,1)]:
                x, y = X(dx*34), Y(dy*34)
                c.create_line(x, y, X(dx*12), y, fill=self._icon_color, width=max(2,int(7*k)), tags=tag)
                c.create_line(x, y, x, Y(dy*12), fill=self._icon_color, width=max(2,int(7*k)), tags=tag)
            c.create_oval(X(-6), Y(-6), X(6), Y(6), fill="white", outline="", tags=tag)

    def set_btn_color(self, name, color):
        b = self.buttons[name]
        self.draw_button(name, b["cx"], b["cy"], color, b["light"], b["icon"], b["cmd"])

    def set_status(self, t):
        self.canvas.itemconfig(self.status_id, text=t)

    def tick(self):
        if self.recording and not self.paused:
            s = int(self.elapsed + (time.time() - self.start_time))
            self.canvas.itemconfig(self.timer_id, text=f"{s//60:02d}:{s%60:02d}")
        self.root.after(500, self.tick)

    def on_resize(self, e):
        if e.widget is not self.root:
            return
        w, h = max(640, e.width), max(280, e.height)
        sc = min(w / 1280, h / 420)
        if abs(sc - self.scale) < 0.02:
            return
        self.scale = sc
        self.redraw_all()

    def open_settings(self):
        win = tk.Toplevel(self.root)
        win.title("Configuracoes - GABE SCREEN")
        win.geometry("460x420")
        win.configure(bg="#063a40")
        win.transient(self.root)
        tk.Label(win, text="Configuracoes", font=("Arial", 18, "bold"), fg="#eafffb", bg="#063a40").pack(pady=14)
        tk.Label(win, text="Microfone:", font=("Arial", 12, "bold"), fg="white", bg="#063a40").pack(anchor="w", padx=24)
        mics = ["Padrao do Windows"]
        self._mic_ids = [None]
        if HAS_AUDIO:
            try:
                for i, d in enumerate(sd.query_devices()):
                    if d.get("max_input_channels", 0) > 0:
                        mics.append(d["name"]); self._mic_ids.append(i)
            except Exception:
                pass
        mic_var = tk.StringVar(value=mics[0] if self.mic_device is None else mics[self._mic_ids.index(self.mic_device)] if self.mic_device in self._mic_ids else mics[0])
        ttk.Combobox(win, textvariable=mic_var, values=mics, state="readonly", width=48).pack(padx=24, pady=6)
        tk.Label(win, text="Qualidade do video:", font=("Arial", 12, "bold"), fg="white", bg="#063a40").pack(anchor="w", padx=24, pady=(12,0))
        q_var = tk.StringVar(value=self.quality)
        ttk.Combobox(win, textvariable=q_var, state="readonly", width=48,
                     values=["Baixa (15 fps)", "Media (24 fps)", "Alta (30 fps)", "Maxima (60 fps)"]).pack(padx=24, pady=6)
        def save():
            self.mic_device = self._mic_ids[mics.index(mic_var.get())]
            self.quality = q_var.get()
            self.set_status(f"Configuracoes salvas: {self.quality}")
            win.destroy()
        tk.Button(win, text="Salvar", command=save, font=("Arial", 12, "bold"), fg="white", bg="#16a34a", width=16).pack(pady=16)
        tk.Frame(win, bg="#2a7a84", height=2).pack(fill="x", padx=24, pady=6)
        tk.Label(win, text="Sobre", font=("Arial", 14, "bold"), fg="#eafffb", bg="#063a40").pack(pady=6)
        tk.Label(win, text="Desenvolvedor: Gabriel Silva\nEmail: tubeblox2@gmail.com\nVersao 1.0",
                 font=("Arial", 12), fg="#bfeee6", bg="#063a40", justify="center").pack()

    def select_area(self):
        self.root.withdraw()
        ov = tk.Toplevel()
        ov.attributes("-fullscreen", True)
        ov.attributes("-alpha", 0.25)
        ov.configure(bg="black")
        ov.attributes("-topmost", True)
        cv = tk.Canvas(ov, bg="black", highlightthickness=0, cursor="crosshair")
        cv.pack(fill="both", expand=True)
        state = {"x": 0, "y": 0, "rect": None}
        def down(e):
            state["x"], state["y"] = e.x, e.y
            state["rect"] = cv.create_rectangle(e.x, e.y, e.x, e.y, outline="red", width=3)
        def move(e):
            if state["rect"]:
                cv.coords(state["rect"], state["x"], state["y"], e.x, e.y)
        def up(e):
            x1, y1 = min(state["x"], e.x), min(state["y"], e.y)
            x2, y2 = max(state["x"], e.x), max(state["y"], e.y)
            ov.destroy(); self.root.deiconify()
            if x2 - x1 < 40 or y2 - y1 < 30:
                self.set_status("Area muito pequena, tente de novo"); return
            self.region = {"left": x1, "top": y1, "width": x2 - x1, "height": y2 - y1}
            self.set_btn_color("area", "#dc2626")
            self.set_status(f"Area selecionada ({x2-x1}x{y2-y1}). Ative o microfone e aperte GRAVAR")
        cv.bind("<ButtonPress-1>", down); cv.bind("<B1-Motion>", move); cv.bind("<ButtonRelease-1>", up)
        ov.bind("<Escape>", lambda e: (ov.destroy(), self.root.deiconify()))

    def toggle_mic(self):
        if not HAS_AUDIO:
            messagebox.showinfo("GABE SCREEN", "Audio nao disponivel nesta versao.")
            return
        self.mic_on = not self.mic_on
        self.set_btn_color("mic", "#1d4ed8" if self.mic_on else "#2563eb")
        self.set_status("Microfone ativado. Aperte GRAVAR" if self.mic_on else "Microfone desligado")

    def play(self):
        if self.recording and self.paused:
            self.paused = False; self.start_time = time.time()
            self.set_status("Gravando..."); return
        if self.recording:
            return
        if not self.region:
            self.set_status("Primeiro selecione a area no botao roxo"); return
        path = filedialog.asksaveasfilename(defaultextension=".mp4",
                    filetypes=[("Video MP4", "*.mp4")],
                    initialfile="gabe-screen.mp4", title="Salvar gravacao")
        if not path:
            return
        self.out_path = path
        self.recording = True; self.paused = False; self.elapsed = 0
        self.start_time = time.time()
        self.set_btn_color("play", "#dc2626")
        self.set_status("Gravando a area selecionada... (a janela do gravador nao entra no video)")
        self.audio_frames = []
        self.frames_thread = threading.Thread(target=self.record_loop, daemon=True)
        self.frames_thread.start()
        if self.mic_on and HAS_AUDIO:
            threading.Thread(target=self.audio_loop, daemon=True).start()

    def record_loop(self):
        region = self.region
        w, h = region["width"], region["height"]
        w -= w % 2; h -= h % 2
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        fps = {"Baixa (15 fps)":15.0,"Media (24 fps)":24.0,"Alta (30 fps)":30.0,"Maxima (60 fps)":60.0}.get(self.quality,30.0)
        writer = cv2.VideoWriter(self.out_path, fourcc, fps, (w, h))
        frame_time = 1 / fps
        with mss.mss() as sct:
            mon = {"left": region["left"], "top": region["top"], "width": w, "height": h}
            while self.recording:
                t0 = time.time()
                if not self.paused:
                    img = np.array(sct.grab(mon))[:, :, :3]
                    writer.write(img)
                dt = frame_time - (time.time() - t0)
                if dt > 0:
                    time.sleep(dt)
        writer.release()
        self.finish()

    def audio_loop(self):
        def cb(indata, frames, t, status):
            if self.recording and not self.paused:
                self.audio_frames.append(indata.copy())
        try:
            with sd.InputStream(samplerate=44100, channels=1, callback=cb, device=self.mic_device):
                while self.recording:
                    time.sleep(0.1)
        except Exception:
            pass

    def pause(self):
        if self.recording and not self.paused:
            self.paused = True
            self.elapsed += time.time() - self.start_time
            self.set_status("Pausado. Aperte GRAVAR para continuar")

    def stop(self):
        if self.recording:
            self.recording = False
            self.set_status("Salvando...")

    def finish(self):
        def done():
            self.set_btn_color("play", "#16a34a")
            msg = f"Gravacao salva em:\n{self.out_path}"
            if self.mic_on and self.audio_frames and HAS_AUDIO:
                try:
                    audio = np.concatenate(self.audio_frames, axis=0)
                    wav = os.path.splitext(self.out_path)[0] + "-microfone.wav"
                    sf.write(wav, audio, 44100)
                    msg += f"\nAudio do microfone:\n{wav}"
                except Exception:
                    pass
            self.set_status("Gravacao salva. Pode gravar de novo")
            messagebox.showinfo("GABE SCREEN", msg)
        self.root.after(0, done)

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
