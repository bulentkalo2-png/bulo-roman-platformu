# -*- coding: utf-8 -*-
"""
LEAK DETECTOR — leak_detector.py
Karakter bilgi sınırı kontrolü — inkos/autonovel ilhamı
"Bir karakter yalnızca bizzat gördüğü şeyleri bilir."
"""

import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class LeakBulgu:
    """Tespit edilen bilgi sızıntısı"""
    karakter: str           # Hangi karakter
    bilgi: str              # Ne biliyor/söylüyor
    sorun: str              # Neden bilemez
    satir: int = 0
    ciddiyet: int = 3       # 1=hafif 5=kritik
    onerim: str = ""        # Düzeltme önerisi


@dataclass
class KarakterBilgi:
    """Bir karakterin sahip olduğu bilgi kaydı"""
    ad: str
    bilinen_gercekler: List[str] = field(default_factory=list)
    bulundugu_sahneler: List[int] = field(default_factory=list)
    gizli_kimlik: bool = False   # Siliniş için: gerçek kimliği gizli


# ──────────────────────────────────────────────────────────────────────────────
# BİLGİ SIZINTISI KONTROL KURALLARI
# ──────────────────────────────────────────────────────────────────────────────

# Bilgi sızıntısına işaret eden fiil/ifade kalıpları
SIZINTI_KALIPLARI = [
    # Önceden bilme
    r"\b(biliyordu|bilmekteydi|öğrenmişti|keşfetmişti)\b",
    # Kehanet/öngörü (güvenilmez anlatıcı dışında)
    r"\b(anlayacaktı|görecekti|fark edecekti)\b",
    # Açıklama kalıpları (karakter okuyucuya açıklıyor)
    r"\b(çünkü biliyordu ki|zira daha önce|aslında öğrenmişti ki)\b",
]

# Zaman çelişkisi kalıpları (Simyager dual-timeline için)
ZAMAN_CELISKISI = {
    "1890s": [
        r"\b(telefon|internet|bilgisayar|uçak|radyo|televizyon)\b",
        r"\b(DNA|gen|nöron|kuantum|atom bombası)\b",
        r"\b(Nazi|Sovyet|NATO|BM|AB)\b",
    ],
    "2020s": [
        r"\b(telgraf|at arabası|buharlı)\b",
        r"\b(Osmanlı padişahı|sultan fermanı)\b",
    ],
}


# ──────────────────────────────────────────────────────────────────────────────
# ANA LEAK DETECTION FONKSİYONLARI
# ──────────────────────────────────────────────────────────────────────────────

def zaman_dilimi_tara(metin: str, zaman_dilimi: str) -> List[LeakBulgu]:
    """Metinde dönemine uymayan anachronism ifadelerini tespit eder"""
    bulgular: List[LeakBulgu] = []
    kaliplar = ZAMAN_CELISKISI.get(zaman_dilimi, [])
    satirlar = metin.split("\n")

    for i, satir in enumerate(satirlar, 1):
        for kalip in kaliplar:
            eslesme = re.search(kalip, satir, re.IGNORECASE)
            if eslesme:
                bulgular.append(LeakBulgu(
                    karakter="[MEKAN/DÖNEM]",
                    bilgi=eslesme.group(0),
                    sorun=f"'{eslesme.group(0)}' ifadesi {zaman_dilimi} dönemine ait değil",
                    satir=i,
                    ciddiyet=4,
                    onerim=f"Bu kavram {zaman_dilimi} döneminde henüz mevcut değil — döneme uygun alternatif kullan",
                ))
    return bulgular


def karakter_bilgi_tara(
    metin: str,
    karakter_ad: str,
    bilmedigi_gercekler: List[str],
) -> List[LeakBulgu]:
    """
    Bir karakterin bilmemesi gereken gerçekleri metinde kullanıp kullanmadığını kontrol eder.
    bilmedigi_gercekler: Canon DB'den gelen, bu karakterin henüz bilmediği gerçekler listesi
    """
    bulgular: List[LeakBulgu] = []
    metin_lower = metin.lower()

    for gercek in bilmedigi_gercekler:
        # Gerçeğin anahtar kelimelerini çıkar
        anahtar_kelimeler = [k for k in gercek.lower().split() if len(k) > 4]
        eslesen = [k for k in anahtar_kelimeler if k in metin_lower]

        if len(eslesen) >= 2:  # En az 2 anahtar kelime eşleşiyorsa sızıntı şüphesi
            bulgular.append(LeakBulgu(
                karakter=karakter_ad,
                bilgi=", ".join(eslesen),
                sorun=f"{karakter_ad} bu noktada şunu bilmiyor olmalı: {gercek[:80]}",
                ciddiyet=3,
                onerim=f"Bu bilgiyi {karakter_ad}'ın sonraki bir sahneye kadar öğrenmemesini sağla",
            ))

    return bulgular


