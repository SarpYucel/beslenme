-- MBP 207 Donem Sonu Projesi: Beslenme Yardimcisi ve Boy Kilo Indeksi
-- Ogrenci: Sarp Yucel (20242425053)
-- Veri Tabani: SQLite 3

PRAGMA foreign_keys = ON;

-- 1. Kullanicilar tablosu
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
);

-- 2. Ogun onerileri katalog tablosu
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
);

-- 3. Kullanicilarin gunluk ogun kayitlari tablosu (Foreign Key iliskili)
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
);

-- Ornek veriler: Kullanicilar
INSERT INTO kullanicilar (ad_soyad, yas, boy_cm, kilo_kg, cinsiyet, aktivite_duzeyi, hedef) VALUES
('Sarp Yücel', 21, 180.0, 78.0, 'Erkek', 'Orta Aktif', 'Kilo Korumak'),
('Deniz Aydın', 23, 168.0, 72.0, 'Kadın', 'Hafif Aktif', 'Kilo Vermek'),
('Mert Kaya', 20, 175.0, 61.0, 'Erkek', 'Çok Aktif', 'Kilo Almak');

-- Ornek veriler: Ogun onerileri
INSERT INTO ogun_onerileri (ogun_tipi, yemek_adi, kalori, protein_g, karbonhidrat_g, yag_g, hedef_etiketi, aciklama) VALUES
('Kahvaltı', 'Yulaf Lapası ve Muz', 320, 12.0, 52.0, 7.0, 'Kilo Vermek', 'Süt, 4 yemek kaşığı yulaf ve yarım muz ile hafif başlangıç.'),
('Kahvaltı', 'Menemen ve 2 Dilim Tam Buğday Ekmeği', 460, 20.0, 42.0, 22.0, 'Kilo Korumak', 'Dengeli protein ve kompleks karbonhidrat.'),
('Kahvaltı', 'Fıstık Ezmeli Tam Tahıllı Tost ve Yumurta', 620, 26.0, 55.0, 31.0, 'Kilo Almak', 'Yüksek kalorili, antrenman öncesi uygun.'),
('Öğle', 'Izgara Tavuklu Salata', 380, 38.0, 18.0, 16.0, 'Kilo Vermek', 'Zeytinyağlı mevsim yeşillikleri ile.'),
('Öğle', 'Bulgur Pilavı ve Köfte', 580, 32.0, 58.0, 22.0, 'Kilo Korumak', 'Yanında ayran ile dengeli öğle öğünü.'),
('Öğle', 'Kıymalı Makarna ve Yoğurt', 740, 34.0, 86.0, 26.0, 'Kilo Almak', 'Kas gelişimi için yüksek enerji.'),
('Akşam', 'Fırın Somon ve Haşlanmış Brokoli', 420, 35.0, 14.0, 24.0, 'Kilo Vermek', 'Omega-3 açısından zengin, hafif akşam öğünü.'),
('Akşam', 'Mercimek Çorbası ve Izgara Balık', 520, 34.0, 44.0, 20.0, 'Kilo Korumak', 'Sindirim dostu ve doyurucu.'),
('Akşam', 'Tavuk Sote, Pirinç Pilavı ve Avokado', 710, 42.0, 68.0, 28.0, 'Kilo Almak', 'Günlük kalori açığını kapatmaya yardımcı.'),
('Ara Öğün', 'Yoğurt ve 10 Adet Çiğ Badem', 190, 9.0, 12.0, 12.0, 'Kilo Vermek', 'Tokluk süresini uzatır.'),
('Ara Öğün', 'Elma ve 1 Yemek Kaşığı Fıstık Ezmesi', 240, 6.0, 28.0, 12.0, 'Kilo Korumak', 'Öğleden sonra enerji desteği.'),
('Ara Öğün', 'Muzlu Protein Smoothie', 390, 24.0, 46.0, 11.0, 'Kilo Almak', 'Süt, muz, yulaf ve fıstık ezmesi karışımı.');

-- Ornek veriler: Ogun kayitlari
INSERT INTO ogun_kayitlari (kullanici_id, ogun_id, tarih, ogun_tipi, yemek_adi, kalori, notlar) VALUES
(1, 2, '2026-12-20', 'Kahvaltı', 'Menemen ve 2 Dilim Tam Buğday Ekmeği', 460, 'Sabah 09:00'),
(1, 5, '2026-12-20', 'Öğle', 'Bulgur Pilavı ve Köfte', 580, 'Öğle arası'),
(2, 1, '2026-12-20', 'Kahvaltı', 'Yulaf Lapası ve Muz', 320, 'Şekersiz');

-- ============================================================================
-- Uygulamanin kullandigi temel parametreli sorgu ornekleri (referans amacli)
-- ============================================================================
-- 1) Secili kullanici ve tarihteki ogun kayitlari + toplam kalori:
-- SELECT ok.id, ok.tarih, ok.ogun_tipi, ok.yemek_adi, ok.kalori, ok.notlar
-- FROM ogun_kayitlari ok
-- WHERE ok.kullanici_id = ? AND ok.tarih = ?
-- ORDER BY ok.id DESC;
--
-- SELECT COALESCE(SUM(kalori), 0) AS toplam_kalori
-- FROM ogun_kayitlari
-- WHERE kullanici_id = ? AND tarih = ?;
--
-- 2) Hedef ve ogun tipine gore ogun onerisi filtreleme:
-- SELECT id, ogun_tipi, yemek_adi, kalori, protein_g, karbonhidrat_g, yag_g, hedef_etiketi, aciklama
-- FROM ogun_onerileri
-- WHERE (? = 'Tümü' OR hedef_etiketi = ?) AND (? = 'Tümü' OR ogun_tipi = ?)
-- ORDER BY kalori ASC;
--
-- 3) Kullanici CRUD:
-- INSERT INTO kullanicilar (ad_soyad, yas, boy_cm, kilo_kg, cinsiyet, aktivite_duzeyi, hedef) VALUES (?, ?, ?, ?, ?, ?, ?);
-- UPDATE kullanicilar SET ad_soyad = ?, yas = ?, boy_cm = ?, kilo_kg = ?, cinsiyet = ?, aktivite_duzeyi = ?, hedef = ? WHERE id = ?;
-- DELETE FROM kullanicilar WHERE id = ?;
--
-- 4) Ogun onerisi CRUD:
-- INSERT INTO ogun_onerileri (ogun_tipi, yemek_adi, kalori, protein_g, karbonhidrat_g, yag_g, hedef_etiketi, aciklama) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
-- UPDATE ogun_onerileri SET ogun_tipi = ?, yemek_adi = ?, kalori = ?, protein_g = ?, karbonhidrat_g = ?, yag_g = ?, hedef_etiketi = ?, aciklama = ? WHERE id = ?;
-- DELETE FROM ogun_onerileri WHERE id = ?;
--
-- 5) Ogun kaydi CRUD:
-- INSERT INTO ogun_kayitlari (kullanici_id, ogun_id, tarih, ogun_tipi, yemek_adi, kalori, notlar) VALUES (?, ?, ?, ?, ?, ?, ?);
-- UPDATE ogun_kayitlari SET tarih = ?, ogun_tipi = ?, yemek_adi = ?, kalori = ?, notlar = ? WHERE id = ?;
-- DELETE FROM ogun_kayitlari WHERE id = ?;
