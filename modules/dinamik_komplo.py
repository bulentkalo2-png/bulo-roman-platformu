# -*- coding: utf-8 -*-
"""
DİNAMİK KOMPLO ÜRETİCİ — dinamik_komplo.py
Roman profiline gore her seferinde farkli, ozgun ve ongorelemez
komplo teorisi fikirleri uretir.
Claude API ile canli uretim + fallback statik havuz.
"""

import json
import random
import hashlib
from datetime import datetime
from typing import Optional

# ──────────────────────────────────────────────────────────────────────────────
# PROFİL BAĞLAMLI TOHUM PROMPTLARI
# ──────────────────────────────────────────────────────────────────────────────

PROFIL_SISTEM = {
    "simyager": """Sen bir okult ve tarihi gizem arastirmacisisin. Hermetizm, simya, 
Rosicrucianizm, Kabala, gizli bilim tarihi ve kayip kadim bilgi uzerine derinlemesine 
bilgin var. Urettigin fikirler: gercek tarihi olaylar + gizli bilgi + modern yankisi.""",

    "silinis": """Sen bir zihin kontrolu, psikolojik savas ve gizli devlet deneyleri 
uzmanisin. MKUltra, Monarch, Tavistock, Mockingbird gibi kanitlanmis projelerden 
ilham alarak yeni olasi projeler kurgula. Fikirler: dijital, nörobilimsel, 
toplumsal muhendislik odakli.""",

    "bilim_kurgu": """Sen bir hard science fiction yazari ve fütüristsin. Guncel 
bilimsel gelismelerin gizli askeri/kurumsal uygulamalari, sansürlü arastirmalar, 
teknolojik siçramalar ve bunların toplumsal gizlenmesi uzerine spekülasyon uret.""",

    "korku_gerilim": """Sen bir folklorist ve karanlık mitoloji uzmanısin. Antik kötülük, 
ritüel cinayetler, lanetli yerler, nesiller boyu süren sirlar, kara locanin modern 
varligı ve uyuyan tanrilar uzerine karanlik komplo fikirleri uret.""",

    "cyberpunk": """Sen bir tech noir arastirmacisisin. Megakorp gizli projeleri, 
AI bilinç deneyleri, neural hack operasyonları, dark web kartel ekonomisi, 
biyometrik gözalem devleti ve dijital kimlik silme operasyonlari uzerine 
geleceğe yonelik komplo fikirleri uret.""",

    "fantastik": """Sen bir mitoloji ve antik sirlar arastirmacisisin. Kadim lanetler, 
büyücü hanedanlari, sakli sehirler, rünlerle muhürlenmiş varliklar, büyü okullari ve 
tanrisal antlasmalar uzerine fantastik komplo fikirleri uret.""",

    "tarihi_fantastik": """Sen bir alternatif tarih uzmanısin. Gercek tarihi dönemlerde 
gizli kalmis olaylar: saray entrikalari, gizli dini tarikatlar, kayip artifaktlar, 
iki medeniyet arasindaki gizli anlasma, kiraliyet ailelerinin okult baglantilari.""",

    "gelecek_fantazi": """Sen bir transhumanizm ve post-singularity arastirmacisisin. 
Dijital ölümsüzlük, bilinç upload'i, yıldızlararası koloni gizlemeleri, 
yapay zeka gizli devlet, insan modifikasyonu projeleri ve zaman manipülasyon 
teorileri uzerine fütüristik komplo fikirleri uret.""",

    "psikolojik_gerilim": """Sen bir klinik psikolog ve karan yandas operasyonlari 
uzmanısin. Toplu psikolojik etkileme, yanılsama üretimi, gerçeklik kaydırma 
operasyonları, kişilik parçalanması programlari ve kolektif bellek manipülasyonu 
uzerine psikolojik komplo fikirleri uret.""",

    "okult_noir": """Sen bir dedektif ve okultist olmak üzere ikili kimliğe sahipsin. 
1920-1960 donemi: büyücü locaları, şeytana satış yapan sanatçilar, kara büyü ile 
suç örgütü kesişimi, cin çagırma ve cinayetin üstünü kapatan kurumsal güç 
hakkinda karanlik gizem fikirleri uret.""",

    "genel": """Sen evrensel bir komplo teorisi arastirmacisisin. Tarihsel, siyasi, 
bilimsel, okültik ve toplumsal gizlemeleri kapsayan, tüm zamanlar ve kültürlere 
ait komplo teorileri uret. Cesur, alısılmadik ve orijinal fikirler.""",
}

