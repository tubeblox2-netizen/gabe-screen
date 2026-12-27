import tkinter as tk
from tkinter import filedialog, messagebox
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
        root.resizable(False, False)
        root.configure(bg="#063a40")
        self.region = None
        self.mic_on = False
        self.recording = False
        self.paused = False
        self.frames_thread = None
        self.audio_frames = []
        self.start_time = None
        self.elapsed = 0

        self.canvas = tk.Canvas(root, width=1280, height=420, highlightthickness=0, bg="#063a40")
        self.canvas.pack()
        self.draw_bg()
        self.canvas.create_text(640, 42, text="GABE SCREEN", font=("Arial", 34, "bold"), fill="#eafffb")
        self.status_id = self.canvas.create_text(640, 84, text="Aperte no botao roxo para selecionar a area",
                                                 font=("Arial", 14), fill="#bfeee6")
        self.timer_id = self.canvas.create_text(640, 118, text="00:00", font=("Arial", 24, "bold"), fill="white")
        self.buttons = {}
        specs = [
            ("play", 250, "#16a34a", "#86efac", "play", self.play),
            ("pause", 450, "#d97706", "#fde68a", "pause", self.pause),
            ("stop", 650, "#dc2626", "#fecaca", "stop", self.stop),
            ("mic", 850, "#2563eb", "#bfdbfe", "mic", self.toggle_mic),
            ("area", 1050, "#7c3aed", "#ddd6fe", "area", self.select_area),
        ]
        for name, cx, color, light, icon, cmd in specs:
            self.draw_button(name, cx, 255, color, light, icon, cmd)
        self.canvas.create_text(640, 398, text="Criado por Eliseu Gabriel Antunes da Silva",
                                font=("Arial", 10), fill="#7fb8b2")
        self.tick()

    def draw_bg(self):
        c = self.canvas
        for y in range(420):
            t = y / 420
            r = int(3 + 10 * t); g = int(42 + 44 * t); b = int(52 + 48 * t)
            c.create_line(0, y, 1280, y, fill=f"#{r:02x}{g:02x}{b:02x}")
        # faixa prata esverdeada
        for y in range(160, 355):
            t = abs(y - 257) / 97
            v = int(190 - 90 * t)
            c.create_line(0, y, 1280, y, fill=f"#{v-30:02x}{v:02x}{v:02x}", stipple="gray25")

    def draw_button(self, name, cx, cy, color, light, icon, cmd):
        c = self.canvas
        tag = f"btn_{name}"
        c.delete(tag)
        r = 78
        c.create_oval(cx-r-8, cy-r-8, cx+r+8, cy+r+8, outline=color, width=3, tags=tag)
        c.create_oval(cx-r, cy-r+10, cx+r, cy+r+10, fill="#02181c", outline="", tags=tag)
        for i in range(r, 0, -4):
            f = i / r
            col = self.shade(color, 0.65 + 0.55 * f)
            c.create_oval(cx-i, cy-i, cx+i, cy+i, fill=col, outline="", tags=tag)
        c.create_oval(cx-r, cy-r, cx+r, cy+r, outline="white", width=4, tags=tag)
        c.create_oval(cx-58, cy-66, cx+18, cy-24, fill="#ffffff", stipple="gray25", outline="", tags=tag)
        self.draw_icon(cx, cy, icon, tag)
        self.buttons[name] = {"cx": cx, "cy": cy, "color": color, "light": light, "icon": icon, "cmd": cmd}
        c.tag_bind(tag, "<Button-1>", lambda e, f=cmd: f())
        c.tag_bind(tag, "<Enter>", lambda e: c.config(cursor="hand2"))
        c.tag_bind(tag, "<Leave>", lambda e: c.config(cursor=""))

    def shade(self, hexcolor, f):
        h = hexcolor.lstrip("#")
        r, g, b = (min(255, int(int(h[i:i+2], 16) * f)) for i in (0, 2, 4))
        return f"#{r:02x}{g:02x}{b:02x}"

    def draw_icon(self, cx, cy, icon, tag):
        c = self.canvas
        if icon == "play":
            c.create_polygon(cx-24, cy-36, cx-24, cy+36, cx+40, cy, fill="white", tags=tag)
        elif icon == "pause":
            c.create_rectangle(cx-32, cy-36, cx-9, cy+36, fill="white", outline="", tags=tag)
            c.create_rectangle(cx+9, cy-36, cx+32, cy+36, fill="white", outline="", tags=tag)
        elif icon == "stop":
            c.create_rectangle(cx-32, cy-32, cx+32, cy+32, fill="white", outline="", tags=tag)
        elif icon == "mic":
            c.create_oval(cx-21, cy-50, cx+21, cy+16, fill="white", outline="", tags=tag)
            c.create_arc(cx-38, cy-26, cx+38, cy+38, start=180, extent=180, outline="white", width=8, tags=tag)
            c.create_line(cx, cy+38, cx, cy+56, fill="white", width=8, tags=tag)
            c.create_line(cx-24, cy+56, cx+24, cy+56, fill="white", width=8, tags=tag)
        elif icon == "area":
            for dx, dy in [(-1,-1),(1,-1),(-1,1),(1,1)]:
                x, y = cx + dx*34, cy + dy*34
                c.create_line(x, y, x - dx*22, y, fill="white", width=7, tags=tag)
                c.create_line(x, y, x, y - dy*22, fill="white", width=7, tags=tag)
            c.create_oval(cx-6, cy-6, cx+6, cy+6, fill="white", outline="", tags=tag)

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
        writer = cv2.VideoWriter(self.out_path, fourcc, 30.0, (w, h))
        frame_time = 1 / 30.0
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
            with sd.InputStream(samplerate=44100, channels=1, callback=cb):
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
