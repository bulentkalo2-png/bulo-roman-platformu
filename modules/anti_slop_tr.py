# -*- coding: utf-8 -*-
"""
ANTI-SLOP TR — anti_slop_tr.py
Türkçe AI klişe tespiti + kelime yorgunluk tarayıcısı
İlham: NousResearch/autonovel ANTI-SLOP.md + ANTI-PATTERNS.md
"""

import re
from dataclasses import dataclass
from typing import List, Tuple


# ──────────────────────────────────────────────────────────────────────────────
# YASAK İFADE LİSTELERİ
# ──────────────────────────────────────────────────────────────────────────────

YASAK_KESINLIKLE = [
    # Doğrudan AI anlatım kalıpları
    "bu noktada", "öte yandan", "sonuç olarak", "özetlemek gerekirse",
    "bu bağlamda", "söz konusu", "bahsetmek gerekirse", "şunu belirtmek gerekir",
    "aslında", "gerçekte", "esasında", "nihayetinde", "netice itibarıyla",
    "bir anlamda", "bir bakıma", "bir nevi",
    # Duygu raporlama (telling)
    "hissetti ki", "düşündü ki", "fark etti ki", "anladı ki", "gördü ki",
    "içinde bir şey", "içini bir şey", "kalbinde bir",
    # Fiziksel klişe
    "kalbi hızlı attı", "nefesi kesildi", "gözleri doldu", "boğazı düğümlendi",
    "midesi bulandı", "elleri titredi", "dili tutuldu",
    "yüreği sıkıştı", "içi daraldı", "kanı dondu",
    # Hareket klişesi
    "derin bir nefes aldı", "yutkundu", "gözlerini kırptı",
    "omuzlarını silkti", "ellerini ovuşturdu",
    # Betimleme klişesi
    "kristal gibi mavi", "zeytin teni", "bal rengi saç",
    "şeytani güzellik", "melek yüzlü",
]

YASAK_ZAYIF = [
    # Dolgu ifadeler
    "tam da", "işte bu yüzden", "böylece", "dolayısıyla",
    "peki ya", "her neyse", "neyse", "artık",
    "sanki", "adeta", "neredeyse", "yaklaşık olarak",
    # Bildirme fiilleri
    "dedi ki", "söyledi ki", "düşündü",
]

AI_YAPI_KALIPLARI = [
    # Gereksiz bağlaç başlangıçları
    r"^(Ancak|Fakat|Lakin|Oysa|Bununla birlikte),",
    r"^(Dahası|Üstelik|Ayrıca|Bunun yanı sıra),",
    r"^(Sonuç olarak|Özetle|Kısacası|Nihayetinde),",
    # Soru-cevap kalıbı
    r"Peki (neden|nasıl|ne zaman)\?.*\.",
    # Açıklama listesi
    r"(İlk olarak|Birincisi|Öncelikle).*\.(.*)(İkinci olarak|İkincisi|Ardından)",
]

DUYGUSAL_TELLING_DESENLERI = [
    r"(çok |son derece |fazlasıyla )?(mutlu|üzgün|kızgın|korkmuş|şaşkın|heyecanlı)(ydi|ydı|du|dı|tu|tı)\b",
    r"\b(sevin|üzül|kork|kız|şaşır)(di|dı|du|dü|ti|tı|miş|muş|mış|müş)\b",
    r"(derin bir|büyük bir) (üzüntü|sevinç|korku|öfke|şaşkınlık) (hissetti|duydu|yaşadı)",
]


# ──────────────────────────────────────────────────────────────────────────────
# TARAMA FONKSİYONLARI
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class SlopBulgu:
    tur: str        # kesin | zayif | yapi | telling | yorgunluk
    ifade: str      # Tespit edilen ifade
    baglam: str     # Etrafındaki metin
    satir: int      # Satır numarası