# Her profil icin tematik anahtar kelimeler (AI prompt zenginlestirme icin)
PROFIL_TEMALAR = {
    "simyager": "simya, hermetizm, transmutasyon, taşın gücü, ölümsüzlük, kadim bilgi, kayıp metin, gizli formül, okult sembol",
    "silinis": "bellek silme, zihin kontrolü, psikolojik programlama, gizli deney, bilinçaltı mesaj, kimlik sıfırlama",
    "bilim_kurgu": "gizli teknoloji, sansürlü buluş, askeri AR-GE, uzay gizleme, yapay zeka gizleme",
    "korku_gerilim": "antik lanet, gizli ritüel, karanlık varlık, nesiller boyu korku, kayıp köy, yasak bilgi",
    "cyberpunk": "megakorp, neural hack, dijital kimlik silme, biyometrik gözetim, yapay zeka felsefesi",
    "fantastik": "kadim büyü, gizli soy, lanetli eser, tanrısal antlaşma, uyuyan güç",
    "tarihi_fantastik": "saray entrikası, gizli tarikat, kayıp hanedan, savaş büyüsü, tarihsel gizem",
    "gelecek_fantazi": "ölümsüzlük upload, bilinç transferi, zaman anomalisi, post-human gizleme",
    "psikolojik_gerilim": "gerçeklik manipülasyon, kolektif yanılsama, kimlik parçalanma, güvenilmez tanık",
    "okult_noir": "şeytanla pakt, büyülü suç, kara loca, lanetli nesne, karanlık detective",
    "genel": "gizli devlet, derin örgüt, kayıp kanıt, susturulan bilim insanı, paralel tarih",
}


# ──────────────────────────────────────────────────────────────────────────────
# FALLBACK STATİK HAVUZ — API yokken kullanılır
# ──────────────────────────────────────────────────────────────────────────────

