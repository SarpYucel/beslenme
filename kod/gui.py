"""
MBP 207 Dönem Sonu Projesi — Tkinter Arayüz Katmanı (GUI)
Bu dosya yalnızca arayüz yerleşimi, tema, kullanıcı etkileşimleri ve
ekran güncelleme işlemlerini içerir. İş mantığı (OOP sınıfları)
models.py dosyasında, SQL işlemleri veritabani.py dosyasındadır.
"""

from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox

try:
    from models import Kullanici, Ogun, OgunKaydi
    from veritabani import VeriTabani
    BACKEND_HAZIR = True
    BACKEND_HATA = ""
except ImportError as exc:
    Kullanici = None
    Ogun = None
    OgunKaydi = None
    VeriTabani = None
    BACKEND_HAZIR = False
    BACKEND_HATA = str(exc)


# Renk paleti (sade sağlık/beslenme teması)
BG = "#F4F7F5"
CARD = "#FFFFFF"
PRIMARY = "#2E6F5E"
PRIMARY_DARK = "#235447"
ACCENT = "#4A907C"
DANGER = "#B84A4A"
TEXT = "#1F2D27"
MUTED = "#5C6F66"
BORDER = "#D6E0DA"

CINSIYETLER = ("Erkek", "Kadın", "Belirtilmedi")
AKTIVITELER = ("Hareketsiz", "Hafif Aktif", "Orta Aktif", "Çok Aktif")
HEDEFLER = ("Kilo Vermek", "Kilo Korumak", "Kilo Almak")
OGUN_TIPLERI = ("Kahvaltı", "Öğle", "Akşam", "Ara Öğün")


