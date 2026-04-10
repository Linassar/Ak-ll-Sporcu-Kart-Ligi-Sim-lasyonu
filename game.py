
import csv
import random
from abc import ABC, abstractmethod

class OzelYetenek(ABC):
    def __init__(self, ad):
        self.ad = ad
        self.pasif = True
        self.kullanildi = False

    @abstractmethod
    def bonus_hesapla(self, kart, tur_no, toplam_tur):
        pass

    def aciklama(self):
        return f"{self.ad}: Açıklama yok"

class ClutchPlayer(OzelYetenek):
    def __init__(self):
        super().__init__("Clutch Player")
        self.pasif = True

    def bonus_hesapla(self, kart, tur_no, toplam_tur):

        if toplam_tur - tur_no < 3:
            return 10
        return 0

    def aciklama(self):
        return "Clutch Player: Son 3 turda +10 puan bonusu"


class CaptainYetenek(OzelYetenek):
    def __init__(self):
        super().__init__("Captain")
        self.pasif = True

    def bonus_hesapla(self, kart, tur_no, toplam_tur):
        return 5

    def aciklama(self):
        return "Captain: Her tur +5 puan bonusu"


class LegendYetenek(OzelYetenek):
    def __init__(self):
        super().__init__("Legend")
        self.pasif = False

    def bonus_hesapla(self, kart, tur_no, toplam_tur):
        if not self.kullanildi:
            self.kullanildi = True
            return 20
        return 0

    def aciklama(self):
        return "Legend: Bir maçta bir kez +20 bonus (tek kullanım)"

class DefenderYetenek(OzelYetenek):
    def __init__(self):
        super().__init__("Defender")
        self.pasif = True

    def bonus_hesapla(self, kart, tur_no, toplam_tur):
        return 3

    def aciklama(self):
        return "Defender: Rakip özel yetenek bonusunu yarıya düşürür"


class VeteranYetenek(OzelYetenek):
    def __init__(self):
        super().__init__("Veteran")
        self.pasif = True

    def bonus_hesapla(self, kart, tur_no, toplam_tur):
        return 5

    def aciklama(self):
        return "Veteran: Enerji kaybını %50 azaltır, +5 sabit bonus"

class FinisherYetenek(OzelYetenek):
    def __init__(self):
        super().__init__("Finisher")
        self.pasif = True

    def bonus_hesapla(self, kart, tur_no, toplam_tur):
        if kart.enerji < 40:
            return 8
        return 0

    def aciklama(self):
        return "Finisher: Enerji düşükken +8 ek bonus"


def yetenek_olustur(ad):
    yetenek_map = {
        "Clutch Player": ClutchPlayer,
        "Captain": CaptainYetenek,
        "Legend": LegendYetenek,
        "Defender": DefenderYetenek,
        "Veteran": VeteranYetenek,
        "Finisher": FinisherYetenek,
    }
    cls = yetenek_map.get(ad)
    return cls() if cls else None


