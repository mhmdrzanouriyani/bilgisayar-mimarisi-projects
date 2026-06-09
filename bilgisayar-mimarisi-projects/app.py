"""
BLM230 — Hamming ECC simulator (GUI).
Python 3.10+ recommended. Run: python app.py
"""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from hamming_core import (
    HammingParams,
    codeword_to_lists,
    correct_single_error,
    encode_data_bits,
    extract_data_bits,
    params_for_data_len,
    syndrome,
)

# --- Tema renkleri ---
COL_BG = "#e8edf4"
COL_HEADER = "#0c1222"
COL_HEADER_MUTED = "#8b9bb4"
COL_CARD = "#ffffff"
COL_CARD_EDGE = "#d0dae8"
COL_ACCENT = "#0d9488"
COL_ACCENT_HOVER = "#0f7669"
COL_TEXT = "#0f172a"
COL_MUTED = "#64748b"
COL_CODE_BG = "#0f172a"
COL_CODE_FG = "#e2e8f0"
COL_CODE_DIM = "#64748b"
COL_SUCCESS = "#059669"
COL_WARN_BG = "#fffbeb"
COL_WARN_FG = "#b45309"


class HammingApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("BLM230 — Hamming ECC Simülatörü")
        self.minsize(900, 620)
        self.configure(bg=COL_BG)

        self.data_len = tk.IntVar(value=8)
        self.memory_codeword: list[int] | None = None
        self.flip_position = tk.IntVar(value=1)

        self._mono = tkfont.nametofont("TkFixedFont")
        try:
            self._mono.configure(family="Cascadia Mono", size=10)
        except tk.TclError:
            self._mono.configure(family="Consolas", size=10)

        self._setup_ttk_style()
        self._build()

    def _setup_ttk_style(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            ".",
            background=COL_BG,
            foreground=COL_TEXT,
            font=("Segoe UI", 10),
        )
        style.configure("TFrame", background=COL_BG)
        style.configure("CardInner.TFrame", background=COL_CARD)
        style.configure("TLabel", background=COL_BG, foreground=COL_TEXT)
        style.configure("Card.TLabel", background=COL_CARD, foreground=COL_TEXT, font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background=COL_CARD, foreground=COL_ACCENT, font=("Segoe UI", 11, "bold"))
        style.configure("Muted.TLabel", background=COL_CARD, foreground=COL_MUTED, font=("Segoe UI", 9))
        style.configure("TRadiobutton", background=COL_BG, font=("Segoe UI", 10))
        style.map("TRadiobutton", background=[("active", COL_BG)])
        style.configure("TEntry", fieldbackground="#ffffff", padding=(10, 8), font=("Consolas", 11))
        style.configure("TSpinbox", fieldbackground="#ffffff", padding=(6, 4))
        style.configure("TButton", padding=(16, 10), font=("Segoe UI", 10))
        style.configure("Accent.TButton", background=COL_ACCENT, foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map(
            "Accent.TButton",
            background=[("active", COL_ACCENT_HOVER), ("pressed", "#115e59")],
            foreground=[("disabled", "#cbd5e1")],
        )
        style.configure("Secondary.TButton", background=COL_CARD, foreground=COL_TEXT, font=("Segoe UI", 10))
        style.map(
            "Secondary.TButton",
            background=[("active", "#f1f5f9")],
        )

    def _params(self) -> HammingParams:
        return params_for_data_len(self.data_len.get())

    def _card(self, parent: tk.Widget, title: str) -> tuple[tk.Frame, ttk.Frame]:
        """Dış çerçeve (gölge hissi) + içerik frame."""
        outer = tk.Frame(parent, bg=COL_CARD_EDGE)
        inner = tk.Frame(outer, bg=COL_CARD, highlightthickness=0)
        inner.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        head = tk.Frame(inner, bg=COL_CARD)
        head.pack(fill=tk.X, padx=16, pady=(14, 8))
        tk.Frame(head, bg=COL_ACCENT, width=4, height=22).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(head, text=title, style="CardTitle.TLabel").pack(side=tk.LEFT)
        body = ttk.Frame(inner, style="CardInner.TFrame", padding=(16, 8, 16, 16))
        body.pack(fill=tk.BOTH, expand=True)
        return outer, body

    def _build(self) -> None:
        root = ttk.Frame(self, padding=0)
        root.pack(fill=tk.BOTH, expand=True)

        # —— Header ——
        header = tk.Frame(root, bg=COL_HEADER)
        header.pack(fill=tk.X)
        header_pad = tk.Frame(header, bg=COL_HEADER)
        header_pad.pack(fill=tk.BOTH, padx=28, pady=22)
        badge = tk.Label(
            header_pad,
            text="BLM230",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=4,
        )
        badge.pack(anchor=tk.W)
        tk.Label(
            header_pad,
            text="Hamming Hata Düzeltme Kodu Simülatörü",
            bg=COL_HEADER,
            fg="#f8fafc",
            font=("Segoe UI", 20, "bold"),
        ).pack(anchor=tk.W, pady=(6, 4))
        tk.Label(
            header_pad,
            text="Veriyi kodlayın, bellekte tutun, tek bit hata verin, sendrom ve düzeltmeyi izleyin.",
            bg=COL_HEADER,
            fg=COL_HEADER_MUTED,
            font=("Segoe UI", 11),
        ).pack(anchor=tk.W)

        # —— Mod seçimi ——
        bar = ttk.Frame(root, padding=(24, 16, 24, 8))
        bar.pack(fill=tk.X)
        ttk.Label(bar, text="Veri uzunluğu", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=(0, 12))
        seg = tk.Frame(bar, bg="#cbd5e1")
        seg.pack(side=tk.LEFT)
        inner_seg = tk.Frame(seg, bg=COL_CARD)
        inner_seg.pack(padx=1, pady=1)
        for i, val in enumerate((8, 16, 32)):
            rb = ttk.Radiobutton(
                inner_seg,
                text=f" {val} bit ",
                variable=self.data_len,
                value=val,
                command=self._on_mode_change,
            )
            rb.grid(row=0, column=i, padx=2, pady=2)
        self.lbl_mode_hint = ttk.Label(bar, text="", foreground=COL_MUTED)
        self.lbl_mode_hint.pack(side=tk.LEFT, padx=(20, 0))

        # —— İki sütun ——
        mid = ttk.Frame(root, padding=(24, 8, 24, 24))
        mid.pack(fill=tk.BOTH, expand=True)
        mid.columnconfigure(0, weight=1, uniform="c")
        mid.columnconfigure(1, weight=1, uniform="c")
        mid.rowconfigure(0, weight=1)

        left_outer, left = self._card(mid, "Yaz — Belleğe Hamming")
        left_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ttk.Label(left, text="İkili veri (MSB solda, boşluksuz)", style="Card.TLabel").pack(anchor=tk.W)
        self.entry_data = ttk.Entry(left, width=36)
        self.entry_data.pack(fill=tk.X, pady=(6, 12))
        self.entry_data.insert(0, "10110110")

        ttk.Button(
            left,
            text="Hamming kodunu hesapla ve belleğe yaz",
            style="Accent.TButton",
            command=self._on_write,
        ).pack(fill=tk.X, pady=(0, 12))

        out_frame = tk.Frame(left, bg=COL_WARN_BG, highlightthickness=1, highlightbackground="#fcd34d")
        out_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 4))
        self.lbl_hamming = tk.Label(
            out_frame,
            text="",
            bg=COL_WARN_BG,
            fg=COL_WARN_FG,
            font=self._mono,
            justify=tk.LEFT,
            anchor=tk.NW,
            wraplength=400,
            padx=12,
            pady=12,
        )
        self.lbl_hamming.pack(fill=tk.BOTH, expand=True)

        right_outer, right = self._card(mid, "Oku — Hata ve sendrom")
        right_outer.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ttk.Label(
            right,
            text="Bellekteki kod kelimesi (poz. 1 = en sağ, LSB)",
            style="Card.TLabel",
        ).pack(anchor=tk.W)
        code_wrap = tk.Frame(right, bg=COL_CODE_BG, highlightthickness=2, highlightbackground=COL_ACCENT)
        code_wrap.pack(fill=tk.BOTH, expand=True, pady=(6, 12))
        self.text_read = tk.Text(
            code_wrap,
            height=8,
            wrap=tk.WORD,
            font=self._mono,
            bg=COL_CODE_BG,
            fg=COL_CODE_FG,
            insertbackground=COL_CODE_FG,
            relief=tk.FLAT,
            padx=14,
            pady=12,
            state=tk.DISABLED,
            highlightthickness=0,
        )
        self.text_read.pack(fill=tk.BOTH, expand=True)
        fam = self._mono.cget("family")
        sz = int(self._mono.cget("size"))
        self.text_read.tag_configure("title", foreground="#38bdf8", font=(fam, sz, "bold"))
        self.text_read.tag_configure("dim", foreground=COL_CODE_DIM)

        flip_row = ttk.Frame(right)
        flip_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(flip_row, text="Hatalı pozisyon (1…n)", style="Card.TLabel").pack(side=tk.LEFT)
        self.spin_flip = ttk.Spinbox(flip_row, from_=1, to=12, width=7, textvariable=self.flip_position)
        self.spin_flip.pack(side=tk.LEFT, padx=(10, 0))

        btn_row = ttk.Frame(right)
        btn_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Button(btn_row, text="Tek bit hata uygula", style="Secondary.TButton", command=self._on_flip).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(btn_row, text="Sendromu hesapla", style="Secondary.TButton", command=self._on_syndrome).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(btn_row, text="Düzelt", style="Accent.TButton", command=self._on_correct).pack(side=tk.LEFT)

        syn_frame = tk.Frame(right, bg="#ecfdf5", highlightthickness=1, highlightbackground="#6ee7b7")
        syn_frame.pack(fill=tk.BOTH, expand=True)
        self.lbl_syndrome = tk.Label(
            syn_frame,
            text="Sendrom ve düzeltme çıktısı burada görünür.",
            bg="#ecfdf5",
            fg=COL_SUCCESS,
            font=self._mono,
            justify=tk.LEFT,
            anchor=tk.NW,
            wraplength=400,
            padx=12,
            pady=12,
        )
        self.lbl_syndrome.pack(fill=tk.BOTH, expand=True)

        foot = tk.Frame(root, bg="#dce3ee")
        foot.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(
            foot,
            text="Bilgisayar Mimarisi · Hamming (SEC) · Tek bit hata modeli",
            bg="#dce3ee",
            fg=COL_MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor=tk.CENTER, pady=(8, 2), padx=24)
        tk.Label(
            foot,
            text="Created by Mohammadreza Nouriyani",
            bg="#dce3ee",
            fg=COL_MUTED,
            font=("Segoe UI", 9, "italic"),
        ).pack(anchor=tk.CENTER, pady=(0, 10), padx=24)

        self._on_mode_change()

    def _on_mode_change(self) -> None:
        p = self._params()
        self.memory_codeword = None
        self.spin_flip.configure(to=p.total_bits)
        self.flip_position.set(1)
        self.lbl_mode_hint.configure(
            text=f"Kod kelimesi: {p.total_bits} bit  ({p.data_bits} veri + {p.parity_bits} parite)"
        )
        self.lbl_hamming.configure(
            text=(
                f"Toplam {p.total_bits} bitlik Hamming düzeni.\n"
                "Veriyi girip «Belleğe yaz» ile başlayın.\n\n"
                "Not: Veri uzunluğu değişince bellek sıfırlanır."
            )
        )
        self.text_read.configure(state=tk.NORMAL)
        self.text_read.delete("1.0", tk.END)
        self.text_read.insert(tk.END, "Bellek boş — önce sol panelden yazın.\n", "title")
        self.text_read.configure(state=tk.DISABLED)
        self.lbl_syndrome.configure(
            text="Sendrom ve düzeltme çıktısı burada görünür.",
            fg=COL_SUCCESS,
            bg="#ecfdf5",
        )
        self.lbl_syndrome.master.configure(bg="#ecfdf5", highlightbackground="#6ee7b7")

    def _parse_bits(self, s: str, need: int) -> list[int]:
        s = s.strip().replace(" ", "")
        if len(s) != need:
            raise ValueError(f"Tam olarak {need} ikili basamak girin (şu an {len(s)}).")
        out: list[int] = []
        for ch in s:
            if ch not in "01":
                raise ValueError("Sadece 0 ve 1 kullanın.")
            out.append(1 if ch == "1" else 0)
        return out

    def _on_write(self) -> None:
        try:
            m = self.data_len.get()
            bits = self._parse_bits(self.entry_data.get(), m)
            cw = encode_data_bits(bits, m)
            self.memory_codeword = cw
            n = len(cw) - 1
            line = " ".join(str(cw[i]) for i in range(n, 0, -1))
            pos = " ".join(str(i).rjust(1) for i in range(n, 0, -1))
            pvals, dvals = codeword_to_lists(cw)
            self.lbl_hamming.configure(
                text=(
                    f"Pozisyonlar  {n} → 1:\n{pos}\n{line}\n\n"
                    f"Parite (1,2,4,…): {''.join(map(str, pvals))}\n"
                    f"Veri MSB→LSB:      {''.join(map(str, dvals))}\n\n"
                    "✓ Belleğe yazıldı."
                )
            )
            self._show_read_word(cw, "Bellekte saklanan kod kelimesi")
        except ValueError as e:
            messagebox.showerror("Giriş hatası", str(e))

    def _get_memory_or_warn(self) -> list[int] | None:
        if self.memory_codeword is None:
            messagebox.showwarning("Bellek boş", "Önce veri yazın (Hamming ile kodlayın).")
            return None
        return self.memory_codeword[:]

    def _show_read_word(self, cw: list[int], title: str) -> None:
        n = len(cw) - 1
        line = " ".join(str(cw[i]) for i in range(n, 0, -1))
        pos = " ".join(str(i).rjust(1) for i in range(n, 0, -1))
        self.text_read.configure(state=tk.NORMAL)
        self.text_read.delete("1.0", tk.END)
        self.text_read.insert(tk.END, title + "\n", "title")
        self.text_read.insert(tk.END, "Poz.: ", "dim")
        self.text_read.insert(tk.END, pos + "\n")
        self.text_read.insert(tk.END, "Bit:  ", "dim")
        self.text_read.insert(tk.END, line + "\n")
        self.text_read.configure(state=tk.DISABLED)

    def _on_flip(self) -> None:
        cw = self._get_memory_or_warn()
        if cw is None:
            return
        n = len(cw) - 1
        pos = int(self.flip_position.get())
        if pos < 1 or pos > n:
            messagebox.showerror("Pozisyon", f"Pozisyon 1 ile {n} arasında olmalı.")
            return
        cw[pos] ^= 1
        self.memory_codeword = cw
        self._show_read_word(cw, f"Pozisyon {pos} çevrildikten sonra")
        self.lbl_syndrome.configure(
            text="Sendrom güncel değil — «Sendromu hesapla» ile yenileyin.",
            fg=COL_WARN_FG,
            bg=COL_WARN_BG,
        )
        self.lbl_syndrome.master.configure(bg=COL_WARN_BG, highlightbackground="#fcd34d")

    def _on_syndrome(self) -> None:
        cw = self._get_memory_or_warn()
        if cw is None:
            return
        s = syndrome(cw)
        n = len(cw) - 1
        if s == 0:
            msg = "Sendrom = 0 — parite tutarlı (hata yok veya model dışı çoklu hata)."
            fg = COL_MUTED
            bg = "#f1f5f9"
        else:
            msg = (
                f"Sendrom (bin): {bin(s)[2:]}   |   onluk: {s}\n"
                f"Tek bit varsayımı → hatalı pozisyon: {s}\n"
                f"(1..{n}, 1 = en sağ)"
            )
            fg = COL_TEXT
            bg = "#ecfdf5"
        self.lbl_syndrome.configure(text=msg, fg=fg, bg=bg)
        self.lbl_syndrome.master.configure(bg=bg, highlightbackground="#6ee7b7" if s else "#cbd5e1")
        self._show_read_word(cw, "Sendrom hesaplandı (mevcut bellek kelimesi)")

    def _on_correct(self) -> None:
        cw = self._get_memory_or_warn()
        if cw is None:
            return
        fixed, s = correct_single_error(cw)
        self.memory_codeword = fixed
        m = self.data_len.get()
        data_out = extract_data_bits(fixed, m)
        bits_str = "".join(str(b) for b in data_out)
        if s == 0:
            extra = "Sendrom 0 idi; kelime değiştirilmedi."
            fg = COL_MUTED
            bg = "#f1f5f9"
        else:
            extra = f"Sendrom {s} → pozisyon {s} düzeltildi."
            fg = COL_SUCCESS
            bg = "#ecfdf5"
        self.lbl_syndrome.configure(
            text=f"{extra}\nÇıkan veri (MSB→LSB): {bits_str}",
            fg=fg,
            bg=bg,
        )
        self.lbl_syndrome.master.configure(bg=bg, highlightbackground="#6ee7b7" if s else "#cbd5e1")
        self._show_read_word(fixed, "Düzeltme sonrası bellek kelimesi")


def main() -> None:
    app = HammingApp()
    app.mainloop()


if __name__ == "__main__":
    main()
