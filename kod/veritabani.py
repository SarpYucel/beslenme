"""
MBP 207 Dönem Sonu Projesi — SQLite veri tabanı erişim katmanı
"""

import sqlite3

from models import Kullanici, Ogun, OgunKaydi


class VeriTabani:
    def __init__(self, db_yolu="beslenme.db"):
        self.db_yolu = db_yolu
        self.baglanti = sqlite3.connect(db_yolu)
        self.baglanti.execute("PRAGMA foreign_keys = ON;")
        self.tablolari_olustur()

    def tablolari_olustur(self):
        imlec = self.baglanti.cursor()
        imlec.execute("""
            CREATE TABLE IF NOT EXISTS kullanicilar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ad_soyad TEXT NOT NULL,
                yas INTEGER NOT NULL CHECK (yas BETWEEN 10 AND 120),
                boy_cm REAL NOT NULL CHECK (boy_cm BETWEEN 100 AND 250),
                kilo_kg REAL NOT NULL CHECK (kilo_kg BETWEEN 25 AND 300),
                cinsiyet TEXT NOT NULL CHECK (cinsiyet IN ('Erkek', 'Kadın', 'Belirtilmedi')),
                aktivite_duzeyi TEXT NOT NULL CHECK (aktivite_duzeyi IN ('Hareketsiz', 'Hafif Aktif', 'Orta Aktif', 'Çok Aktif')),
                hedef TEXT NOT NULL CHECK (hedef IN ('Kilo Vermek', 'Kilo Korumak', 'Kilo Almak')),
                olusturma_tarihi TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
        """)
        imlec.execute("""
            CREATE TABLE IF NOT EXISTS ogun_onerileri (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ogun_tipi TEXT NOT NULL CHECK (ogun_tipi IN ('Kahvaltı', 'Öğle', 'Akşam', 'Ara Öğün')),
                yemek_adi TEXT NOT NULL,
                kalori INTEGER NOT NULL CHECK (kalori > 0 AND kalori <= 5000),
                protein_g REAL NOT NULL DEFAULT 0 CHECK (protein_g >= 0),
                karbonhidrat_g REAL NOT NULL DEFAULT 0 CHECK (karbonhidrat_g >= 0),
                yag_g REAL NOT NULL DEFAULT 0 CHECK (yag_g >= 0),
                hedef_etiketi TEXT NOT NULL CHECK (hedef_etiketi IN ('Kilo Vermek', 'Kilo Korumak', 'Kilo Almak')),
                aciklama TEXT
            )
        """)
        imlec.execute("""
            CREATE TABLE IF NOT EXISTS ogun_kayitlari (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kullanici_id INTEGER NOT NULL,
                ogun_id INTEGER,
                tarih TEXT NOT NULL,
                ogun_tipi TEXT NOT NULL CHECK (ogun_tipi IN ('Kahvaltı', 'Öğle', 'Akşam', 'Ara Öğün')),
                yemek_adi TEXT NOT NULL,
                kalori INTEGER NOT NULL CHECK (kalori > 0 AND kalori <= 5000),
                notlar TEXT,
                FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
                FOREIGN KEY (ogun_id) REFERENCES ogun_onerileri(id) ON DELETE SET NULL
            )
        """)
        self.baglanti.commit()

    def kapat(self):
        self.baglanti.close()

    # ------------------------------------------------------------------
    # Kullanıcılar
    # ------------------------------------------------------------------
    def kullanicilari_getir(self):
        imlec = self.baglanti.execute(
            "SELECT id, ad_soyad, yas, boy_cm, kilo_kg, cinsiyet, "
            "aktivite_duzeyi, hedef FROM kullanicilar ORDER BY id"
        )
        return [
            Kullanici(id=s[0], ad_soyad=s[1], yas=s[2], boy_cm=s[3], kilo_kg=s[4],
                      cinsiyet=s[5], aktivite_duzeyi=s[6], hedef=s[7])
            for s in imlec.fetchall()
        ]

    def kullanici_ekle(self, k):
        k.dogrula()
        imlec = self.baglanti.execute(
            "INSERT INTO kullanicilar (ad_soyad, yas, boy_cm, kilo_kg, cinsiyet, "
            "aktivite_duzeyi, hedef) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (k.ad_soyad, k.yas, k.boy_cm, k.kilo_kg, k.cinsiyet,
             k.aktivite_duzeyi, k.hedef),
        )
        self.baglanti.commit()
        return imlec.lastrowid

    def kullanici_guncelle(self, k):
        k.dogrula()
        self.baglanti.execute(
            "UPDATE kullanicilar SET ad_soyad = ?, yas = ?, boy_cm = ?, kilo_kg = ?, "
            "cinsiyet = ?, aktivite_duzeyi = ?, hedef = ? WHERE id = ?",
            (k.ad_soyad, k.yas, k.boy_cm, k.kilo_kg, k.cinsiyet,
             k.aktivite_duzeyi, k.hedef, k.id),
        )
        self.baglanti.commit()

    def kullanici_sil(self, kullanici_id):
        self.baglanti.execute("DELETE FROM kullanicilar WHERE id = ?", (kullanici_id,))
        self.baglanti.commit()

    # ------------------------------------------------------------------
    # Öğün önerileri
    # ------------------------------------------------------------------
    def ogun_onerilerini_getir(self, hedef="Tümü", ogun_tipi="Tümü"):
        imlec = self.baglanti.execute(
            "SELECT id, ogun_tipi, yemek_adi, kalori, protein_g, karbonhidrat_g, "
            "yag_g, hedef_etiketi, aciklama FROM ogun_onerileri "
            "WHERE (? = 'Tümü' OR hedef_etiketi = ?) AND (? = 'Tümü' OR ogun_tipi = ?) "
            "ORDER BY kalori ASC",
            (hedef, hedef, ogun_tipi, ogun_tipi),
        )
        return [
            Ogun(id=s[0], ogun_tipi=s[1], yemek_adi=s[2], kalori=s[3], protein_g=s[4],
                 karbonhidrat_g=s[5], yag_g=s[6], hedef_etiketi=s[7], aciklama=s[8] or "")
            for s in imlec.fetchall()
        ]

    def ogun_onerisi_ekle(self, o):
        o.dogrula()
        imlec = self.baglanti.execute(
            "INSERT INTO ogun_onerileri (ogun_tipi, yemek_adi, kalori, protein_g, "
            "karbonhidrat_g, yag_g, hedef_etiketi, aciklama) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (o.ogun_tipi, o.yemek_adi, o.kalori, o.protein_g, o.karbonhidrat_g,
             o.yag_g, o.hedef_etiketi, o.aciklama),
        )
        self.baglanti.commit()
        return imlec.lastrowid

    def ogun_onerisi_guncelle(self, o):
        o.dogrula()
        self.baglanti.execute(
            "UPDATE ogun_onerileri SET ogun_tipi = ?, yemek_adi = ?, kalori = ?, "
            "protein_g = ?, karbonhidrat_g = ?, yag_g = ?, hedef_etiketi = ?, "
            "aciklama = ? WHERE id = ?",
            (o.ogun_tipi, o.yemek_adi, o.kalori, o.protein_g, o.karbonhidrat_g,
             o.yag_g, o.hedef_etiketi, o.aciklama, o.id),
        )
        self.baglanti.commit()

    def ogun_onerisi_sil(self, ogun_id):
        self.baglanti.execute("DELETE FROM ogun_onerileri WHERE id = ?", (ogun_id,))
        self.baglanti.commit()

    # ------------------------------------------------------------------
    # Öğün kayıtları
    # ------------------------------------------------------------------
    def ogun_kayitlarini_getir(self, kullanici_id, tarih):
        imlec = self.baglanti.execute(
            "SELECT id, kullanici_id, ogun_id, tarih, ogun_tipi, yemek_adi, kalori, notlar "
            "FROM ogun_kayitlari WHERE kullanici_id = ? AND tarih = ? ORDER BY id DESC",
            (kullanici_id, tarih),
        )
        return [
            OgunKaydi(id=s[0], kullanici_id=s[1], ogun_id=s[2], tarih=s[3],
                      ogun_tipi=s[4], yemek_adi=s[5], kalori=s[6], notlar=s[7] or "")
            for s in imlec.fetchall()
        ]

    def ogun_kaydi_ekle(self, kayit):
        kayit.dogrula()
        imlec = self.baglanti.execute(
            "INSERT INTO ogun_kayitlari (kullanici_id, ogun_id, tarih, ogun_tipi, "
            "yemek_adi, kalori, notlar) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (kayit.kullanici_id, kayit.ogun_id, kayit.tarih, kayit.ogun_tipi,
             kayit.yemek_adi, kayit.kalori, kayit.notlar),
        )
        self.baglanti.commit()
        return imlec.lastrowid

    def ogun_kaydi_guncelle(self, kayit):
        kayit.dogrula()
        self.baglanti.execute(
            "UPDATE ogun_kayitlari SET tarih = ?, ogun_tipi = ?, yemek_adi = ?, "
            "kalori = ?, notlar = ? WHERE id = ?",
            (kayit.tarih, kayit.ogun_tipi, kayit.yemek_adi, kayit.kalori,
             kayit.notlar, kayit.id),
        )
        self.baglanti.commit()

    def ogun_kaydi_sil(self, kayit_id):
        self.baglanti.execute("DELETE FROM ogun_kayitlari WHERE id = ?", (kayit_id,))
        self.baglanti.commit()