class Sporcu(ABC):
    _id_sayaci = 1

    def __init__(self, ad, takim, ozellik1, ozellik2, ozellik3,
                 dayaniklilik, enerji, ozel_yetenek_katsayisi, ozel_yetenek_ad):
        self.sporcu_id = Sporcu._id_sayaci
        Sporcu._id_sayaci += 1
        self.sporcu_adi = ad
        self.sporcu_takim = takim

        self._temel_ozellik1 = int(ozellik1)
        self._temel_ozellik2 = int(ozellik2)
        self._temel_ozellik3 = int(ozellik3)

        self.ozellik1 = int(ozellik1)
        self.ozellik2 = int(ozellik2)
        self.ozellik3 = int(ozellik3)

        self.dayaniklilik = int(dayaniklilik)
        self.enerji = int(enerji)
        self.max_enerji = int(enerji)
        self.ozel_yetenek_katsayisi = float(ozel_yetenek_katsayisi)
        self.seviye = 1
        self.deneyim_puani = 0
        self.kart_kullanildi_mi = False
        self.kazanma_sayisi = 0
        self.kaybetme_sayisi = 0
        self.kullanim_sayisi = 0
        self.moral = 50

        self.ozel_yetenek = yetenek_olustur(ozel_yetenek_ad)
        self.ozel_yetenek_adi = ozel_yetenek_ad if self.ozel_yetenek else "Yok"

    @property
    @abstractmethod
    def brans(self):
        pass

    @property
    @abstractmethod
    def ozellik_adlari(self):
        pass

    def ozellikler(self):
        return [self.ozellik1, self.ozellik2, self.ozellik3]

    def sporcu_puani_goster(self):
        return sum(self.ozellikler()) / 3

    def kart_bilgisi_yazdir(self):
        return (f"[{self.brans}] {self.sporcu_adi} ({self.sporcu_takim}) "
                f"| Seviye: {self.seviye} | Enerji: {self.enerji}/{self.max_enerji} "
                f"| Yetenek: {self.ozel_yetenek_adi} (x{self.ozel_yetenek_katsayisi})"
                f"| Kullanım: {self.kullanim_sayisi} | G:{self.kazanma_sayisi} K:{self.kaybetme_sayisi}")

    def enerji_guncelle(self, miktar, ozel_yetenek_kullanildi=False):
        """Enerjiden düş; Veteran yeteneği %50 azaltır."""
        if self.ozel_yetenek and isinstance(self.ozel_yetenek, VeteranYetenek):
            miktar = miktar // 2
        if ozel_yetenek_kullanildi:
            miktar += 5
        self.enerji = max(0, self.enerji - miktar)

    def seviye_atla_kontrol(self):
        """Deneyim puanına göre seviye atlar."""
        atladi = False
        if self.seviye == 1 and self.deneyim_puani >= 4:
            self.seviye = 2
            self._seviye_bonusu_uygula()
            atladi = True
        elif self.seviye == 2 and self.deneyim_puani >= 8:
            self.seviye = 3
            self._seviye_bonusu_uygula()
            atladi = True
        return atladi

    def _seviye_bonusu_uygula(self):
        self.ozellik1 += 5
        self.ozellik2 += 5
        self.ozellik3 += 5
        self.max_enerji += 10
        self.dayaniklilik += 5

    def moral_bonusu(self):
        if self.moral >= 80:
            return 10
        elif self.moral >= 50:
            return 5
        else:
            return -5

    def seviye_bonusu(self):
        return (self.seviye - 1) * 5

    def enerji_cezasi(self, temel_puan):
        if self.enerji > 70:
            return 0
        elif self.enerji >= 40:
            return int(temel_puan * 0.10)
        elif self.enerji > 0:
            return int(temel_puan * 0.20)
        return 0

    def performans_hesapla(self, ozellik_index, tur_no=0, toplam_tur=12):
        if self.enerji == 0:
            return 0
        temel = self.ozellikler()[ozellik_index]
        moral_b = self.moral_bonusu()
        seviye_b = self.seviye_bonusu()
        enerji_c = self.enerji_cezasi(temel)

        ozel_b = 0
        ozel_etkin = False
        if self.ozel_yetenek:
            ham_bonus = self.ozel_yetenek.bonus_hesapla(self, tur_no, toplam_tur)
            # OzelYetenekKatsayisi bonusu çarpar
            ozel_b = int(ham_bonus * self.ozel_yetenek_katsayisi)
            if ozel_b > 0:
                ozel_etkin = True

        puan = temel + moral_b + ozel_b - enerji_c + seviye_b
        return max(0, puan), ozel_etkin

    def ozel_yetenek_uygula(self, tur_no, toplam_tur):
        if self.ozel_yetenek:
            return self.ozel_yetenek.bonus_hesapla(self, tur_no, toplam_tur)
        return 0

    def deneyim_ekle(self, sonuc):
        """sonuc: 'W'=galibiyet, 'D'=beraberlik, 'L'=mağlubiyet"""
        if sonuc == 'W':
            self.deneyim_puani += 2
            self.kazanma_sayisi += 1
        elif sonuc == 'D':
            self.deneyim_puani += 1
        else:
            self.kaybetme_sayisi += 1

class Futbolcu(Sporcu):
    @property
    def brans(self):
        return "Futbol"

    @property
    def ozellik_adlari(self):
        return ["Penaltı", "Serbest Vuruş", "KaleciKarşıKarşıya"]

class Basketbolcu(Sporcu):
    @property
    def brans(self):
        return "Basketbol"

    @property
    def ozellik_adlari(self):
        return ["Üçlük", "İkilik", "Serbest Atış"]


