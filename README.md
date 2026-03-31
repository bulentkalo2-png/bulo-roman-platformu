# BULO ROMAN PLATFORMU v1.1

**Türkçe Roman Yazma & Geliştirme Platformu**  
Gölge Yazar · ORACLE Araştırma · Canon Engine · Fikir Motoru · Roman Geliştirici

---

## 📖 Nedir?

Bulo Roman Platformu, komplo teorisi temelli Türkçe roman yazmak için tasarlanmış uçtan uca bir yazarlık platformudur.

**Fikir → Tohum → Sinopsis → İncil → Taslak → Bölüm Yazımı → Kitap**

---

## ✨ Özellikler

| Modül | Açıklama |
|-------|----------|
| 🔥 **Fikir Motoru** | Profil bazlı dinamik komplo teorisi kombinasyonları, roman tohumu üretimi |
| 📝 **Roman Geliştir** | Tohum → Sinopsis → İncil → Gerilim Eğrisi → Sıralı Bölüm Yazımı → Kitap |
| ✍️ **Yaratıcı Atölye** | 7 analiz modu: imla, devam yazımı, show/tell, tam analiz, karakter derinlik |
| 🔮 **Araştırma** | Stanford STORM entegrasyonu, hızlı Claude/GPT/Gemini araştırması |
| 🏛️ **Canon Engine** | Roman tutarlılık motoru: zaman haritası, karakter bilgi takibi, çelişki tespiti |
| ⚙️ **Pipeline** | 6 aşamalı roman yazım akışı |
| 📁 **Arşiv** | Tüm kayıtların kategorize arşivi |

---

## 🤖 Desteklenen AI Sağlayıcıları

- 🟣 **Claude** (Anthropic) — Varsayılan
- 🟢 **GPT-4o** (OpenAI)
- 🔵 **Gemini 2.0 Flash** (Google)

---

## 🚀 Kurulum

### Gereksinim
- Python 3.10+
- Windows 10/11 (macOS/Linux için `launcher.py` yerine doğrudan `streamlit run app.py`)

### Adımlar

```bash
# 1. Repoyu klonla
git clone https://github.com/bulentkalo2-png/bulo-roman-platformu.git
cd bulo-roman-platformu

# 2. Sanal ortam oluştur
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # macOS/Linux

# 3. Paketleri kur
pip install -r requirements.txt

# 4. Çalıştır
streamlit run app.py
```

### Windows - Tek Tıkla Başlatma
```
BASLAT.bat → çift tıkla
```
İlk açılışta `.venv` otomatik oluşturulur, paketler kurulur, platform başlar.

---

## 🔑 API Key Ayarı

Uygulamayı başlattıktan sonra Sidebar > API AYARLARI bölümüne gir:
- **Claude**: `sk-ant-...`
- **OpenAI**: `sk-...`
- **Gemini**: `AIza...`

Ya da ortam değişkeni olarak:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

---

## 📁 Proje Yapısı

```
bulo-roman-platformu/
├── app.py                    — Ana Streamlit uygulaması (7 modül)
├── launcher.py               — Windows native pencere başlatıcı
├── requirements.txt
│
├── core/
│   ├── analysis_engine.py    — Gölge Yazar analiz motoru (9 mod)
│   ├── document_engine.py    — PDF/TXT bölüm yükleme
│   └── BULO_WRITING_SKILL.md — Yazarlık anayasası v2.0
│
├── modules/
│   ├── canon_db.py           — SQLite canon hafıza motoru
│   ├── fikir_motoru.py       — Tohum üreticisi
│   ├── dinamik_komplo.py     — Profil bazlı dinamik komplo listesi
│   ├── roman_gelistirici.py  — Sinopsis → Kitap pipeline
│   ├── anti_slop_tr.py       — Türkçe AI klişe dedektörü
│   ├── kayit_sistemi.py      — Merkezi arşiv motoru
│   └── leak_detector.py      — Karakter bilgi sızıntı kontrolü
│
└── oracle/
    └── storm_engine.py       — Stanford STORM araştırma motoru
```

---

## 🎭 Roman Profilleri

| Profil | Tür |
|--------|-----|
| ⚗️ Simyager | Hermetik thriller, 1890s+2020s dual-timeline |
| 🌀 Siliniş | Psikolojik distopya, güvenilmez anlatıcı |
| 🚀 Bilim Kurgu | Hard SF, spekülatif teknoloji |
| 🩸 Korku/Gerilim | Kozmik korku, atmosferik |
| 🤖 Cyberpunk | Megakorp, neural-hack, neon noir |
| 🏰 Tarihi Fantastik | Gerçek tarih + fantastik unsur |
| 🌌 Gelecek Fantazisi | Post-singularity, transhumanizm |
| 🧠 Psikolojik Gerilim | Gerçeklik kayması |
| 🕯️ Okült Noir | 1920-1960 karanlık gizem |

---

## 📜 Lisans

MIT License — Özgürce kullanabilirsin.

---

*Geliştirici: Bülent Kalaycıoğlu (Bulo) · İstanbul · 2026*
