import tkinter as tk
from tkinter import font as tkfont
import time
import threading

BG = "#070714"
CARD = "#0f0f2a"
ACCENT = "#818cf8"
GREEN = "#22c55e"
RED = "#ef4444"
FG = "#e2e8f0"


class BinarySearchViz(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Binary Search Visualizer")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.geometry("760x520")
        self.arr = []
        self.running = False
        self._build()
        self._generate_array()

    def _build(self):
        tk.Label(self, text="🔍  Binary Search Visualizer", bg=BG, fg=FG,
                 font=tkfont.Font(family="Helvetica", size=20, weight="bold")).pack(pady=(20,6))

        # Controls
        ctrl = tk.Frame(self, bg=BG)
        ctrl.pack(pady=6)

        for lbl, attr, default in [("Size:", "size_var", 20), ("Target:", "target_var", None)]:
            f = tk.Frame(ctrl, bg=BG)
            f.pack(side="left", padx=14)
            tk.Label(f, text=lbl, bg=BG, fg="#94a3b8",
                     font=tkfont.Font(family="Helvetica", size=11)).pack(anchor="w")
            if attr == "size_var":
                var = tk.IntVar(value=default)
            else:
                var = tk.StringVar(value="")
            setattr(self, attr, var)
            tk.Entry(f, textvariable=var, width=8,
                     font=tkfont.Font(family="Courier", size=14),
                     bg=CARD, fg=FG, insertbackground=FG, relief="flat",
                     justify="center").pack(ipady=6)

        tk.Button(ctrl, text="⟳ New Array", command=self._generate_array,
                  bg="#374151", fg=FG, relief="flat",
                  font=tkfont.Font(family="Helvetica", size=11, weight="bold"),
                  padx=14, pady=8, cursor="hand2").pack(side="left", padx=8, pady=(18,0))
        self.search_btn = tk.Button(ctrl, text="▶ Search", command=self._start_search,
                                    bg=ACCENT, fg="#0a0a20", relief="flat",
                                    font=tkfont.Font(family="Helvetica", size=11, weight="bold"),
                                    padx=14, pady=8, cursor="hand2")
        self.search_btn.pack(side="left", padx=8, pady=(18,0))

        # Speed
        spd_f = tk.Frame(ctrl, bg=BG)
        spd_f.pack(side="left", padx=14, pady=(18,0))
        tk.Label(spd_f, text="Speed:", bg=BG, fg="#94a3b8",
                 font=tkfont.Font(family="Helvetica", size=10)).pack(anchor="w")
        self.speed_var = tk.DoubleVar(value=0.6)
        tk.Scale(spd_f, variable=self.speed_var, from_=0.1, to=1.5, resolution=0.1,
                 orient="horizontal", bg=BG, fg=FG, troughcolor=CARD,
                 sliderrelief="flat", highlightthickness=0, showvalue=False, length=100).pack()

        # Canvas
        self.canvas = tk.Canvas(self, width=720, height=260, bg=CARD,
                                highlightthickness=2, highlightbackground="#1e1e45")
        self.canvas.pack(padx=20, pady=10)

        # Log
        log_f = tk.Frame(self, bg=CARD)
        log_f.pack(padx=20, pady=6, fill="x")
        self.log_txt = tk.Text(log_f, height=4, font=tkfont.Font(family="Courier", size=11),
                               bg=CARD, fg=FG, relief="flat", padx=12, pady=8, wrap="word",
                               state="disabled")
        self.log_txt.pack(fill="x")
        self.log_txt.tag_configure("found",  foreground=GREEN)
        self.log_txt.tag_configure("miss",   foreground=RED)
        self.log_txt.tag_configure("step",   foreground=ACCENT)

        self.status = tk.Label(self, text="", bg=BG, fg=ACCENT,
                               font=tkfont.Font(family="Helvetica", size=12))
        self.status.pack(pady=(0,14))

    def _generate_array(self):
        import random
        n = min(max(int(self.size_var.get()), 5), 30)
        self.arr = sorted(random.sample(range(1, 200), n))
        self.target_var.set(str(self.arr[n//2]))
        self._draw_array([])
        self.log_txt.config(state="normal")
        self.log_txt.delete("1.0","end")
        self.log_txt.config(state="disabled")
        self.status.config(text="Array generated. Set a target and click Search.")

    def _draw_array(self, highlights, mid=-1, left=-1, right=-1, found=-1):
        self.canvas.delete("all")
        n = len(self.arr)
        if not n:
            return
        w, h = 720, 260
        bar_w = w / n
        max_v = max(self.arr) if self.arr else 1

        for i, v in enumerate(self.arr):
            x0 = i * bar_w + 4
            x1 = (i+1) * bar_w - 4
            bar_h = int(v / max_v * (h - 40))
            y0 = h - bar_h
            y1 = h

            if i == found:
                color = GREEN
            elif i == mid:
                color = "#f59e0b"
            elif left <= i <= right:
                color = "#4f46e5"
            else:
                color = "#1e1e45"

            self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
            if bar_w > 24:
                self.canvas.create_text((x0+x1)//2, y0-8, text=str(v),
                                        fill=FG, font=("Courier", 9))

    def _start_search(self):
        if self.running:
            return
        try:
            target = int(self.target_var.get())
        except:
            self.status.config(text="Enter a valid integer target")
            return
        self.running = True
        self.search_btn.config(state="disabled")
        threading.Thread(target=self._binary_search, args=(target,), daemon=True).start()

    def _binary_search(self, target):
        arr = self.arr[:]
        lo, hi = 0, len(arr)-1
        delay = self.speed_var.get()
        step = 0

        def log(msg, tag="step"):
            self.log_txt.config(state="normal")
            self.log_txt.insert("end", msg+"\n", tag)
            self.log_txt.see("end")
            self.log_txt.config(state="disabled")

        while lo <= hi:
            mid = (lo + hi) // 2
            self._draw_array([], mid=mid, left=lo, right=hi)
            step += 1
            log(f"Step {step}: lo={lo}, mid={mid}, hi={hi} | arr[mid]={arr[mid]}")
            time.sleep(delay)

            if arr[mid] == target:
                self._draw_array([], found=mid)
                log(f"✅ Found {target} at index {mid}!", "found")
                self.status.config(text=f"✅ Found {target} at index {mid} in {step} steps!", fg=GREEN)
                break
            elif arr[mid] < target:
                lo = mid + 1
                log(f"   → {arr[mid]} < {target}, search right half")
            else:
                hi = mid - 1
                log(f"   → {arr[mid]} > {target}, search left half")
        else:
            log(f"❌ {target} not found in array.", "miss")
            self.status.config(text=f"❌ {target} not in array.", fg=RED)

        self.running = False
        self.search_btn.config(state="normal")


if __name__ == "__main__":
    BinarySearchViz().mainloop()