def silinis_anlatici_tara(metin: str) -> List[LeakBulgu]:
    """
    Siliniş romanı için özel: güvenilmez anlatıcı tutarlılığını kontrol eder.
    Anlatıcı kendi yarattığı versiyondan sapıyor mu?
    """
    bulgular: List[LeakBulgu] = []
    satirlar = metin.split("\n")

    # Gerçeklik iddiası kalıpları — Siliniş'te bunlar şüpheli
    kesin_ifadeler = [
        r"\b(kesinlikle|mutlaka|hiç şüphesiz|tartışmasız|gerçekte)\b",
        r"\b(hatırlıyorum ki|tam olarak|tam hatırlıyorum)\b",
        r"\bgerçek (şu|şudur|buydu)\b",
    ]

    for i, satir in enumerate(satirlar, 1):
        for kalip in kesin_ifadeler:
            m = re.search(kalip, satir, re.IGNORECASE)
            if m:
                bulgular.append(LeakBulgu(
                    karakter="[ANLATICI]",
                    bilgi=m.group(0),
                    sorun="Güvenilmez anlatıcı kesin ifade kullanıyor — bu okuyucu için ipucu olabilir",
                    satir=i,
                    ciddiyet=2,
                    onerim="Daha muğlak bir ifade kullan ya da kasıtlı bir ipucu bırakıyorsan koru",
                ))

    return bulgular


def tam_leak_raporu(
    metin: str,
    roman_profili: str = "simyager",
    zaman_dilimi: str = "",
    karakter_bilgileri: Optional[List[KarakterBilgi]] = None,
) -> dict:
    """
    Tüm leak detection taramalarını çalıştırır ve özet rapor döner.
    canon_db ile entegrasyon: karakter_bilgileri = canon_db.karakterleri_getir(roman)
    """
    tum_bulgular: List[LeakBulgu] = []

    # 1. Zaman dilimi anachronism taraması
    if zaman_dilimi:
        tum_bulgular.extend(zaman_dilimi_tara(metin, zaman_dilimi))

    # 2. Karakter bilgi sızıntısı
    if karakter_bilgileri:
        for karakter in karakter_bilgileri:
            # Canon DB'den gelen bilgiler: karakter.bilmedigi → henüz bilmemesi gerekenler
            # Bu örnek için bilinen gerçeklerin DİĞER karakterlerin sahne öncesi bilgileri
            # ile karşılaştırması yapılabilir — basit heuristic:
            tum_bulgular.extend(karakter_bilgi_tara(
                metin=metin,
                karakter_ad=karakter.ad,
                bilmedigi_gercekler=[],  # Canon DB entegrasyonu app.py'den gelecek
            ))

    # 3. Siliniş özel taraması
    if "silinis" in roman_profili.lower() or "siliniş" in roman_profili.lower():
        tum_bulgular.extend(silinis_anlatici_tara(metin))

    # Özet istatistikler
    kritik = [b for b in tum_bulgular if b.ciddiyet >= 4]
    orta   = [b for b in tum_bulgular if b.ciddiyet == 3]
    hafif  = [b for b in tum_bulgular if b.ciddiyet <= 2]

    return {
        "toplam": len(tum_bulgular),
        "kritik": kritik,
        "orta": orta,
        "hafif": hafif,
        "tum_bulgular": tum_bulgular,
        "temiz": len(tum_bulgular) == 0,
        "ozet": _leak_ozet(len(kritik), len(orta), len(hafif)),
    }


def _leak_ozet(kritik: int, orta: int, hafif: int) -> str:
    if kritik == 0 and orta == 0 and hafif == 0:
        return "✅ Bilgi sızıntısı tespit edilmedi"
    elif kritik > 0:
        return f"🔴 {kritik} kritik bilgi sızıntısı — düzeltme gerekiyor"
    elif orta > 0:
        return f"⚠️ {orta} olası bilgi sızıntısı — gözden geçir"
    else:
        return f"💡 {hafif} hafif uyarı — isteğe bağlı"
