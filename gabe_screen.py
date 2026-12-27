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
        root.geometry("960x300")
        root.configure(bg="#063a40")
        self.region = None
        self.mic_on = False
        self.recording = False
        self.paused = False
        self.frames_thread = None
        self.audio_frames = []
        self.start_time = None
        self.elapsed = 0

        tk.Label(root, text="GABE SCREEN", font=("Arial", 26, "bold"),
                 fg="#eafffb", bg="#063a40").pack(pady=(14, 2))
        self.status = tk.Label(root, text="Aperte no botao roxo para selecionar a area",
                               font=("Arial", 13), fg="#bfeee6", bg="#063a40")
        self.status.pack()
        self.timer = tk.Label(root, text="00:00", font=("Arial", 22, "bold"),
                              fg="white", bg="#063a40")
        self.timer.pack(pady=4)

        bar = tk.Frame(root, bg="#063a40"); bar.pack(pady=10)
        self.btn_play = self.make_btn(bar, "▶\nGRAVAR", "#16a34a", self.play)
        self.btn_pause = self.make_btn(bar, "⏸\nPAUSAR", "#d97706", self.pause)
        self.btn_stop = self.make_btn(bar, "⏹\nPARAR", "#dc2626", self.stop)
        self.btn_mic = self.make_btn(bar, "🎤\nMICROFONE", "#2563eb", self.toggle_mic)
        self.btn_area = self.make_btn(bar, "⛶\nAREA", "#7c3aed", self.select_area)
        tk.Label(root, text="Criado por Eliseu Gabriel Antunes da Silva",
                 font=("Arial", 9), fg="#7fb8b2", bg="#063a40").pack(side="bottom", pady=8)
        self.tick()

    def make_btn(self, parent, text, color, cmd):
        b = tk.Button(parent, text=text, command=cmd, width=11, height=4,
                      font=("Arial", 13, "bold"), fg="white", bg=color,
                      activebackground=color, relief="raised", bd=3, cursor="hand2")
        b.pack(side="left", padx=10)
        return b

    def set_status(self, t):
        self.status.config(text=t)

    def tick(self):
        if self.recording and not self.paused:
            s = int(self.elapsed + (time.time() - self.start_time))
            self.timer.config(text=f"{s//60:02d}:{s%60:02d}")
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
            self.btn_area.config(bg="#dc2626", activebackground="#dc2626")
            self.set_status(f"Area selecionada ({x2-x1}x{y2-y1}). Ative o microfone e aperte GRAVAR")
        cv.bind("<ButtonPress-1>", down); cv.bind("<B1-Motion>", move); cv.bind("<ButtonRelease-1>", up)
        ov.bind("<Escape>", lambda e: (ov.destroy(), self.root.deiconify()))

    def toggle_mic(self):
        if not HAS_AUDIO:
            messagebox.showinfo("GABE SCREEN", "Audio nao disponivel nesta versao.")
            return
        self.mic_on = not self.mic_on
        self.btn_mic.config(bg="#1d4ed8" if self.mic_on else "#2563eb",
                            relief="sunken" if self.mic_on else "raised")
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
        self.btn_play.config(bg="#dc2626", activebackground="#dc2626")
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
            self.btn_play.config(bg="#16a34a", activebackground="#16a34a")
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
