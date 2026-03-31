# -*- coding: utf-8 -*-
"""
FİKİR MOTORU — fikir_motoru.py
Komplo × Tür × Dönem kombinasyonu ile roman tohumu üreticisi
İlham: mvanhorn/last30days-skill · NousResearch/autonovel seed sistemi
"""

import anthropic
import json
import random
from pathlib import Path
from typing import Optional


# ──────────────────────────────────────────────────────────────────────────────
# TEMA HAVUZLARI
# ──────────────────────────────────────────────────────────────────────────────

KOMPLO_HAVUZLARI = {
    "simyager": [
        "Newton'un gizli simya çalışmaları ve Filozof Taşı denemeleri",
        "Hermetik geleneğin modern bilim kurumlarına sızdırılması",
        "Paracelsus'un yok edilen el yazmaları ve içerdikleri formüller",
        "Rönesans döneminde Kilise'nin bastırdığı transmütasyon deneyleri",
        "Flamel'in gerçekten ölümsüzlük ilacını bulup bulmadığı meselesi",
        "Osmanlı döneminde İstanbul'da faaliyet gösteren gizli simyager locaları",
        "John Dee'nin Enochian alfabesi ile açmaya çalıştığı boyutlar",
        "Dürer'in Melankoli gravüründeki gizli simyasal harita",
        "Orta Doğu'dan Avrupa'ya taşınan kayıp İslam simya metinleri",
        "Geç Antik dönemde Mısır tapınaklarında saklanan transmütasyon süreçleri",
    ],
    "silinis": [
        "MKUltra devam projelerinin günümüz psikoloji kliniklerine entegrasyonu",
        "Dijital platformların bellek manipülasyon protokolleri",
        "Totaliter rejimlerin bireysel anıyı yeniden yazma teknikleri",
        "Beyin-makine arayüzlerinin gizli askeri uygulamaları",
        "Kolektif travmanın kasıtlı olarak üretildiği sosyal mühendislik deneyleri",
        "Kimlik silme programlarını yürüten gizli devlet kurumları",
        "Sosyal medya algoritmalarının gerçeklik algısı üzerindeki hesaplanmış etkisi",
        "Sürveyans sistemlerinin bireyin öz-sansür mekanizmalarını şekillendirmesi",
        "İlaç şirketlerinin bilinç değiştirici madde araştırmalarının gizlenmesi",
        "Yapay zeka sistemlerinin insana özgü anı hataları taklit etmesi",
    ],
    "genel": [
        "Kayıp uygarlıkların bıraktığı yeraltı ağları ve gizli odalar",
        "Küresel para sisteminin görünmez mimarları ve kesişme noktaları",
        "Antik tarih yazımında sistematik olarak silinen kanıtlar",
        "Salgın hastalıkların coğrafi ve siyasi kalıplarının bilinçli bağlantısı",
        "Uzay keşfinde kamuoyundan saklanan bulguların içerdiği teknoloji",
        "Birden fazla ülkenin gizli servislerini kesen çapraz ajan ağı",
        "Mistik örgütlerin modern finans yapılarına entegrasyonu",
        "Antik kehanetlerin günümüz teknoloji devleri tarafından takip edilmesi",
    ],
}

TUR_HAVUZU = [
    "karanlık fantezi", "psikolojik gerilim", "tarihsel korku", "distopik bilim kurgu",
    "okült noir", "mistik gerilim", "gotik roman", "spekülatif tarih",
    "kozmik korku", "siyasi thriller",
]

DONEM_HAVUZU = {
    "geç antik": "MS 200-600, Mısır ve Levant",
    "orta çağ": "900-1400, Avrupa ve Ortadoğu",
    "rönesans": "1450-1600, İtalya ve İspanya",
    "aydınlanma": "1680-1789, İngiltere ve Fransa",
    "sanayi devrimi": "1780-1880, Avrupa ve Osmanlı",
    "belle époque": "1880-1914, Viyana ve İstanbul",
    "1930ler kriz": "1929-1939, küresel çöküş dönemi",
    "soğuk savaş": "1950-1989, iki kutuplu dünya",
    "yakın geçmiş": "2000-2015, dijital dönüşüm",
    "şimdiki zaman": "2020-2026, post-pandemi",
    "yakın gelecek": "2030-2050, yapay zeka çağı",
    "çift zaman": "1890s + 2020s paralel kurgu",
}

KARAKTER_ARKETİPLERİ = [
    "güvenilmez anlatıcı / hafıza bozulmuş araştırmacı",
    "bilgiye ulaşmış ama inandırılamayan akademisyen",
    "sisteme dahil edilmiş ama uyanmakta olan ajan",
    "dışarıdan gözlemleyen göçmen / yabancı",
    "arşivci / yasak belgelerle boğuşan kütüphaneci",
    "hasta / kurumda bellek silinen denek",
    "gazeteci / gerçeği bulmakla yok olmak arasındaki",
    "miras yoluyla sırra ortak olan torune",
    "iki taraf için de çalışan çift ajan",
    "ritüeli devam ettirmekle yükümlü son üye",
]


# ──────────────────────────────────────────────────────────────────────────────
# FİKİR ÜRETİCİ
# ──────────────────────────────────────────────────────────────────────────────