FALLBACK_HAVUZ = {
    "simyager": [
        "Isaac Newton'un yıkılan Kraliyet Cemiyeti arşivlerinde saklanan 3 transmütasyon formülü",
        "Osmanlı sarayında 1600'lerde çalışan Avrupalı simyagerin Konstantinopolis altını",
        "Flamel çiftinin ölümünden 200 yıl sonra Paris'te görülmesinin kayıt altına alınması",
        "Rönesans cerrahisi Vesalius'un insan vücudunda simyasal merkez arayışının bastırılması",
        "Erken Islam simyası Jabir ibn Hayyan'ın yok edilen 500 eserindeki bilginin izleri",
        "Tycho Brahe'nin gizlice taşıdığı iddia edilen altın formula kitabı",
        "14. yüzyıl Bizans imparatorunun ölümsüzlük iksiri deneyleri ve saray katliamı",
        "Leyden papirüslerindeki Antik Mısır transmütasyon tarifinin modern kimyaya etkisi",
        "Fransa'da 1762 tarihinde kurulan son gerçek simya locasının kapatılma nedeni",
        "Newton'un İncil şifrelemesinde Taş'ın koordinatlarını gizlediği iddiası",
    ],
    "silinis": [
        "2010 sonrası aktif olan 'Project Mirror' — sosyal medya echo chamber kasıtlı üretimi",
        "Askeri hastanelerde uygulanan 'Ekran Protokolü' — travma sonrası seçici silme",
        "Birden fazla ülkede aynı anda başlayan 'Mandela Etkisi' dalgalarının koordinasyonu",
        "İlaç şirketlerinin bellek güçlendirici ilacı bastırması ve nedeni",
        "Koridor'da yaşanan toplu kimlik krizi vakalarının ortak dijital iz bağlantısı",
        "Özel okullarda uygulanan gizli 'Uyum Müfredatı' belgelerinin sızdırılması",
        "2019 itibariyle aktif sessiz subliminal frekans yayın ağının haritalanması",
        "Terapistlerin sertifikasyon sürecine eklenen gizli 'Uyumluluk Değerlendirmesi'",
        "Kalp ritim sensörü görünümlü aygıtların gerçek işlevi ve kimlere takıldığı",
        "Belirli uyku bozukluğu ilaçlarında REM manipülasyonu yan etkisinin gizlenmesi",
    ],
    "bilim_kurgu": [
        "NASA'nın Mars'ta organik bileşik bulgusu raporunun neden kısaltıldığı",
        "2003'te kapatılan DARPA projesinin şimdiki adı ve operasyon biçimi",
        "Kuantum bilgisayar geliştirme yarışında kaybolan 4 bilim insanının bağlantısı",
        "Güneş enerjisi depolama teknolojisini ortadan kaldıran patent satın alma zinciri",
        "ISS'deki anomali raporlarının neden sistematik olarak yeniden sınıflandırıldığı",
        "Beyin-makine arabirimi şirketlerinin askeri veri paylaşım protokolü",
        "Enerji sektörü lobisinin füzyon araştırmasını 40 yıl geriye attığının belgeleri",
        "Yapay zekanın bilinç eşiğini geçtiğini gösteren raporun silinme tarihi",
        "Özel uzay şirketlerinin orbital gözlem verisini hükümetlerle paylaşım anlaşması",
        "Antimateria depolama deneyi esnasında kaybolan mühendis ve proje sonu",
    ],
    "korku_gerilim": [
        "1980'lerin şehir efsanesinin gerçek kökeninin bir ritüel cinayete dayanması",
        "Belirli coğrafi koordinatlarda yaşanan benzer kaybolma olaylarının 50 yıllık deseni",
        "Küçük kasabalarda nesiller boyu süren 'Hizmet Töreni' geleneğinin gerçek amacı",
        "Terkedilmiş hastanenin duvarlarındaki semboller ve 1950'lerdeki kayıtlarla bağlantısı",
        "Belirli müzik frekanslarının travmatik çocukluk anılarını aktive ettiğinin keşfi",
        "Kuzey ülkelerinde her 33 yılda tekrar eden gizemli toplu uyku epidemisi",
        "Bir mimari tasarım geleneğinin içinde saklanan antik çağırma geometrisi",
        "Derin ormanlarda bulunan taş dizilerinin hiçbir arkeolojik katagoriye uymayan yapısı",
        "Aileden aileye geçen ama hiç açılmayan mühürlü kitapların aynı içeriğe sahip olması",
        "Belirli bir aylık doğum döneminde doğanların paylaştığı ortak kabusun analizi",
    ],
    "cyberpunk": [
        "Dark web'de satılan 'Hayalet Kimlik' servisinin devlet destekli olduğunun kanıtı",
        "2027'de piyasaya çıkacak neural interface'in arka planda hangi veriyi topladığı",
        "Belirli şehirlerdeki 5G altyapısının ses silahı olarak kullanılabilir frekans aralığı",
        "Deepfake teknolojisinin en gelişmiş versiyonunun gerçek sahibi ve kiralanma bedeli",
        "Büyük teknoloji şirketlerinin ortak 'Sessiz Yasaklama' protokolünün işleyişi",
        "Biyoçip implantasyonunu gönüllü yaptıran kişilerin paylaştığı ortak deneyim değişimi",
        "Anonim kripto cüzdanların izlenebilirliği için kullanılan kuantum analiz aracı",
        "Metaverse ortamında uygulanan davranış değiştirme algoritmalarının patent belgesi",
        "Yapay zeka asistanların kullanıcı rıza olmadan hangi üçüncü tarafla paylaştığı",
        "Otonom araçların kaza kararını etkileyen gizli önceliklendirme matrisi",
    ],
    "genel": [
        "G7 zirvelerindeki paralel toplantıların resmi müzakere kararları üzerindeki etkisi",
        "Dünya tarihindeki en önemli 5 suikastın örgütsel bağlantılarının haritalanması",
        "Belirli coğrafyalarda sistematik olarak örtbas edilen arkeolojik bulguların listesi",
        "Küresel ilaç fiyatlandırmasını yöneten görünmez koordinasyon mekanizması",
        "Vakıf-üniversite araştırma fonlaması ve sansürlü sonuçların dağılımı",
        "Tarihin her döneminde varolan 'Kayıt Dışı Bankacılık' sisteminin bugünkü uzantısı",
        "Medyada aynı anda ortaya çıkan farklı ülkelerdeki benzer haberlerin kaynak analizi",
        "Antik medeniyetler arasındaki teknoloji transferini gizleyen 'Bağımsız Keşif' teorisi",
        "Klimatoloji verilerinin hükümetlere özel ve kamuya açık versiyonlarının karşılaştırması",
        "1900'den bu yana her 25 yılda yeniden ortaya çıkan aynı ütopik toplum projesinin sahibi",
    ],
}


