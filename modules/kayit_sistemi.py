# -*- coding: utf-8 -*-
"""
KAYIT SİSTEMİ — kayit_sistemi.py
Bulo Roman Platformu merkezi arşiv motoru.
Tüm kayıtlar → KAYITLAR/ altında kategorize edilmiş klasörlere gider.

Klasör yapısı:
  KAYITLAR/
  ├── fikir_motoru/        → tohum JSON dosyaları
  ├── arastirma/           → CODEX araştırma raporları (MD)
  ├── yaratici_atolye/     → analiz çıktıları (TXT)
  ├── bolumler/
  │   ├── simyager/        → yazılan bölümler (TXT)
  │   └── silinis/
  ├── roman_incili/
  │   ├── simyager/        → world.md · characters.md · MYSTERY.md
  │   └── silinis/
  ├── canon_raporlari/     → consistency check & çelişki raporları (MD)
  └── export/
      ├── simyager/        → DOCX · EPUB · TXT export
      └── silinis/
"""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

# ── Kök yolu ─────────────────────────────────────────────────────────────────
_ROOT: Optional[Path] = None


def root_ayarla(yol: Path):
    """app.py'den ROOT'u aktar"""
    global _ROOT
    _ROOT = yol


def _root() -> Path:
    global _ROOT
    if _ROOT is None:
        _ROOT = Path(__file__).parent.parent
    return _ROOT


def _kayitlar() -> Path:
    return _root() / "KAYITLAR"


def _zaman() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H%M%S")


def _temiz(metin: str, uzunluk: int = 30) -> str:
    """Dosya adı için güvenli kısa string"""
    import re
    temiz = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', metin)
    temiz = temiz.replace(' ', '_').strip('._')
    return temiz[:uzunluk]


# ──────────────────────────────────────────────────────────────────────────────
# KAYIT FONKSİYONLARI
# ──────────────────────────────────────────────────────────────────────────────