class BeslenmeApp(tk.Tk):
    """Beslenme Yardımcısı ve Boy Kilo İndeksi ana penceresi."""

    def __init__(self):
        super().__init__()
        self.title("Beslenme Yardımcısı ve Boy Kilo İndeksi")
        self.geometry("1120x720")
        self.minsize(980, 640)
        self.configure(bg=BG)

        self.db = None
        self.aktif_kullanici_id = None
        self.secili_kullanici_id = None
        self.secili_ogun_id = None
        self.secili_kayit_id = None

        self._stil_ayarla()
        self._ust_baslik_olustur()

        if not BACKEND_HAZIR:
            self._backend_eksik_ekrani()
            return

        try:
            self.db = VeriTabani("beslenme.db")
        except Exception as exc:
            messagebox.showerror("Veri Tabanı Hatası", f"Veri tabanı açılamadı:\n{exc}")
            self.destroy()
            return

        self._sekmeleri_olustur()
        self._kullanicilari_yukle()
        self._onerileri_yukle()
        self._kayitlari_yukle()

    # ------------------------------------------------------------------
    # Tema ve üst başlık
    # ------------------------------------------------------------------
    def _stil_ayarla(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD, relief="flat")
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Card.TLabel", background=CARD, foreground=TEXT)
        style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Header.TLabel", background=PRIMARY, foreground="white", font=("Segoe UI", 15, "bold"))
        style.configure("SubHeader.TLabel", background=PRIMARY, foreground="#DDECE7", font=("Segoe UI", 9))
        style.configure("Section.TLabel", background=CARD, foreground=PRIMARY_DARK, font=("Segoe UI", 11, "bold"))
        style.configure("KPI.TLabel", background=CARD, foreground=PRIMARY_DARK, font=("Segoe UI", 20, "bold"))

        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 9), font=("Segoe UI", 10, "bold"), background="#E3ECE7", foreground=TEXT)
        style.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", PRIMARY_DARK)])

        style.configure("Primary.TButton", background=PRIMARY, foreground="white", padding=(12, 7), borderwidth=0, font=("Segoe UI", 10, "bold"))
        style.map("Primary.TButton", background=[("active", PRIMARY_DARK)])

        style.configure("Secondary.TButton", background="#E2EAE6", foreground=TEXT, padding=(11, 7), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#CFDCD5")])

        style.configure("Danger.TButton", background=DANGER, foreground="white", padding=(11, 7), borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#963A3A")])

        style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT, rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background="#E6EFEA", foreground=PRIMARY_DARK, font=("Segoe UI", 9, "bold"), padding=6)
        style.map("Treeview", background=[("selected", "#CBE1D8")], foreground=[("selected", TEXT)])

    def _ust_baslik_olustur(self):
        header = tk.Frame(self, bg=PRIMARY, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        sol = tk.Frame(header, bg=PRIMARY)
        sol.pack(side="left", padx=22, pady=12)
        ttk.Label(sol, text="Beslenme Yardımcısı ve Boy Kilo İndeksi", style="Header.TLabel").pack(anchor="w")
        ttk.Label(sol, text="Profil yönetimi, VKİ & kalori hesabı, hedefe uygun öğün önerileri ve günlük takip", style="SubHeader.TLabel").pack(anchor="w")

        sag = tk.Frame(header, bg=PRIMARY)
        sag.pack(side="right", padx=22, pady=14)
        tk.Label(sag, text="Aktif Profil:", bg=PRIMARY, fg="#DDECE7", font=("Segoe UI", 9)).pack(side="left", padx=(0, 8))
        self.aktif_profil_var = tk.StringVar()
        self.aktif_profil_combo = ttk.Combobox(sag, textvariable=self.aktif_profil_var, state="readonly", width=24)
        self.aktif_profil_combo.pack(side="left")
        self.aktif_profil_combo.bind("<<ComboboxSelected>>", self._aktif_profil_degisti)

    def _backend_eksik_ekrani(self):
        kart = ttk.Frame(self, style="Card.TFrame", padding=30)
        kart.pack(expand=True, padx=40, pady=40)
        ttk.Label(kart, text="Back-end Dosyaları Henüz Hazır Değil", style="Section.TLabel").pack(anchor="w", pady=(0, 10))
        mesaj = (
            "Arayüz (gui.py) başarıyla yüklendi ancak models.py veya veritabani.py bulunamadı.\n\n"
            "Beklenen modüller ve sınıflar:\n"
            "  • models.py  -> TemelKayit, Kullanici, Ogun, OgunKaydi\n"
            "  • veritabani.py -> VeriTabani\n\n"
            f"Ayrıntı: {BACKEND_HATA}"
        )
        ttk.Label(kart, text=mesaj, style="Card.TLabel", justify="left").pack(anchor="w")

    def _sekmeleri_olustur(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=14)

        self.tab_profil = ttk.Frame(self.notebook)
        self.tab_oneri = ttk.Frame(self.notebook)
        self.tab_takip = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_profil, text="Profil & VKİ Hesapla")
        self.notebook.add(self.tab_oneri, text="Öğün Önerileri")
        self.notebook.add(self.tab_takip, text="Günlük Öğün Takibi")

        self._profil_sekmesi_kur()
        self._oneri_sekmesi_kur()
        self._takip_sekmesi_kur()

    # ------------------------------------------------------------------
    # Yardımcı bileşenler
    # ------------------------------------------------------------------
    def _form_alani(self, parent, row, etiket, widget_tur="entry", degerler=None):
        ttk.Label(parent, text=etiket, style="Card.TLabel").grid(row=row, column=0, sticky="w", pady=5, padx=(0, 10))
        var = tk.StringVar()
        if widget_tur == "combo":
            widget = ttk.Combobox(parent, textvariable=var, values=degerler or (), state="readonly", width=22)
        else:
            widget = ttk.Entry(parent, textvariable=var, width=25)
        widget.grid(row=row, column=1, sticky="ew", pady=5)
        return var, widget

    def _kullanici_map_guncelle(self, kullanicilar):
        self._kullanici_map = {f"{k.id} - {k.ad_soyad}": k for k in kullanicilar}
        degerler = list(self._kullanici_map.keys())
        self.aktif_profil_combo["values"] = degerler
        if not degerler:
            self.aktif_profil_var.set("")
            self.aktif_kullanici_id = None
            return
        if self.aktif_kullanici_id:
            eslesen = [label for label, k in self._kullanici_map.items() if k.id == self.aktif_kullanici_id]
            if eslesen:
                self.aktif_profil_var.set(eslesen[0])
                return
        self.aktif_profil_var.set(degerler[0])
        self.aktif_kullanici_id = self._kullanici_map[degerler[0]].id

    def _aktif_kullanici_getir(self):
        label = self.aktif_profil_var.get()
        return self._kullanici_map.get(label) if hasattr(self, "_kullanici_map") else None

    def _aktif_profil_degisti(self, _event=None):
        k = self._aktif_kullanici_getir()
        self.aktif_kullanici_id = k.id if k else None
        if k:
            self.oneri_filtre_hedef.set(k.hedef)
        self._kpi_guncelle(k)
        self._onerileri_yukle()
        self._kayitlari_yukle()

    # ------------------------------------------------------------------
    # Sekme 1: Profil & VKİ Hesapla (Kullanıcı CRUD)
    # ------------------------------------------------------------------
    def _profil_sekmesi_kur(self):
        self.tab_profil.columnconfigure(0, weight=1)
        self.tab_profil.columnconfigure(1, weight=2)
        self.tab_profil.rowconfigure(1, weight=1)

        # Sol form kartı
        form_kart = ttk.Frame(self.tab_profil, style="Card.TFrame", padding=18)
        form_kart.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 12), pady=4)
        form_kart.columnconfigure(1, weight=1)

        ttk.Label(form_kart, text="Kullanıcı Bilgileri", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        self.k_ad, _ = self._form_alani(form_kart, 1, "Ad Soyad:")
        self.k_yas, _ = self._form_alani(form_kart, 2, "Yaş:")
        self.k_boy, _ = self._form_alani(form_kart, 3, "Boy (cm):")
        self.k_kilo, _ = self._form_alani(form_kart, 4, "Kilo (kg):")
        self.k_cinsiyet, _ = self._form_alani(form_kart, 5, "Cinsiyet:", "combo", CINSIYETLER)
        self.k_aktivite, _ = self._form_alani(form_kart, 6, "Aktivite Düzeyi:", "combo", AKTIVITELER)
        self.k_hedef, _ = self._form_alani(form_kart, 7, "Hedef:", "combo", HEDEFLER)
        self.k_cinsiyet.set(CINSIYETLER[0])
        self.k_aktivite.set(AKTIVITELER[1])
        self.k_hedef.set(HEDEFLER[1])

        btn_frame = ttk.Frame(form_kart, style="Card.TFrame")
        btn_frame.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(16, 4))
        ttk.Button(btn_frame, text="Ekle", style="Primary.TButton", command=self._kullanici_ekle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Güncelle", style="Secondary.TButton", command=self._kullanici_guncelle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Sil", style="Danger.TButton", command=self._kullanici_sil).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Temizle", style="Secondary.TButton", command=self._kullanici_form_temizle).pack(side="right")

        # Sağ üst KPI kartları
        kpi_alan = ttk.Frame(self.tab_profil, style="TFrame")
        kpi_alan.grid(row=0, column=1, sticky="ew", pady=4)
        for i in range(3):
            kpi_alan.columnconfigure(i, weight=1)

        self.kpi_vki_var = tk.StringVar(value="—")
        self.kpi_durum_var = tk.StringVar(value="Profil seçiniz")
        self.kpi_kalori_var = tk.StringVar(value="—")

        self._kpi_kutu_ekle(kpi_alan, 0, "BOY KİLO İNDEKSİ (VKİ)", self.kpi_vki_var, "kg / m²")
        self._kpi_kutu_ekle(kpi_alan, 1, "VKİ DEĞERLENDİRMESİ", self.kpi_durum_var, "aktif profil")
        self._kpi_kutu_ekle(kpi_alan, 2, "GÜNLÜK KALORİ HEDEFİ", self.kpi_kalori_var, "kcal / gün")

        # Sağ alt kullanıcı listesi
        liste_kart = ttk.Frame(self.tab_profil, style="Card.TFrame", padding=16)
        liste_kart.grid(row=1, column=1, sticky="nsew", pady=(10, 4))
        liste_kart.rowconfigure(1, weight=1)
        liste_kart.columnconfigure(0, weight=1)

        ttk.Label(liste_kart, text="Kayıtlı Kullanıcılar", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))

        cols = ("id", "ad_soyad", "yas", "boy_cm", "kilo_kg", "cinsiyet", "aktivite", "hedef")
        self.kullanici_tree = ttk.Treeview(liste_kart, columns=cols, show="headings", selectmode="browse")
        basliklar = {
            "id": ("ID", 45),
            "ad_soyad": ("Ad Soyad", 150),
            "yas": ("Yaş", 50),
            "boy_cm": ("Boy", 65),
            "kilo_kg": ("Kilo", 65),
            "cinsiyet": ("Cinsiyet", 80),
            "aktivite": ("Aktivite", 105),
            "hedef": ("Hedef", 105),
        }
        for c, (txt, w) in basliklar.items():
            self.kullanici_tree.heading(c, text=txt)
            self.kullanici_tree.column(c, width=w, anchor="center" if c in ("id", "yas", "boy_cm", "kilo_kg") else "w")

        scroll = ttk.Scrollbar(liste_kart, orient="vertical", command=self.kullanici_tree.yview)
        self.kullanici_tree.configure(yscrollcommand=scroll.set)
        self.kullanici_tree.grid(row=1, column=0, sticky="nsew")
        scroll.grid(row=1, column=1, sticky="ns")
        self.kullanici_tree.bind("<<TreeviewSelect>>", self._kullanici_secildi)

    def _kpi_kutu_ekle(self, parent, col, baslik, deger_var, alt_metin):
        pad = (0, 8) if col < 2 else (0, 0)
        kutu = ttk.Frame(parent, style="Card.TFrame", padding=16)
        kutu.grid(row=0, column=col, sticky="ew", padx=pad)
        ttk.Label(kutu, text=baslik, style="Muted.TLabel").pack(anchor="w")
        ttk.Label(kutu, textvariable=deger_var, style="KPI.TLabel").pack(anchor="w", pady=(4, 2))
        ttk.Label(kutu, text=alt_metin, style="Muted.TLabel").pack(anchor="w")

    def _kpi_guncelle(self, kullanici):
        if not kullanici:
            self.kpi_vki_var.set("—")
            self.kpi_durum_var.set("Profil seçiniz")
            self.kpi_kalori_var.set("—")
            return
        try:
            vki = kullanici.vki_hesapla()
            durum = kullanici.vki_kategorisi()
            kalori = kullanici.gunluk_kalori_ihtiyaci()
            self.kpi_vki_var.set(f"{vki:.1f}")
            self.kpi_durum_var.set(str(durum))
            self.kpi_kalori_var.set(f"{int(round(kalori))}")
        except Exception as exc:
            self.kpi_vki_var.set("Hata")
            self.kpi_durum_var.set(str(exc)[:22])
            self.kpi_kalori_var.set("—")

    def _kullanicilari_yukle(self):
        try:
            kullanicilar = self.db.kullanicilari_getir()
        except Exception as exc:
            messagebox.showerror("Hata", f"Kullanıcılar yüklenemedi:\n{exc}")
            return
        for row in self.kullanici_tree.get_children():
            self.kullanici_tree.delete(row)
        for k in kullanicilar:
            self.kullanici_tree.insert("", "end", values=(k.id, k.ad_soyad, k.yas, k.boy_cm, k.kilo_kg, k.cinsiyet, k.aktivite_duzeyi, k.hedef))
        self._kullanici_map_guncelle(kullanicilar)
        self._kpi_guncelle(self._aktif_kullanici_getir())

    def _kullanici_secildi(self, _event=None):
        secim = self.kullanici_tree.selection()
        if not secim:
            return
        vals = self.kullanici_tree.item(secim[0], "values")
        self.secili_kullanici_id = int(vals[0])
        self.k_ad.set(vals[1])
        self.k_yas.set(vals[2])
        self.k_boy.set(vals[3])
        self.k_kilo.set(vals[4])
        self.k_cinsiyet.set(vals[5])
        self.k_aktivite.set(vals[6])
        self.k_hedef.set(vals[7])

    def _kullanici_form_temizle(self):
        self.secili_kullanici_id = None
        self.k_ad.set("")
        self.k_yas.set("")
        self.k_boy.set("")
        self.k_kilo.set("")
        self.k_cinsiyet.set(CINSIYETLER[0])
        self.k_aktivite.set(AKTIVITELER[1])
        self.k_hedef.set(HEDEFLER[1])

    def _formdan_kullanici_olustur(self, kayit_id=None):
        return Kullanici(
            id=kayit_id,
            ad_soyad=self.k_ad.get().strip(),
            yas=int(self.k_yas.get().strip()),
            boy_cm=float(self.k_boy.get().strip().replace(",", ".")),
            kilo_kg=float(self.k_kilo.get().strip().replace(",", ".")),
            cinsiyet=self.k_cinsiyet.get(),
            aktivite_duzeyi=self.k_aktivite.get(),
            hedef=self.k_hedef.get(),
        )

    def _kullanici_ekle(self):
        try:
            k = self._formdan_kullanici_olustur()
            yeni_id = self.db.kullanici_ekle(k)
            self.aktif_kullanici_id = yeni_id
            self._kullanici_form_temizle()
            self._kullanicilari_yukle()
            self._kayitlari_yukle()
            messagebox.showinfo("Başarılı", "Kullanıcı profili eklendi.")
        except ValueError as exc:
            messagebox.showwarning("Doğrulama Hatası", f"Lütfen geçerli sayısal/metin değerler girin:\n{exc}")
        except Exception as exc:
            messagebox.showerror("Hata", f"Kullanıcı eklenemedi:\n{exc}")

    def _kullanici_guncelle(self):
        if not self.secili_kullanici_id:
            messagebox.showwarning("Seçim Yok", "Güncellemek için listeden bir kullanıcı seçin.")
            return
        try:
            k = self._formdan_kullanici_olustur(self.secili_kullanici_id)
            self.db.kullanici_guncelle(k)
            self._kullanicilari_yukle()
            self._kayitlari_yukle()
            messagebox.showinfo("Başarılı", "Kullanıcı bilgileri güncellendi.")
        except ValueError as exc:
            messagebox.showwarning("Doğrulama Hatası", f"Lütfen geçerli değerler girin:\n{exc}")
        except Exception as exc:
            messagebox.showerror("Hata", f"Güncelleme başarısız:\n{exc}")

    def _kullanici_sil(self):
        if not self.secili_kullanici_id:
            messagebox.showwarning("Seçim Yok", "Silmek için listeden bir kullanıcı seçin.")
            return
        if not messagebox.askyesno("Onay", "Seçili kullanıcı ve ona ait öğün kayıtları silinecek. Emin misiniz?"):
            return
        try:
            self.db.kullanici_sil(self.secili_kullanici_id)
            if self.aktif_kullanici_id == self.secili_kullanici_id:
                self.aktif_kullanici_id = None
            self._kullanici_form_temizle()
            self._kullanicilari_yukle()
            self._kayitlari_yukle()
            messagebox.showinfo("Başarılı", "Kullanıcı silindi.")
        except Exception as exc:
            messagebox.showerror("Hata", f"Silme başarısız:\n{exc}")

    # ------------------------------------------------------------------
    # Sekme 2: Öğün Önerileri
    # ------------------------------------------------------------------
    def _oneri_sekmesi_kur(self):
        self.tab_oneri.columnconfigure(0, weight=1)
        self.tab_oneri.columnconfigure(1, weight=2)
        self.tab_oneri.rowconfigure(1, weight=1)

        # Üst filtre çubuğu
        filtre_kart = ttk.Frame(self.tab_oneri, style="Card.TFrame", padding=14)
        filtre_kart.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(4, 10))
        ttk.Label(filtre_kart, text="Hedef Filtresi:", style="Card.TLabel").pack(side="left", padx=(0, 6))
        self.oneri_filtre_hedef = tk.StringVar(value="Tümü")
        ttk.Combobox(filtre_kart, textvariable=self.oneri_filtre_hedef, values=("Tümü",) + HEDEFLER, state="readonly", width=16).pack(side="left", padx=(0, 16))
        ttk.Label(filtre_kart, text="Öğün Tipi:", style="Card.TLabel").pack(side="left", padx=(0, 6))
        self.oneri_filtre_tip = tk.StringVar(value="Tümü")
        ttk.Combobox(filtre_kart, textvariable=self.oneri_filtre_tip, values=("Tümü",) + OGUN_TIPLERI, state="readonly", width=14).pack(side="left", padx=(0, 16))
        ttk.Button(filtre_kart, text="Filtrele", style="Primary.TButton", command=self._onerileri_yukle).pack(side="left", padx=(0, 8))
        ttk.Button(filtre_kart, text="Aktif Profile Göre Öner", style="Secondary.TButton", command=self._aktif_hedefe_gore_filtrele).pack(side="left")

        # Sol: Öğün kataloğu CRUD formu
        form_kart = ttk.Frame(self.tab_oneri, style="Card.TFrame", padding=18)
        form_kart.grid(row=1, column=0, sticky="nsew", padx=(0, 12), pady=4)
        form_kart.columnconfigure(1, weight=1)
        ttk.Label(form_kart, text="Öğün Önerisi Yönetimi", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        self.o_tip, _ = self._form_alani(form_kart, 1, "Öğün Tipi:", "combo", OGUN_TIPLERI)
        self.o_ad, _ = self._form_alani(form_kart, 2, "Yemek Adı:")
        self.o_kalori, _ = self._form_alani(form_kart, 3, "Kalori (kcal):")
        self.o_protein, _ = self._form_alani(form_kart, 4, "Protein (g):")
        self.o_karb, _ = self._form_alani(form_kart, 5, "Karbonhidrat (g):")
        self.o_yag, _ = self._form_alani(form_kart, 6, "Yağ (g):")
        self.o_hedef, _ = self._form_alani(form_kart, 7, "Hedef Etiketi:", "combo", HEDEFLER)
        self.o_aciklama, _ = self._form_alani(form_kart, 8, "Açıklama:")
        self.o_tip.set(OGUN_TIPLERI[0])
        self.o_hedef.set(HEDEFLER[1])

        btn_frame = ttk.Frame(form_kart, style="Card.TFrame")
        btn_frame.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(14, 4))
        ttk.Button(btn_frame, text="Ekle", style="Primary.TButton", command=self._oneri_ekle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Güncelle", style="Secondary.TButton", command=self._oneri_guncelle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Sil", style="Danger.TButton", command=self._oneri_sil).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Temizle", style="Secondary.TButton", command=self._oneri_form_temizle).pack(side="right")

        ttk.Button(form_kart, text="Seçili Öğünü Bugünkü Takibe Ekle", style="Primary.TButton", command=self._secili_oneriyi_takibe_ekle).grid(
            row=10, column=0, columnspan=2, sticky="ew", pady=(12, 0)
        )

        # Sağ: Öneri tablosu
        liste_kart = ttk.Frame(self.tab_oneri, style="Card.TFrame", padding=16)
        liste_kart.grid(row=1, column=1, sticky="nsew", pady=4)
        liste_kart.rowconfigure(1, weight=1)
        liste_kart.columnconfigure(0, weight=1)
        ttk.Label(liste_kart, text="Önerilen Öğünler", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))

        cols = ("id", "ogun_tipi", "yemek_adi", "kalori", "protein", "karb", "yag", "hedef", "aciklama")
        self.oneri_tree = ttk.Treeview(liste_kart, columns=cols, show="headings", selectmode="browse")
        basliklar = {
            "id": ("ID", 40),
            "ogun_tipi": ("Öğün", 80),
            "yemek_adi": ("Yemek Adı", 185),
            "kalori": ("kcal", 55),
            "protein": ("Prot", 48),
            "karb": ("Karb", 48),
            "yag": ("Yağ", 45),
            "hedef": ("Hedef", 95),
            "aciklama": ("Açıklama", 190),
        }
        for c, (txt, w) in basliklar.items():
            self.oneri_tree.heading(c, text=txt)
            self.oneri_tree.column(c, width=w, anchor="center" if c in ("id", "kalori", "protein", "karb", "yag") else "w")

        scroll = ttk.Scrollbar(liste_kart, orient="vertical", command=self.oneri_tree.yview)
        self.oneri_tree.configure(yscrollcommand=scroll.set)
        self.oneri_tree.grid(row=1, column=0, sticky="nsew")
        scroll.grid(row=1, column=1, sticky="ns")
        self.oneri_tree.bind("<<TreeviewSelect>>", self._oneri_secildi)

    def _aktif_hedefe_gore_filtrele(self):
        k = self._aktif_kullanici_getir()
        if not k:
            messagebox.showwarning("Profil Yok", "Önce bir kullanıcı profili oluşturun veya seçin.")
            return
        self.oneri_filtre_hedef.set(k.hedef)
        self._onerileri_yukle()

    def _onerileri_yukle(self):
        try:
            hedef = self.oneri_filtre_hedef.get()
            tip = self.oneri_filtre_tip.get()
            oneriler = self.db.ogun_onerilerini_getir(hedef=hedef, ogun_tipi=tip)
        except Exception as exc:
            messagebox.showerror("Hata", f"Öğün önerileri yüklenemedi:\n{exc}")
            return
        for row in self.oneri_tree.get_children():
            self.oneri_tree.delete(row)
        for o in oneriler:
            self.oneri_tree.insert("", "end", values=(o.id, o.ogun_tipi, o.yemek_adi, o.kalori, o.protein_g, o.karbonhidrat_g, o.yag_g, o.hedef_etiketi, o.aciklama))

    def _oneri_secildi(self, _event=None):
        secim = self.oneri_tree.selection()
        if not secim:
            return
        v = self.oneri_tree.item(secim[0], "values")
        self.secili_ogun_id = int(v[0])
        self.o_tip.set(v[1])
        self.o_ad.set(v[2])
        self.o_kalori.set(v[3])
        self.o_protein.set(v[4])
        self.o_karb.set(v[5])
        self.o_yag.set(v[6])
        self.o_hedef.set(v[7])
        self.o_aciklama.set(v[8])

    def _oneri_form_temizle(self):
        self.secili_ogun_id = None
        self.o_tip.set(OGUN_TIPLERI[0])
        self.o_ad.set("")
        self.o_kalori.set("")
        self.o_protein.set("0")
        self.o_karb.set("0")
        self.o_yag.set("0")
        self.o_hedef.set(HEDEFLER[1])
        self.o_aciklama.set("")

    def _formdan_ogun_olustur(self, ogun_id=None):
        return Ogun(
            id=ogun_id,
            ogun_tipi=self.o_tip.get(),
            yemek_adi=self.o_ad.get().strip(),
            kalori=int(self.o_kalori.get().strip()),
            protein_g=float((self.o_protein.get().strip() or "0").replace(",", ".")),
            karbonhidrat_g=float((self.o_karb.get().strip() or "0").replace(",", ".")),
            yag_g=float((self.o_yag.get().strip() or "0").replace(",", ".")),
            hedef_etiketi=self.o_hedef.get(),
            aciklama=self.o_aciklama.get().strip(),
        )

    def _oneri_ekle(self):
        try:
            self.db.ogun_onerisi_ekle(self._formdan_ogun_olustur())
            self._oneri_form_temizle()
            self._onerileri_yukle()
            messagebox.showinfo("Başarılı", "Öğün önerisi eklendi.")
        except ValueError as exc:
            messagebox.showwarning("Doğrulama Hatası", f"Geçersiz değer girdiniz:\n{exc}")
        except Exception as exc:
            messagebox.showerror("Hata", f"Öğün önerisi eklenemedi:\n{exc}")

    def _oneri_guncelle(self):
        if not self.secili_ogun_id:
            messagebox.showwarning("Seçim Yok", "Güncellemek için bir öğün önerisi seçin.")
            return
        try:
            self.db.ogun_onerisi_guncelle(self._formdan_ogun_olustur(self.secili_ogun_id))
            self._onerileri_yukle()
            messagebox.showinfo("Başarılı", "Öğün önerisi güncellendi.")
        except ValueError as exc:
            messagebox.showwarning("Doğrulama Hatası", f"Geçersiz değer girdiniz:\n{exc}")
        except Exception as exc:
            messagebox.showerror("Hata", f"Güncelleme başarısız:\n{exc}")

    def _oneri_sil(self):
        if not self.secili_ogun_id:
            messagebox.showwarning("Seçim Yok", "Silmek için bir öğün önerisi seçin.")
            return
        if not messagebox.askyesno("Onay", "Seçili öğün önerisi silinsin mi?"):
            return
        try:
            self.db.ogun_onerisi_sil(self.secili_ogun_id)
            self._oneri_form_temizle()
            self._onerileri_yukle()
            messagebox.showinfo("Başarılı", "Öğün önerisi silindi.")
        except Exception as exc:
            messagebox.showerror("Hata", f"Silme başarısız:\n{exc}")

    def _secili_oneriyi_takibe_ekle(self):
        k = self._aktif_kullanici_getir()
        if not k:
            messagebox.showwarning("Profil Yok", "Önce aktif bir kullanıcı profili seçin.")
            return
        if not self.secili_ogun_id:
            messagebox.showwarning("Seçim Yok", "Önce tablodan bir öğün önerisi seçin.")
            return
        try:
            kayit = OgunKaydi(
                id=None,
                kullanici_id=k.id,
                ogun_id=self.secili_ogun_id,
                tarih=self.takip_tarih_var.get().strip() or date.today().isoformat(),
                ogun_tipi=self.o_tip.get(),
                yemek_adi=self.o_ad.get().strip(),
                kalori=int(self.o_kalori.get().strip()),
                notlar="Öneri listesinden eklendi",
            )
            self.db.ogun_kaydi_ekle(kayit)
            self._kayitlari_yukle()
            self.notebook.select(self.tab_takip)
            messagebox.showinfo("Eklendi", "Öğün bugünkü takibinize eklendi.")
        except Exception as exc:
            messagebox.showerror("Hata", f"Takibe eklenemedi:\n{exc}")

    # ------------------------------------------------------------------
    # Sekme 3: Günlük Öğün Takibi (Kayıt CRUD)
    # ------------------------------------------------------------------
    def _takip_sekmesi_kur(self):
        self.tab_takip.columnconfigure(0, weight=1)
        self.tab_takip.columnconfigure(1, weight=2)
        self.tab_takip.rowconfigure(1, weight=1)

        # Üst özet ve tarih seçimi
        ozet_kart = ttk.Frame(self.tab_takip, style="Card.TFrame", padding=16)
        ozet_kart.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(4, 10))
        ozet_kart.columnconfigure(4, weight=1)

        ttk.Label(ozet_kart, text="Tarih (YYYY-AA-GG):", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 6))
        self.takip_tarih_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(ozet_kart, textvariable=self.takip_tarih_var, width=14).grid(row=0, column=1, padx=(0, 8))
        ttk.Button(ozet_kart, text="Günü Göster", style="Secondary.TButton", command=self._kayitlari_yukle).grid(row=0, column=2, padx=(0, 20))

        self.kalori_ozet_var = tk.StringVar(value="Alınan: 0 kcal / Hedef: — kcal")
        ttk.Label(ozet_kart, textvariable=self.kalori_ozet_var, style="Section.TLabel").grid(row=0, column=3, sticky="w", padx=(0, 16))
        self.kalori_bar = ttk.Progressbar(ozet_kart, orient="horizontal", mode="determinate", maximum=100)
        self.kalori_bar.grid(row=0, column=4, sticky="ew")

        # Sol: Öğün kaydı formu
        form_kart = ttk.Frame(self.tab_takip, style="Card.TFrame", padding=18)
        form_kart.grid(row=1, column=0, sticky="nsew", padx=(0, 12), pady=4)
        form_kart.columnconfigure(1, weight=1)
        ttk.Label(form_kart, text="Öğün Kaydı Ekle / Düzenle", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        self.t_tarih, _ = self._form_alani(form_kart, 1, "Tarih (YYYY-AA-GG):")
        self.t_tip, _ = self._form_alani(form_kart, 2, "Öğün Tipi:", "combo", OGUN_TIPLERI)
        self.t_ad, _ = self._form_alani(form_kart, 3, "Yemek Adı:")
        self.t_kalori, _ = self._form_alani(form_kart, 4, "Kalori (kcal):")
        self.t_not, _ = self._form_alani(form_kart, 5, "Notlar:")
        self.t_tarih.set(date.today().isoformat())
        self.t_tip.set(OGUN_TIPLERI[0])

        btn_frame = ttk.Frame(form_kart, style="Card.TFrame")
        btn_frame.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(16, 4))
        ttk.Button(btn_frame, text="Ekle", style="Primary.TButton", command=self._kayit_ekle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Güncelle", style="Secondary.TButton", command=self._kayit_guncelle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Sil", style="Danger.TButton", command=self._kayit_sil).pack(side="left", padx=(0, 6))
        ttk.Button(btn_frame, text="Temizle", style="Secondary.TButton", command=self._kayit_form_temizle).pack(side="right")

        # Sağ: Günlük kayıt tablosu
        liste_kart = ttk.Frame(self.tab_takip, style="Card.TFrame", padding=16)
        liste_kart.grid(row=1, column=1, sticky="nsew", pady=4)
        liste_kart.rowconfigure(1, weight=1)
        liste_kart.columnconfigure(0, weight=1)
        ttk.Label(liste_kart, text="Seçili Günün Öğün Kayıtları", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))

        cols = ("id", "tarih", "ogun_tipi", "yemek_adi", "kalori", "notlar")
        self.kayit_tree = ttk.Treeview(liste_kart, columns=cols, show="headings", selectmode="browse")
        basliklar = {
            "id": ("ID", 45),
            "tarih": ("Tarih", 95),
            "ogun_tipi": ("Öğün", 85),
            "yemek_adi": ("Yemek Adı", 200),
            "kalori": ("Kalori", 65),
            "notlar": ("Notlar", 190),
        }
        for c, (txt, w) in basliklar.items():
            self.kayit_tree.heading(c, text=txt)
            self.kayit_tree.column(c, width=w, anchor="center" if c in ("id", "tarih", "kalori") else "w")

        scroll = ttk.Scrollbar(liste_kart, orient="vertical", command=self.kayit_tree.yview)
        self.kayit_tree.configure(yscrollcommand=scroll.set)
        self.kayit_tree.grid(row=1, column=0, sticky="nsew")
        scroll.grid(row=1, column=1, sticky="ns")
        self.kayit_tree.bind("<<TreeviewSelect>>", self._kayit_secildi)

    def _kayitlari_yukle(self):
        for row in self.kayit_tree.get_children():
            self.kayit_tree.delete(row)

        k = self._aktif_kullanici_getir()
        if not k:
            self.kalori_ozet_var.set("Alınan: 0 kcal / Hedef: — kcal")
            self.kalori_bar["value"] = 0
            return

        tarih = self.takip_tarih_var.get().strip() or date.today().isoformat()
        try:
            kayitlar = self.db.ogun_kayitlarini_getir(k.id, tarih)
            toplam = sum(r.kalori for r in kayitlar)
            hedef = k.gunluk_kalori_ihtiyaci()
        except Exception as exc:
            messagebox.showerror("Hata", f"Günlük kayıtlar yüklenemedi:\n{exc}")
            return

        for r in kayitlar:
            self.kayit_tree.insert("", "end", values=(r.id, r.tarih, r.ogun_tipi, r.yemek_adi, r.kalori, r.notlar or ""))

        hedef_int = max(1, int(round(hedef)))
        yuzde = min(100, (toplam / hedef_int) * 100)
        self.kalori_ozet_var.set(f"Alınan: {toplam} kcal / Hedef: {hedef_int} kcal (Kalan: {hedef_int - toplam} kcal)")
        self.kalori_bar["value"] = yuzde

    def _kayit_secildi(self, _event=None):
        secim = self.kayit_tree.selection()
        if not secim:
            return
        v = self.kayit_tree.item(secim[0], "values")
        self.secili_kayit_id = int(v[0])
        self.t_tarih.set(v[1])
        self.t_tip.set(v[2])
        self.t_ad.set(v[3])
        self.t_kalori.set(v[4])
        self.t_not.set(v[5])

    def _kayit_form_temizle(self):
        self.secili_kayit_id = None
        self.t_tarih.set(self.takip_tarih_var.get().strip() or date.today().isoformat())
        self.t_tip.set(OGUN_TIPLERI[0])
        self.t_ad.set("")
        self.t_kalori.set("")
        self.t_not.set("")

    def _kayit_ekle(self):
        k = self._aktif_kullanici_getir()
        if not k:
            messagebox.showwarning("Profil Yok", "Önce aktif bir kullanıcı profili oluşturun.")
            return
        try:
            kayit = OgunKaydi(
                id=None,
                kullanici_id=k.id,
                ogun_id=None,
                tarih=self.t_tarih.get().strip(),
                ogun_tipi=self.t_tip.get(),
                yemek_adi=self.t_ad.get().strip(),
                kalori=int(self.t_kalori.get().strip()),
                notlar=self.t_not.get().strip(),
            )
            self.db.ogun_kaydi_ekle(kayit)
            self.takip_tarih_var.set(kayit.tarih)
            self._kayit_form_temizle()
            self._kayitlari_yukle()
            messagebox.showinfo("Başarılı", "Öğün kaydı eklendi.")
        except ValueError as exc:
            messagebox.showwarning("Doğrulama Hatası", f"Lütfen geçerli değerler girin:\n{exc}")
        except Exception as exc:
            messagebox.showerror("Hata", f"Kayıt eklenemedi:\n{exc}")

    def _kayit_guncelle(self):
        k = self._aktif_kullanici_getir()
        if not k or not self.secili_kayit_id:
            messagebox.showwarning("Seçim Yok", "Güncellemek için listeden bir öğün kaydı seçin.")
            return
        try:
            kayit = OgunKaydi(
                id=self.secili_kayit_id,
                kullanici_id=k.id,
                ogun_id=None,
                tarih=self.t_tarih.get().strip(),
                ogun_tipi=self.t_tip.get(),
                yemek_adi=self.t_ad.get().strip(),
                kalori=int(self.t_kalori.get().strip()),
                notlar=self.t_not.get().strip(),
            )
            self.db.ogun_kaydi_guncelle(kayit)
            self.takip_tarih_var.set(kayit.tarih)
            self._kayitlari_yukle()
            messagebox.showinfo("Başarılı", "Öğün kaydı güncellendi.")
        except ValueError as exc:
            messagebox.showwarning("Doğrulama Hatası", f"Lütfen geçerli değerler girin:\n{exc}")
        except Exception as exc:
            messagebox.showerror("Hata", f"Güncelleme başarısız:\n{exc}")

    def _kayit_sil(self):
        if not self.secili_kayit_id:
            messagebox.showwarning("Seçim Yok", "Silmek için listeden bir öğün kaydı seçin.")
            return
        if not messagebox.askyesno("Onay", "Seçili öğün kaydı silinsin mi?"):
            return
        try:
            self.db.ogun_kaydi_sil(self.secili_kayit_id)
            self._kayit_form_temizle()
            self._kayitlari_yukle()
            messagebox.showinfo("Başarılı", "Öğün kaydı silindi.")
        except Exception as exc:
            messagebox.showerror("Hata", f"Silme başarısız:\n{exc}")