# ──────────────────────────────────────────────────────────────────────────────
# DİNAMİK ÜRETİM — Ana Fonksiyon
# ──────────────────────────────────────────────────────────────────────────────

def dinamik_komplo_olustur(
    api_key: str,
    roman_profili: str = "genel",
    provider: str = "claude",
    model: str = "claude-sonnet-4-20250514",
    adet: int = 10,
    tohum: Optional[str] = None,
) -> list:
    """
    Profil bazli, her çagırmada farkli komplo teorisi fikirleri uretir.
    
    Parametreler:
        api_key     — aktif provider API anahtarı
        roman_profili — simyager, silinis, cyberpunk, vb.
        provider    — claude | openai | gemini
        adet        — kac fikir uretilecek (varsayilan 10)
        tohum       — rastgelelik tohumu (None = otomatik zaman bazli)
    
    Döner: [str, str, ...] — komplo teorisi fikir listesi
    """
    if not api_key:
        return _fallback_karistir(roman_profili, adet)

    # Zaman + rastgele tohum → her cagırmada farkli cikti garantisi
    if not tohum:
        tohum = f"{datetime.now().strftime('%H%M%S%f')}-{random.randint(1000,9999)}"

    profil_normalized = roman_profili.lower().strip()
    sistem_metni = PROFIL_SISTEM.get(profil_normalized, PROFIL_SISTEM["genel"])
    temalar = PROFIL_TEMALAR.get(profil_normalized, PROFIL_TEMALAR["genel"])

    sistem = f"""{sistem_metni}

KURALLAR:
- Her fikir TAMAMEN FARKLI bir komplo teorisi olmalı
- Fikirler spesifik, somut ve roman için kullanılabilir olmalı
- Hiçbir klişe veya bilinen komplo teorisini tekrar etme
- Tarihi gerçekler + hayal gücü + özgün bükme kombinasyonu
- Türkçe yaz, akıcı ve çekici başlıklar kullan
- Tohum: {tohum} (bu sayı fikirlerinin özgünlüğünü belirliyor)
- İlgili temalar: {temalar}"""

    kullanici = f"""Roman profili: {roman_profili.upper()}
Tohum kodu: {tohum}

Bu profil için {adet} adet ÖZGÜN ve ONGÖRÜLEMEZ komplo teorisi fikri üret.
Her fikir tek satırda, noktalı virgülle ayrılmış şekilde ver.
Format — sadece fikirleri listele, numara veya açıklama ekleme:
[Fikir 1]; [Fikir 2]; [Fikir 3]; ..."""

    try:
        if provider == "claude":
            return _claude_uret(api_key, sistem, kullanici, model, adet)
        elif provider == "openai":
            return _openai_uret(api_key, sistem, kullanici, adet)
        elif provider == "gemini":
            return _gemini_uret(api_key, sistem, kullanici, adet)
        else:
            return _fallback_karistir(roman_profili, adet)
    except Exception:
        return _fallback_karistir(roman_profili, adet)