def tohum_kaydet(tohum: dict, profil: str) -> Path:
    """
    Fikir Motoru tohum kaydı.
    → KAYITLAR/fikir_motoru/YYYY-MM-DD_HHMMSS_[profil]_[komplo_kısa].json
    """
    klasor = _kayitlar() / "fikir_motoru"
    klasor.mkdir(parents=True, exist_ok=True)

    komplo_kisa = _temiz(
        tohum.get("kombinasyon", {}).get("komplo", "")[:25]
    )
    ad = f"{_zaman()}_{profil}_{komplo_kisa}.json"
    yol = klasor / ad
    yol.write_text(
        json.dumps(tohum, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    return yol


def arastirma_kaydet(konu: str, icerik: str, profil: str) -> Path:
    """
    Araştırma raporu kaydı (CODEX).
    → KAYITLAR/arastirma/YYYY-MM-DD_HHMMSS_[profil]_[konu].md
    """
    klasor = _kayitlar() / "arastirma"
    klasor.mkdir(parents=True, exist_ok=True)

    konu_kisa = _temiz(konu[:28])
    ad = f"{_zaman()}_{profil}_{konu_kisa}.md"
    yol = klasor / ad
    baslik_satiri = f"# {konu}\n**Tarih:** {datetime.now().strftime('%d.%m.%Y %H:%M')}  \n**Profil:** {profil}\n\n---\n\n"
    yol.write_text(baslik_satiri + icerik, encoding="utf-8")
    return yol


def analiz_kaydet(
    metin: str,
    mod: str,
    profil: str,
    bolum_baslik: str = "",
) -> Path:
    """
    Yaratıcı Atölye analiz çıktısı kaydı.
    → KAYITLAR/yaratici_atolye/YYYY-MM-DD_HHMMSS_[profil]_[mod]_[baslik].txt
    """
    klasor = _kayitlar() / "yaratici_atolye"
    klasor.mkdir(parents=True, exist_ok=True)

    baslik_kisa = _temiz(bolum_baslik[:20]) if bolum_baslik else ""
    parcalar = [_zaman(), profil, mod]
    if baslik_kisa:
        parcalar.append(baslik_kisa)
    ad = "_".join(parcalar) + ".txt"
    yol = klasor / ad

    baslik = f"MOD: {mod.upper()} | PROFİL: {profil} | {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
    if bolum_baslik:
        baslik += f"BÖLÜM: {bolum_baslik}\n"
    baslik += "─" * 60 + "\n\n"
    yol.write_text(baslik + metin, encoding="utf-8")
    return yol


def bolum_kaydet(
    metin: str,
    bolum_no: int,
    bolum_baslik: str,
    profil: str,
) -> Path:
    """
    Yazılmış bölüm kaydı.
    → KAYITLAR/bolumler/[profil]/YYYY-MM-DD_B[NN]_[baslik].txt
    """
    klasor = _kayitlar() / "bolumler" / profil
    klasor.mkdir(parents=True, exist_ok=True)

    baslik_kisa = _temiz(bolum_baslik[:25])
    ad = f"{datetime.now().strftime('%Y-%m-%d')}_B{bolum_no:02d}_{baslik_kisa}.txt"
    yol = klasor / ad

    baslik = f"BÖLÜM {bolum_no}: {bolum_baslik}\n"
    baslik += f"Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M')} | Profil: {profil}\n"
    baslik += "═" * 60 + "\n\n"
    yol.write_text(baslik + metin, encoding="utf-8")
    return yol


def roman_incili_kaydet(
    profil: str,
    world: str = "",
    characters: str = "",
    mystery: str = "",
    outline: str = "",
    voice: str = "",
) -> dict:
    """
    Roman incili dosyalarını kaydet (versiyonlama ile).
    → KAYITLAR/roman_incili/[profil]/world.md + characters.md + MYSTERY.md
    → Eski versiyon → roman_incili/[profil]/arsiv/ klasörüne taşınır
    """
    klasor = _kayitlar() / "roman_incili" / profil
    arsiv  = klasor / "arsiv"
    klasor.mkdir(parents=True, exist_ok=True)
    arsiv.mkdir(parents=True, exist_ok=True)

    kaydedilenler = {}
    zaman = _zaman()

    dosya_map = {
        "world.md":      world,
        "characters.md": characters,
        "MYSTERY.md":    mystery,
        "outline.md":    outline,
        "voice.md":      voice,
    }

    for dosya_adi, icerik in dosya_map.items():
        if not icerik.strip():
            continue
        yol = klasor / dosya_adi
        # Mevcut dosyayı arşive taşı
        if yol.exists():
            arsiv_yolu = arsiv / f"{zaman}_{dosya_adi}"
            shutil.copy2(str(yol), str(arsiv_yolu))
        yol.write_text(icerik, encoding="utf-8")
        kaydedilenler[dosya_adi] = yol

    return kaydedilenler


def canon_raporu_kaydet(rapor: str, profil: str, bolum_no: int = 0) -> Path:
    """
    Canon consistency check veya çelişki raporu kaydı.
    → KAYITLAR/canon_raporlari/YYYY-MM-DD_HHMMSS_[profil]_B[N].md
    """
    klasor = _kayitlar() / "canon_raporlari"
    klasor.mkdir(parents=True, exist_ok=True)

    b_str = f"_B{bolum_no:02d}" if bolum_no else ""
    ad = f"{_zaman()}_{profil}{b_str}_consistency.md"
    yol = klasor / ad

    baslik = f"# Canon Raporu — {profil.upper()}\n"
    baslik += f"**Tarih:** {datetime.now().strftime('%d.%m.%Y %H:%M')}  \n"
    if bolum_no:
        baslik += f"**Bölüm:** {bolum_no}  \n"
    baslik += "\n---\n\n"
    yol.write_text(baslik + rapor, encoding="utf-8")
    return yol


def export_kaydet(icerik: str, profil: str, format: str = "txt") -> Path:
    """
    Final export kaydı (TXT / MD / DOCX yolu).
    → KAYITLAR/export/[profil]/YYYY-MM-DD_[profil].[format]
    """
    klasor = _kayitlar() / "export" / profil
    klasor.mkdir(parents=True, exist_ok=True)

    ad = f"{datetime.now().strftime('%Y-%m-%d')}_{profil}_roman.{format}"
    yol = klasor / ad
    yol.write_text(icerik, encoding="utf-8")
    return yol


# ──────────────────────────────────────────────────────────────────────────────
# ARŞİV OKUYUCU — Streamlit için
# ──────────────────────────────────────────────────────────────────────────────

def arsiv_listele(kategori: str, profil: str = "", uzanti: str = "*") -> list:
    """
    Belirli kategorideki tüm kayıtları listele.
    Döner: [{"ad": ..., "yol": ..., "boyut": ..., "tarih": ...}, ...]
    Yeniden eskiye sıralı.
    """
    if profil:
        klasor = _kayitlar() / kategori / profil
    else:
        klasor = _kayitlar() / kategori

    if not klasor.exists():
        return []

    dosyalar = sorted(
        klasor.glob(f"*.{uzanti}" if uzanti != "*" else "*"),
        key=lambda f: f.stat().st_mtime,
        reverse=True
    )

    sonuc = []
    for d in dosyalar:
        if d.is_file() and not d.name.startswith('.'):
            try:
                boyut = d.stat().st_size
                mtime = datetime.fromtimestamp(d.stat().st_mtime)
                sonuc.append({
                    "ad":     d.name,
                    "yol":    d,
                    "boyut":  boyut,
                    "boyut_str": _boyut_str(boyut),
                    "tarih":  mtime.strftime("%d.%m.%Y %H:%M"),
                    "tarih_raw": mtime,
                })
            except Exception:
                pass
    return sonuc


def kayit_oku(yol: Path) -> str:
    """Kayıt dosyasının içeriğini döner"""
    try:
        if yol.suffix == ".json":
            return json.dumps(
                json.loads(yol.read_text(encoding="utf-8")),
                ensure_ascii=False, indent=2
            )
        return yol.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"[OKUMA HATASI: {e}]"


def kayit_sil(yol: Path) -> bool:
    """Kayıt dosyasını sil"""
    try:
        yol.unlink()
        return True
    except Exception:
        return False


def arsiv_istatistik() -> dict:
    """Tüm arşiv için özet istatistik"""
    kayitlar_yolu = _kayitlar()
    if not kayitlar_yolu.exists():
        return {}

    kategoriler = [
        "fikir_motoru", "arastirma", "yaratici_atolye",
        "bolumler", "roman_incili", "canon_raporlari", "export"
    ]
    sonuc = {}
    toplam_dosya = 0
    toplam_boyut = 0

    for kat in kategoriler:
        kat_yolu = kayitlar_yolu / kat
        if not kat_yolu.exists():
            sonuc[kat] = {"dosya": 0, "boyut": 0}
            continue
        dosyalar = list(kat_yolu.rglob("*"))
        dosyalar = [d for d in dosyalar if d.is_file()]
        boyut = sum(d.stat().st_size for d in dosyalar)
        sonuc[kat] = {"dosya": len(dosyalar), "boyut": boyut}
        toplam_dosya += len(dosyalar)
        toplam_boyut += boyut

    sonuc["_toplam"] = {"dosya": toplam_dosya, "boyut": toplam_boyut}
    return sonuc


def _boyut_str(boyut: int) -> str:
    if boyut < 1024:
        return f"{boyut} B"
    elif boyut < 1024 * 1024:
        return f"{boyut/1024:.1f} KB"
    else:
        return f"{boyut/1024/1024:.1f} MB"
