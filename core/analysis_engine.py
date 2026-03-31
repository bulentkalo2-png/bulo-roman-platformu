# -*- coding: utf-8 -*-
"""
ANALİZ MOTORU — analysis_engine.py  v3.1
Bölüm bazlı zincir analiz + BULO_WRITING_SKILL.md anayasa entegrasyonu
BULO ROMAN PLATFORMU için düzenlenmiş — import yolu düzeltildi
"""

import re
import os
import threading
import time
from typing import List, Callable, Optional

# Çift import — hem tek başına hem core/ içinden çalışır
try:
    from document_engine import Bolum, Belge
except ImportError:
    try:
        from core.document_engine import Bolum, Belge
    except ImportError:
        from modules.document_engine import Bolum, Belge

# ─── Anayasa Yükleyici ─────────────────────────────────────────────────────

_ANAYASA_CACHE: str = ""

def anayasa_yukle(klasor: str = "") -> str:
    global _ANAYASA_CACHE
    if _ANAYASA_CACHE:
        return _ANAYASA_CACHE
    aradigim_yerler = []
    if klasor:
        aradigim_yerler.append(os.path.join(klasor, "BULO_WRITING_SKILL.md"))
    aradigim_yerler += [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "BULO_WRITING_SKILL.md"),
        os.path.join(os.getcwd(), "BULO_WRITING_SKILL.md"),
        os.path.join(os.getcwd(), "core", "BULO_WRITING_SKILL.md"),
    ]
    for yol in aradigim_yerler:
        if os.path.exists(yol):
            try:
                with open(yol, "r", encoding="utf-8") as f:
                    _ANAYASA_CACHE = f.read().strip()
                return _ANAYASA_CACHE
            except Exception:
                pass
    _ANAYASA_CACHE = _minimal_anayasa()
    return _ANAYASA_CACHE

def anayasa_temizle():
    global _ANAYASA_CACHE
    _ANAYASA_CACHE = ""

def _minimal_anayasa() -> str:
    return """# BULO YAZARLIK ANAYASASI — MİNİMAL
Sen Bulo'nun Gölge Yazarısın. Türkçe edebi kurgu uzmanısın.
Kurallar: Show don't tell | Duyusal derinlik (en az 3 duygu) | Cümle ritmi (kısa+uzun)
Yasak: özetleme, yapay zeka klişeleri, hissetti ki, aslında, sonuç olarak
Referanslar: Pamuk, Dick, Eco, Harris, McCarthy, King, Lovecraft."""

# ─── Sistem Promptu Oluşturucu ─────────────────────────────────────────────

def sistem_promptu_olustur(
    mod: str,
    onceki_ozet: str = "",
    bolum_baslik: str = "",
    roman_profili: str = "genel",
    anayasa_klasor: str = "",
) -> str:
    anayasa      = anayasa_yukle(anayasa_klasor)
    profil_vurgu = _profil_vurgusu(roman_profili)
    baglamsal    = ""
    if onceki_ozet:
        baglamsal = f"\n─── ÖNCEKİ BÖLÜM BAĞLAMI ───\n{onceki_ozet}\n─────────────────────────────\n"
    mod_talimati = _mod_talimati(mod)
    return f"""{anayasa}\n\n{'─'*60}\nAKTİF ROMAN PROFİLİ: {roman_profili.upper()}\n{profil_vurgu}\n{'─'*60}\n{baglamsal}\n{mod_talimati}"""


def _profil_vurgusu(profil: str) -> str:
    profil = profil.lower().strip()
    if "simyager" in profil:
        return """AKTİF: SİMYAGER KURALLARI
• Ton: Entelektüel, bilimsel-gizemli harmonu
• Dil: Ağır ama akışkan, teknik terim organik
• Tempo: Yavaş inşa, her bölüm yeni sır katmanı
• Simya: Metafor değil, gerçek fizik boyutu
• Hermetizm/Paracelsus/Newton referanslarına sadık kal
• YASAK: Kaba büyü klişeleri, kolay çözümler"""
    elif "siliniş" in profil or "silinis" in profil:
        return """AKTİF: SİLİNİŞ KURALLARI
• Ton: Bunaltıcı, paranoyak, gerçekliği sorgulatan
• Dil: Kırık, içe dönük — cümle yapısı zihinsel durumu yansıtır
• Tempo: Artan baskı, nefes sahneleri bile tehditkâr
• Anlatıcı güvenilmez — okuyucu ne zaman kandırıldığını bilmemeli
• YASAK: Deli mi değil mi çözümü, motivasyonsuz kötülük"""
    return """AKTİF: GENEL YAZARLIK KURALLARI\n• Tüm anayasa kuralları geçerli"""