def _anayasa_yukle() -> str:
    """BULO_WRITING_SKILL.md'yi bul ve yükle"""
    arama = [
        Path(__file__).parent.parent / "core" / "BULO_WRITING_SKILL.md",
        Path(__file__).parent.parent / "BULO_WRITING_SKILL.md",
    ]
    for yol in arama:
        if yol.exists():
            return yol.read_text(encoding="utf-8")
    return ""


def kombinasyon_sec(
    roman_profili: str = "genel",
    tur: Optional[str] = None,
    donem: Optional[str] = None,
    komplo: Optional[str] = None,
) -> dict:
    """Rastgele ya da belirtilmiş kombinasyon döner"""
    havuz = KOMPLO_HAVUZLARI.get(roman_profili, KOMPLO_HAVUZLARI["genel"])
    secilen_komplo  = komplo  or random.choice(havuz)
    secilen_tur     = tur     or random.choice(TUR_HAVUZU)
    secilen_donem   = donem   or random.choice(list(DONEM_HAVUZU.keys()))
    secilen_arketip = random.choice(KARAKTER_ARKETİPLERİ)

    return {
        "komplo": secilen_komplo,
        "tur": secilen_tur,
        "donem": secilen_donem,
        "donem_tanim": DONEM_HAVUZU.get(secilen_donem, ""),
        "arketip": secilen_arketip,
        "roman_profili": roman_profili,
    }


def roman_tohumu_uret(
    api_key: str,
    kombinasyon: dict,
    model: str = "claude-sonnet-4-20250514",
) -> dict:
    """
    Claude API ile roman tohumu üretir.
    Döner: {premise, world_seed, characters_seed, mystery, 3_senaryo, voice_notlari}
    """
    anayasa = _anayasa_yukle()

    sistem = f"""{anayasa}

─────────────────────────────────────────────
GÖREV: ROMAN TOHUMU ÜRETİCİSİ

Sen Bulo'nun yaratıcı ortağısın. Verilen kombinasyondan yola çıkarak
özgün, derinlikli, karanlık ve kışkırtıcı bir roman tohumu üretiyorsun.
Üretilen tohum bir sonraki aşamada roman dünyası ve bölümlere dönüşecek.

ÇIKTI FORMATI — Bu tagları AYNEN kullan:

<PREMISE>
[Tek paragraf — romanın çekirdeği. Resmi tarih yüzeyi + altındaki gerçek + bu gerilimi yaşayacak karakter. Max 150 kelime.]
</PREMISE>

<WORLD_SEED>
Mekan: [Ana mekan — şehir/bölge/dönem atmosferi, 2-3 cümle]
Atmosfer: [Tek dominant his — bu dünyanın tonu]
Gizli Güç: [Arka planda işleyen mekanizma veya örgüt]
Tehlike: [Ana karakteri bekleyen en büyük tehdit]
</WORLD_SEED>

<CHARACTERS_SEED>
Protagonist: [Ad, arketip, çekirdek korkusu, dış maskesi]
Antagonist: [Ad veya tanım, motivasyonu — kötülük için değil kendi mantığıyla]
Katalizör: [Ana karakteri harekete geçiren üçüncü figür]
</CHARACTERS_SEED>

<MYSTERY>
[Romanın merkezi sırrı — okuyucu son bölüme kadar tam çözmemeli. 2-3 cümle.]
</MYSTERY>

<SENARYO_1>
[Birinci olası açılış — ilk sahne fikri, tek paragraf]
</SENARYO_1>

<SENARYO_2>
[İkinci olası açılış — farklı giriş noktası, tek paragraf]
</SENARYO_2>

<SENARYO_3>
[Üçüncü olası açılış — en cesur, en alışılmadık yaklaşım]
</SENARYO_3>

<VOICE_NOTLARI>
[Bu roman için önerilen anlatıcı sesi — POV, ton, bilinç akışı mı yoksa mesafeli mi, zaman geçişleri]
</VOICE_NOTLARI>
"""

    kullanici = f"""KOMBİNASYON:
• Komplo: {kombinasyon['komplo']}
• Tür: {kombinasyon['tur']}
• Dönem: {kombinasyon['donem']} — {kombinasyon['donem_tanim']}
• Protagonist Arketipi: {kombinasyon['arketip']}
• Roman Profili: {kombinasyon['roman_profili'].upper()}

Bu kombinasyondan Bulo'nun stiline uygun roman tohumu üret."""

    client = anthropic.Anthropic(api_key=api_key)
    mesaj = client.messages.create(
        model=model,
        max_tokens=2500,
        system=sistem,
        messages=[{"role": "user", "content": kullanici}],
    )
    ham = mesaj.content[0].text

    def blok(tag: str) -> str:
        import re
        m = re.search(rf"<{tag}>(.*?)</{tag}>", ham, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else ""

    return {
        "ham": ham,
        "premise": blok("PREMISE"),
        "world_seed": blok("WORLD_SEED"),
        "characters_seed": blok("CHARACTERS_SEED"),
        "mystery": blok("MYSTERY"),
        "senaryo_1": blok("SENARYO_1"),
        "senaryo_2": blok("SENARYO_2"),
        "senaryo_3": blok("SENARYO_3"),
        "voice_notlari": blok("VOICE_NOTLARI"),
        "kombinasyon": kombinasyon,
        "model_kullanim": {
            "input_tokens": mesaj.usage.input_tokens,
            "output_tokens": mesaj.usage.output_tokens,
        },
    }
