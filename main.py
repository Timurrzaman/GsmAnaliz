import customtkinter as ctk
from tkinter import filedialog, messagebox
import analiz_motoru
from datetime import datetime
import os
import webbrowser
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
import platform

# Modern fontlar
if platform.system() == "Darwin":
    ANA_FONT = "SF Pro Display"
    YARDIMCI_FONT = "SF Pro Text"
else:
    ANA_FONT = "Segoe UI"
    YARDIMCI_FONT = "Segoe UI"

class UltraModernGSMDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Ultra Modern Renk Paleti
        self.colors = {
            'bg': '#0a0a0f',
            'surface': '#14141c',
            'card': '#1e1e2a',
            'card_hover': '#2a2a36',
            'accent': '#6c5ce7',
            'accent_light': '#8b7cf0',
            'success': '#00b894',
            'warning': '#fdcb6e',
            'danger': '#ff7675',
            'info': '#74b9ff',
            'text_primary': '#ffffff',
            'text_secondary': '#a0a0b0',
            'text_muted': '#6a6a7a',
            'border': '#2d2d3a',
            'hover': '#2a2a36'
        }
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        self.title("GSM Commander Ultra")
        self.geometry("1400x900")
        self.minsize(1200, 700)
        self.configure(fg_color=self.colors['bg'])
        
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.son_veriler = []
        self.card_widgets = []
        self.filtre_modu = "tumu"
        
        self.create_layout()
        
    def create_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.create_sidebar()
        self.create_main_content()
        self.create_top_bar()
        
    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self, 
            width=320,
            fg_color=self.colors['surface'],
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        # Logo
        logo_container = ctk.CTkFrame(self.sidebar, fg_color="transparent", height=180)
        logo_container.pack(fill="x", pady=(0, 20))
        
        logo_frame = ctk.CTkFrame(logo_container, fg_color="transparent")
        logo_frame.pack(expand=True)
        
        ctk.CTkLabel(
            logo_frame,
            text="GSM",
            font=(ANA_FONT, 42, "bold"),
            text_color=self.colors['accent']
        ).pack()
        
        ctk.CTkLabel(
            logo_frame,
            text="Commander",
            font=(ANA_FONT, 32),
            text_color=self.colors['text_secondary']
        ).pack()
        
        ctk.CTkLabel(
            logo_frame,
            text="v3.0 · Ultra Edition",
            font=(YARDIMCI_FONT, 10),
            text_color=self.colors['text_muted']
        ).pack(pady=(5, 0))
        
        # Arama
        search_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color=self.colors['card'],
            corner_radius=16,
            height=50
        )
        search_frame.pack(pady=(0, 20), padx=20, fill="x")
        search_frame.pack_propagate(False)
        
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self.ara_filtrele)
        
        ctk.CTkLabel(
            search_frame,
            text="🔍",
            font=(YARDIMCI_FONT, 14),
            text_color=self.colors['text_secondary']
        ).pack(side="left", padx=(15, 5))
        
        ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            font=(YARDIMCI_FONT, 13),
            border_width=0,
            fg_color="transparent",
            placeholder_text="Kullanıcı ara...",
            placeholder_text_color=self.colors['text_muted']
        ).pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        # Filtreler
        filter_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        filter_container.pack(pady=(0, 25), padx=20, fill="x")
        
        ctk.CTkLabel(
            filter_container,
            text="Filtrele",
            font=(YARDIMCI_FONT, 11, "bold"),
            text_color=self.colors['text_muted']
        ).pack(anchor="w", pady=(0, 8))
        
        filter_buttons_frame = ctk.CTkFrame(filter_container, fg_color="transparent")
        filter_buttons_frame.pack(fill="x")
        
        self.filter_buttons = []
        filter_configs = [
            ("🔵 Tümü", "tumu", self.colors['accent']),
            ("🔴 Yüksek", "yuksek", self.colors['danger']),
            ("🟢 Normal", "normal", self.colors['success'])
        ]
        
        for i, (text, mode, color) in enumerate(filter_configs):
            btn = ctk.CTkButton(
                filter_buttons_frame,
                text=text,
                command=lambda m=mode: self.hizli_filtre(m),
                font=(YARDIMCI_FONT, 12),
                height=36,
                corner_radius=10,
                fg_color=self.colors['card'] if mode == "tumu" else "transparent",
                text_color=color,
                hover_color=self.colors['hover'],
                border_width=1,
                border_color=self.colors['border'] if mode != "tumu" else color
            )
            btn.pack(side="left", fill="x", expand=True, padx=2)
            self.filter_buttons.append((btn, mode))
        
        # Limit
        limit_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        limit_container.pack(pady=(0, 30), padx=20, fill="x")
        
        ctk.CTkLabel(
            limit_container,
            text="Aşım Limiti",
            font=(YARDIMCI_FONT, 11, "bold"),
            text_color=self.colors['text_muted']
        ).pack(anchor="w", pady=(0, 5))
        
        limit_value_frame = ctk.CTkFrame(limit_container, fg_color="transparent")
        limit_value_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            limit_value_frame,
            text="₺",
            font=(ANA_FONT, 18, "bold"),
            text_color=self.colors['accent']
        ).pack(side="left")
        
        self.limit_label = ctk.CTkLabel(
            limit_value_frame,
            text="500",
            font=(ANA_FONT, 32, "bold"),
            text_color=self.colors['text_primary']
        )
        self.limit_label.pack(side="left")
        
        ctk.CTkLabel(
            limit_value_frame,
            text="TL",
            font=(YARDIMCI_FONT, 14),
            text_color=self.colors['text_muted']
        ).pack(side="left", padx=(5, 0))
        
        self.limit_slider = ctk.CTkSlider(
            limit_container,
            from_=100,
            to=2000,
            command=self.update_slider,
            fg_color=self.colors['border'],
            progress_color=self.colors['accent'],
            height=6,
            button_color=self.colors['accent'],
            button_hover_color=self.colors['accent_light']
        )
        self.limit_slider.set(500)
        self.limit_slider.pack(fill="x")
        
        # Analiz butonu
        self.btn_start = ctk.CTkButton(
            self.sidebar,
            text="🚀 ANALİZİ BAŞLAT",
            command=self.analiz_baslat_thread,
            font=(ANA_FONT, 16, "bold"),
            height=56,
            corner_radius=16,
            fg_color=self.colors['accent'],
            hover_color=self.colors['accent_light'],
            text_color="white",
            border_width=0
        )
        self.btn_start.pack(pady=(20, 15), padx=20, fill="x")
        
        # Mini istatistikler
        stats_mini_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        stats_mini_frame.pack(pady=(10, 20), padx=20, fill="x")
        
        stats_mini_frame.grid_columnconfigure(0, weight=1)
        stats_mini_frame.grid_columnconfigure(1, weight=1)
        
        # Toplam
        total_frame = ctk.CTkFrame(
            stats_mini_frame,
            fg_color=self.colors['card'],
            corner_radius=12,
            height=70
        )
        total_frame.grid(row=0, column=0, padx=(0, 5), pady=2, sticky="nsew")
        total_frame.grid_propagate(False)
        
        ctk.CTkLabel(total_frame, text="👥", font=(ANA_FONT, 18)).pack(pady=(10, 2))
        self.mini_total = ctk.CTkLabel(
            total_frame, text="0", font=(ANA_FONT, 16, "bold"),
            text_color=self.colors['text_primary']
        )
        self.mini_total.pack()
        
        # Yüksek
        high_frame = ctk.CTkFrame(
            stats_mini_frame,
            fg_color=self.colors['card'],
            corner_radius=12,
            height=70
        )
        high_frame.grid(row=0, column=1, padx=(5, 0), pady=2, sticky="nsew")
        high_frame.grid_propagate(False)
        
        ctk.CTkLabel(high_frame, text="⚠️", font=(ANA_FONT, 18)).pack(pady=(10, 2))
        self.mini_high = ctk.CTkLabel(
            high_frame, text="0", font=(ANA_FONT, 16, "bold"),
            text_color=self.colors['danger']
        )
        self.mini_high.pack()
        
    def create_main_content(self):
        self.main_content = ctk.CTkFrame(
            self,
            fg_color=self.colors['bg'],
            corner_radius=0
        )
        self.main_content.grid(row=0, column=1, sticky="nsew")
        
        container = ctk.CTkFrame(self.main_content, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Header
        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 25))
        
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text="Analiz Sonuçları",
            font=(ANA_FONT, 28, "bold"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            title_frame,
            text="Gerçek zamanlı aşım analizi",
            font=(YARDIMCI_FONT, 12),
            text_color=self.colors['text_muted']
        ).pack(anchor="w")
        
        # Aksiyon butonları
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right")
        
     
        ctk.CTkButton(
            actions_frame,
            text="📊 Excel",
            command=self.excel_export,
            font=(YARDIMCI_FONT, 13),
            width=80,
            height=45,
            corner_radius=12,
            fg_color="transparent",
            text_color=self.colors['text_secondary'],
            hover_color=self.colors['hover'],
            border_width=1,
            border_color=self.colors['border']
        ).pack(side="left")
        
        # Stat kartları
        stats_frame = ctk.CTkFrame(container, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 30))
        
        for i in range(3):
            stats_frame.grid_columnconfigure(i, weight=1)
        
        self.stat_cards = []
        stat_configs = [
            ("👥 Toplam Kayıt", "0", self.colors['info']),
            ("⚠️ Kritik Aşım", "0", self.colors['danger']),
            ("💰 Toplam Tutar", "0 ₺", self.colors['success'])
        ]
        
        for i, (title, value, color) in enumerate(stat_configs):
            card = self.create_stat_card(stats_frame, title, value, color, i)
            self.stat_cards.append(card)
        
        # Liste başlığı
        list_header = ctk.CTkFrame(container, fg_color="transparent")
        list_header.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            list_header,
            text="Personel Listesi",
            font=(ANA_FONT, 18, "bold"),
            text_color=self.colors['text_primary']
        ).pack(side="left")
        
        self.kayit_sayisi_label = ctk.CTkLabel(
            list_header,
            text="0 kayıt",
            font=(YARDIMCI_FONT, 12),
            text_color=self.colors['text_muted']
        )
        self.kayit_sayisi_label.pack(side="right")
        
        # Scroll frame
        self.scroll_frame = ctk.CTkScrollableFrame(
            container,
            fg_color="transparent",
            border_width=0,
            scrollbar_button_color=self.colors['card'],
            scrollbar_button_hover_color=self.colors['accent']
        )
        self.scroll_frame.pack(fill="both", expand=True)
        
        # Progress bar
        progress_container = ctk.CTkFrame(container, fg_color="transparent", height=30)
        progress_container.pack(fill="x", pady=(15, 0))
        
        self.progress_bar = ctk.CTkProgressBar(
            progress_container,
            fg_color=self.colors['border'],
            progress_color=self.colors['accent'],
            height=4,
            border_width=0,
            corner_radius=2
        )
        self.progress_bar.pack(fill="x", pady=(0, 5))
        self.progress_bar.set(0)
        
        self.progress_label = ctk.CTkLabel(
            progress_container,
            text="Hazır",
            font=(YARDIMCI_FONT, 10),
            text_color=self.colors['text_muted']
        )
        self.progress_label.pack()
        
    def create_stat_card(self, parent, title, value, color, col):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.colors['surface'],
            corner_radius=20,
            border_width=1,
            border_color=self.colors['border'],
            height=120
        )
        card.grid(row=0, column=col, padx=6, sticky="nsew")
        card.grid_propagate(False)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(expand=True, fill="both", padx=20, pady=15)
        
        top = ctk.CTkFrame(content, fg_color="transparent")
        top.pack(fill="x")
        
        ctk.CTkLabel(
            top,
            text=title.split()[0],
            font=(ANA_FONT, 20)
        ).pack(side="left")
        
        ctk.CTkLabel(
            top,
            text=title[2:],
            font=(YARDIMCI_FONT, 12),
            text_color=self.colors['text_muted']
        ).pack(side="left", padx=(8, 0))
        
        value_label = ctk.CTkLabel(
            content,
            text=value,
            font=(ANA_FONT, 28, "bold"),
            text_color=color,
            anchor="w"
        )
        value_label.pack(fill="x", pady=(10, 0))
        
        return value_label
        
    def create_top_bar(self):
        self.top_bar = ctk.CTkFrame(
            self,
            fg_color=self.colors['surface'],
            height=40,
            corner_radius=0
        )
        self.top_bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.top_bar.grid_propagate(False)
        
        status_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        status_frame.pack(side="left", padx=20)
        
        ctk.CTkLabel(
            status_frame,
            text="●",
            font=(ANA_FONT, 12),
            text_color=self.colors['success']
        ).pack(side="left", padx=(0, 8))
        
        ctk.CTkLabel(
            status_frame,
            text="Sistem Aktif",
            font=(YARDIMCI_FONT, 11),
            text_color=self.colors['text_secondary']
        ).pack(side="left")
        
        time_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        time_frame.pack(side="right", padx=20)
        
        self.time_label = ctk.CTkLabel(
            time_frame,
            text=datetime.now().strftime("%H:%M"),
            font=(ANA_FONT, 12, "bold"),
            text_color=self.colors['text_secondary']
        )
        self.time_label.pack()
        
        self.update_time()
        
    def create_person_card(self, data):
        card = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=self.colors['surface'],
            corner_radius=16,
            border_width=1,
            border_color=self.colors['border'],
            height=90
        )
        card.pack(fill="x", pady=5)
        card.pack_propagate(False)
        
        card.bind("<Enter>", lambda e: card.configure(fg_color=self.colors['card_hover']))
        card.bind("<Leave>", lambda e: card.configure(fg_color=self.colors['surface']))
        
        main_row = ctk.CTkFrame(card, fg_color="transparent")
        main_row.pack(fill="both", expand=True, padx=16, pady=12)
        
        # Avatar
        avatar_frame = ctk.CTkFrame(
            main_row,
            fg_color=self.colors['accent'],
            width=50,
            height=50,
            corner_radius=15
        )
        avatar_frame.pack(side="left", padx=(0, 15))
        avatar_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            avatar_frame,
            text=data["KULLANICI"][0].upper(),
            font=(ANA_FONT, 22, "bold"),
            text_color="white"
        ).pack(expand=True)
        
        # Bilgiler
        info_frame = ctk.CTkFrame(main_row, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True)
        
        name_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        name_frame.pack(anchor="w", pady=(0, 4))
        
        ctk.CTkLabel(
            name_frame,
            text=data["KULLANICI"],
            font=(ANA_FONT, 15, "bold"),
            text_color=self.colors['text_primary']
        ).pack(side="left")
        
        if data["ANALİZ SONUCU"] == "YÜKSEK AŞIM":
            badge_color = self.colors['danger']
            badge_text = "YÜKSEK RİSK"
        else:
            badge_color = self.colors['success']
            badge_text = "NORMAL"
            
        ctk.CTkLabel(
            name_frame,
            text=badge_text,
            font=(YARDIMCI_FONT, 9, "bold"),
            fg_color=badge_color,
            text_color="white",
            corner_radius=8,
            padx=8,
            pady=2
        ).pack(side="left", padx=(10, 0))
        
        ctk.CTkLabel(
            info_frame,
            text=f"{data['GSM NUMARASI']}  ·  {data.get('DEPARTMAN', 'Genel')}",
            font=(YARDIMCI_FONT, 12),
            text_color=self.colors['text_secondary'],
            anchor="w"
        ).pack(anchor="w")
        
        # Sağ taraf
        right_frame = ctk.CTkFrame(main_row, fg_color="transparent")
        right_frame.pack(side="right")
        
        tutar_color = self.colors['danger'] if data["ANALİZ SONUCU"] == "YÜKSEK AŞIM" else self.colors['success']
        
        ctk.CTkLabel(
            right_frame,
            text=f"₺{data['TUTAR']:,.2f}",
            font=(ANA_FONT, 18, "bold"),
            text_color=tutar_color
        ).pack(side="top", pady=(0, 4))
        
        button_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        button_frame.pack()
        
        ctk.CTkButton(
            button_frame,
            text="Detay",
            command=lambda d=data: self.detay_penceresi(d),
            font=(YARDIMCI_FONT, 11),
            width=70,
            height=30,
            corner_radius=10,
            fg_color="transparent",
            text_color=self.colors['accent'],
            hover_color=self.colors['hover'],
            border_width=1,
            border_color=self.colors['accent']
        ).pack(side="left", padx=(0, 4))
        
        ctk.CTkButton(
            button_frame,
            text="📱",
            command=lambda d=data: self.whatsapp_bildir(d),
            font=(YARDIMCI_FONT, 14),
            width=30,
            height=30,
            corner_radius=10,
            fg_color="transparent",
            text_color="#25D366",
            hover_color=self.colors['hover'],
            border_width=1,
            border_color="#25D366"
        ).pack(side="left")
        
        return card
        
    def update_time(self):
        self.time_label.configure(text=datetime.now().strftime("%H:%M"))
        self.after(1000, self.update_time)
        
    def update_slider(self, value):
        self.limit_label.configure(text=f"{int(value)}")
        
    def sonuclari_goster(self, res):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.card_widgets.clear()
        
        self.stat_cards[0].configure(text=str(res["toplam_kayit"]))
        self.stat_cards[1].configure(text=str(res["yuksek_fatura"]))
        self.stat_cards[2].configure(text=f"{res['toplam_tutar']:,.0f} ₺")
        
        self.mini_total.configure(text=str(res["toplam_kayit"]))
        self.mini_high.configure(text=str(res["yuksek_fatura"]))
        
        self.kayit_sayisi_label.configure(text=f"{res['toplam_kayit']} kayıt")
        
        self.son_veriler = res["tablo_verisi"].to_dict("records")
        self.add_user_cards_batch(0)
        self.progress_label.configure(text="Analiz tamamlandı")
        
    def add_user_cards_batch(self, start):
        batch_size = 10
        end = min(start + batch_size, len(self.son_veriler))
        
        for i in range(start, end):
            card = self.create_person_card(self.son_veriler[i])
            self.card_widgets.append((
                card, 
                self.son_veriler[i]["KULLANICI"].lower(), 
                self.son_veriler[i]["ANALİZ SONUCU"]
            ))
            
        if len(self.son_veriler) > 0:
            progress = end / len(self.son_veriler)
            self.progress_bar.set(progress)
            self.progress_label.configure(text=f"%{int(progress*100)} tamamlandı")
            
        if end < len(self.son_veriler):
            self.after(5, lambda: self.add_user_cards_batch(end))
            
    def hizli_filtre(self, mod):
        self.filtre_modu = mod
        
        for btn, mode in self.filter_buttons:
            if mode == mod:
                btn.configure(
                    fg_color=self.colors['card'],
                    border_color=self.colors['accent'] if mode == "tumu" else 
                               (self.colors['danger'] if mode == "yuksek" else self.colors['success'])
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    border_color=self.colors['border']
                )
                
        self._gercek_filtre()
        
    def ara_filtrele(self, *args):
        self.after(300, self._gercek_filtre)
        
    def _gercek_filtre(self):
        arama = self.search_var.get().lower()
        
        for card, kullanici, sonuc in self.card_widgets:
            ara_uygun = arama in kullanici if arama else True
            
            if self.filtre_modu == "tumu":
                filtre_uygun = True
            elif self.filtre_modu == "yuksek":
                filtre_uygun = (sonuc == "YÜKSEK AŞIM")
            else:
                filtre_uygun = (sonuc != "YÜKSEK AŞIM")
            
            if ara_uygun and filtre_uygun:
                card.pack(fill="x", pady=5)
            else:
                card.pack_forget()
                
    def analiz_baslat_thread(self):
        dosya = filedialog.askopenfilename(
            title="Excel Dosyası Seç",
            filetypes=[("Excel dosyaları", "*.xlsx *.xls"), ("Tüm dosyalar", "*.*")]
        )
        if not dosya:
            return
            
        kayit = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            title="Raporu Kaydet",
            filetypes=[("Excel dosyaları", "*.xlsx"), ("Tüm dosyalar", "*.*")]
        )
        if not kayit:
            return
            
        self.btn_start.configure(state="disabled", text="⏳ İşleniyor...")
        self.progress_label.configure(text="Analiz başlatılıyor...")
        self.executor.submit(self.analiz_islemi, dosya, kayit)
        
    def analiz_islemi(self, d_yolu, k_yolu):
        try:
            limit = int(self.limit_slider.get())
            res = analiz_motoru.sayfa_bazli_isle(d_yolu, k_yolu, limit)
            self.after(0, lambda: self.sonuclari_goster(res))
        except Exception as e:
            hata = str(e)
            self.after(0, lambda m=hata: messagebox.showerror("Hata", f"İşlem Hatası:\n{m}"))
        finally:
            self.after(0, lambda: self.btn_start.configure(state="normal", text="🚀 ANALİZİ BAŞLAT"))
            
   
        
    def excel_export(self):
        yol = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
        if not yol:
            return
        messagebox.showinfo("Bilgi", "Excel raporu oluşturulacak (yakında)")
        
    def detay_penceresi(self, data):
        win = ctk.CTkToplevel(self)
        win.title("")
        win.geometry("480x600")
        win.configure(fg_color=self.colors['bg'])
        win.transient(self)
        win.grab_set()
        
        container = ctk.CTkFrame(win, fg_color=self.colors['surface'], corner_radius=24)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkButton(
            container,
            text="✕",
            command=win.destroy,
            font=(ANA_FONT, 16),
            width=36,
            height=36,
            corner_radius=12,
            fg_color="transparent",
            text_color=self.colors['text_secondary'],
            hover_color=self.colors['hover']
        ).pack(anchor="ne", padx=15, pady=15)
        
        avatar_frame = ctk.CTkFrame(
            container,
            fg_color=self.colors['accent'],
            width=90,
            height=90,
            corner_radius=25
        )
        avatar_frame.pack(pady=(0, 15))
        avatar_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            avatar_frame,
            text=data["KULLANICI"][0].upper(),
            font=(ANA_FONT, 36, "bold"),
            text_color="white"
        ).pack(expand=True)
        
        ctk.CTkLabel(
            container,
            text=data["KULLANICI"],
            font=(ANA_FONT, 24, "bold"),
            text_color=self.colors['text_primary']
        ).pack()
        
        ctk.CTkLabel(
            container,
            text=data['GSM NUMARASI'],
            font=(YARDIMCI_FONT, 14),
            text_color=self.colors['text_secondary']
        ).pack(pady=(5, 20))
        
        detail_card = ctk.CTkFrame(
            container,
            fg_color=self.colors['card'],
            corner_radius=16,
            height=150
        )
        detail_card.pack(fill="x", padx=25, pady=15)
        detail_card.pack_propagate(False)
        
        ctk.CTkLabel(
            detail_card,
            text="AŞIM NEDENİ",
            font=(YARDIMCI_FONT, 11, "bold"),
            text_color=self.colors['text_muted']
        ).pack(pady=(20, 5))
        
        ctk.CTkLabel(
            detail_card,
            text=data.get('NEDEN', 'Belirtilmemiş'),
            font=(ANA_FONT, 14),
            text_color=self.colors['text_secondary'],
            wraplength=350
        ).pack(pady=(0, 20))
        
        if data["ANALİZ SONUCU"] == "YÜKSEK AŞIM":
            tutar_color = self.colors['danger']
            risk_text = "YÜKSEK RİSKLİ AŞIM"
        else:
            tutar_color = self.colors['success']
            risk_text = "NORMAL AŞIM"
            
        ctk.CTkLabel(
            container,
            text=risk_text,
            font=(YARDIMCI_FONT, 12),
            text_color=self.colors['text_muted']
        ).pack()
        
        ctk.CTkLabel(
            container,
            text=f"₺{data['TUTAR']:,.2f}",
            font=(ANA_FONT, 40, "bold"),
            text_color=tutar_color
        ).pack(pady=(5, 20))
        
        ctk.CTkButton(
            container,
            text="📱 WhatsApp ile Bildir",
            command=lambda: self.whatsapp_bildir(data),
            font=(YARDIMCI_FONT, 14, "bold"),
            height=48,
            corner_radius=14,
            fg_color="#25D366",
            hover_color="#128C7E",
            text_color="white"
        ).pack(fill="x", padx=25, pady=(0, 25))
        
    def whatsapp_bildir(self, data):
        gsm = str(data['GSM NUMARASI']).replace(" ", "")
        if not gsm.startswith("90"):
            gsm = "90" + gsm
            
        mesaj = f"Sayın {data['KULLANICI']},\n\nFaturanızdaki {data['TUTAR']:.2f} TL tutarındaki aşım tespit edilmiştir.\nNeden: {data.get('NEDEN', 'Aşım')}"
        
        webbrowser.open(f"https://wa.me/{gsm}?text={urllib.parse.quote(mesaj)}")

if __name__ == "__main__":
    app = UltraModernGSMDashboard()
    app.mainloop()