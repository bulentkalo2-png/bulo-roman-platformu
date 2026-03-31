# -*- coding: utf-8 -*-
"""
BELGE MOTORU — document_engine.py
PDF/TXT yükleme, akıllı bölüm tespiti, chunk yönetimi
"""

import re
import os
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
from pathlib import Path

# ─── Veri Yapıları ─────────────────────────────────────────────────────────

@dataclass
class Bolum:
    """Tespit edilen tek bir bölüm/bab/kısım"""
    index: int
    baslik: str                    # Tespit edilen başlık (yoksa "Bölüm N")
    baslangic_satir: int
    bitis_satir: int
    metin: str                     # Ham bölüm metni
    kelime_sayisi: int = 0
    karakter_sayisi: int = 0
    islem_durumu: str = "bekliyor" # bekliyor | isleniyor | tamamlandi | hata
    analiz_sonucu: dict = field(default_factory=dict)
    ozet: str = ""                 # Sonraki bölüme taşınacak bağlam özeti

    def __post_init__(self):
        self.kelime_sayisi = len(self.metin.split())
        self.karakter_sayisi = len(self.metin)


@dataclass
class Belge:
    """Yüklenen tüm belge"""
    dosya_yolu: str
    dosya_adi: str
    tam_metin: str
    bolumler: List[Bolum] = field(default_factory=list)
    toplam_kelime: int = 0
    toplam_karakter: int = 0
    tespit_yontemi: str = ""

    def __post_init__(self):
        self.toplam_kelime = len(self.tam_metin.split())
        self.toplam_karakter = len(self.tam_metin)


# ─── Bölüm Tespit Desenleri ────────────────────────────────────────────────

# Türkçe ve İngilizce bölüm başlıklarını kapsayan regex havuzu
BOLUM_DESENLERI = [
    # Türkçe sayısal bölümler
    r'^(?:BÖLÜM|Bölüm|bölüm)\s+\d+[\s:.\-–—]*.*$',
    r'^(?:BAB|Bab|bab)\s+\d+[\s:.\-–—]*.*$',
    r'^(?:KISIM|Kısım|kısım)\s+\d+[\s:.\-–—]*.*$',
    r'^(?:BÖLÜM|Bölüm)\s+[IVXLCDMivxlcdm]+[\s:.\-–—]*.*$',

    # Türkçe yazıyla bölüm
    r'^(?:BİRİNCİ|İKİNCİ|ÜÇÜNCÜ|DÖRDÜNCÜ|BEŞİNCİ|ALTINCI|YEDİNCİ|SEKİZİNCİ|DOKUZUNCU|ONUNCU)\s+(?:BÖLÜM|BAB|KISIM).*$',
    r'^(?:Birinci|İkinci|Üçüncü|Dördüncü|Beşinci|Altıncı|Yedinci|Sekizinci|Dokuzuncu|Onuncu)\s+(?:[Bb]ölüm|[Bb]ab|[Kk]ısım).*$',

    # İngilizce
    r'^(?:CHAPTER|Chapter)\s+\d+[\s:.\-–—]*.*$',
    r'^(?:CHAPTER|Chapter)\s+[IVXLCDMivxlcdm]+[\s:.\-–—]*.*$',
    r'^(?:PART|Part)\s+\d+[\s:.\-–—]*.*$',
    r'^(?:SECTION|Section)\s+\d+[\s:.\-–—]*.*$',

    # Saf rakam bölümleri (1. veya 1 gibi)
    r'^\s*\d{1,3}\s*[.:]\s*\n',
    r'^\s*\d{1,3}\s*$',

    # Roma rakamı
    r'^\s*[IVXLCDMivxlcdm]{1,6}\s*[.:\-]?\s*$',

    # Yıldız/tire ile bölme (sahne geçişi)
    r'^\s*[*\-—]{3,}\s*$',
    r'^\s*\*\s*\*\s*\*\s*$',

    # Büyük harf kısa başlıklar (3-40 karakter, tek satır)
    r'^[A-ZÇĞİÖŞÜ][A-ZÇĞİÖŞÜ\s]{2,38}$',
]

