# -*- coding: utf-8 -*-
"""
CANON ENGINE — canon_db.py
Simyager & Siliniş romanları için temporal hafıza motoru
İlham: NousResearch/autonovel · getzep/graphiti · Narcooo/inkos
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional


# ──────────────────────────────────────────────────────────────────────────────
# VERİ YAPILARI
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class Gercek:
    """Canon DB'ye kayıtlı doğrulanmış bir gerçek"""
    roman: str                          # simyager | silinis | genel
    metin: str                          # Gerçeğin ifadesi
    kategori: str = "olay"             # olay | karakter | mekan | nesne | kural
    zaman_dilimi: str = ""             # 1890s | 2020s | belirsiz
    bolum_no: int = 0                  # Hangi bölümde geçiyor
    dogrulandı: bool = True
    notlar: str = ""
    id: Optional[int] = None
    tarih: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Karakter:
    """Bir karakterin ne bildiğini takip eden kayıt"""
    roman: str
    ad: str
    ne_biliyor: str                     # JSON liste olarak saklanır
    hangi_sahneden: int = 0            # Bu bilgiye kaçıncı bölümden sonra sahip
    gizli_mi: bool = False             # Okuyucudan gizlenen bilgi
    notlar: str = ""
    id: Optional[int] = None


@dataclass
class ZamanOlayi:
    """Temporal harita için olay noktası"""
    roman: str
    baslik: str
    zaman_dilimi: str                  # 1890s | 2020s | gecmis | simdiki
    bolum_no: int = 0
    katman: str = "gercek"            # gercek | hatirlanan | hayal
    bagli_olay_id: Optional[int] = None   # Paralel zaman bağlantısı
    id: Optional[int] = None


@dataclass
class CelisKi:
    """Tespit edilen tutarsızlık kaydı"""
    roman: str
    bolum_no: int
    aciklama: str
    ciddiyet: int = 3                  # 1=hafif 5=kritik
    cozuldu: bool = False
    cozum: str = ""
    id: Optional[int] = None
    tarih: str = field(default_factory=lambda: datetime.now().isoformat())


# ──────────────────────────────────────────────────────────────────────────────
# VERİTABANI YÖNETİCİSİ
# ──────────────────────────────────────────────────────────────────────────────