class Voleybolcu(Sporcu):
    @property
    def brans(self):
        return "Voleybol"

    @property
    def ozellik_adlari(self):
        return ["Servis", "Blok", "Smaç"]

class Oyuncu(ABC):
    def __init__(self, oyuncu_adi):
        self.oyuncu_adi = oyuncu_adi
        self.skor = 0
        self.moral = 70
        self.kart_listesi = []
        self.galibiyet_serisi = 0
        self.kaybetme_serisi = 0
        self.toplam_galibiyet = 0
        self.toplam_beraberlik = 0
        self.ozel_yetenek_galibiyet = 0
        self.hukmen_galibiyet = 0
        self.son_atlamayi_yeni_kazandi = False

    def brans_kartlari(self, brans):
        return [k for k in self.kart_listesi if k.brans == brans and k.enerji > 0]

    def oynayabilir_mi(self, brans):
        return len(self.brans_kartlari(brans)) > 0

    def moral_guncelle(self, sonuc):
        if sonuc == 'W':
            if self.galibiyet_serisi >= 3:
                self.moral = min(100, self.moral + 15)
            elif self.galibiyet_serisi >= 2:
                self.moral = min(100, self.moral + 10)
        elif sonuc == 'L':
            if self.kaybetme_serisi >= 2:
                self.moral = max(0, self.moral - 10)


    @abstractmethod
    def kart_sec(self, brans, strateji=None, tur_no=0, toplam_tur=12):
        pass


class Kullanici(Oyuncu):
    def __init__(self):
        super().__init__("Oyuncu")

    def kart_sec(self, brans, strateji=None, tur_no=0, toplam_tur=12):
        # GUI üzerinden seçim yapılır; bu metot doğrudan kullanılmaz
        return None


class Bilgisayar(Oyuncu):
    def __init__(self):
        super().__init__("Bilgisayar")
        self.strateji = KolayStrateji()

    def kart_sec(self, brans, strateji=None, tur_no=0, toplam_tur=12):
        s = strateji or self.strateji
        return s.kart_sec(self.brans_kartlari(brans), tur_no, toplam_tur)


class KartSecmeStratejisi(ABC):
    @abstractmethod
    def kart_sec(self, kartlar, tur_no, toplam_tur):
        pass


class KolayStrateji(KartSecmeStratejisi):
    def kart_sec(self, kartlar, tur_no, toplam_tur):
        if not kartlar:
            return None
        return random.choice(kartlar)


class OrtaStrateji(KartSecmeStratejisi):
    def kart_sec(self, kartlar, tur_no, toplam_tur):
        if not kartlar:
            return None

        en_iyi = max(kartlar, key=lambda k: k.sporcu_puani_goster())
        return en_iyi