def _mod_talimati(mod: str) -> str:
    TALIMATLAR = {
        "imla": """GÖREV: İMLA & DİLBİLGİSİ DÜZELTİCİ
1. Tüm imla ve dilbilgisi hatalarını tespit et
2. Noktalama hatalarını düzelt — Türkçe yazım kurallarını uygula
3. Edebi üsluba DOKUNMA — sadece hataları düzelt

ÇIKTI:
<HATA_SAYISI>[Toplam hata sayısı]</HATA_SAYISI>
<HATALAR>• [hatalı] → [doğru] | Kural: [açıklama]</HATALAR>
<DUZELTILMIS>[Tam düzeltilmiş metin]</DUZELTILMIS>
<BOLUM_OZETI>[2-3 cümlelik özet]</BOLUM_OZETI>""",

        "golge_yazar": """GÖREV: GÖLGE YAZAR — DEVAM YAZIMI
Metnin DEVAMINI yaz. Mevcut metni kopyalama, tekrar etme.
• Yazarın üslubunu ve cümle ritmini koru
• En az 3 duyusal katman yerleştir
• Momentum'u yakala ve yoğunlaştır

ÇIKTI:
<DEVAM>[Metnin devamı]</DEVAM>
<YAZARA_NOT>[Anlatı kararları]</YAZARA_NOT>
<BOLUM_OZETI>[2-3 cümlelik özet]</BOLUM_OZETI>""",

        "show_dont_tell": """GÖREV: SHOW DON'T TELL DÖNÜŞTÜRÜCÜ
✗ "Korkmuştu." → ✓ "Parmakları kapı koluna yapıştı."
✗ "Hava soğuktu." → ✓ "Nefes her seferinde küçük bir bulut bırakıyordu."

ÇIKTI:
<TESPITLER>[Telling ifade sayısı + liste]</TESPITLER>
<DONUSTURULMUS>[Tam dönüştürülmüş metin]</DONUSTURULMUS>
<TEKNIK_NOTLAR>[Kullanılan teknikler]</TEKNIK_NOTLAR>
<BOLUM_OZETI>[2-3 cümlelik özet]</BOLUM_OZETI>""",

        "full_analiz": """GÖREV: TAM ANALİZ — TÜM ANAYASA KURALLARI
1. İMLA & DİLBİLGİSİ  2. SHOW DON'T TELL  3. DUYUSAL KATMANLAR
4. CÜMLE RİTMİ  5. YASAK KELİMELER  6. KARAKTER TUTARLILIĞI

ÇIKTI:
<HATA_SAYISI>[N]</HATA_SAYISI>
<HATALAR>[liste]</HATALAR>
<DUZELTILMIS_VE_GELISMIS>[Düzeltilmiş + güçlendirilmiş metin]</DUZELTILMIS_VE_GELISMIS>
<ANALIZ_RAPORU>Güçlü: [...] | Zayıf: [...] | İhlaller: [...]</ANALIZ_RAPORU>
<BOLUM_OZETI>[2-3 cümlelik özet]</BOLUM_OZETI>""",

        "karakter_analiz": """GÖREV: KARAKTER DERİNLİK ANALİZİ
• Çekirdek (en derin korku/arzu) mevcut mu?
• Diyalog tını — diğer karakterlerden ayrışıyor mu?

ÇIKTI:
<KARAKTER_ANALIZI>[Her karakter: Ad | Çekirdek | Maske | Ses]</KARAKTER_ANALIZI>
<DIYALOG_DUZELTME>[Sorunlu diyaloglar + öneriler]</DIYALOG_DUZELTME>
<GELISTIRILMIS>[Derinleştirilmiş bölüm]</GELISTIRILMIS>
<BOLUM_OZETI>[2-3 cümlelik özet]</BOLUM_OZETI>""",

        "konu_dal": """GÖREV: KONU & DAL ÜRETİCİSİ
3 farklı ve özgün roman yönü üret.
<DAL_1>Başlık: | Tür: | Özet: | Twist Potansiyeli:</DAL_1>
<DAL_2>[aynı format]</DAL_2>
<DAL_3>[aynı format]</DAL_3>
<GENEL_TAVSIYE>[Hangi dal daha güçlü]</GENEL_TAVSIYE>""",

        "roman_plani": """GÖREV: ROMAN PLANI OLUŞTURUCUSUVerilen roman bilgilerinden kapsamlı bölüm planı oluştur.
<ROMAN_PLANI>
BÖLÜM 1: [Başlık]
Özet: [...] Ana Olaylar: [...] Atmosfer: [...] Kapanış Kancası: [...]
[Devam et...]
</ROMAN_PLANI>
<TEMALAR>Ana Tema: | Yan Temalar: | Semboller:</TEMALAR>
<KARAKTER_ARKLARI>[Her karakter: Başlangıç → Dönüşüm → Son]</KARAKTER_ARKLARI>""",

        "bolum_yaz": """GÖREV: BÖLÜM YAZICI — TAM METİN ÜRETİCİSİ (minimum 900 kelime)
• Sahne bazında yaz — asla özet verme
• En az 3 duyusal katman zorunlu
• Cümle ritmi: kısa-sert ve uzun-şiirsel dönüşüm

ÇIKTI:
<BOLUM_METNI>[Tam bölüm metni]</BOLUM_METNI>
<YAZARA_NOT>[Anlatı kararları]</YAZARA_NOT>
<BOLUM_OZETI>[2-3 cümlelik özet]</BOLUM_OZETI>""",
    }
    return TALIMATLAR.get(mod, TALIMATLAR["imla"])