class CanonDB:
    """
    SQLite tabanlı canon hafıza motoru.
    Kullanım:
        db = CanonDB("data/canon.db")
        db.gercek_ekle(Gercek(roman="simyager", metin="Alchemy stone 1889 da yaratıldı"))
    """

    def __init__(self, db_yolu: str = "data/canon.db"):
        Path(db_yolu).parent.mkdir(parents=True, exist_ok=True)
        self.yol = db_yolu
        self._baglan_ve_kur()

    # ── Bağlantı ──────────────────────────────────────────────────────────────

    def _baglan(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.yol, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _baglan_ve_kur(self):
        """Tabloları oluştur (yoksa)"""
        with self._baglan() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS gercekler (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    roman       TEXT NOT NULL,
                    metin       TEXT NOT NULL,
                    kategori    TEXT DEFAULT 'olay',
                    zaman_dilimi TEXT DEFAULT '',
                    bolum_no    INTEGER DEFAULT 0,
                    dogrulandı  INTEGER DEFAULT 1,
                    notlar      TEXT DEFAULT '',
                    tarih       TEXT
                );

                CREATE TABLE IF NOT EXISTS karakterler (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    roman           TEXT NOT NULL,
                    ad              TEXT NOT NULL,
                    ne_biliyor      TEXT DEFAULT '[]',
                    hangi_sahneden  INTEGER DEFAULT 0,
                    gizli_mi        INTEGER DEFAULT 0,
                    notlar          TEXT DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS zaman_olaylari (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    roman           TEXT NOT NULL,
                    baslik          TEXT NOT NULL,
                    zaman_dilimi    TEXT NOT NULL,
                    bolum_no        INTEGER DEFAULT 0,
                    katman          TEXT DEFAULT 'gercek',
                    bagli_olay_id   INTEGER
                );

                CREATE TABLE IF NOT EXISTS bolumler (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    roman           TEXT NOT NULL,
                    bolum_no        INTEGER NOT NULL,
                    baslik          TEXT DEFAULT '',
                    metin_ozet      TEXT DEFAULT '',
                    kelime_sayisi   INTEGER DEFAULT 0,
                    canon_skor      REAL DEFAULT 10.0,
                    celiskiler      TEXT DEFAULT '[]',
                    tarih           TEXT
                );

                CREATE TABLE IF NOT EXISTS kelime_yorgunluk (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    roman       TEXT NOT NULL,
                    kelime      TEXT NOT NULL,
                    kullanimlar INTEGER DEFAULT 1,
                    son_bolum   INTEGER DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS celiskiler (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    roman       TEXT NOT NULL,
                    bolum_no    INTEGER DEFAULT 0,
                    aciklama    TEXT NOT NULL,
                    ciddiyet    INTEGER DEFAULT 3,
                    cozuldu     INTEGER DEFAULT 0,
                    cozum       TEXT DEFAULT '',
                    tarih       TEXT
                );
            """)

    # ── GERÇEKLER ─────────────────────────────────────────────────────────────

    def gercek_ekle(self, g: Gercek) -> int:
        with self._baglan() as conn:
            cur = conn.execute(
                """INSERT INTO gercekler
                   (roman, metin, kategori, zaman_dilimi, bolum_no, dogrulandı, notlar, tarih)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (g.roman, g.metin, g.kategori, g.zaman_dilimi,
                 g.bolum_no, int(g.dogrulandı), g.notlar, g.tarih)
            )
            return cur.lastrowid

    def gercekleri_getir(self, roman: str, kategori: str = "") -> list:
        with self._baglan() as conn:
            if kategori:
                rows = conn.execute(
                    "SELECT * FROM gercekler WHERE roman=? AND kategori=? ORDER BY bolum_no",
                    (roman, kategori)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM gercekler WHERE roman=? ORDER BY bolum_no",
                    (roman,)
                ).fetchall()
            return [dict(r) for r in rows]

    def gercek_sil(self, gercek_id: int):
        with self._baglan() as conn:
            conn.execute("DELETE FROM gercekler WHERE id=?", (gercek_id,))

    def canon_ozeti(self, roman: str) -> str:
        """Claude API için kısa canon özeti döner"""
        gercekler = self.gercekleri_getir(roman)
        if not gercekler:
            return "(Canon DB boş — henüz kayıt yok)"
        satirlar = [f"• [{g['kategori'].upper()}] {g['metin']}" for g in gercekler[:40]]
        return "\n".join(satirlar)

    # ── KARAKTERLER ───────────────────────────────────────────────────────────

    def karakter_ekle(self, k: Karakter) -> int:
        ne_biliyor_json = json.dumps(
            k.ne_biliyor if isinstance(k.ne_biliyor, list) else [k.ne_biliyor],
            ensure_ascii=False
        )
        with self._baglan() as conn:
            cur = conn.execute(
                """INSERT OR REPLACE INTO karakterler
                   (roman, ad, ne_biliyor, hangi_sahneden, gizli_mi, notlar)
                   VALUES (?,?,?,?,?,?)""",
                (k.roman, k.ad, ne_biliyor_json,
                 k.hangi_sahneden, int(k.gizli_mi), k.notlar)
            )
            return cur.lastrowid

    def karakterleri_getir(self, roman: str) -> list:
        with self._baglan() as conn:
            rows = conn.execute(
                "SELECT * FROM karakterler WHERE roman=? ORDER BY ad",
                (roman,)
            ).fetchall()
            result = []
            for r in rows:
                d = dict(r)
                try:
                    d["ne_biliyor"] = json.loads(d["ne_biliyor"])
                except Exception:
                    d["ne_biliyor"] = []
                result.append(d)
            return result

    def karakter_bilgisi_guncelle(self, roman: str, ad: str, yeni_bilgi: str):
        """Karaktere yeni bir bilgi ekle"""
        with self._baglan() as conn:
            row = conn.execute(
                "SELECT ne_biliyor FROM karakterler WHERE roman=? AND ad=?",
                (roman, ad)
            ).fetchone()
            if row:
                mevcut = json.loads(row["ne_biliyor"] or "[]")
                if yeni_bilgi not in mevcut:
                    mevcut.append(yeni_bilgi)
                conn.execute(
                    "UPDATE karakterler SET ne_biliyor=? WHERE roman=? AND ad=?",
                    (json.dumps(mevcut, ensure_ascii=False), roman, ad)
                )
            else:
                self.karakter_ekle(Karakter(roman=roman, ad=ad, ne_biliyor=[yeni_bilgi]))

    # ── ZAMAN OLAYLARI ────────────────────────────────────────────────────────

    def olay_ekle(self, o: ZamanOlayi) -> int:
        with self._baglan() as conn:
            cur = conn.execute(
                """INSERT INTO zaman_olaylari
                   (roman, baslik, zaman_dilimi, bolum_no, katman, bagli_olay_id)
                   VALUES (?,?,?,?,?,?)""",
                (o.roman, o.baslik, o.zaman_dilimi,
                 o.bolum_no, o.katman, o.bagli_olay_id)
            )
            return cur.lastrowid

    def olaylari_getir(self, roman: str, zaman_dilimi: str = "") -> list:
        with self._baglan() as conn:
            if zaman_dilimi:
                rows = conn.execute(
                    """SELECT * FROM zaman_olaylari
                       WHERE roman=? AND zaman_dilimi=? ORDER BY bolum_no""",
                    (roman, zaman_dilimi)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM zaman_olaylari WHERE roman=? ORDER BY bolum_no",
                    (roman,)
                ).fetchall()
            return [dict(r) for r in rows]

    # ── ÇELİŞKİLER ───────────────────────────────────────────────────────────

    def celeski_ekle(self, c: CelisKi) -> int:
        with self._baglan() as conn:
            cur = conn.execute(
                """INSERT INTO celiskiler
                   (roman, bolum_no, aciklama, ciddiyet, cozuldu, cozum, tarih)
                   VALUES (?,?,?,?,?,?,?)""",
                (c.roman, c.bolum_no, c.aciklama,
                 c.ciddiyet, int(c.cozuldu), c.cozum, c.tarih)
            )
            return cur.lastrowid

    def celeskileri_getir(self, roman: str, sadece_acik: bool = False) -> list:
        with self._baglan() as conn:
            if sadece_acik:
                rows = conn.execute(
                    "SELECT * FROM celiskiler WHERE roman=? AND cozuldu=0 ORDER BY ciddiyet DESC",
                    (roman,)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM celiskiler WHERE roman=? ORDER BY tarih DESC",
                    (roman,)
                ).fetchall()
            return [dict(r) for r in rows]

    def celiski_coz(self, celiski_id: int, cozum: str):
        with self._baglan() as conn:
            conn.execute(
                "UPDATE celiskiler SET cozuldu=1, cozum=? WHERE id=?",
                (cozum, celiski_id)
            )

    # ── KELIME YORGUNLUK ──────────────────────────────────────────────────────

    def kelime_guncelle(self, roman: str, metin: str, bolum_no: int):
        """Metindeki kelimelerin kullanım sayısını güncelle"""
        import re
        kelimeler = re.findall(r'\b\w{5,}\b', metin.lower())
        with self._baglan() as conn:
            for k in set(kelimeler):
                sayi = kelimeler.count(k)
                row = conn.execute(
                    "SELECT id, kullanimlar FROM kelime_yorgunluk WHERE roman=? AND kelime=?",
                    (roman, k)
                ).fetchone()
                if row:
                    conn.execute(
                        "UPDATE kelime_yorgunluk SET kullanimlar=?, son_bolum=? WHERE id=?",
                        (row["kullanimlar"] + sayi, bolum_no, row["id"])
                    )
                else:
                    conn.execute(
                        "INSERT INTO kelime_yorgunluk (roman, kelime, kullanimlar, son_bolum) VALUES (?,?,?,?)",
                        (roman, k, sayi, bolum_no)
                    )

    def yorgun_kelimeleri_getir(self, roman: str, esik: int = 8) -> list:
        """Eşiğin üzerinde kullanılmış kelimeleri döner"""
        with self._baglan() as conn:
            rows = conn.execute(
                """SELECT kelime, kullanimlar, son_bolum FROM kelime_yorgunluk
                   WHERE roman=? AND kullanimlar>=? ORDER BY kullanimlar DESC LIMIT 30""",
                (roman, esik)
            ).fetchall()
            return [dict(r) for r in rows]

    # ── İSTATİSTİK ────────────────────────────────────────────────────────────

    def istatistik(self, roman: str) -> dict:
        with self._baglan() as conn:
            return {
                "gercek_sayisi":    conn.execute("SELECT COUNT(*) FROM gercekler WHERE roman=?", (roman,)).fetchone()[0],
                "karakter_sayisi":  conn.execute("SELECT COUNT(*) FROM karakterler WHERE roman=?", (roman,)).fetchone()[0],
                "olay_sayisi":      conn.execute("SELECT COUNT(*) FROM zaman_olaylari WHERE roman=?", (roman,)).fetchone()[0],
                "acik_celiski":     conn.execute("SELECT COUNT(*) FROM celiskiler WHERE roman=? AND cozuldu=0", (roman,)).fetchone()[0],
                "toplam_celiski":   conn.execute("SELECT COUNT(*) FROM celiskiler WHERE roman=?", (roman,)).fetchone()[0],
            }
