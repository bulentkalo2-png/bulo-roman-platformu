# -*- coding: utf-8 -*-
"""
ROMAN GELİŞTİRİCİ — roman_gelistirici.py
Tohum → Sinopsis → İncil → Taslak → Sıralı Bölüm Yazımı → Kitap

Pipeline:
  Aşama 1: Sinopsis Genişletme (premise → tam sayfalık sinopsis)
  Aşama 2: Roman İncili (dünya + karakterler + kurallar + gizem haritası)
  Aşama 3: Gerilim Eğrisi + Bölüm Taslağı (arc + 15-25 bölüm)
  Aşama 4: Sıralı Bölüm Yazımı (bağlam zinciri + canon kayıt)
  Aşama 5: Revizyon + Export
"""

import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional, Callable

# ──────────────────────────────────────────────────────────────────────────────
# SİNOPSİS GENİŞLETİCİ
# ──────────────────────────────────────────────────────────────────────────────

def sinopsis_genislet(
    tohum: dict,
    api_call_fn: Callable,
    roman_profili: str = "genel",
    anayasa: str = "",
) -> dict:
    """
    Roman tohumundan tam sinopsis üretir.
    Döner: {sinopsis, merkezi_catisma, cozumsuz_son, tema}
    """
    premise     = tohum.get("premise", "")
    world       = tohum.get("world_seed", "")
    karakterler = tohum.get("characters_seed", "")
    mystery     = tohum.get("mystery", "")
    tur         = tohum.get("kombinasyon", {}).get("tur", "")
    donem       = tohum.get("kombinasyon", {}).get("donem", "")

    sistem = f"""{anayasa}

Sen güçlü bir roman sinopsisi yazarısın. Türkçe yaz.
Profil: {roman_profili.upper()} | Tür: {tur} | Dönem: {donem}"""

    kullanici = f"""Aşağıdaki roman tohumunu tam bir sinopsise dönüştür.

PREMISE: {premise}
DÜNYA: {world}
KARAKTERLER: {karakterler}
SIR: {mystery}

Şunu üret — formatı AYNEN koru:

<SİNOPSİS>
[350-500 kelime. Romanın tamamını anlat — başlangıç, gelişme, doruk, son.
Okuyucuya heyecan ver ama tüm gizemi verme. Canlı ve çekici dil.]
</SİNOPSİS>

<MERKEZI_CATISMA>
[Romanın tek cümlelik merkezi çatışması: "X, Y yüzünden Z'yi yapmak zorundadır."]
</MERKEZI_CATISMA>

<TEMA>
[Ana tema + 2 yan tema — her biri tek cümle]
</TEMA>

<COZUMSUZ_SON>
[Okuyucuyu takip eden bir son için kapı aralık bırakacak unsur]
</COZUMSUZ_SON>

<BASLANGIC_SAHNESI>
[Romanın ilk sahnesi için somut fikir — mekan, an, karakter durumu]
</BASLANGIC_SAHNESI>"""

    ham, in_tok, out_tok = api_call_fn(sistem, kullanici, 3000)

    def blok(tag):
        m = re.search(rf"<{tag}>(.*?)</{tag}>", ham, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else ""

    return {
        "ham": ham,
        "sinopsis": blok("SİNOPSİS") or blok("SINOPSIS"),
        "merkezi_catisma": blok("MERKEZI_CATISMA"),
        "tema": blok("TEMA"),
        "cozumsuz_son": blok("COZUMSUZ_SON"),
        "baslangic_sahnesi": blok("BASLANGIC_SAHNESI"),
        "token": {"in": in_tok, "out": out_tok},
    }


# ──────────────────────────────────────────────────────────────────────────────
# ROMAN İNCİLİ GENERATÖRü
# ──────────────────────────────────────────────────────────────────────────────

def roman_incili_uret(
    tohum: dict,
    sinopsis: dict,
    api_call_fn: Callable,
    roman_profili: str = "genel",
    anayasa: str = "",
) -> dict:
    """
    Tam roman incili üretir: dünya kuralları + karakter profilleri + gizem haritası.
    """
    sistem = f"""{anayasa}

Sen bir roman dünyası ve karakter yaratıcısısın. Türkçe yaz.
Profil: {roman_profili.upper()}"""

    kullanici = f"""Bu roman tohumu ve sinopsisi için kapsamlı roman incili oluştur.

SİNOPSİS: {sinopsis.get('sinopsis','')[:600]}
KARAKTERLER TOHUMU: {tohum.get('characters_seed','')[:400]}
DÜNYA TOHUMU: {tohum.get('world_seed','')[:400]}
MERKEZİ ÇATIŞMA: {sinopsis.get('merkezi_catisma','')}

Üret — bu formatı AYNEN koru:

<DÜNYA_KURALLARI>
Fizik/Büyü/Teknoloji: [Bu dünyada nasıl çalışıyor?]
Güç Yapısı: [Kim kimi yönetiyor?]
Gizli Gerçek: [Okuyucu ilerledikçe anlayacağı dünya sırrı]
Mekanlar: [3-4 kritik mekan + atmosfer notları]
Dönem Dili: [Bu dönemde insanlar nasıl konuşur, neye dikkat eder?]
</DÜNYA_KURALLARI>

<KARAKTER_PROFILLERI>
[Her karakter için:]
AD: [İsim]
ROL: [Protagonist/Antagonist/Katalizör/...]
CEKIRDEK: [En derin korkusu veya arzusu — tek cümle]
MASKE: [Dünyaya ne gösteriyor?]
GIZLI_SIR: [Kimsenin bilmediği şey]
SES_TINI: [Nasıl konuşur? Karakteristik söylem kalıbı]
ARK: [Romanın başında → sonunda nasıl değişecek?]
---
</KARAKTER_PROFILLERI>

<GIZEM_HARITASI>
Merkezi Sır: [Romanın kalbi]
İpucu 1 (erken): [İlk üç bölümde gömülecek ipucu]
İpucu 2 (orta): [Ortada okuyucunun şüpheleneceği ama anlayamayacağı]
İpucu 3 (geç): [Son dörtte birde anlamaya başlayacağı]
Yanıltıcı İz: [Okuyucuyu yanlış yönlendirecek bir unsur]
</GIZEM_HARITASI>

<ROMAN_SESI>
Anlatıcı: [1. tekil / 3. tekil / güvenilmez / vb.]
Ton: [Tek kelime veya kısa ifade]
Cümle Ritmi: [Bu roman için ideal cümle yapısı]
Kaçınılacaklar: [Bu romana özgü yasaklar]
</ROMAN_SESI>"""

    ham, in_tok, out_tok = api_call_fn(sistem, kullanici, 4000)

    def blok(tag):
        m = re.search(rf"<{tag}>(.*?)</{tag}>", ham, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else ""

    return {
        "ham": ham,
        "dunya_kurallari": blok("DÜNYA_KURALLARI") or blok("DUNYA_KURALLARI"),
        "karakter_profilleri": blok("KARAKTER_PROFILLERI"),
        "gizem_haritasi": blok("GIZEM_HARITASI"),
        "roman_sesi": blok("ROMAN_SESI"),
        "token": {"in": in_tok, "out": out_tok},
    }

# ──────────────────────────────────────────────────────────────────────────────
# GERİLİM EĞRİSİ + BÖLÜM TASLAĞI
# ──────────────────────────────────────────────────────────────────────────────

GERILIM_ARKI = {
    "klasik_3_perde": {
        "isim": "Klasik 3 Perde",
        "dagılım": [25, 50, 25],
        "acıklama": "Kurulum → Gelişme/Çatışma → Çözüm",
    },
    "heros_journey": {
        "isim": "Kahraman Yolculuğu",
        "dagılım": [15, 65, 20],
        "acıklama": "Çağrı → Dönüşüm → Dönüş",
    },
    "gerilim_spiral": {
        "isim": "Gerilim Spirali",
        "dagılım": [20, 60, 20],
        "acıklama": "Her bölüm bir öncekinden daha karanlık — dorukta patlama",
    },
    "non_linear": {
        "isim": "Doğrusal Olmayan",
        "dagılım": [33, 34, 33],
        "acıklama": "Zaman atlamaları, paralel anlatılar — Simyager için ideal",
    },
    "psikolojik_cokus": {
        "isim": "Psikolojik Çöküş",
        "dagılım": [20, 55, 25],
        "acıklama": "Gerçeklik yavaş aşınır — Siliniş için ideal",
    },
}


def gerilim_egrisi_ve_taslak_uret(
    sinopsis: dict,
    incil: dict,
    api_call_fn: Callable,
    roman_profili: str = "genel",
    bolum_sayisi: int = 20,
    ark_tipi: str = "klasik_3_perde",
    anayasa: str = "",
) -> dict:
    """
    Gerilim eğrisi ve bölüm bölüm taslak üretir.
    """
    ark = GERILIM_ARKI.get(ark_tipi, GERILIM_ARKI["klasik_3_perde"])

    sistem = f"""{anayasa}

Sen bir roman yapı uzmanısın. Güçlü, sürprizli, okuyucuyu bırakan bölüm taslakları yaratırsın.
Türkçe yaz. Profil: {roman_profili.upper()} | Ark: {ark['isim']}"""

    kullanici = f"""Bu roman için {bolum_sayisi} bölümlük taslak üret.

SİNOPSİS: {sinopsis.get('sinopsis','')[:500]}
MERKEZİ ÇATIŞMA: {sinopsis.get('merkezi_catisma','')}
TEMA: {sinopsis.get('tema','')}
GİZEM HARİTASI: {incil.get('gizem_haritasi','')[:300]}
ARK TİPİ: {ark['isim']} — {ark['acıklama']}

Her bölüm için şu formatı kullan — toplam {bolum_sayisi} bölüm:

BÖLÜM 1: [Başlık]
Amaç: [Bu bölüm romanın yapısına ne katar? — tek cümle]
Sahne: [Nerede, ne zaman, hangi karakterlerle]
Kilit Olay: [Bu bölümün tek en önemli olayı]
Gerilim Seviyesi: [1-10]
Bölüm Kancası: [Son cümle hissi — okuyucu neden sayfayı çevirecek?]
---

[Devam et tüm bölümler için]

ÖNEMLİ: Gerilim seviyeleri {ark['isim']} arkına uygun olmalı.
İlk bölümün gerilimi düşük, orta bölümlerde yükseliyor, dorukta patlıyor."""

    ham, in_tok, out_tok = api_call_fn(sistem, kullanici, 5000)

    # Bölümleri parse et
    bolumler = _taslak_parse(ham, bolum_sayisi)

    return {
        "ham": ham,
        "bolumler": bolumler,
        "bolum_sayisi": len(bolumler),
        "ark_tipi": ark_tipi,
        "ark_isim": ark["isim"],
        "token": {"in": in_tok, "out": out_tok},
    }


def _taslak_parse(metin: str, beklenen: int) -> list:
    """Bölüm taslağını liste olarak ayıklar"""
    bolumler = []

    # Bölüm başlıklarını bul
    parcalar = re.split(r'BÖLÜM\s+(\d+)\s*:', metin, flags=re.IGNORECASE)

    i = 1
    while i < len(parcalar) - 1:
        try:
            no = int(parcalar[i])
            icerik = parcalar[i + 1].strip() if i + 1 < len(parcalar) else ""

            # Başlığı ayıkla
            baslik_match = re.match(r'^([^\n]+)', icerik)
            baslik = baslik_match.group(1).strip() if baslik_match else f"Bölüm {no}"

            # Gerilim seviyesi
            gerilim_match = re.search(r'Gerilim Seviyesi:\s*(\d+)', icerik, re.IGNORECASE)
            gerilim = int(gerilim_match.group(1)) if gerilim_match else 5

            # Kilit olay
            kilit_match = re.search(r'Kilit Olay:\s*([^\n]+)', icerik, re.IGNORECASE)
            kilit = kilit_match.group(1).strip() if kilit_match else ""

            # Kanca
            kanca_match = re.search(r'Bölüm Kancası:\s*([^\n]+)', icerik, re.IGNORECASE)
            kanca = kanca_match.group(1).strip() if kanca_match else ""

            bolumler.append({
                "no": no,
                "baslik": baslik[:80],
                "icerik_ham": icerik[:600],
                "gerilim": gerilim,
                "kilit_olay": kilit,
                "kanca": kanca,
                "yazildi": False,
                "kelime_sayisi": 0,
            })
        except Exception:
            pass
        i += 2

    return bolumler[:beklenen]


# ──────────────────────────────────────────────────────────────────────────────
# BÖLÜM YAZICI — Sıralı Zincir Yazımı
# ──────────────────────────────────────────────────────────────────────────────

def bolum_yaz(
    bolum_no: int,
    bolum_taslak: dict,
    onceki_ozetler: list,
    incil: dict,
    sinopsis: dict,
    api_call_fn: Callable,
    roman_profili: str = "genel",
    anayasa: str = "",
    hedef_kelime: int = 1500,
) -> dict:
    """
    Tek bölüm yazar. Önceki bölümlerin özetleri bağlam olarak enjekte edilir.
    """
    # Önceki bağlamı hazırla
    if onceki_ozetler:
        son_3 = onceki_ozetler[-3:]
        baglamsal = "ÖNCEKI BÖLÜM ÖZETLERİ:\n" + "\n".join(
            [f"• §{i+max(1,bolum_no-len(son_3))}: {oz}" for i, oz in enumerate(son_3)]
        )
    else:
        baglamsal = "Bu romanın ilk bölümü."

    # Karakter sesi enjeksiyonu
    karakter_profil = incil.get("karakter_profilleri", "")[:600]

    sistem = f"""{anayasa}

Sen Bulo'nun Gölge Yazarısın. Bu bölümü Bulo'nun sesiyle yaz.
Profil: {roman_profili.upper()}

ROMAN SESİ:
{incil.get('roman_sesi', '')}

KARAKTER PROFİLLERİ (ses tutarlılığı için):
{karakter_profil}

GİZEM HARİTASI:
{incil.get('gizem_haritasi', '')[:300]}"""

    kullanici = f"""{baglamsal}

BÖLÜM {bolum_no}: {bolum_taslak.get('baslik', '')}

BÖLÜM TASLAĞINDAN:
{bolum_taslak.get('icerik_ham', '')[:400]}

KİLİT OLAY: {bolum_taslak.get('kilit_olay', '')}
BÖLÜM KANCASI (kapanış hissi): {bolum_taslak.get('kanca', '')}
GERİLİM HEDEFİ: {bolum_taslak.get('gerilim', 5)}/10

Bu bölümü tam olarak yaz. Minimum {hedef_kelime} kelime.
• Sahne bazında ilerle — asla özetleme
• En az 3 duyusal katman
• Cümle ritmi: kısa/sert ve uzun/lirik dönüşümü
• Diyalog karakteri inşa etsin, bilgi vermesin
• Bölümü kancayla bitir

<BÖLÜM_METNİ>
[Tam bölüm metni buraya]
</BÖLÜM_METNİ>

<YAZAR_NOTU>
[Aldığın anlatı kararları — kısa, 2-3 cümle]
</YAZAR_NOTU>

<BÖLÜM_ÖZETİ>
[Sonraki bölüm için 1-2 cümlelik bağlam özeti]
</BÖLÜM_ÖZETİ>"""

    ham, in_tok, out_tok = api_call_fn(sistem, kullanici, max(3000, hedef_kelime * 2))

    def blok(tag):
        # Türkçe ve ASCII versiyonlarını dene
        for t in [tag, tag.replace("İ","I").replace("Ö","O").replace("Ü","U")]:
            m = re.search(rf"<{t}>(.*?)</{t}>", ham, re.DOTALL | re.IGNORECASE)
            if m:
                return m.group(1).strip()
        return ""

    metin   = blok("BÖLÜM_METNİ") or blok("BOLUM_METNI") or ham
    ozet    = blok("BÖLÜM_ÖZETİ") or blok("BOLUM_OZETI")
    notlar  = blok("YAZAR_NOTU")

    # Kelime sayısı
    kelime_sayisi = len(metin.split())

    return {
        "bolum_no":     bolum_no,
        "baslik":       bolum_taslak.get("baslik", f"Bölüm {bolum_no}"),
        "metin":        metin,
        "ozet":         ozet,
        "notlar":       notlar,
        "kelime_sayisi": kelime_sayisi,
        "token":        {"in": in_tok, "out": out_tok},
        "tarih":        datetime.now().isoformat(),
    }


# ──────────────────────────────────────────────────────────────────────────────
# PROJE YÖNETİCİSİ — State & Disk
# ──────────────────────────────────────────────────────────────────────────────

def proje_kaydet(proje_yolu: Path, proje: dict):
    """Roman geliştirme projesini JSON olarak saklar"""
    proje_yolu.parent.mkdir(parents=True, exist_ok=True)
    with open(proje_yolu, "w", encoding="utf-8") as f:
        json.dump(proje, f, ensure_ascii=False, indent=2)


def proje_yukle(proje_yolu: Path) -> dict:
    """Kayıtlı projeyi yükler"""
    if not proje_yolu.exists():
        return {}
    try:
        with open(proje_yolu, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def bolum_dosyasi_yaz(bolumler_klasor: Path, bolum: dict):
    """Yazılan bölümü .txt dosyasına kaydeder"""
    bolumler_klasor.mkdir(parents=True, exist_ok=True)
    dosya_adi = f"B{bolum['bolum_no']:02d}_{bolum['baslik'][:30].replace(' ', '_')}.txt"
    yol = bolumler_klasor / dosya_adi
    icerik = (
        f"BÖLÜM {bolum['bolum_no']}: {bolum['baslik']}\n"
        f"Tarih: {bolum.get('tarih','')[:10]} | "
        f"Kelime: {bolum['kelime_sayisi']}\n"
        f"{'═'*60}\n\n"
        f"{bolum['metin']}"
    )
    yol.write_text(icerik, encoding="utf-8")
    return yol


def roman_birleştir(bolumler_klasor: Path, roman_adi: str = "roman") -> Path:
    """Tüm bölümleri tek dosyada birleştirir"""
    dosyalar = sorted(bolumler_klasor.glob("B*.txt"))
    if not dosyalar:
        return None
    parcalar = [f.read_text(encoding="utf-8") for f in dosyalar]
    tam_metin = "\n\n\n".join(parcalar)
    cikti = bolumler_klasor.parent / f"{roman_adi}_tam.txt"
    cikti.write_text(tam_metin, encoding="utf-8")
    return cikti


def kelime_sayisi_hesapla(bolumler_klasor: Path) -> int:
    """Tüm yazılmış bölümlerin toplam kelime sayısını döner"""
    if not bolumler_klasor.exists():
        return 0
    toplam = 0
    for f in bolumler_klasor.glob("B*.txt"):
        try:
            metin = f.read_text(encoding="utf-8")
            # Başlık satırlarını atla
            satirlar = metin.split("\n")[3:]
            toplam += len(" ".join(satirlar).split())
        except Exception:
            pass
    return toplam
