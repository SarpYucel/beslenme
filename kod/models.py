"""
MBP 207 Dönem Sonu Projesi — OOP iş mantığı katmanı
Sınıflar: TemelKayit (ebeveyn), Kullanici, Ogun, OgunKaydi
"""

from datetime import datetime

OGUN_TIPLERI = ("Kahvaltı", "Öğle", "Akşam", "Ara Öğün")
HEDEFLER = ("Kilo Vermek", "Kilo Korumak", "Kilo Almak")
CINSIYETLER = ("Erkek", "Kadın", "Belirtilmedi")
AKTIVITE_DUZEYLERI = ("Hareketsiz", "Hafif Aktif", "Orta Aktif", "Çok Aktif")


class TemelKayit:
    """Tüm kayıt sınıfları için ortak ebeveyn sınıf."""

    def __init__(self, id=None):
        self.id = id  # _id değil id: setter otomatik çalışır

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, deger):
        if deger is None:
            self._id = None
            return
        if isinstance(deger, bool) or not isinstance(deger, int) or deger <= 0:
            raise ValueError("ID pozitif bir tam sayı olmalıdır.")
        self._id = deger

    def dogrula(self):
        """Çocuk sınıflar kendi doğrulama kurallarını burada yazar."""
        pass


class Kullanici(TemelKayit):
    def __init__(self, id=None, ad_soyad="", yas=0, boy_cm=0.0, kilo_kg=0.0,
                 cinsiyet="Belirtilmedi", aktivite_duzeyi="Hafif Aktif",
                 hedef="Kilo Korumak"):
        super().__init__(id)
        self.ad_soyad = ad_soyad
        self.yas = yas
        self.boy_cm = boy_cm
        self.kilo_kg = kilo_kg
        self.cinsiyet = cinsiyet
        self.aktivite_duzeyi = aktivite_duzeyi
        self.hedef = hedef
        self.dogrula()

    # --- yas ---
    @property
    def yas(self):
        return self._yas

    @yas.setter
    def yas(self, deger):
        if not 10 <= deger <= 120:
            raise ValueError("Yaş 10 ile 120 arasında olmalıdır.")
        self._yas = deger

    # --- boy_cm ---
    @property
    def boy_cm(self):
        return self._boy_cm

    @boy_cm.setter
    def boy_cm(self, deger):
        if not 100 <= deger <= 250:
            raise ValueError("Boy 100 ile 250 cm arasında olmalıdır.")
        self._boy_cm = deger

    # --- kilo_kg ---
    @property
    def kilo_kg(self):
        return self._kilo_kg

    @kilo_kg.setter
    def kilo_kg(self, deger):
        if not 25 <= deger <= 300:
            raise ValueError("Kilo 25 ile 300 kg arasında olmalıdır.")
        self._kilo_kg = deger

    def dogrula(self):
        if not self.ad_soyad.strip():
            raise ValueError("Ad soyad boş olamaz.")
        if self.cinsiyet not in CINSIYETLER:
            raise ValueError("Geçersiz cinsiyet değeri.")
        if self.aktivite_duzeyi not in AKTIVITE_DUZEYLERI:
            raise ValueError("Geçersiz aktivite düzeyi.")
        if self.hedef not in HEDEFLER:
            raise ValueError("Geçersiz hedef değeri.")

    # --- İş mantığı ---
    def vki_hesapla(self):
        boy_m = self.boy_cm / 100
        return self.kilo_kg / (boy_m ** 2)

    def vki_kategorisi(self):
        vki = self.vki_hesapla()
        if vki < 18.5:
            return "Zayıf"
        if vki < 25:
            return "Normal"
        if vki < 30:
            return "Fazla Kilolu"
        return "Obez"

    def gunluk_kalori_ihtiyaci(self):
        bmr = 10 * self.kilo_kg + 6.25 * self.boy_cm - 5 * self.yas
        if self.cinsiyet == "Erkek":
            bmr += 5
        elif self.cinsiyet == "Kadın":
            bmr -= 161
        else:
            bmr -= 78

        carpanlar = {
            "Hareketsiz": 1.2,
            "Hafif Aktif": 1.375,
            "Orta Aktif": 1.55,
            "Çok Aktif": 1.725,
        }
        toplam = bmr * carpanlar[self.aktivite_duzeyi]

        hedef_farki = {"Kilo Vermek": -450, "Kilo Korumak": 0, "Kilo Almak": 450}
        toplam += hedef_farki[self.hedef]
        return max(1200.0, toplam)


class Ogun(TemelKayit):
    def __init__(self, id=None, ogun_tipi="", yemek_adi="", kalori=0,
                 protein_g=0.0, karbonhidrat_g=0.0, yag_g=0.0,
                 hedef_etiketi="", aciklama=""):
        super().__init__(id)
        self.ogun_tipi = ogun_tipi
        self.yemek_adi = yemek_adi
        self.kalori = kalori
        self.protein_g = protein_g
        self.karbonhidrat_g = karbonhidrat_g
        self.yag_g = yag_g
        self.hedef_etiketi = hedef_etiketi
        self.aciklama = aciklama
        self.dogrula()

    @property
    def kalori(self):
        return self._kalori

    @kalori.setter
    def kalori(self, deger):
        if not 1 <= deger <= 5000:
            raise ValueError("Kalori 1 ile 5000 arasında olmalıdır.")
        self._kalori = deger

    def dogrula(self):
        if not self.yemek_adi.strip():
            raise ValueError("Yemek adı boş olamaz.")
        if self.ogun_tipi not in OGUN_TIPLERI:
            raise ValueError("Geçersiz öğün tipi.")
        if self.hedef_etiketi not in HEDEFLER:
            raise ValueError("Geçersiz hedef etiketi.")
        if self.protein_g < 0 or self.karbonhidrat_g < 0 or self.yag_g < 0:
            raise ValueError("Protein, karbonhidrat ve yağ değerleri negatif olamaz.")


class OgunKaydi(TemelKayit):
    def __init__(self, id=None, kullanici_id=0, ogun_id=None, tarih="",
                 ogun_tipi="", yemek_adi="", kalori=0, notlar=""):
        super().__init__(id)
        self.kullanici_id = kullanici_id
        self.ogun_id = ogun_id
        self.tarih = tarih
        self.ogun_tipi = ogun_tipi
        self.yemek_adi = yemek_adi
        self.kalori = kalori
        self.notlar = notlar
        self.dogrula()

    @property
    def kalori(self):
        return self._kalori

    @kalori.setter
    def kalori(self, deger):
        if not 1 <= deger <= 5000:
            raise ValueError("Kalori 1 ile 5000 arasında olmalıdır.")
        self._kalori = deger

    def dogrula(self):
        if self.kullanici_id <= 0:
            raise ValueError("Geçerli bir kullanıcı seçilmelidir.")
        if not self.tarih.strip():
            raise ValueError("Tarih boş olamaz.")
        try:
            datetime.strptime(self.tarih.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValueError("Tarih YYYY-AA-GG biçiminde olmalıdır.")
        if self.ogun_tipi not in OGUN_TIPLERI:
            raise ValueError("Geçersiz öğün tipi.")
        if not self.yemek_adi.strip():
            raise ValueError("Yemek adı boş olamaz.")