DERLENMIS_DESENLER = [re.compile(p, re.MULTILINE | re.UNICODE) for p in BOLUM_DESENLERI]


# ─── PDF Okuyucu ───────────────────────────────────────────────────────────

def pdf_oku(dosya_yolu: str) -> str:
    """pdfplumber ile PDF'den metin çıkar"""
    try:
        import pdfplumber
        metin_parcalari = []
        with pdfplumber.open(dosya_yolu) as pdf:
            for sayfa in pdf.pages:
                sayfa_metni = sayfa.extract_text()
                if sayfa_metni:
                    metin_parcalari.append(sayfa_metni)
        return "\n".join(metin_parcalari)
    except ImportError:
        raise ImportError("pdfplumber yüklü değil: pip install pdfplumber")
    except Exception as e:
        raise Exception(f"PDF okunamadı: {e}")


def txt_oku(dosya_yolu: str) -> str:
    """TXT/MD dosyası oku, encoding algıla"""
    encodings = ["utf-8", "utf-8-sig", "cp1254", "latin-1", "iso-8859-9"]
    for enc in encodings:
        try:
            with open(dosya_yolu, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise Exception("Dosya encoding'i tespit edilemedi.")


# ─── Akıllı Bölüm Tespiti ─────────────────────────────────────────────────

def _satir_bolum_mu(satir: str, sonraki_satir: str = "") -> Tuple[bool, str]:
    """Tek satırın bölüm başlığı olup olmadığını değerlendir. (bool, başlık) döner"""
    temiz = satir.strip()
    if not temiz or len(temiz) > 120:
        return False, ""

    for desen in DERLENMIS_DESENLER:
        if desen.match(temiz):
            # Yıldız/tire ayırıcıları başlıksız bölüm
            if re.match(r'^[*\-—]{3,}$', temiz) or re.match(r'^\*\s*\*\s*\*$', temiz):
                return True, "— ○ —"
            return True, temiz

    # Büyük harf kısa satır + sonraki satır boşsa muhtemelen başlık
    if (temiz.isupper() and 3 <= len(temiz) <= 60 and
            not any(c in temiz for c in '.?!,;') and
            (not sonraki_satir.strip() or len(sonraki_satir.strip()) > 30)):
        return True, temiz

    return False, ""


def bolum_tespit_et(tam_metin: str, min_bolum_kelime: int = 50) -> List[Bolum]:
    """
    Metni akıllıca bölümlere ayır.
    Önce pattern matching, bulamazsa token-tabanlı fallback.
    """
    satirlar = tam_metin.split('\n')
    bolum_baslangic_satirlari: List[Tuple[int, str]] = []  # (satir_no, baslik)

    for i, satir in enumerate(satirlar):
        sonraki = satirlar[i + 1] if i + 1 < len(satirlar) else ""
        tespit, baslik = _satir_bolum_mu(satir, sonraki)
        if tespit:
            # Önceki bölümden çok yakınsa birleştir (sahne geçişleri için buffer)
            if bolum_baslangic_satirlari and (i - bolum_baslangic_satirlari[-1][0]) < 15:
                continue
            bolum_baslangic_satirlari.append((i, baslik))

    # Eğer hiç bölüm bulunamadıysa → token tabanlı böl
    if len(bolum_baslangic_satirlari) < 2:
        return _token_bazli_bol(tam_metin, hedef_kelime=800)

    # Bölümleri oluştur
    bolumler = []
    for idx, (satir_no, baslik) in enumerate(bolum_baslangic_satirlari):
        bitis = (bolum_baslangic_satirlari[idx + 1][0] - 1
                 if idx + 1 < len(bolum_baslangic_satirlari)
                 else len(satirlar) - 1)

        bolum_metni = "\n".join(satirlar[satir_no + 1: bitis + 1]).strip()

        # Çok kısa bölümleri atla (başlık sayfaları vs.)
        if len(bolum_metni.split()) < min_bolum_kelime:
            continue

        b = Bolum(
            index=len(bolumler),
            baslik=baslik if baslik != "— ○ —" else f"Sahne {len(bolumler) + 1}",
            baslangic_satir=satir_no,
            bitis_satir=bitis,
            metin=bolum_metni
        )
        bolumler.append(b)

    # Yine boş çıktıysa fallback
    if not bolumler:
        return _token_bazli_bol(tam_metin)

    return bolumler


def _token_bazli_bol(metin: str, hedef_kelime: int = 800) -> List[Bolum]:
    """
    Bölüm başlığı bulunamazsa paragraf sınırlarına göre böl.
    Ortalama hedef_kelime büyüklüğünde parçalar oluşturur.
    """
    paragraflar = re.split(r'\n\s*\n', metin)
    bolumler = []
    mevcut_parca: List[str] = []
    mevcut_kelime = 0

    for paragraf in paragraflar:
        paragraf = paragraf.strip()
        if not paragraf:
            continue
        p_kelime = len(paragraf.split())
        mevcut_parca.append(paragraf)
        mevcut_kelime += p_kelime

        if mevcut_kelime >= hedef_kelime:
            metin_parca = "\n\n".join(mevcut_parca)
            b = Bolum(
                index=len(bolumler),
                baslik=f"Parça {len(bolumler) + 1}",
                baslangic_satir=0,
                bitis_satir=0,
                metin=metin_parca
            )
            bolumler.append(b)
            mevcut_parca = []
            mevcut_kelime = 0

    # Kalan paragrafları son bölüme ekle
    if mevcut_parca:
        metin_parca = "\n\n".join(mevcut_parca)
        if bolumler and mevcut_kelime < hedef_kelime // 2:
            # Çok kısa kalan → öncekiyle birleştir
            bolumler[-1].metin += "\n\n" + metin_parca
            bolumler[-1].kelime_sayisi = len(bolumler[-1].metin.split())
        else:
            b = Bolum(
                index=len(bolumler),
                baslik=f"Parça {len(bolumler) + 1}",
                baslangic_satir=0,
                bitis_satir=0,
                metin=metin_parca
            )
            bolumler.append(b)

    return bolumler


# ─── Ana Belge Yükleyici ───────────────────────────────────────────────────

def belge_yukle(dosya_yolu: str) -> Belge:
    """Dosyayı yükle, bölümlere ayır, Belge nesnesi döndür"""
    uzanti = Path(dosya_yolu).suffix.lower()
    dosya_adi = Path(dosya_yolu).name

    if uzanti == ".pdf":
        tam_metin = pdf_oku(dosya_yolu)
        yontem = "PDF → pdfplumber"
    elif uzanti in (".txt", ".md"):
        tam_metin = txt_oku(dosya_yolu)
        yontem = "TXT/MD → düz metin"
    else:
        raise ValueError(f"Desteklenmeyen dosya türü: {uzanti}")

    if not tam_metin.strip():
        raise ValueError("Dosyadan metin çıkarılamadı.")

    # Metni temizle
    tam_metin = _metin_temizle(tam_metin)

    # Bölümleri tespit et
    bolumler = bolum_tespit_et(tam_metin)

    return Belge(
        dosya_yolu=dosya_yolu,
        dosya_adi=dosya_adi,
        tam_metin=tam_metin,
        bolumler=bolumler,
        tespit_yontemi=yontem
    )


def _metin_temizle(metin: str) -> str:
    """PDF'den gelen gürültülü metni temizle"""
    # Çoklu boş satırları tek satıra indir
    metin = re.sub(r'\n{4,}', '\n\n\n', metin)
    # Satır ortasındaki tire birleştirmelerini düzelt
    metin = re.sub(r'(\w)-\n(\w)', r'\1\2', metin)
    # Sayfa numaralarını temizle (tek başına rakam olan satırlar)
    metin = re.sub(r'^\s*\d{1,4}\s*$', '', metin, flags=re.MULTILINE)
    return metin.strip()


# ─── Bölüm Önizleme ───────────────────────────────────────────────────────

def bolum_ozeti_olustur(bolum: Bolum, max_karakter: int = 200) -> str:
    """Bölümün ilk N karakterini önizleme için döndür"""
    temiz = bolum.metin.replace('\n', ' ').strip()
    if len(temiz) <= max_karakter:
        return temiz
    return temiz[:max_karakter].rsplit(' ', 1)[0] + "..."