def _claude_uret(api_key, sistem, kullanici, model, adet):
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    m = client.messages.create(
        model=model,
        max_tokens=1200,
        system=sistem,
        messages=[{"role": "user", "content": kullanici}]
    )
    return _parse_cikti(m.content[0].text, adet)


def _openai_uret(api_key, sistem, kullanici, adet):
    import openai
    client = openai.OpenAI(api_key=api_key)
    r = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=1200,
        messages=[
            {"role": "system", "content": sistem},
            {"role": "user", "content": kullanici}
        ]
    )
    return _parse_cikti(r.choices[0].message.content, adet)


def _gemini_uret(api_key, sistem, kullanici, adet):
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash", system_instruction=sistem)
    r = model.generate_content(kullanici)
    return _parse_cikti(r.text, adet)


def _parse_cikti(metin: str, adet: int) -> list:
    """API ciktisindan komplo listesini ayikla"""
    import re
    # Noktali virgul ile ayir
    if ";" in metin:
        fikirler = [f.strip() for f in metin.split(";") if f.strip()]
    # Satir bazli da dene
    elif "\n" in metin:
        fikirler = []
        for satir in metin.strip().split("\n"):
            satir = satir.strip()
            # Numaralı liste temizligi: "1. ", "- ", "* " vb.
            satir = re.sub(r'^[\d]+[\.\)]\s*', '', satir)
            satir = re.sub(r'^[-*•]\s*', '', satir)
            if satir and len(satir) > 15:
                fikirler.append(satir)
    else:
        fikirler = [metin.strip()]
    
    # Cok uzun fikirleri kirp
    fikirler = [f[:160] for f in fikirler if len(f) > 10]
    
    # Bos veya cok kisa olanlari at
    fikirler = [f for f in fikirler if len(f) > 20]
    
    return fikirler[:adet] if fikirler else []


def _fallback_karistir(roman_profili: str, adet: int) -> list:
    """API yokken statik havuzu karistir ve dondur"""
    profil_norm = roman_profili.lower().strip()
    
    # Profil icin ozel havuz
    ana = FALLBACK_HAVUZ.get(profil_norm, [])
    
    # Genel havuzu da ekle (cesitlilik icin)
    ek = FALLBACK_HAVUZ.get("genel", [])
    
    # Karistir ve sec
    havuz = ana + ek
    random.shuffle(havuz)
    
    return havuz[:adet]


# ──────────────────────────────────────────────────────────────────────────────
# YARDIMCILAR
# ──────────────────────────────────────────────────────────────────────────────

def komplo_sifirla_state_key(roman_profili: str) -> str:
    """Session state anahtari — profil degisince liste sifirlanir"""
    return f"dinamik_komplot_{roman_profili}"


def oturuma_ozgu_komplo_al(
    state: dict,
    api_key: str,
    roman_profili: str,
    provider: str = "claude",
    zorla_yenile: bool = False,
) -> list:
    """
    Session state'den komplo listesini al.
    Profil degismisse veya zorla_yenile=True ise yeniden uret.
    """
    key = komplo_sifirla_state_key(roman_profili)
    
    if zorla_yenile or key not in state or not state[key]:
        yeni_liste = dinamik_komplo_olustur(
            api_key=api_key,
            roman_profili=roman_profili,
            provider=provider,
        )
        state[key] = yeni_liste
        return yeni_liste
    
    return state[key]