def yasak_tara(metin: str) -> List[SlopBulgu]:
    """Metindeki tüm yasak ifadeleri tespit eder"""
    bulgular: List[SlopBulgu] = []
    satirlar = metin.split("\n")

    for i, satir in enumerate(satirlar, 1):
        satir_lower = satir.lower()

        for ifade in YASAK_KESINLIKLE:
            if ifade in satir_lower:
                bulgular.append(SlopBulgu(
                    tur="kesin",
                    ifade=ifade,
                    baglam=satir.strip()[:100],
                    satir=i,
                ))

        for ifade in YASAK_ZAYIF:
            if ifade in satir_lower:
                bulgular.append(SlopBulgu(
                    tur="zayif",
                    ifade=ifade,
                    baglam=satir.strip()[:100],
                    satir=i,
                ))

    # Yapı kalıpları (paragraf bazlı)
    for kalip in AI_YAPI_KALIPLARI:
        for m in re.finditer(kalip, metin, re.MULTILINE | re.IGNORECASE):
            bulgular.append(SlopBulgu(
                tur="yapi",
                ifade=m.group(0)[:60],
                baglam=metin[max(0, m.start()-20):m.end()+20],
                satir=metin[:m.start()].count("\n") + 1,
            ))

    # Duygusal telling
    for desen in DUYGUSAL_TELLING_DESENLERI:
        for m in re.finditer(desen, metin, re.IGNORECASE):
            bulgular.append(SlopBulgu(
                tur="telling",
                ifade=m.group(0),
                baglam=metin[max(0, m.start()-30):m.end()+30],
                satir=metin[:m.start()].count("\n") + 1,
            ))

    return bulgular


def kelime_yorgunlugu_tara(
    metin: str,
    esik_pencere: int = 500,
    esik_tekrar: int = 3,
) -> List[Tuple[str, int, List[int]]]:
    """
    Her 500 kelimede esik_tekrar+ kez geçen kelimeleri bulur.
    Döner: [(kelime, toplam_tekrar, [pencere_indexleri]), ...]
    """
    kelimeler = re.findall(r'\b[a-zA-ZçğıöşüÇĞİÖŞÜ]{5,}\b', metin.lower())
    pencere_sayisi = max(1, len(kelimeler) // esik_pencere)
    yorgun = []

    for i in range(pencere_sayisi):
        baslangic = i * esik_pencere
        bitis = baslangic + esik_pencere
        pencere = kelimeler[baslangic:bitis]
        sayim = {}
        for k in pencere:
            sayim[k] = sayim.get(k, 0) + 1
        for k, sayi in sayim.items():
            if sayi >= esik_tekrar:
                mevcut = next((x for x in yorgun if x[0] == k), None)
                if mevcut:
                    if i not in mevcut[2]:
                        mevcut[2].append(i)
                        yorgun[yorgun.index(mevcut)] = (k, mevcut[1] + sayi, mevcut[2])
                else:
                    yorgun.append((k, sayi, [i]))

    return sorted(yorgun, key=lambda x: x[1], reverse=True)[:20]


def cumleLong_tara(metin: str, esik: int = 60) -> List[Tuple[int, str]]:
    """Kelime sayısı eşiği aşan çok uzun cümleleri tespit eder"""
    cumleler = re.split(r'[.!?]\s+', metin)
    uzunlar = []
    for i, c in enumerate(cumleler, 1):
        kelimeler = len(c.split())
        if kelimeler > esik:
            uzunlar.append((kelimeler, c[:80] + "..."))
    return sorted(uzunlar, reverse=True)[:10]


def tam_slop_raporu(metin: str) -> dict:
    """Tam slop analizi — tüm bulgular tek sözlükte"""
    bulgular = yasak_tara(metin)
    yorgunluk = kelime_yorgunlugu_tara(metin)
    uzun_cumleler = cumleLong_tara(metin)

    kesin = [b for b in bulgular if b.tur == "kesin"]
    zayif = [b for b in bulgular if b.tur == "zayif"]
    yapi = [b for b in bulgular if b.tur == "yapi"]
    telling = [b for b in bulgular if b.tur == "telling"]

    skor = 100
    skor -= len(kesin) * 8
    skor -= len(zayif) * 3
    skor -= len(yapi) * 5
    skor -= len(telling) * 6
    skor -= len(yorgunluk) * 2
    skor = max(0, skor)

    return {
        "skor": skor,
        "kesin_ihlaller": kesin,
        "zayif_ihlaller": zayif,
        "yapi_ihlaller": yapi,
        "telling_ihlaller": telling,
        "yorgun_kelimeler": yorgunluk,
        "uzun_cumleler": uzun_cumleler,
        "toplam_sorun": len(bulgular),
        "ozet": _ozet_olustur(skor, len(kesin), len(telling), len(yorgunluk)),
    }


def _ozet_olustur(skor: int, kesin: int, telling: int, yorgunluk: int) -> str:
    if skor >= 85:
        return "✅ Metin temiz — tespit edilen slop minimal"
    elif skor >= 65:
        return f"⚠️ Orta düzey sorun: {kesin} kesin yasak, {telling} telling ifadesi"
    else:
        return f"🔴 Yüksek slop yoğunluğu: {kesin} kesin + {telling} telling + {yorgunluk} yorgun kelime"
