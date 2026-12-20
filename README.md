# Beslenme Yardımcısı ve Boy Kilo İndeksi

## Öğrenci Bilgileri
| Ad–Soyad | Öğrenci No | GitHub Kullanıcı Adı | Görev Dağılımı |
| --- | --- | --- | --- |
| Sarp Yücel | 20242425053 | SarpYucel | Bireysel proje: Tüm OOP sınıfları (`models.py`), veri tabanı erişim katmanı (`veritabani.py`), entegrasyon ve test |

- **GitHub Deposu:** https://github.com/SarpYucel/beslenme.git
- **Kullanılan GUI Modülü:** Tkinter (`tkinter` / `ttk` — Python standart kütüphanesi)
- **Kullanılan Veri Tabanı:** SQLite (`sqlite3` — `beslenme.db` dosyası)

## Projenin Amacı
Kullanıcının yaş, boy, kilo, cinsiyet, aktivite düzeyi ve hedef bilgilerini kaydederek Boy Kilo İndeksi (VKİ) ve tahmini günlük kalori ihtiyacını hesaplayan; hedefine göre öğün önerileri sunan ve günlük öğün/kalori takibi yapabilen bir masaüstü beslenme yardımcısı uygulamasıdır.

## Klasör ve Dosya Yapısı
```text
kod/
├── main.py             # Uygulama başlangıç dosyası
├── gui.py              # Tkinter arayüz katmanı (3 sekme, tüm CRUD ekranları)
├── models.py           # OOP iş mantığı sınıfları (TemelKayit, Kullanici, Ogun, OgunKaydi)
├── veritabani.py       # SQLite veri tabanı erişim sınıfı (VeriTabani)
├── beslenme.db         # SQLite veri tabanı dosyası
└── requirements.txt    # Bağımlılık bilgisi (ek paket gerekmez)
veritabani.sql          # Tablo oluşturma (CREATE), örnek veri (INSERT) ve temel sorgular
sinif_diyagrami.png     # UML sınıf diyagramı
ekran_goruntuleri.pdf   # Uygulama ekran görüntüleri ve açıklamaları
sunum.pdf / .pptx       # Ders içi sunum dosyası
commit_gecmisi.pdf      # GitHub commit ve katkı geçmişi çıktısı
README.md               # Proje dokümantasyonu ve YZ kullanım beyanı
```

## Kurulum ve Çalıştırma
1. Projeyi PyCharm ile açın (Python 3.10 veya üzeri önerilir).
2. Ek bir harici kütüphane gerekmez (`requirements.txt` yalnızca standart kütüphane kullanıldığını belirtir).
3. `kod/main.py` dosyasını çalıştırın (`python main.py`).
4. `beslenme.db` dosyası yoksa `veritabani.sql` üzerinden oluşturulabilir.

## Yapay Zekâ Kullanım Beyanı
MBP 207 dönem sonu projesi yönergesine uygun olarak:
- **Arayüz (GUI) tasarımı ve kodu (`kod/gui.py`, `kod/main.py`):** Tkinter pencere yerleşimi, tema, sekmeler, tablolar ve form bileşenleri yapay zekâ (Gemini) desteğiyle oluşturulmuştur.
- **Veri tabanı şeması (`veritabani.sql`):** Tablo tasarımı, `CHECK`/`FOREIGN KEY` kısıtları, örnek `INSERT` verileri ve temel sorgu şablonları için yapay zekâ (Gemini) desteği alınmıştır.
- **Dokümantasyon (`README.md`, `sinif_diyagrami.png`):** README yapısı ve UML sınıf diyagramı görseli yapay zekâ (Gemini) desteğiyle hazırlanmıştır.
- **Python OOP iş mantığı (`kod/models.py`, `kod/veritabani.py`):** Yönerge gereği bu katmandaki sınıflar, kalıtım, kapsülleme (`@property`), veri doğrulama ve iş kuralları **tamamen öğrenci tarafından** yazılmıştır; yapay zekâ yalnızca kavramsal mimari rehberlik için kullanılmıştır.