class VeriOkuyucu:
    @staticmethod
    def oku(dosya_yolu):
        kartlar = []
        try:
            with open(dosya_yolu, newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for satir in reader:
                    try:
                        tur = satir['tur'].strip().lower()
                        ad = satir['ad'].strip()
                        takim = satir['takim'].strip()

                        cols = list(satir.keys())
                        o1 = satir[cols[3]].strip()
                        o2 = satir[cols[4]].strip()
                        o3 = satir[cols[5]].strip()
                        day = satir['dayaniklilik'].strip()
                        enj = satir['enerji'].strip()
                        katsayi = satir['ozel_yetenek_katsayisi'].strip()
                        yetenek = satir['ozel_yetenek'].strip()

                        if tur == 'futbolcu':
                            kart = Futbolcu(ad, takim, o1, o2, o3, day, enj, katsayi, yetenek)
                        elif tur == 'basketbolcu':
                            kart = Basketbolcu(ad, takim, o1, o2, o3, day, enj, katsayi, yetenek)
                        elif tur == 'voleybolcu':
                            kart = Voleybolcu(ad, takim, o1, o2, o3, day, enj, katsayi, yetenek)
                        else:
                            continue
                        kartlar.append(kart)
                    except (ValueError, KeyError) as e:
                        print(f"Satır hatası atlandı: {e}")
        except FileNotFoundError:
            raise FileNotFoundError(f"Dosya bulunamadı: {dosya_yolu}")
        return kartlar

class MacIstatistik:
    def __init__(self):
        self.tur_kayitlari = []

    def tur_kaydet(self, tur_no, brans, oyuncu_kart, bilgisayar_kart,
                   secilen_ozellik, oyuncu_puan, bilgisayar_puan, sonuc):
        self.tur_kayitlari.append({
            'tur': tur_no,
            'brans': brans,
            'oyuncu_kart': oyuncu_kart.sporcu_adi if oyuncu_kart else '-',
            'bilgisayar_kart': bilgisayar_kart.sporcu_adi if bilgisayar_kart else '-',
            'ozellik': secilen_ozellik,
            'oyuncu_puan': oyuncu_puan,
            'bilgisayar_puan': bilgisayar_puan,
            'sonuc': sonuc,
        })

    def rapor_olustur(self, oyuncu, bilgisayar):
        lines = ["=" * 50, "MAÇ SONU RAPORU", "=" * 50]
        for r in self.tur_kayitlari:
            lines.append(
                f"Tur {r['tur']} [{r['brans']}]: "
                f"{r['oyuncu_kart']} ({r['oyuncu_puan']}) vs "
                f"{r['bilgisayar_kart']} ({r['bilgisayar_puan']}) → {r['sonuc']}"
            )
        lines.append("-" * 50)
        lines.append(f"Toplam Puan → {oyuncu.oyuncu_adi}: {oyuncu.skor}  |  "
                     f"{bilgisayar.oyuncu_adi}: {bilgisayar.skor}")
        return "\n".join(lines)

class OyunYonetici:
    BRANS_SIRASI = ["Futbol", "Basketbol", "Voleybol"]

    def __init__(self, zorluk="kolay"):
        self.oyuncu = Kullanici()
        self.bilgisayar = Bilgisayar()
        self.istatistik = MacIstatistik()
        self.tur_no = 0
        self.toplam_tur = 12
        self.oyun_bitti = False
        self.zorluk = zorluk
        self._strateji_sec(zorluk)

    def _strateji_sec(self, zorluk):
        if zorluk == "orta":
            self.bilgisayar.strateji = OrtaStrateji()
        else:
            self.bilgisayar.strateji = KolayStrateji()

    def kartlari_yukle(self, dosya_yolu):
        tum_kartlar = VeriOkuyucu.oku(dosya_yolu)
        random.shuffle(tum_kartlar)


        futbol = [k for k in tum_kartlar if k.brans == "Futbol"]
        basket = [k for k in tum_kartlar if k.brans == "Basketbol"]
        voley  = [k for k in tum_kartlar if k.brans == "Voleybol"]

        oyuncu_kartlar = futbol[:4] + basket[:4] + voley[:4]
        bilgisayar_kartlar = futbol[4:] + basket[4:] + voley[4:]

        self.oyuncu.kart_listesi = oyuncu_kartlar
        self.bilgisayar.kart_listesi = bilgisayar_kartlar

    def mevcut_brans(self):
        return self.BRANS_SIRASI[self.tur_no % 3]

    def tur_oyna(self, oyuncu_kart, ozellik_index=None):
        """
        oyuncu_kart: Kullanıcının seçtiği kart
        ozellik_index: None ise rastgele seçilir
        Döndürür: dict (tur sonucu bilgileri)
        """
        brans = self.mevcut_brans()
        self.tur_no += 1


        if ozellik_index is None:
            ozellik_index = random.randint(0, 2)
        ozellik_adi = oyuncu_kart.ozellik_adlari[ozellik_index]


        bilgisayar_kart = self.bilgisayar.kart_sec(
            brans, tur_no=self.tur_no, toplam_tur=self.toplam_tur)

        if not bilgisayar_kart:

            self.oyuncu.skor += 8
            self.oyuncu.hukmen_galibiyet += 1
            self.istatistik.tur_kaydet(
                self.tur_no, brans, oyuncu_kart, None,
                ozellik_adi, 0, 0, "Hükmen Galibiyet (Oyuncu)")
            oyuncu_kart.kart_kullanildi_mi = True
            self.oyuncu.kart_listesi.remove(oyuncu_kart)
            return {"sonuc": "hukmen_galibiyet", "kazanan": "oyuncu",
                    "ozellik": ozellik_adi, "ozellik_index": ozellik_index,
                    "oyuncu_puan": 0, "bilgisayar_puan": 0,
                    "bilgisayar_kart": None, "ozel_etkin_oyuncu": False,
                    "ozel_etkin_bilgisayar": False}


        oyuncu_result = oyuncu_kart.performans_hesapla(
            ozellik_index, self.tur_no, self.toplam_tur)
        bilgisayar_result = bilgisayar_kart.performans_hesapla(
            ozellik_index, self.tur_no, self.toplam_tur)

        oyuncu_puan_raw = oyuncu_result if isinstance(oyuncu_result, (int, float)) else oyuncu_result[0]
        bilgisayar_puan_raw = bilgisayar_result if isinstance(bilgisayar_result, (int, float)) else bilgisayar_result[0]

        if isinstance(oyuncu_result, tuple):
            oyuncu_puan, ozel_etkin_o = oyuncu_result
        else:
            oyuncu_puan, ozel_etkin_o = oyuncu_puan_raw, False

        if isinstance(bilgisayar_result, tuple):
            bilgisayar_puan, ozel_etkin_b = bilgisayar_result
        else:
            bilgisayar_puan, ozel_etkin_b = bilgisayar_puan_raw, False


        if oyuncu_kart.ozel_yetenek and isinstance(oyuncu_kart.ozel_yetenek, DefenderYetenek):
            if ozel_etkin_b:
                bonus = bilgisayar_kart.ozel_yetenek_uygula(self.tur_no, self.toplam_tur)
                bilgisayar_puan -= bonus // 2
        if bilgisayar_kart.ozel_yetenek and isinstance(bilgisayar_kart.ozel_yetenek, DefenderYetenek):
            if ozel_etkin_o:
                bonus = oyuncu_kart.ozel_yetenek_uygula(self.tur_no, self.toplam_tur)
                oyuncu_puan -= bonus // 2


        sonuc = self._karsilastir(
            oyuncu_kart, bilgisayar_kart, oyuncu_puan, bilgisayar_puan,
            ozellik_index, ozel_etkin_o, ozel_etkin_b)


        if sonuc == "kazandı":
            oyuncu_kart.enerji_guncelle(5, ozel_etkin_o)
            bilgisayar_kart.enerji_guncelle(10, ozel_etkin_b)
        elif sonuc == "kaybetti":
            oyuncu_kart.enerji_guncelle(10, ozel_etkin_o)
            bilgisayar_kart.enerji_guncelle(5, ozel_etkin_b)
        else:
            oyuncu_kart.enerji_guncelle(3, ozel_etkin_o)
            bilgisayar_kart.enerji_guncelle(3, ozel_etkin_b)


        oyuncu_kart.deneyim_ekle('W' if sonuc == "kazandı" else ('D' if sonuc == "berabere" else 'L'))
        bilgisayar_kart.deneyim_ekle('W' if sonuc == "kaybetti" else ('D' if sonuc == "berabere" else 'L'))
        atladi_o = oyuncu_kart.seviye_atla_kontrol()
        atladi_b = bilgisayar_kart.seviye_atla_kontrol()


        tur_skoru = self._skor_hesapla(
            sonuc, ozel_etkin_o, oyuncu_kart, self.oyuncu)

        tur_skoru_bilgisayar = 0
        if sonuc == "kaybetti":
            tur_skoru_bilgisayar = self._skor_hesapla("kazandı", ozel_etkin_b, bilgisayar_kart, self.bilgisayar)
        elif sonuc == "berabere":
            self._skor_hesapla("berabere", ozel_etkin_b, bilgisayar_kart, self.bilgisayar)
        self._seri_moral_guncelle(self.oyuncu, sonuc == "kazandı", sonuc == "berabere")
        self._seri_moral_guncelle(self.bilgisayar, sonuc == "kaybetti", sonuc == "berabere")


        self.istatistik.tur_kaydet(
            self.tur_no, brans, oyuncu_kart, bilgisayar_kart,
            ozellik_adi, oyuncu_puan, bilgisayar_puan, sonuc)


        if oyuncu_kart.enerji == 0:
            if oyuncu_kart in self.oyuncu.kart_listesi:
                self.oyuncu.kart_listesi.remove(oyuncu_kart)
        else:
            oyuncu_kart.kart_kullanildi_mi = True


        if bilgisayar_kart.enerji == 0:
            if bilgisayar_kart in self.bilgisayar.kart_listesi:
                self.bilgisayar.kart_listesi.remove(bilgisayar_kart)
        else:
            bilgisayar_kart.kart_kullanildi_mi = True


        if self.tur_no >= self.toplam_tur:
            self.oyun_bitti = True
        if not self.oyuncu.kart_listesi and not self.bilgisayar.kart_listesi:
            self.oyun_bitti = True

        return {
            "sonuc": sonuc,
            "ozellik": ozellik_adi,
            "ozellik_index": ozellik_index,
            "oyuncu_puan": oyuncu_puan,
            "bilgisayar_puan": bilgisayar_puan,
            "bilgisayar_kart": bilgisayar_kart,
            "ozel_etkin_oyuncu": ozel_etkin_o,
            "ozel_etkin_bilgisayar": ozel_etkin_b,
            "tur_skoru": tur_skoru,
            "tur_skoru_bilgisayar": tur_skoru_bilgisayar,
            "atladi_oyuncu": atladi_o,
            "atladi_bilgisayar": atladi_b,
        }

    def _karsilastir(self, ok, bk, op, bp, oi, ozel_o, ozel_b):
        """Çok aşamalı karşılaştırma"""
        if op != bp:
            return "kazandı" if op > bp else "kaybetti"


        for i in range(3):
            if i == oi:
                continue
            o_val = ok.ozellikler()[i]
            b_val = bk.ozellikler()[i]
            if o_val != b_val:
                return "kazandı" if o_val > b_val else "kaybetti"


        oy = ok.ozel_yetenek_uygula(self.tur_no, self.toplam_tur) if ok.ozel_yetenek else 0
        by = bk.ozel_yetenek_uygula(self.tur_no, self.toplam_tur) if bk.ozel_yetenek else 0
        if oy != by:
            return "kazandı" if oy > by else "kaybetti"


        if ok.dayaniklilik != bk.dayaniklilik:
            return "kazandı" if ok.dayaniklilik > bk.dayaniklilik else "kaybetti"


        if ok.enerji != bk.enerji:
            return "kazandı" if ok.enerji > bk.enerji else "kaybetti"


        if ok.seviye != bk.seviye:
            return "kazandı" if ok.seviye > bk.seviye else "kaybetti"

        return "berabere"

    def _skor_hesapla(self, sonuc, ozel_etkin, kart, oyuncu):
        if sonuc == "kazandı":
            puan = 15 if ozel_etkin else 10

            if kart.enerji < 30:
                puan += 5

            if oyuncu.galibiyet_serisi >= 5:
                puan += 20
            elif oyuncu.galibiyet_serisi >= 3:
                puan += 10
            oyuncu.skor += puan
            oyuncu.toplam_galibiyet += 1
            if ozel_etkin:
                oyuncu.ozel_yetenek_galibiyet += 1
            return puan
        elif sonuc == "berabere":
            oyuncu.toplam_beraberlik += 1
            return 0
        return 0

    def _seri_moral_guncelle(self, oyuncu, kazandi, berabere):
        if kazandi:
            oyuncu.galibiyet_serisi += 1
            oyuncu.kaybetme_serisi = 0
        elif berabere:
            pass
        else:
            oyuncu.kaybetme_serisi += 1
            oyuncu.galibiyet_serisi = 0
        oyuncu.moral_guncelle('W' if kazandi else ('D' if berabere else 'L'))

    def kazanani_belirle(self):
        o = self.oyuncu
        b = self.bilgisayar
        if o.skor != b.skor:
            return "oyuncu" if o.skor > b.skor else "bilgisayar"

        if o.toplam_galibiyet != b.toplam_galibiyet:
            return "oyuncu" if o.toplam_galibiyet > b.toplam_galibiyet else "bilgisayar"

        if o.galibiyet_serisi != b.galibiyet_serisi:
            return "oyuncu" if o.galibiyet_serisi > b.galibiyet_serisi else "bilgisayar"

        o_enerji = sum(k.enerji for k in o.kart_listesi)
        b_enerji = sum(k.enerji for k in b.kart_listesi)
        if o_enerji != b_enerji:
            return "oyuncu" if o_enerji > b_enerji else "bilgisayar"

        if o.ozel_yetenek_galibiyet != b.ozel_yetenek_galibiyet:
            return "oyuncu" if o.ozel_yetenek_galibiyet > b.ozel_yetenek_galibiyet else "bilgisayar"

        if o.toplam_beraberlik != b.toplam_beraberlik:
            return "oyuncu" if o.toplam_beraberlik < b.toplam_beraberlik else "bilgisayar"
        return "berabere"