# ─── Yanıt Ayrıştırıcı ─────────────────────────────────────────────────────

def yaniT_parse(yanit: str, mod: str) -> dict:
    def blok(tag: str) -> str:
        m = re.search(rf"<{tag}>(.*?)</{tag}>", yanit, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else ""

    ozet = blok("BOLUM_OZETI")
    if not ozet:
        ilk = (blok("DUZELTILMIS") or blok("DUZELTILMIS_VE_GELISMIS")
               or blok("DONUSTURULMUS") or blok("DEVAM") or yanit)
        cumleler = re.split(r'[.!?]\s+', ilk.replace('\n', ' '))[:2]
        ozet = '. '.join(c.strip() for c in cumleler if c.strip())

    sonuc = {"ham": yanit, "ozet": ozet}

    if mod == "imla":
        sonuc["ana"] = blok("DUZELTILMIS")
        sonuc["hatalar"] = blok("HATALAR")
        sonuc["hata_sayisi"] = blok("HATA_SAYISI")
        sonuc["notlar"] = sonuc["hatalar"]
    elif mod == "golge_yazar":
        sonuc["ana"] = blok("DEVAM") or blok("GELISMIS")
        sonuc["notlar"] = blok("YAZARA_NOT")
    elif mod == "show_dont_tell":
        sonuc["ana"] = blok("DONUSTURULMUS")
        sonuc["notlar"] = blok("TEKNIK_NOTLAR") or blok("TESPITLER")
        sonuc["tespitler"] = blok("TESPITLER")
    elif mod == "full_analiz":
        sonuc["ana"] = blok("DUZELTILMIS_VE_GELISMIS")
        sonuc["notlar"] = blok("ANALIZ_RAPORU")
        sonuc["hatalar"] = blok("HATALAR")
        sonuc["hata_sayisi"] = blok("HATA_SAYISI")
    elif mod == "karakter_analiz":
        sonuc["ana"] = blok("GELISTIRILMIS")
        sonuc["notlar"] = blok("KARAKTER_ANALIZI") + "\n\n" + blok("DIYALOG_DUZELTME")
    elif mod == "konu_dal":
        sonuc["ana"] = yanit
        sonuc["notlar"] = blok("GENEL_TAVSIYE")
    elif mod == "roman_plani":
        sonuc["ana"] = blok("ROMAN_PLANI")
        sonuc["notlar"] = blok("TEMALAR") + "\n\n" + blok("KARAKTER_ARKLARI")
    elif mod == "bolum_yaz":
        sonuc["ana"] = blok("BOLUM_METNI")
        sonuc["notlar"] = blok("YAZARA_NOT")

    if not sonuc.get("ana"):
        sonuc["ana"] = yanit
    return sonuc


# ─── Tek Bölüm İşleyici ────────────────────────────────────────────────────

def bolum_isle(
    bolum: Bolum,
    mod: str,
    api_yoneticisi,
    onceki_ozet: str = "",
    roman_profili: str = "genel",
    max_token: int = 6000,
    anayasa_klasor: str = "",
) -> dict:
    sistem = sistem_promptu_olustur(
        mod, onceki_ozet=onceki_ozet,
        bolum_baslik=bolum.baslik,
        roman_profili=roman_profili,
        anayasa_klasor=anayasa_klasor,
    )
    if mod == "golge_yazar":
        kullanici = (f"BÖLÜM: {bolum.baslik}\nKelime: {bolum.kelime_sayisi}\n\n"
                     f"DEVAMINI YAZ:\n---\n{bolum.metin}\n---")
    else:
        kullanici = (f"BÖLÜM: {bolum.baslik}\nKelime: {bolum.kelime_sayisi}\n\n"
                     f"---\n{bolum.metin}\n---")
    yanit = api_yoneticisi.isle_ham(sistem, kullanici, max_token=max_token)
    return yaniT_parse(yanit, mod)


# ─── Batch İşleme ──────────────────────────────────────────────────────────

class BatchIsleyici:
    def __init__(self, belge: Belge, mod: str, api_yoneticisi,
                 roman_profili: str = "genel", anayasa_klasor: str = ""):
        self.belge = belge
        self.mod = mod
        self.api = api_yoneticisi
        self.roman_profili = roman_profili
        self.anayasa_klasor = anayasa_klasor
        self._durdur = threading.Event()
        self._durakla = threading.Event()
        self._durakla.set()

    def durdur(self):   self._durdur.set()
    def durakla(self):  self._durakla.clear()
    def devam_et(self): self._durakla.set()

    def calistir(self, ilerleme_callback: Callable, bolum_tamamlandi_callback: Callable,
                 bitis_callback: Callable, secili_indeksler: Optional[List[int]] = None):
        islencek = (secili_indeksler if secili_indeksler is not None
                    else list(range(len(self.belge.bolumler))))
        toplam = len(islencek)
        onceki_ozet = ""
        for sira, bolum_idx in enumerate(islencek):
            if self._durdur.is_set():
                bitis_callback(False, "Durduruldu.")
                return
            while not self._durakla.is_set():
                if self._durdur.is_set():
                    bitis_callback(False, "Durduruldu.")
                    return
                time.sleep(0.5)
            bolum = self.belge.bolumler[bolum_idx]
            bolum.islem_durumu = "isleniyor"
            ilerleme_callback(sira, toplam, f"İşleniyor: {bolum.baslik}")
            try:
                sonuc = bolum_isle(bolum, self.mod, self.api, onceki_ozet=onceki_ozet,
                                   roman_profili=self.roman_profili,
                                   anayasa_klasor=self.anayasa_klasor)
                bolum.analiz_sonucu = sonuc
                bolum.ozet = sonuc.get("ozet", "")
                bolum.islem_durumu = "tamamlandi"
                onceki_ozet = bolum.ozet
                bolum_tamamlandi_callback(bolum_idx, sonuc)
            except Exception as e:
                bolum.islem_durumu = "hata"
                hata = {"ham": "", "ana": "", "notlar": f"HATA: {e}", "ozet": ""}
                bolum.analiz_sonucu = hata
                bolum_tamamlandi_callback(bolum_idx, hata)
            ilerleme_callback(sira + 1, toplam, f"Tamamlandı: {bolum.baslik}")
        bitis_callback(True, f"{toplam} bölüm işlendi.")


# ─── Yardımcılar ───────────────────────────────────────────────────────────

def tam_metin_birlestir(belge: Belge, cikti_turu: str = "ana") -> str:
    parcalar = []
    for bolum in belge.bolumler:
        if bolum.islem_durumu == "tamamlandi" and bolum.analiz_sonucu:
            icerik = bolum.analiz_sonucu.get(cikti_turu, "")
            if icerik:
                parcalar.append(f"\n{'='*60}\n{bolum.baslik}\n{'='*60}\n\n{icerik}")
        else:
            parcalar.append(f"\n{'='*60}\n{bolum.baslik} [İŞLENMEDİ]\n{'='*60}\n\n{bolum.metin}")
    return "\n\n".join(parcalar)


def analiz_raporu_olustur(belge: Belge) -> str:
    satirlar = [
        "BULO ROMAN PLATFORMU — ANALİZ RAPORU",
        f"Belge: {belge.dosya_adi}",
        f"Toplam: {belge.toplam_kelime:,} kelime | {len(belge.bolumler)} bölüm\n",
    ]
    tamamlanan = 0
    for bolum in belge.bolumler:
        ikon = {"bekliyor": "⏳", "isleniyor": "⚙️", "tamamlandi": "✅", "hata": "❌"}.get(
            bolum.islem_durumu, "?")
        satirlar.append(f"{ikon} [{bolum.index+1}] {bolum.baslik} — {bolum.kelime_sayisi} kelime")
        if bolum.islem_durumu == "tamamlandi":
            tamamlanan += 1
            if bolum.ozet:
                satirlar.append(f"   └─ {bolum.ozet}")
    satirlar.append(f"\nTamamlanan: {tamamlanan}/{len(belge.bolumler)} bölüm")
    return "\n".join(satirlar)
