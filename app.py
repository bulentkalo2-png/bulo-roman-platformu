# -*- coding: utf-8 -*-
"""
BULO ROMAN PLATFORMU v1.1
Ana Streamlit uygulamasi — 6 modul, tek cati
Golge Yazar v3.0 + ORACLE + Canon Engine + Fikir Motoru + Pipeline + Arsiv
"""

import os, sys, json, re, time, threading, subprocess
from pathlib import Path
from datetime import datetime

import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

try:
    from modules.kayit_sistemi import (
        root_ayarla, tohum_kaydet, arastirma_kaydet, analiz_kaydet,
        bolum_kaydet, roman_incili_kaydet, canon_raporu_kaydet,
        export_kaydet, arsiv_listele, arsiv_istatistik, kayit_oku, kayit_sil
    )
    root_ayarla(ROOT)
    _KS_OK = True
except Exception:
    _KS_OK = False

st.set_page_config(
    page_title="BULO ROMAN PLATFORMU",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap');
html,body,[class*="css"]{font-family:'JetBrains Mono',monospace!important}
.stApp{background:#07090f}
[data-testid="stSidebar"]{background:#0d1117!important;border-right:1px solid #1e2530!important}
[data-testid="stSidebar"] div[data-testid="stRadio"] label{
  background:#0d1117!important;border:1px solid #21262d!important;border-radius:6px;
  padding:8px 14px!important;margin:3px 0!important;color:#c9d1d9!important;cursor:pointer;transition:all .2s}
[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover{border-color:#58a6ff!important;color:#58a6ff!important}
div[data-testid="metric-container"]{background:#0d1117!important;border:1px solid #21262d!important;border-radius:8px!important;padding:12px 16px!important}
div[data-testid="metric-container"] label{color:#8b949e!important;font-size:10px!important}
div[data-testid="metric-container"] [data-testid="stMetricValue"]{color:#58a6ff!important}
.stButton>button{background:#161b22!important;border:1px solid #30363d!important;color:#c9d1d9!important;border-radius:6px!important;font-family:'JetBrains Mono',monospace!important;transition:all .2s}
.stButton>button:hover{border-color:#58a6ff!important;color:#58a6ff!important;background:#0d2139!important}
.stButton>button[kind="primary"]{background:#1f6feb!important;border-color:#1f6feb!important;color:white!important}
.stTextArea textarea,.stTextInput input,.stSelectbox select{background:#0d1117!important;border:1px solid #30363d!important;color:#c9d1d9!important;border-radius:6px!important;font-family:'JetBrains Mono',monospace!important}
[data-testid="stExpander"]{background:#0d1117!important;border:1px solid #21262d!important;border-radius:8px!important}
.plat-header{background:linear-gradient(135deg,#0d1117 0%,#161b22 100%);border:1px solid #21262d;border-radius:10px;padding:14px 20px;margin-bottom:18px}
.plat-title{font-size:1.4rem;font-weight:700;color:#58a6ff;margin:0}
.plat-subtitle{font-size:.78rem;color:#8b949e;margin:0;letter-spacing:2px;text-transform:uppercase}
.result-box{background:#0d1117;border:1px solid #30363d;border-left:3px solid #58a6ff;border-radius:0 8px 8px 0;padding:16px;margin:10px 0;white-space:pre-wrap;font-family:'Crimson Text',serif!important;font-size:16px;line-height:1.8;color:#e6edf3}
.warn-box{background:#0d1117;border:1px solid #d29922;border-left:3px solid #d29922;border-radius:0 8px 8px 0;padding:12px 16px;margin:6px 0;color:#d29922;font-size:13px}
.error-box{background:#0d1117;border:1px solid #f85149;border-left:3px solid #f85149;border-radius:0 8px 8px 0;padding:12px 16px;margin:6px 0;color:#f85149;font-size:13px}
.ok-box{background:#0d1117;border:1px solid #3fb950;border-left:3px solid #3fb950;border-radius:0 8px 8px 0;padding:12px 16px;margin:6px 0;color:#3fb950;font-size:13px}
.sec-label{font-size:10px;color:#8b949e;letter-spacing:3px;text-transform:uppercase;margin:16px 0 8px}
.token-badge{display:inline-block;background:#161b22;border:1px solid #30363d;border-radius:4px;padding:2px 8px;font-size:11px;color:#8b949e}
</style>
""", unsafe_allow_html=True)

# ── Roman Profilleri ─────────────────────────────────────────────────────────
PROFILLER = [
    "simyager", "silinis",
    "bilim_kurgu", "korku_gerilim", "fantastik",
    "cyberpunk", "tarihi_fantastik", "gelecek_fantazi",
    "psikolojik_gerilim", "okult_noir", "genel",
]
PROFIL_ETIKET = {
    "simyager":           "⚗️  Simyager (Aktif Roman)",
    "silinis":            "🌀  Silinis (Aktif Roman)",
    "bilim_kurgu":        "🚀  Bilim Kurgu",
    "korku_gerilim":      "🩸  Korku / Gerilim",
    "fantastik":          "🧙  Fantastik",
    "cyberpunk":          "🤖  Cyberpunk",
    "tarihi_fantastik":   "🏰  Tarihi Fantastik",
    "gelecek_fantazi":    "🌌  Gelecek Fantazisi",
    "psikolojik_gerilim": "🧠  Psikolojik Gerilim",
    "okult_noir":         "🕯️  Okult Noir",
    "genel":              "📝  Genel Yazarlik",
}

# ── Session State ─────────────────────────────────────────────────────────────
def state_init():
    defaults = {
        "api_key":          "",
        "openai_api_key":   "",
        "gemini_api_key":   "",
        "api_provider":     "claude",
        "roman_profili":    "simyager",
        "aktif_modul":      "🔥 Fikir Motoru",
        "belge":            None,
        "bolumler":         [],
        "secili_bolum":     0,
        "son_analiz":       {},
        "onceki_ozet":      "",
        "manuel_metin":     "",
        "son_tohum":        {},
        "son_kombinasyon":  {},
        "dinamik_komplo_listesi": [],
        "dinamik_komplo_profil":  "",   # hangi profil icin uretildi
        "manuel_komplo_sec":      "",   # secilen komplo
        "manuel_tur_sec":         "",
        "manuel_donem_sec":       "",
        "canon_db":         None,
        "pipeline_durum":   {},
        # Roman Geliştirici
        "rg_proje":         {},       # aktif geliştirici projesi
        "rg_sinopsis":      {},
        "rg_incil":         {},
        "rg_taslak":        {},
        "rg_yazilan_ozetler": [],     # bölüm bağlam zinciri
        "rg_aktif_bolum":   1,        # sıradaki yazılacak bölüm
        "rg_hedef_kelime":  80000,    # hedef kelime sayısı
        "rg_ark_tipi":      "klasik_3_perde",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

state_init()

# ── API Yardımcıları ──────────────────────────────────────────────────────────
def get_api_key(provider=""):
    if not provider:
        provider = st.session_state.get("api_provider", "claude")
    if provider == "claude":
        k = st.session_state.get("api_key", "").strip()
        return k or os.environ.get("ANTHROPIC_API_KEY", "")
    elif provider == "openai":
        k = st.session_state.get("openai_api_key", "").strip()
        return k or os.environ.get("OPENAI_API_KEY", "")
    elif provider == "gemini":
        k = st.session_state.get("gemini_api_key", "").strip()
        return k or os.environ.get("GEMINI_API_KEY", "")
    return ""

def aktif_provider():
    return st.session_state.get("api_provider", "claude")

def api_key_gerekli():
    if not get_api_key():
        prov = aktif_provider()
        st.markdown(
            f'<div class="error-box">⚠ {prov.upper()} API key girilmedi — Sidebar > API Ayarları</div>',
            unsafe_allow_html=True
        )
        st.stop()

def bolum_metni(idx):
    if st.session_state.bolumler and idx < len(st.session_state.bolumler):
        return st.session_state.bolumler[idx].metin
    return ""

def canon_db_al():
    if st.session_state.canon_db is None:
        try:
            from modules.canon_db import CanonDB
            st.session_state.canon_db = CanonDB(str(ROOT / "data" / "canon.db"))
        except Exception as e:
            st.error(f"Canon DB baslatılamadı: {e}")
            return None
    return st.session_state.canon_db

def api_call_claude(sistem, kullanici, max_tok=4000):
    import anthropic
    client = anthropic.Anthropic(api_key=get_api_key("claude"))
    m = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=max_tok,
        system=sistem,
        messages=[{"role": "user", "content": kullanici}],
    )
    return m.content[0].text, m.usage.input_tokens, m.usage.output_tokens

def api_call_openai(sistem, kullanici, max_tok=4000):
    import openai
    client = openai.OpenAI(api_key=get_api_key("openai"))
    resp = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=max_tok,
        messages=[
            {"role": "system", "content": sistem},
            {"role": "user", "content": kullanici},
        ],
    )
    m = resp.choices[0].message.content
    return m, resp.usage.prompt_tokens, resp.usage.completion_tokens

def api_call_gemini(sistem, kullanici, max_tok=4000):
    import google.generativeai as genai
    genai.configure(api_key=get_api_key("gemini"))
    model = genai.GenerativeModel(
        "gemini-2.0-flash",
        system_instruction=sistem,
    )
    resp = model.generate_content(kullanici)
    return resp.text, 0, 0

def api_call(sistem, kullanici, max_tok=4000):
    prov = aktif_provider()
    if prov == "openai":
        return api_call_openai(sistem, kullanici, max_tok)
    elif prov == "gemini":
        return api_call_gemini(sistem, kullanici, max_tok)
    else:
        return api_call_claude(sistem, kullanici, max_tok)

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
MODULLER = [
    "🔥 Fikir Motoru", "📝 Roman Geliştir", "✍️ Yaratıcı Atölye", "🔮 Araştırma",
    "🏛️ Canon Engine", "⚙️ Pipeline", "📁 Arşiv"
]

with st.sidebar:
    st.markdown("## 📖 BULO ROMAN")
    st.markdown('<p style="font-size:10px;color:#8b949e;letter-spacing:2px">PLATFORM v1.1</p>', unsafe_allow_html=True)
    st.divider()

    aktif_idx = MODULLER.index(st.session_state.aktif_modul) if st.session_state.aktif_modul in MODULLER else 0
    modul = st.radio("MODÜL", MODULLER, index=aktif_idx, label_visibility="visible")
    st.session_state.aktif_modul = modul
    st.divider()

    st.markdown('<p class="sec-label">Roman Profili</p>', unsafe_allow_html=True)
    mevcut = st.session_state.roman_profili if st.session_state.roman_profili in PROFILLER else "simyager"
    profil = st.selectbox(
        "Profil", PROFILLER,
        index=PROFILLER.index(mevcut),
        format_func=lambda p: PROFIL_ETIKET.get(p, p),
        label_visibility="collapsed",
    )
    st.session_state.roman_profili = profil
    st.divider()

    st.markdown('<p class="sec-label">API AYARLARI</p>', unsafe_allow_html=True)
    prov = st.radio(
        "Provider",
        ["claude", "openai", "gemini"],
        index=["claude", "openai", "gemini"].index(st.session_state.get("api_provider", "claude")),
        format_func=lambda p: {"claude": "🟣 Claude (Anthropic)", "openai": "🟢 GPT (OpenAI)", "gemini": "🔵 Gemini (Google)"}.get(p, p),
        label_visibility="collapsed",
    )
    st.session_state.api_provider = prov

    if prov == "claude":
        v = st.text_input("Anthropic API Key", type="password",
                          value=st.session_state.api_key, placeholder="sk-ant-...")
        if v: st.session_state.api_key = v
    elif prov == "openai":
        v = st.text_input("OpenAI API Key", type="password",
                          value=st.session_state.openai_api_key, placeholder="sk-...")
        if v: st.session_state.openai_api_key = v
    elif prov == "gemini":
        v = st.text_input("Gemini API Key", type="password",
                          value=st.session_state.gemini_api_key, placeholder="AIza...")
        if v: st.session_state.gemini_api_key = v

    if get_api_key():
        st.markdown(f'<div class="ok-box" style="font-size:10px;padding:4px 10px">✅ {prov.upper()} baglı</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="warn-box" style="font-size:10px;padding:4px 10px">⚠ Key girilmedi</div>', unsafe_allow_html=True)

    db = canon_db_al()
    if db:
        istat = db.istatistik(profil)
        st.divider()
        st.markdown(f'<p class="sec-label">CANON — {profil.upper()[:8]}</p>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Gercek", istat["gercek_sayisi"])
            st.metric("Karakter", istat["karakter_sayisi"])
        with c2:
            st.metric("Olay", istat["olay_sayisi"])
            r = "🔴" if istat["acik_celiski"] > 0 else "🟢"
            st.metric("Celiski", f"{r} {istat['acik_celiski']}")

# ── MODÜL 1 — FİKİR MOTORU ───────────────────────────────────────────────────
def modul_fikir():
    st.markdown('<div class="plat-header"><p class="plat-title">🔥 FİKİR MOTORU</p><p class="plat-subtitle">Komplo × Tür × Dönem — Roman Tohumu</p></div>', unsafe_allow_html=True)

    try:
        from modules.fikir_motoru import (
            KOMPLO_HAVUZLARI, TUR_HAVUZU, DONEM_HAVUZU,
            KARAKTER_ARKETİPLERİ, kombinasyon_sec, roman_tohumu_uret
        )
    except Exception as e:
        st.error(f"Fikir Motoru yuklenemedi: {e}")
        return

    profil = st.session_state.roman_profili
    col_a, col_b = st.columns([1, 1])

    with col_a:
        st.markdown('<p class="sec-label">KOMBİNASYON</p>', unsafe_allow_html=True)
        mod_sec = st.radio("Secim", ["🎲 Rastgele", "✏️ Manuel"], horizontal=True, label_visibility="collapsed")

        if mod_sec == "🎲 Rastgele":
            if st.button("🎲 Yeni Kombinasyon", use_container_width=True):
                st.session_state.son_kombinasyon = kombinasyon_sec(roman_profili=profil)
            k = st.session_state.get("son_kombinasyon", {})
            if k:
                with st.container(border=True):
                    st.markdown(f"**Komplo:** {k.get('komplo','—')}")
                    st.markdown(f"**Tür:** {k.get('tur','—')}")
                    st.markdown(f"**Dönem:** {k.get('donem','—')}")
                    st.markdown(f"**Arketip:** {k.get('arketip','—')}")
        else:
            # ── Dinamik Komplo Listesi ────────────────────────────────────
            try:
                from modules.dinamik_komplo import (
                    oturuma_ozgu_komplo_al, dinamik_komplo_olustur,
                    FALLBACK_HAVUZ, TUR_HAVUZU as DIN_TUR, DONEM_HAVUZU as DIN_DONEM
                )
                _din_ok = True
            except Exception as _din_err:
                _din_ok = False
                from modules.fikir_motoru import KOMPLO_HAVUZLARI, TUR_HAVUZU as DIN_TUR, DONEM_HAVUZU as DIN_DONEM

            # Profil degistiyse listeyi sifirla
            if st.session_state.get("dinamik_komplo_profil") != profil:
                st.session_state.dinamik_komplo_listesi = []
                st.session_state.dinamik_komplo_profil = profil
                st.session_state.manuel_komplo_sec = ""

            # Yenile butonu ve profil etiketi
            yenile_col, info_col = st.columns([2, 3])
            with yenile_col:
                yenile_tiklandi = st.button(
                    "🔄 Fikirleri Yenile",
                    use_container_width=True,
                    help="Her tiklamada AI yeni komplo teorileri uretir",
                )
            with info_col:
                if get_api_key():
                    st.markdown(
                        f'<div class="ok-box" style="font-size:10px;padding:4px 10px">🧠 {aktif_provider().upper()} ile uretiliyor · Profil: {profil}</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        '<div class="warn-box" style="font-size:10px;padding:4px 10px">⚠ API key yok — statik liste kullanılıyor</div>',
                        unsafe_allow_html=True
                    )

            # Liste bos veya yenile tiklandiysa uret
            if yenile_tiklandi or not st.session_state.dinamik_komplo_listesi:
                if get_api_key() and _din_ok:
                    with st.spinner("🧠 Yeni komplo fikirleri üretiliyor..."):
                        try:
                            liste = dinamik_komplo_olustur(
                                api_key=get_api_key(),
                                roman_profili=profil,
                                provider=aktif_provider(),
                                adet=10,
                            )
                            if liste:
                                st.session_state.dinamik_komplo_listesi = liste
                                st.session_state.manuel_komplo_sec = liste[0]
                        except Exception as _de:
                            # Fallback: statik + karistirilmis
                            from modules.dinamik_komplo import _fallback_karistir
                            st.session_state.dinamik_komplo_listesi = _fallback_karistir(profil, 10)
                else:
                    # API yok — fallback
                    if _din_ok:
                        from modules.dinamik_komplo import _fallback_karistir
                        st.session_state.dinamik_komplo_listesi = _fallback_karistir(profil, 10)
                    else:
                        fallback = KOMPLO_HAVUZLARI.get(profil, KOMPLO_HAVUZLARI.get("genel", []))
                        import random; random.shuffle(fallback)
                        st.session_state.dinamik_komplo_listesi = fallback[:10]

            # Komplo secim dropdown (dinamik liste)
            komplo_listesi = st.session_state.get("dinamik_komplo_listesi", [])
            if not komplo_listesi:
                komplo_listesi = ["Henuz fikir uretilmedi — Yenile tusuna basin"]

            # Secili komplo secimi koru
            mevcut_sec = st.session_state.get("manuel_komplo_sec", "")
            try:
                sec_idx = komplo_listesi.index(mevcut_sec) if mevcut_sec in komplo_listesi else 0
            except Exception:
                sec_idx = 0

            st.markdown('<p style="font-size:11px;color:#8b949e;margin:8px 0 3px">Komplo Teorisi Sec:</p>', unsafe_allow_html=True)
            komplo = st.selectbox(
                "Komplo Sec",
                komplo_listesi,
                index=sec_idx,
                label_visibility="collapsed",
                key=f"komplo_dd_{profil}",
            )
            st.session_state.manuel_komplo_sec = komplo

            # Serbest yazim secenegi
            serbest_yaz = st.checkbox("✏️ Kendim yazayim", key="serbest_komplo_cb")
            if serbest_yaz:
                komplo = st.text_area(
                    "Kendi Komplo Teorini Yaz",
                    value=komplo,
                    height=80,
                    label_visibility="visible",
                    key="serbest_komplo_txt",
                )

            # Tur ve donem secimi
            tur = st.selectbox("Tur", list(DIN_TUR) if isinstance(DIN_TUR, list) else DIN_TUR, label_visibility="visible")
            donem_secenekler = list(DIN_DONEM.keys()) if isinstance(DIN_DONEM, dict) else DIN_DONEM
            donem = st.selectbox("Donem", donem_secenekler, label_visibility="visible")

            if st.button("✅ Kombinasyonu Kaydet", use_container_width=True, type="primary"):
                if komplo and komplo != "Henuz fikir uretilmedi — Yenile tusuna basin":
                    st.session_state.son_kombinasyon = kombinasyon_sec(
                        roman_profili=profil, komplo=komplo, tur=tur, donem=donem
                    )
                    st.success("✅ Kombinasyon kaydedildi!")
                    st.session_state.manuel_komplo_sec = komplo
                else:
                    st.warning("Gecerli bir komplo secin veya yazin")

        st.divider()
        api_tamam = bool(get_api_key())
        kombinasyon_var = bool(st.session_state.get("son_kombinasyon"))
        uret_btn = st.button(
            "🚀 Roman Tohumu Üret", use_container_width=True, type="primary",
            disabled=not api_tamam or not kombinasyon_var
        )
        if not api_tamam:
            st.caption("⚠ API key gerekli")
        if not kombinasyon_var:
            st.caption("⚠ Once kombinasyon sec/uret")

        if uret_btn:
            api_key_gerekli()
            k = st.session_state.son_kombinasyon
            prov = aktif_provider()
            with st.spinner("🔮 Tohum üretiliyor..."):
                try:
                    if prov == "claude":
                        sonuc = roman_tohumu_uret(
                            api_key=get_api_key(),
                            kombinasyon=k,
                            model="claude-sonnet-4-20250514",
                        )
                    else:
                        from modules.fikir_motoru import _anayasa_yukle
                        import re as _re
                        anayasa = _anayasa_yukle()
                        sistem = f"{anayasa}\n\nGOREV: ROMAN TOHUMU URETICI\n..."
                        kullanici = f"Komplo: {k.get('komplo','')}\nTur: {k.get('tur','')}\nDonem: {k.get('donem','')}"
                        ham, _, _ = api_call(sistem, kullanici, 2500)
                        sonuc = {"ham": ham, "premise": ham[:500], "kombinasyon": k, "model_kullanim": {}}
                    st.session_state.son_tohum = sonuc
                    st.success("✅ Tohum hazir!")
                except Exception as e:
                    st.error(f"Hata: {e}")

    with col_b:
        st.markdown('<p class="sec-label">ROMAN TOHUMU</p>', unsafe_allow_html=True)
        tohum = st.session_state.get("son_tohum", {})
        if not tohum:
            st.markdown('<div class="warn-box">Henuz tohum uretilmedi.</div>', unsafe_allow_html=True)
            return

        tab1, tab2, tab3 = st.tabs(["Premise & Dunya", "Karakterler & Sir", "3 Acilis Senaryosu"])
        with tab1:
            if tohum.get("premise"):
                st.markdown("**Premise**")
                st.markdown(f'<div class="result-box">{tohum["premise"]}</div>', unsafe_allow_html=True)
            if tohum.get("world_seed"):
                st.markdown("**Dunya Tohumu**")
                st.markdown(f'<div class="result-box">{tohum["world_seed"]}</div>', unsafe_allow_html=True)
        with tab2:
            if tohum.get("characters_seed"):
                st.markdown("**Karakter Tohumlari**")
                st.markdown(f'<div class="result-box">{tohum["characters_seed"]}</div>', unsafe_allow_html=True)
            if tohum.get("mystery"):
                st.markdown("**Merkezi Sir**")
                st.markdown(f'<div class="result-box">{tohum["mystery"]}</div>', unsafe_allow_html=True)
        with tab3:
            for i, key in enumerate(["senaryo_1", "senaryo_2", "senaryo_3"], 1):
                if tohum.get(key):
                    st.markdown(f"**Senaryo {i}**")
                    st.markdown(f'<div class="result-box">{tohum[key]}</div>', unsafe_allow_html=True)

        ku = tohum.get("model_kullanim", {})
        if ku:
            st.markdown(f'<span class="token-badge">↑{ku.get("input_tokens",0)} / ↓{ku.get("output_tokens",0)} token</span>', unsafe_allow_html=True)

        # Aksiyon butonlari
        ab1, ab2 = st.columns(2)
        with ab1:
            if st.button("💾 Tohumu Kaydet", use_container_width=True):
                if _KS_OK:
                    yol = tohum_kaydet(tohum, profil)
                    st.markdown(f'<div class="ok-box">📁 KAYITLAR/fikir_motoru/{yol.name}</div>', unsafe_allow_html=True)
                else:
                    st.warning("Kayit sistemi yuklenemedi")
        with ab2:
            if st.button("🚀 Bu Tohumu Romana Dönüştür", use_container_width=True, type="primary"):
                # Projeyi Roman Gelistir modülüne aktar
                st.session_state.rg_proje = {
                    "tohum": tohum,
                    "profil": profil,
                    "baslik": tohum.get("kombinasyon",{}).get("komplo","Yeni Roman")[:50],
                    "olusturma_tarihi": datetime.now().isoformat(),
                    "asama": 1,
                }
                st.session_state.rg_sinopsis = {}
                st.session_state.rg_incil = {}
                st.session_state.rg_taslak = {}
                st.session_state.rg_yazilan_ozetler = []
                st.session_state.rg_aktif_bolum = 1
                st.session_state.aktif_modul = "📝 Roman Geliştir"
                st.rerun()
        
        st.markdown('<div class="ok-box" style="font-size:11px;margin-top:8px">💡 Tohumu Romana Dönüştür → Sinopsis → İncil → Taslak → Sıralı Bölüm Yazımı</div>', unsafe_allow_html=True)

# ── MODÜL 2 — YARATICI ATÖLYE ─────────────────────────────────────────────────
def modul_atolye():
    st.markdown('<div class="plat-header"><p class="plat-title">✍️ YARATICI ATÖLYE</p><p class="plat-subtitle">Golge Yazar · Analiz · Devam Yazimi · ANTI-SLOP</p></div>', unsafe_allow_html=True)

    try:
        from core.analysis_engine import sistem_promptu_olustur, yaniT_parse
        from core.document_engine import belge_yukle
    except Exception as e:
        st.error(f"Core moduller yuklenemedi: {e}")
        return

    profil = st.session_state.roman_profili
    col_sol, col_sag = st.columns([1, 2])

    with col_sol:
        st.markdown('<p class="sec-label">KAYNAK</p>', unsafe_allow_html=True)
        kaynak = st.radio(
            "Kaynak",
            ["📄 Dosya Yukle", "✏️ Metin Gir"],
            horizontal=True,
            label_visibility="collapsed",
            key="atolye_kaynak_radio",
        )

        metin_giris = ""

        if kaynak == "📄 Dosya Yukle":
            yuklenen = st.file_uploader("PDF veya TXT", type=["pdf", "txt"], label_visibility="collapsed")
            if yuklenen and st.button("📂 Belgeyi Yukle", use_container_width=True):
                tmp = ROOT / "data" / "tmp" / yuklenen.name
                tmp.parent.mkdir(parents=True, exist_ok=True)
                tmp.write_bytes(yuklenen.read())
                try:
                    belge = belge_yukle(str(tmp))
                    st.session_state.belge = belge
                    st.session_state.bolumler = belge.bolumler
                    st.session_state.secili_bolum = 0
                    st.success(f"✅ {len(belge.bolumler)} bolum tespit edildi")
                except Exception as e:
                    st.error(f"Hata: {e}")
        else:
            st.markdown('<p style="font-size:11px;color:#8b949e;margin-bottom:4px">Metni buraya yapistir veya yaz:</p>', unsafe_allow_html=True)
            metin_giris = st.text_area(
                "Manuel Metin Girisi",
                value=st.session_state.get("manuel_metin", ""),
                height=220,
                placeholder="Analiz, devam yazimi veya duzenleme icin metni buraya yapistir...",
                label_visibility="visible",
            )
            if metin_giris:
                st.session_state.manuel_metin = metin_giris
            col_tm1, col_tm2 = st.columns(2)
            with col_tm1:
                if st.button("🧹 Temizle", use_container_width=True):
                    st.session_state.manuel_metin = ""
                    st.rerun()
            with col_tm2:
                if metin_giris:
                    st.caption(f"{len(metin_giris.split())} kelime")

        st.divider()
        st.markdown('<p class="sec-label">BOLUM</p>', unsafe_allow_html=True)
        bolumler = st.session_state.bolumler
        if bolumler:
            secimler = [f"§{b.index+1} — {b.baslik[:28]}" for b in bolumler]
            idx = st.selectbox("Bolum", range(len(secimler)),
                               format_func=lambda i: secimler[i],
                               label_visibility="collapsed")
            st.session_state.secili_bolum = idx
            st.caption(f"{bolumler[idx].kelime_sayisi} kelime")
        elif not metin_giris:
            st.info("Dosya yukle veya metin gir")

        st.divider()
        st.markdown('<p class="sec-label">ANALİZ MODU</p>', unsafe_allow_html=True)
        MODLAR = {
            "imla":            "📝 Imla & Dilbilgisi",
            "golge_yazar":     "👻 Golge Yazar (Devam)",
            "show_dont_tell":  "👁️ Show Dont Tell",
            "full_analiz":     "🔬 Tam Analiz",
            "karakter_analiz": "👥 Karakter Analizi",
            "roman_plani":     "📋 Roman Plani",
            "bolum_yaz":       "✍️ Bolum Yaz",
        }
        mod_key = st.selectbox(
            "Mod", list(MODLAR.keys()),
            format_func=lambda k: MODLAR[k],
            label_visibility="collapsed",
        )
        max_tok = st.slider("Max Token", 1000, 8000, 4000, 500)
        analiz_btn = st.button("▶ Analizi Baslat", use_container_width=True, type="primary")

    with col_sag:
        st.markdown('<p class="sec-label">CALISMA ALANI</p>', unsafe_allow_html=True)
        if metin_giris:
            calisma_metni = metin_giris
        elif bolumler:
            calisma_metni = bolum_metni(st.session_state.secili_bolum)
        else:
            calisma_metni = ""

        if calisma_metni:
            with st.expander("📄 Mevcut Metin", expanded=False):
                st.text(calisma_metni[:2000] + ("..." if len(calisma_metni) > 2000 else ""))

        if calisma_metni:
            with st.expander("🔍 ANTI-SLOP Tarama"):
                try:
                    from modules.anti_slop_tr import tam_slop_raporu
                    rapor = tam_slop_raporu(calisma_metni)
                    skor = rapor["skor"]
                    renk = "#3fb950" if skor >= 80 else "#d29922" if skor >= 60 else "#f85149"
                    st.markdown(f'<div style="color:{renk};font-size:22px;font-weight:700">Slop Skoru: {skor}/100</div>', unsafe_allow_html=True)
                    st.caption(rapor["ozet"])
                    for b in rapor.get("kesin_ihlaller", [])[:5]:
                        st.markdown(f'<div class="error-box">"{b.ifade}" → Satir {b.satir}</div>', unsafe_allow_html=True)
                    yorgun = rapor.get("yorgun_kelimeler", [])
                    if yorgun:
                        st.caption(" · ".join([f"{k[0]}({k[1]}x)" for k in yorgun[:8]]))
                except Exception as e:
                    st.caption(f"Slop tarayici yuklenemedi: {e}")

        if analiz_btn:
            if not calisma_metni:
                st.warning("Analiz edilecek metin yok")
            else:
                api_key_gerekli()
                try:
                    ank_klasor = str(ROOT / "core")
                    sistem = sistem_promptu_olustur(
                        mod=mod_key,
                        onceki_ozet=st.session_state.onceki_ozet,
                        roman_profili=profil,
                        anayasa_klasor=ank_klasor,
                    )
                    with st.spinner(f"⚙️ {MODLAR[mod_key]} calisiyor..."):
                        ham, in_tok, out_tok = api_call(sistem, calisma_metni, max_tok)

                    sonuc = yaniT_parse(ham, mod_key)
                    st.session_state.son_analiz = sonuc
                    st.session_state.onceki_ozet = sonuc.get("ozet", "")
                    st.markdown(f'<span class="token-badge">↑{in_tok} / ↓{out_tok} token · {aktif_provider().upper()}</span>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Hata: {e}")

        sonuc = st.session_state.get("son_analiz", {})
        if sonuc:
            st.markdown("---")
            ana = sonuc.get("ana", "")
            notlar = sonuc.get("notlar", "")
            ozet = sonuc.get("ozet", "")
            if ana:
                st.markdown("**Ana Cikti**")
                st.markdown(f'<div class="result-box">{ana}</div>', unsafe_allow_html=True)
                c1, c2, c3 = st.columns(3)
                with c1:
                    if st.button("📋 Kopyala", use_container_width=True):
                        st.code(ana)
                with c2:
                    if st.button("📤 Canona Kaydet", use_container_width=True):
                        db = canon_db_al()
                        if db:
                            from modules.canon_db import Gercek
                            db.gercek_ekle(Gercek(
                                roman=profil,
                                metin=ozet[:200] if ozet else ana[:200],
                                kategori="bolum",
                                bolum_no=st.session_state.secili_bolum + 1,
                            ))
                            st.success("Canona eklendi ✅")
                with c3:
                    if st.button("💾 Arsive Kaydet", use_container_width=True):
                        if _KS_OK:
                            bl = st.session_state.bolumler
                            bl_baslik = bl[st.session_state.secili_bolum].baslik if bl else ""
                            yol = analiz_kaydet(ana, mod_key, profil, bl_baslik)
                            st.markdown(f'<div class="ok-box">📁 KAYITLAR/yaratici_atolye/{yol.name}</div>', unsafe_allow_html=True)
                        else:
                            st.warning("Kayit sistemi yuklenemedi")
            if notlar:
                with st.expander("📊 Analiz Notlari"):
                    st.markdown(notlar)
            if ozet:
                st.markdown(f'<div class="ok-box">🔗 Baglam: {ozet[:200]}</div>', unsafe_allow_html=True)

# ── MODÜL 3 — ARAŞTIRMA ──────────────────────────────────────────────────────
def modul_arastirma():
    st.markdown('<div class="plat-header"><p class="plat-title">🔮 ARAŞTIRMA MERKEZİ</p><p class="plat-subtitle">ORACLE · Stanford STORM · Komplo Arastirma</p></div>', unsafe_allow_html=True)
    profil = st.session_state.roman_profili
    col_sol, col_sag = st.columns([1, 2])

    with col_sol:
        st.markdown('<p class="sec-label">ARAŞTIRMA KONUSU</p>', unsafe_allow_html=True)
        SABLONLAR = {
            "simyager": ["Newton simya deneyleri gizli el yazmalari", "Hermetik gizli orgutler Ronesans", "Paracelsus transmuatasyon formuller"],
            "silinis":  ["MKUltra bellek manipulasyon", "Dijital gozetim sistemi", "Totaliter kimlık silme"],
            "genel":    ["Kuresel gizli orgutler finans", "Tarihi kahramanlar kayip donemi", "Uzay programi gizli bulgular"],
        }
        sablonlar = SABLONLAR.get(profil, SABLONLAR["genel"])
        secili = st.selectbox("Sablon", ["— Manuel gir —"] + sablonlar, label_visibility="collapsed")
        konu = st.text_input(
            "Konu",
            value="" if secili == "— Manuel gir —" else secili,
            placeholder="Arastirilacak konuyu yaz...",
            label_visibility="collapsed",
        )
        roman_odak = st.checkbox(f"🎯 {profil.upper()} profiline odaklan", value=True)
        hizli_btn = st.button("⚡ Hizli Arastirma", use_container_width=True, type="primary",
                              disabled=not konu.strip())

    with col_sag:
        st.markdown('<p class="sec-label">ARASTIRMA SONUCU</p>', unsafe_allow_html=True)
        if hizli_btn and konu.strip():
            api_key_gerekli()
            profil_ek = f"\n\n'{profil.upper()}' romani icin komplo ve gizem acısından kullanilabilecekleri belirt." if roman_odak else ""
            sistem = "Sen uzman bir arastirmaci ve komplo teorileri analistisin. Turkce yaz."
            kullanici = f"""Konu: {konu}

1. Tarihsel Arka Plan — kanitlanmis gercekler
2. Tartismali Noktalar — resmi aciklamalarin yetersiz kaldigi yerler
3. Komplo Boyutu — alternatif yorumlar ve kanitlar
4. Gizem Katamanları — hala bilinmeyen unsurlar
5. Roman Materyali — kurguda kullanilabilecek 5 somut detay{profil_ek}"""

            with st.spinner("Arastiriliyor..."):
                try:
                    sonuc_metin, in_tok, out_tok = api_call(sistem, kullanici, 3000)
                    st.markdown(f'<div class="result-box">{sonuc_metin}</div>', unsafe_allow_html=True)
                    st.markdown(f'<span class="token-badge">↑{in_tok} / ↓{out_tok} token · {aktif_provider().upper()}</span>', unsafe_allow_html=True)
                    if _KS_OK:
                        yol = arastirma_kaydet(konu, sonuc_metin, profil)
                        st.markdown(f'<div class="ok-box">📁 KAYITLAR/arastirma/{yol.name}</div>', unsafe_allow_html=True)
                    else:
                        codex = ROOT / "data" / "CODEX_DATA" / f"{konu[:25].replace(' ','_')}.md"
                        codex.parent.mkdir(parents=True, exist_ok=True)
                        codex.write_text(f"# {konu}\n\n{sonuc_metin}", encoding="utf-8")
                        st.markdown(f'<div class="ok-box">📁 {codex.name} kaydedildi</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Hata: {e}")

        st.divider()
        st.markdown('<p class="sec-label">CODEX ARSİVİ</p>', unsafe_allow_html=True)
        if _KS_OK:
            dosyalar = arsiv_listele("arastirma")
        else:
            codex_dir = ROOT / "data" / "CODEX_DATA"
            dosyalar = [{"ad": f.name, "yol": f, "tarih": "—", "boyut_str": "—"}
                        for f in sorted(codex_dir.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True)] if codex_dir.exists() else []

        for d in dosyalar[:8]:
            with st.expander(f"📄 {d['ad']}  ·  {d.get('tarih','—')}"):
                icerik = d["yol"].read_text(encoding="utf-8", errors="replace") if isinstance(d.get("yol"), Path) else kayit_oku(d["yol"])
                st.markdown(icerik[:1200])

# ── MODÜL 4 — CANON ENGINE ────────────────────────────────────────────────────
def modul_canon():
    st.markdown('<div class="plat-header"><p class="plat-title">🏛️ CANON ENGINE</p><p class="plat-subtitle">Roman Hafizasi · Temporal Harita · Tutarlilik Denetimi</p></div>', unsafe_allow_html=True)
    db = canon_db_al()
    if not db: return
    profil = st.session_state.roman_profili
    tab_g, tab_k, tab_t, tab_c, tab_ch = st.tabs(["📚 Gercekler", "👥 Karakterler", "⏱️ Zaman Haritasi", "⚠️ Celiskiler", "🔬 Consistency"])

    with tab_g:
        c1, c2 = st.columns([1, 2])
        with c1:
            st.markdown('<p class="sec-label">YENİ GERÇEK EKLE</p>', unsafe_allow_html=True)
            kat = st.selectbox("Kategori", ["olay", "karakter", "mekan", "nesne", "kural"])
            zd = st.selectbox("Zaman Dilimi", ["", "1890s", "2020s", "gecmis", "simdiki", "belirsiz"])
            bno = st.number_input("Bolum No", 0, 200, 0)
            metin = st.text_area("Gercek", height=100)
            if st.button("➕ Ekle", use_container_width=True, type="primary") and metin.strip():
                from modules.canon_db import Gercek
                db.gercek_ekle(Gercek(roman=profil, metin=metin.strip(), kategori=kat, zaman_dilimi=zd, bolum_no=bno))
                st.success("Eklendi ✅"); st.rerun()
        with c2:
            filtre = st.selectbox("Filtre", ["tumü", "olay", "karakter", "mekan", "nesne", "kural"])
            gercekler = db.gercekleri_getir(profil, "" if filtre == "tumü" else filtre)
            for g in gercekler:
                ca, cb = st.columns([4, 1])
                with ca:
                    etiket = f"[{g['kategori'].upper()}]" + (f" {g['zaman_dilimi']}" if g['zaman_dilimi'] else "")
                    st.markdown(f'<div class="result-box" style="font-size:13px;padding:8px 12px"><span style="color:#8b949e;font-size:10px">{etiket} §{g["bolum_no"]}</span><br>{g["metin"]}</div>', unsafe_allow_html=True)
                with cb:
                    if st.button("🗑", key=f"sg_{g['id']}"):
                        db.gercek_sil(g["id"]); st.rerun()

    with tab_k:
        c1, c2 = st.columns([1, 2])
        with c1:
            kad = st.text_input("Karakter Adi")
            kbilgi = st.text_area("Bildigi Sey", height=80)
            if st.button("💾 Kaydet", use_container_width=True) and kad.strip():
                db.karakter_bilgisi_guncelle(profil, kad.strip(), kbilgi.strip())
                st.success(f"✅ {kad} guncellendi"); st.rerun()
        with c2:
            for k in db.karakterleri_getir(profil):
                with st.expander(f"👤 {k['ad']}"):
                    for b in k.get("ne_biliyor", []):
                        st.markdown(f"• {b}")

    with tab_t:
        c1, c2 = st.columns([1, 2])
        with c1:
            olay_b = st.text_input("Olay Basligi")
            olay_z = st.selectbox("Zaman", ["1890s", "2020s", "gecmis", "simdiki", "belirsiz"])
            olay_n = st.number_input("Bolum", 0, 200, 0, key="obn")
            olay_k = st.selectbox("Katman", ["gercek", "hatirlanan", "hayal"])
            if st.button("➕ Olay Ekle", use_container_width=True) and olay_b.strip():
                from modules.canon_db import ZamanOlayi
                db.olay_ekle(ZamanOlayi(roman=profil, baslik=olay_b.strip(), zaman_dilimi=olay_z, bolum_no=olay_n, katman=olay_k))
                st.success("Eklendi ✅"); st.rerun()
        with c2:
            zg = {}
            for o in db.olaylari_getir(profil):
                zg.setdefault(o["zaman_dilimi"], []).append(o)
            for zd2, grup in zg.items():
                st.markdown(f"**⏱ {zd2.upper()}**")
                for o in sorted(grup, key=lambda x: x["bolum_no"]):
                    rk = {"gercek": "#3fb950", "hatirlanan": "#d29922", "hayal": "#f85149"}.get(o["katman"], "#8b949e")
                    st.markdown(f'<div class="result-box" style="border-left-color:{rk};font-size:12px;padding:5px 10px">§{o["bolum_no"]} — {o["baslik"]}</div>', unsafe_allow_html=True)

    with tab_c:
        c1, c2 = st.columns([1, 2])
        with c1:
            cb2 = st.number_input("Bolum", 0, 200, 0, key="cbn")
            cac = st.text_area("Celiski Aciklamasi", height=80)
            ccid = st.slider("Ciddiyet", 1, 5, 3)
            if st.button("🔴 Kaydet", use_container_width=True) and cac.strip():
                from modules.canon_db import CelisKi
                db.celeski_ekle(CelisKi(roman=profil, bolum_no=cb2, aciklama=cac.strip(), ciddiyet=ccid))
                st.success("Kaydedildi"); st.rerun()
        with c2:
            sadece_acik = st.checkbox("Sadece cozulmemisler", value=True)
            for c in db.celeskileri_getir(profil, sadece_acik):
                rk = ["", "#3fb950", "#8b949e", "#d29922", "#f85149", "#ff0000"][c["ciddiyet"]]
                st.markdown(f'<div class="result-box" style="border-left-color:{rk};font-size:12px">§{c["bolum_no"]} · {c["ciddiyet"]}/5<br>{c["aciklama"]}</div>', unsafe_allow_html=True)
                if not c["cozuldu"]:
                    cz = st.text_input("Cozum", key=f"cz_{c['id']}", placeholder="Nasil cozuldu?")
                    if st.button("✅ Coz", key=f"czb_{c['id']}") and cz:
                        db.celiski_coz(c["id"], cz); st.rerun()

    with tab_ch:
        bolum_gir = st.text_area("Kontrol edilecek bolum", height=200,
                                  placeholder="Yeni yazilan bolumu buraya yapistir...")
        bn_ch = st.number_input("Bu kacinci bolum?", 1, 200, 1)
        if st.button("🔬 Canon Check Baslat", use_container_width=True, type="primary") and bolum_gir.strip():
            api_key_gerekli()
            canon_ozet = db.canon_ozeti(profil)
            karlar = "\n".join([f"• {k['ad']}: " + ", ".join(k.get("ne_biliyor", [])[:2]) for k in db.karakterleri_getir(profil)]) or "(Kayit yok)"
            prompt = f"""Canon ({profil.upper()}):
{canon_ozet}

Karakterler:
{karlar}

Bolum §{bn_ch}:
{bolum_gir}

Gorev: celiski bul, bilgi sizintisi tespit et, yeni canon gerceklerini listele, skor ver (0-10).

Format:
**CELISKILER:** ...
**BILGI SIZINTISI:** ...
**YENI CANON:** ...
**TUTARLILIK SKORU: X/10**"""

            with st.spinner("Kontrol ediliyor..."):
                try:
                    sonuc, in_tok, out_tok = api_call("Edebi tutarlilik uzmanısin. Turkce cevapla.", prompt, 2000)
                    st.markdown(f'<div class="result-box">{sonuc}</div>', unsafe_allow_html=True)
                    st.markdown(f'<span class="token-badge">↑{in_tok} / ↓{out_tok} token</span>', unsafe_allow_html=True)
                    if _KS_OK:
                        ryol = canon_raporu_kaydet(sonuc, profil, bn_ch)
                        st.markdown(f'<div class="ok-box">📁 KAYITLAR/canon_raporlari/{ryol.name}</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Hata: {e}")

# ── MODÜL 5 — PİPELİNE ───────────────────────────────────────────────────────
def _dosya_oku(yol):
    try:
        return yol.read_text(encoding="utf-8") if yol.exists() else ""
    except Exception:
        return ""

def modul_pipeline():
    st.markdown('<div class="plat-header"><p class="plat-title">⚙️ ROMAN PİPELİNE</p><p class="plat-subtitle">6 Asama · Premise → DOCX Export</p></div>', unsafe_allow_html=True)
    profil = st.session_state.roman_profili
    proje = ROOT / "data" / profil
    proje.mkdir(parents=True, exist_ok=True)

    ASAMALAR = [
        ("1", "🔥 Premise & Arastirma", "Fikir Motoru + ORACLE"),
        ("2", "📖 Roman Incili",         "world · characters · voice · MYSTERY"),
        ("3", "📋 Bolum Taslagi",        "10-20 bolum ozeti"),
        ("4", "✍️ Bolum Yazimi",         "BULO_WRITING_SKILL ile yaz"),
        ("5", "🔬 Revizyon",             "full_analiz + ANTI-SLOP + Canon"),
        ("6", "📦 Export",               "DOCX · EPUB · Markdown"),
    ]

    c1, c2 = st.columns([1, 2])
    durum_f = proje / "pipeline_durum.json"
    durum = {}
    if durum_f.exists():
        try: durum = json.loads(durum_f.read_text(encoding="utf-8"))
        except: pass

    with c1:
        st.markdown('<p class="sec-label">PROJE DURUMU</p>', unsafe_allow_html=True)
        for no, baslik, acik in ASAMALAR:
            tamam = durum.get(f"asama_{no}", False)
            rk = "#3fb950" if tamam else "#30363d"
            st.markdown(f'<div style="border:1px solid {rk};border-radius:6px;padding:8px 12px;margin:4px 0"><span style="color:{rk}">{"✅" if tamam else "⬜"}</span> <strong style="color:#c9d1d9">{baslik}</strong><br><span style="font-size:11px;color:#8b949e">{acik}</span></div>', unsafe_allow_html=True)

    with c2:
        secili = st.selectbox("Asama", [f"Asama {a[0]} — {a[1]}" for a in ASAMALAR], label_visibility="collapsed")
        no = secili.split("—")[0].strip().split()[-1]

        if no == "1":
            st.info("Fikir Motoru'ndan tohum al, Arastirma modülünde konu ara.")
            tohum = st.session_state.get("son_tohum", {})
            if tohum.get("premise"):
                st.markdown(f'<div class="result-box">{tohum["premise"][:500]}</div>', unsafe_allow_html=True)
        elif no == "2":
            w = st.text_area("world.md", value=_dosya_oku(proje / "world.md"), height=140)
            ch = st.text_area("characters.md", value=_dosya_oku(proje / "characters.md"), height=140)
            my = st.text_area("MYSTERY.md", value=_dosya_oku(proje / "MYSTERY.md"), height=100)
            if st.button("💾 Incili Kaydet", type="primary"):
                if w: (proje / "world.md").write_text(w, encoding="utf-8")
                if ch: (proje / "characters.md").write_text(ch, encoding="utf-8")
                if my: (proje / "MYSTERY.md").write_text(my, encoding="utf-8")
                if _KS_OK:
                    kds = roman_incili_kaydet(profil, w, ch, my)
                    st.markdown(f'<div class="ok-box">📁 KAYITLAR/roman_incili/{profil}/ — {len(kds)} dosya</div>', unsafe_allow_html=True)
                else:
                    st.success("✅ Incil kaydedildi")
        elif no == "3":
            taslak = st.text_area("Bolum taslagi", value=_dosya_oku(proje / "outline.md"), height=300, placeholder="BOLUM 1: Baslik\nOzet: ...")
            ca, cb = st.columns(2)
            with ca:
                if st.button("💾 Kaydet", use_container_width=True) and taslak:
                    (proje / "outline.md").write_text(taslak, encoding="utf-8")
                    st.success("Kaydedildi")
            with cb:
                if st.button("🤖 Claude ile Uret", use_container_width=True, type="primary"):
                    api_key_gerekli()
                    p = st.session_state.get("son_tohum", {}).get("premise", "")
                    w2 = _dosya_oku(proje / "world.md")
                    with st.spinner("Uretiliyor..."):
                        try:
                            sonuc, _, _ = api_call("Roman planlayicisisin. Turkce yaz.", f"Premise: {p}\nDunya: {w2[:400]}\n\n15 bolümlük outline üret.", 3000)
                            (proje / "outline.md").write_text(sonuc, encoding="utf-8")
                            st.success("✅ Uretildi"); st.rerun()
                        except Exception as e:
                            st.error(f"Hata: {e}")
        elif no in ["4", "5"]:
            st.info("Yaratici Atolye modülünü kullan.")
            if _dosya_oku(proje / "outline.md"):
                with st.expander("📋 Taslak"):
                    st.markdown(_dosya_oku(proje / "outline.md"))
        elif no == "6":
            ca, cb = st.columns(2)
            with ca:
                if st.button("📄 TXT Export", use_container_width=True):
                    bl_d = proje / "bolumler"
                    if bl_d.exists():
                        tam = "\n\n".join([f.read_text(encoding="utf-8") for f in sorted(bl_d.glob("*.txt"))])
                        if _KS_OK:
                            yol = export_kaydet(tam, profil, "txt")
                            st.success(f"📁 KAYITLAR/export/{profil}/{yol.name}")
                        else:
                            (proje / f"{profil}_roman.txt").write_text(tam, encoding="utf-8")
                            st.success("Kaydedildi")
            with cb:
                if st.button("📝 Markdown", use_container_width=True):
                    bl_d = proje / "bolumler"
                    if bl_d.exists():
                        tam = "\n\n".join([f.read_text(encoding="utf-8") for f in sorted(bl_d.glob("*.txt"))])
                        cikti = proje / f"{profil}.md"
                        cikti.write_text(tam, encoding="utf-8")
                        st.success(f"Kaydedildi: {cikti.name}")

        st.divider()
        if st.button(f"✅ Asama {no} Tamamlandi", use_container_width=True):
            durum[f"asama_{no}"] = True
            durum_f.write_text(json.dumps(durum, ensure_ascii=False, indent=2), encoding="utf-8")
            st.success("✅ Isaretlendi"); st.rerun()


# ── MODÜL 6 — ARŞİV ─────────────────────────────────────────────────────────
def modul_arsiv():
    st.markdown('<div class="plat-header"><p class="plat-title">📁 ARŞİV</p><p class="plat-subtitle">Tum Kayitlar · Arastirma · Bolumler · Incil · Export</p></div>', unsafe_allow_html=True)

    if not _KS_OK:
        st.markdown('<div class="error-box">Kayit sistemi yuklenemedi — modules/kayit_sistemi.py kontrol edin.</div>', unsafe_allow_html=True)
        return

    profil = st.session_state.roman_profili

    # Istatistik kartlari
    try:
        istat = arsiv_istatistik()
        if istat:
            from modules.kayit_sistemi import _boyut_str
            kat_etiket = {
                "fikir_motoru":    "🔥 Fikirler",
                "arastirma":       "🔮 Arastirma",
                "yaratici_atolye": "✍️ Atolye",
                "bolumler":        "📝 Bolumler",
                "roman_incili":    "📖 Incil",
                "canon_raporlari": "🏛️ Canon",
                "export":          "📦 Export",
            }
            cols = st.columns(7)
            for i, (kat, etiket) in enumerate(kat_etiket.items()):
                d = istat.get(kat, {"dosya": 0, "boyut": 0})
                with cols[i]:
                    st.metric(etiket, d["dosya"])
            toplam = istat.get("_toplam", {})
            if toplam:
                st.caption(f"Toplam {toplam['dosya']} dosya · {_boyut_str(toplam['boyut'])}")
    except Exception as e:
        st.caption(f"Istatistik hatasi: {e}")

    st.divider()

    # Kategori haritasi
    KAT_MAP = {
        "🔥 Fikir Motoru Tohumlari":     ("fikir_motoru",    ""),
        "🔮 Arastirma Raporlari":         ("arastirma",       ""),
        "✍️ Yaratici Atolye Ciktilari":  ("yaratici_atolye", ""),
        f"📝 Bolumler — {profil}":        ("bolumler",        profil),
        f"📖 Roman Incili — {profil}":    ("roman_incili",    profil),
        "🏛️ Canon Raporlari":             ("canon_raporlari", ""),
        f"📦 Export — {profil}":          ("export",          profil),
    }

    col_sol, col_sag = st.columns([1, 2])

    with col_sol:
        st.markdown('<p class="sec-label">KATEGORİ</p>', unsafe_allow_html=True)
        secili_label = st.radio("Kategori", list(KAT_MAP.keys()), label_visibility="collapsed")
        secili_kat, secili_profil = KAT_MAP[secili_label]
        st.divider()

        # Klasoru ac
        try:
            from modules.kayit_sistemi import _kayitlar
            kat_yolu = _kayitlar() / secili_kat
            if secili_profil:
                kat_yolu = kat_yolu / secili_profil
            if st.button("📂 Klasoru Ac", use_container_width=True):
                subprocess.Popen(["explorer", str(kat_yolu)])
            if st.button("📂 Tum Arsivi Ac", use_container_width=True):
                subprocess.Popen(["explorer", str(_kayitlar())])
        except Exception:
            pass

    with col_sag:
        st.markdown('<p class="sec-label">KAYITLAR</p>', unsafe_allow_html=True)
        try:
            dosyalar = arsiv_listele(secili_kat, secili_profil)
        except Exception as e:
            st.error(f"Listeleme hatasi: {e}")
            return

        if not dosyalar:
            st.markdown('<div class="warn-box">Bu kategoride henuz kayit yok.</div>', unsafe_allow_html=True)
            return

        arama = st.text_input("🔍 Ara", placeholder="Dosya adinda ara...", label_visibility="collapsed")
        if arama:
            dosyalar = [d for d in dosyalar if arama.lower() in d["ad"].lower()]
            st.caption(f"{len(dosyalar)} sonuc")

        for d in dosyalar[:20]:
            with st.expander(f"📄 {d['ad']}  ·  {d.get('boyut_str','—')}  ·  {d.get('tarih','—')}"):
                try:
                    icerik = kayit_oku(d["yol"])
                    if d["yol"].suffix == ".json":
                        try:
                            parsed = json.loads(icerik)
                            if "premise" in parsed:
                                st.markdown("**Premise:**")
                                st.markdown(f'<div class="result-box" style="font-size:13px">{parsed["premise"][:400]}</div>', unsafe_allow_html=True)
                            if "kombinasyon" in parsed:
                                kk = parsed["kombinasyon"]
                                st.caption(f"{kk.get('komplo','')[:50]} · {kk.get('tur','')} · {kk.get('donem','')}")
                            if st.checkbox("Ham JSON", key=f"j_{d['ad']}"):
                                st.code(icerik[:2000], language="json")
                        except Exception:
                            st.text(icerik[:1500])
                    else:
                        st.markdown(f'<div class="result-box" style="font-size:13px;line-height:1.5">{icerik[:1500]}{"..." if len(icerik)>1500 else ""}</div>', unsafe_allow_html=True)

                    ca, cb, cc = st.columns(3)
                    with ca:
                        if st.button("📋 Kopyala", key=f"kp_{d['ad']}", use_container_width=True):
                            st.code(icerik)
                    with cb:
                        if st.button("📂 Gezginde Goster", key=f"gz_{d['ad']}", use_container_width=True):
                            try:
                                subprocess.Popen(["explorer", "/select,", str(d["yol"])])
                            except Exception:
                                st.info(str(d["yol"]))
                    with cc:
                        if st.button("🗑️ Sil", key=f"sl_{d['ad']}", use_container_width=True):
                            if kayit_sil(d["yol"]):
                                st.success("Silindi"); st.rerun()
                            else:
                                st.error("Silinemedi")
                except Exception as e:
                    st.error(f"Okuma hatasi: {e}")


# ── ANA YÖNLENDİRME ─────────────────────────────────────────────────────────
_modul = st.session_state.aktif_modul

if _modul == "🔥 Fikir Motoru":
    modul_fikir()
elif _modul == "📝 Roman Geliştir":
    modul_roman_gelistir()
elif _modul == "✍️ Yaratıcı Atölye":
    modul_atolye()
elif _modul == "🔮 Araştırma":
    modul_arastirma()
elif _modul == "🏛️ Canon Engine":
    modul_canon()
elif _modul == "⚙️ Pipeline":
    modul_pipeline()
elif _modul == "📁 Arşiv":
    modul_arsiv()

# ── MODÜL RG — ROMAN GELİŞTİR ─────────────────────────────────────────────────
def modul_roman_gelistir():
    st.markdown("""
    <div class="plat-header">
        <p class="plat-title">📝 ROMAN GELİŞTİR</p>
        <p class="plat-subtitle">Sinopsis · İncil · Gerilim Eğrisi · Sıralı Bölüm Yazımı · Kitap</p>
    </div>""", unsafe_allow_html=True)

    try:
        from modules.roman_gelistirici import (
            sinopsis_genislet, roman_incili_uret,
            gerilim_egrisi_ve_taslak_uret, GERILIM_ARKI,
            bolum_yaz, proje_kaydet, proje_yukle,
            bolum_dosyasi_yaz, roman_birleştir, kelime_sayisi_hesapla,
        )
        from modules.anti_slop_tr import tam_slop_raporu
        from core.analysis_engine import anayasa_yukle
    except Exception as e:
        st.error(f"Roman Geliştirici yüklenemedi: {e}"); return

    profil = st.session_state.roman_profili
    proje  = st.session_state.get("rg_proje", {})
    tohum  = proje.get("tohum", st.session_state.get("son_tohum", {}))

    # ── Proje yok uyarısı ─────────────────────────────────────────────────────
    if not tohum:
        st.markdown("""
        <div class="warn-box">
        Henüz Roman Tohumu yok.<br>
        → <strong>Fikir Motoru</strong> sekmesinden tohum üret → <strong>🚀 Bu Tohumu Romana Dönüştür</strong> butonuna tıkla.
        </div>""", unsafe_allow_html=True)
        if st.button("🔥 Fikir Motoruna Git", type="primary"):
            st.session_state.aktif_modul = "🔥 Fikir Motoru"; st.rerun()
        return

    anayasa = anayasa_yukle(str(ROOT / "core"))
    proje_yolu = ROOT / "data" / profil / "rg_proje.json"
    bolumler_klasor = ROOT / "KAYITLAR" / "bolumler" / profil

    # ── İlerleme çubuğu ───────────────────────────────────────────────────────
    sinopsis = st.session_state.get("rg_sinopsis", {})
    incil    = st.session_state.get("rg_incil", {})
    taslak   = st.session_state.get("rg_taslak", {})
    bolumler_taslak = taslak.get("bolumler", [])
    yazilan_ozetler = st.session_state.get("rg_yazilan_ozetler", [])
    aktif_bolum = st.session_state.get("rg_aktif_bolum", 1)
    toplam_kelime = kelime_sayisi_hesapla(bolumler_klasor)
    hedef_kelime = st.session_state.get("rg_hedef_kelime", 80000)

    # İlerleme barı
    asamalar = ["Tohum", "Sinopsis", "İncil", "Taslak", "Yazım", "Kitap"]
    asama_tamamlandi = 1
    if sinopsis: asama_tamamlandi = 2
    if incil:    asama_tamamlandi = 3
    if bolumler_taslak: asama_tamamlandi = 4
    if yazilan_ozetler: asama_tamamlandi = 5
    if toplam_kelime > hedef_kelime * 0.9: asama_tamamlandi = 6

    ilerleme_cols = st.columns(6)
    for i, (col, asama) in enumerate(zip(ilerleme_cols, asamalar)):
        tamam = i < asama_tamamlandi
        with col:
            renk = "#3fb950" if tamam else "#30363d"
            simge = "✅" if tamam else "○"
            st.markdown(f'<div style="text-align:center;color:{renk};font-size:11px">{simge}<br>{asama}</div>',
                        unsafe_allow_html=True)

    # Kelime sayacı
    if toplam_kelime > 0:
        yuzde = min(100, int(toplam_kelime / hedef_kelime * 100))
        st.progress(yuzde / 100, text=f"📖 {toplam_kelime:,} / {hedef_kelime:,} kelime — %{yuzde}")

    st.divider()

    # ── Ana Sekmeler ──────────────────────────────────────────────────────────
    tab_sin, tab_inc, tab_taslak, tab_yaz, tab_kitap = st.tabs([
        "📋 Sinopsis", "📖 Roman İncili", "🗺️ Taslak & Eğri", "✍️ Bölüm Yazımı", "📦 Kitap"
    ])

    # ── SİNOPSİS SEKMESİ ─────────────────────────────────────────────────────
    with tab_sin:
        cs1, cs2 = st.columns([1, 2])
        with cs1:
            st.markdown('<p class="sec-label">TOHUM ÖZETİ</p>', unsafe_allow_html=True)
            premise = tohum.get("premise","")
            if premise:
                st.markdown(f'<div class="result-box" style="font-size:13px">{premise[:400]}</div>',
                            unsafe_allow_html=True)
            comb = tohum.get("kombinasyon", {})
            if comb:
                st.caption(f"Tür: {comb.get('tur','')} · Dönem: {comb.get('donem','')}")

            st.divider()
            if st.button("🧠 Sinopsis Genişlet", use_container_width=True, type="primary",
                         disabled=not get_api_key()):
                api_key_gerekli()
                with st.spinner("Sinopsis genişletiliyor..."):
                    try:
                        sin = sinopsis_genislet(tohum, api_call, profil, anayasa)
                        st.session_state.rg_sinopsis = sin
                        st.success("✅ Sinopsis hazır!")
                    except Exception as e:
                        st.error(f"Hata: {e}")

        with cs2:
            if sinopsis:
                st.markdown('<p class="sec-label">SİNOPSİS</p>', unsafe_allow_html=True)
                sin_text = sinopsis.get("sinopsis","")
                if sin_text:
                    st.markdown(f'<div class="result-box">{sin_text}</div>', unsafe_allow_html=True)
                if sinopsis.get("merkezi_catisma"):
                    st.markdown(f'**⚔️ Merkezi Çatışma:** {sinopsis["merkezi_catisma"]}')
                if sinopsis.get("tema"):
                    st.markdown(f'**🎭 Tema:** {sinopsis["tema"]}')
                if sinopsis.get("baslangic_sahnesi"):
                    with st.expander("🎬 Açılış Sahnesi Fikri"):
                        st.markdown(sinopsis["baslangic_sahnesi"])
                tok = sinopsis.get("token",{})
                st.markdown(f'<span class="token-badge">↑{tok.get("in",0)}/↓{tok.get("out",0)}</span>',
                            unsafe_allow_html=True)

                # Düzenle
                duz = st.text_area("Sinopsisi Düzenle", value=sin_text, height=200)
                if st.button("💾 Sinopsisi Kaydet", use_container_width=True):
                    st.session_state.rg_sinopsis["sinopsis"] = duz
                    st.success("Kaydedildi")
            else:
                st.markdown('<div class="warn-box">Sinopsis henüz üretilmedi.</div>',
                            unsafe_allow_html=True)

    # ── ROMAN İNCİLİ SEKMESİ ─────────────────────────────────────────────────
    with tab_inc:
        ci1, ci2 = st.columns([1, 2])
        with ci1:
            if not sinopsis:
                st.markdown('<div class="warn-box">Önce Sinopsis oluştur.</div>', unsafe_allow_html=True)
            else:
                if st.button("📖 Roman İncili Üret", use_container_width=True, type="primary",
                             disabled=not get_api_key()):
                    api_key_gerekli()
                    with st.spinner("İncil oluşturuluyor... (30-60 sn)"):
                        try:
                            inc = roman_incili_uret(tohum, sinopsis, api_call, profil, anayasa)
                            st.session_state.rg_incil = inc
                            st.success("✅ İncil hazır!")
                        except Exception as e:
                            st.error(f"Hata: {e}")

        with ci2:
            if incil:
                inc_tabs = st.tabs(["🌍 Dünya", "👥 Karakterler", "🔐 Gizem", "🎙️ Ses"])
                with inc_tabs[0]:
                    st.markdown(f'<div class="result-box">{incil.get("dunya_kurallari","—")}</div>',
                                unsafe_allow_html=True)
                with inc_tabs[1]:
                    st.markdown(f'<div class="result-box">{incil.get("karakter_profilleri","—")}</div>',
                                unsafe_allow_html=True)
                with inc_tabs[2]:
                    st.markdown(f'<div class="result-box">{incil.get("gizem_haritasi","—")}</div>',
                                unsafe_allow_html=True)
                with inc_tabs[3]:
                    st.markdown(f'<div class="result-box">{incil.get("roman_sesi","—")}</div>',
                                unsafe_allow_html=True)

                # Dosyaya kaydet
                if st.button("💾 İncili Dosyaya Kaydet", use_container_width=True):
                    pd = ROOT / "data" / profil
                    pd.mkdir(parents=True, exist_ok=True)
                    for alan, dosya in [
                        ("dunya_kurallari","world.md"),
                        ("karakter_profilleri","characters.md"),
                        ("gizem_haritasi","MYSTERY.md"),
                        ("roman_sesi","voice.md"),
                    ]:
                        if incil.get(alan):
                            (pd / dosya).write_text(incil[alan], encoding="utf-8")
                    st.markdown('<div class="ok-box">📁 data/{profil}/ kaydedildi</div>',
                                unsafe_allow_html=True)

    # ── TASLAK & GERİLİM EĞRİSİ ─────────────────────────────────────────────
    with tab_taslak:
        ct1, ct2 = st.columns([1, 2])
        with ct1:
            if not incil:
                st.markdown('<div class="warn-box">Önce Roman İncili oluştur.</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown('<p class="sec-label">AYARLAR</p>', unsafe_allow_html=True)
                bolum_sayisi = st.slider("Bölüm Sayısı", 10, 35, 20)
                ark_sec = st.selectbox(
                    "Gerilim Arkı",
                    list(GERILIM_ARKI.keys()),
                    format_func=lambda k: f"{GERILIM_ARKI[k]['isim']} — {GERILIM_ARKI[k]['acıklama'][:40]}",
                )
                hedef = st.number_input("Hedef Kelime Sayısı", 30000, 200000, 80000, 10000)
                st.session_state.rg_hedef_kelime = hedef
                st.session_state.rg_ark_tipi = ark_sec
                if st.button("🗺️ Taslak & Gerilim Eğrisi Üret", use_container_width=True,
                             type="primary", disabled=not get_api_key()):
                    api_key_gerekli()
                    with st.spinner(f"{bolum_sayisi} bölümlük taslak üretiliyor..."):
                        try:
                            tsl = gerilim_egrisi_ve_taslak_uret(
                                sinopsis, incil, api_call, profil,
                                bolum_sayisi, ark_sec, anayasa
                            )
                            st.session_state.rg_taslak = tsl
                            st.session_state.rg_aktif_bolum = 1
                            st.success(f"✅ {tsl['bolum_sayisi']} bölüm taslağı hazır!")
                        except Exception as e:
                            st.error(f"Hata: {e}")

        with ct2:
            if bolumler_taslak:
                # Gerilim Eğrisi Görselleştirici
                st.markdown('<p class="sec-label">GERİLİM EĞRİSİ</p>', unsafe_allow_html=True)
                try:
                    import plotly.graph_objects as go
                    nos = [b["no"] for b in bolumler_taslak]
                    seviyeler = [b.get("gerilim", 5) for b in bolumler_taslak]
                    # Yazılmış olanları işaretle
                    yazildi_nos = [b["no"] for b in bolumler_taslak if b.get("yazildi")]

                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=nos, y=seviyeler,
                        mode="lines+markers",
                        line=dict(color="#58a6ff", width=2),
                        marker=dict(
                            color=["#3fb950" if b.get("yazildi") else "#58a6ff" for b in bolumler_taslak],
                            size=10,
                        ),
                        hovertemplate="<b>Bölüm %{x}</b><br>Gerilim: %{y}/10<extra></extra>",
                    ))
                    fig.update_layout(
                        height=220,
                        paper_bgcolor="#0d1117",
                        plot_bgcolor="#0d1117",
                        font=dict(color="#8b949e", size=11),
                        xaxis=dict(gridcolor="#21262d", title="Bölüm"),
                        yaxis=dict(gridcolor="#21262d", title="Gerilim", range=[0,10]),
                        margin=dict(l=40,r=20,t=20,b=40),
                        showlegend=False,
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    st.caption("Plotly yüklenemedi — grafik gösterilemiyor")

                # Bölüm listesi
                st.markdown('<p class="sec-label">BÖLÜM LİSTESİ</p>', unsafe_allow_html=True)
                for b in bolumler_taslak[:30]:
                    yazildi = b.get("yazildi", False)
                    rk = "#3fb950" if yazildi else "#30363d"
                    simge = "✅" if yazildi else f"📍 G{b.get('gerilim',5)}"
                    with st.expander(f"{simge} §{b['no']} — {b['baslik']}"):
                        st.markdown(b.get("icerik_ham","")[:300])
                        if b.get("kilit_olay"):
                            st.caption(f"⚡ Kilit: {b['kilit_olay']}")
                        if b.get("kanca"):
                            st.caption(f"🎣 Kanca: {b['kanca']}")

    # ── BÖLÜM YAZIM SEKMESİ ──────────────────────────────────────────────────
    with tab_yaz:
        if not bolumler_taslak:
            st.markdown('<div class="warn-box">Önce Taslak oluştur.</div>', unsafe_allow_html=True)
        else:
            cw1, cw2 = st.columns([1, 2])

            with cw1:
                st.markdown('<p class="sec-label">YAZIM KONTROLÜ</p>', unsafe_allow_html=True)

                # Bölüm seçici
                bolum_secenekler = [
                    f"§{b['no']} — {b['baslik'][:30]} {'✅' if b.get('yazildi') else ''}"
                    for b in bolumler_taslak
                ]
                secili_idx = min(aktif_bolum - 1, len(bolumler_taslak) - 1)
                secim = st.selectbox("Bölüm Seç", range(len(bolum_secenekler)),
                                     format_func=lambda i: bolum_secenekler[i],
                                     index=secili_idx,
                                     label_visibility="collapsed")
                aktif = bolumler_taslak[secim]
                st.session_state.rg_aktif_bolum = aktif["no"]

                # Seçili bölüm özeti
                with st.container(border=True):
                    st.markdown(f"**§{aktif['no']} {aktif['baslik']}**")
                    st.caption(f"Gerilim: {aktif.get('gerilim',5)}/10")
                    if aktif.get("kilit_olay"):
                        st.caption(f"⚡ {aktif['kilit_olay']}")
                    if aktif.get("kanca"):
                        st.caption(f"🎣 {aktif['kanca']}")

                hedef_b = st.slider("Hedef Kelime (bu bölüm)", 800, 3000, 1500, 100)

                # Önceki özet göster
                if yazilan_ozetler:
                    with st.expander(f"🔗 Bağlam Zinciri ({len(yazilan_ozetler)} bölüm)"):
                        for i, oz in enumerate(yazilan_ozetler[-5:], max(1, len(yazilan_ozetler)-4)):
                            st.caption(f"§{i}: {oz[:120]}...")

                # Yaz butonu
                api_tamam = bool(get_api_key())
                yaz_btn = st.button(
                    f"✍️ §{aktif['no']} Bölümü Yaz",
                    use_container_width=True, type="primary",
                    disabled=not api_tamam,
                )

                # Otomatik sıralı yazım
                st.divider()
                oto_sayi = st.number_input("Otomatik kaç bölüm?", 1, 5, 1)
                oto_btn = st.button(
                    f"🤖 Sıradaki {oto_sayi} Bölümü Otomatik Yaz",
                    use_container_width=True,
                    disabled=not api_tamam,
                )

            with cw2:
                st.markdown('<p class="sec-label">YAZILAN METİN</p>', unsafe_allow_html=True)

                # Mevcut bölümü göster
                bolum_dosyasi = None
                for f in bolumler_klasor.glob(f"B{aktif['no']:02d}*.txt"):
                    bolum_dosyasi = f; break

                if bolum_dosyasi and bolum_dosyasi.exists():
                    mevcut_metin = bolum_dosyasi.read_text(encoding="utf-8", errors="replace")
                    with st.expander(f"✅ §{aktif['no']} — Mevcut Metin ({len(mevcut_metin.split())} kelime)", expanded=False):
                        st.markdown(f'<div class="result-box">{mevcut_metin[200:1800]}</div>',
                                    unsafe_allow_html=True)

                # Tek bölüm yaz
                if yaz_btn:
                    api_key_gerekli()
                    with st.spinner(f"§{aktif['no']} yazılıyor..."):
                        try:
                            sonuc = bolum_yaz(
                                aktif["no"], aktif, yazilan_ozetler,
                                incil, sinopsis, api_call, profil, anayasa, hedef_b
                            )
                            # Dosyaya kaydet
                            yol = bolum_dosyasi_yaz(bolumler_klasor, sonuc)
                            # Özet zincire ekle
                            ozetler = st.session_state.rg_yazilan_ozetler
                            if len(ozetler) < aktif["no"]:
                                ozetler.extend([""] * (aktif["no"] - len(ozetler)))
                            ozetler[aktif["no"]-1] = sonuc.get("ozet","")
                            st.session_state.rg_yazilan_ozetler = ozetler
                            # Taslakta işaretle
                            bolumler_taslak[secim]["yazildi"] = True
                            bolumler_taslak[secim]["kelime_sayisi"] = sonuc["kelime_sayisi"]
                            st.session_state.rg_taslak["bolumler"] = bolumler_taslak
                            # Sonraki bölüme geç
                            if aktif["no"] < len(bolumler_taslak):
                                st.session_state.rg_aktif_bolum = aktif["no"] + 1

                            # Anti-slop kontrolü
                            slop = tam_slop_raporu(sonuc["metin"])

                            st.markdown(f'<div class="ok-box">✅ §{aktif["no"]} yazıldı — {sonuc["kelime_sayisi"]} kelime · 📁 {yol.name}</div>',
                                        unsafe_allow_html=True)

                            # Metin göster
                            st.markdown(f'<div class="result-box">{sonuc["metin"][:2500]}{"..." if len(sonuc["metin"])>2500 else ""}</div>',
                                        unsafe_allow_html=True)

                            # ANTI-SLOP özeti
                            skor = slop["skor"]
                            rk = "#3fb950" if skor>=75 else "#d29922" if skor>=55 else "#f85149"
                            st.markdown(f'<div class="warn-box" style="border-color:{rk}">ANTI-SLOP: {skor}/100 — {slop["ozet"]}</div>',
                                        unsafe_allow_html=True)

                            if sonuc.get("notlar"):
                                with st.expander("📝 Yazar Notu"):
                                    st.markdown(sonuc["notlar"])

                            tok = sonuc.get("token",{})
                            st.markdown(f'<span class="token-badge">↑{tok.get("in",0)}/↓{tok.get("out",0)}</span>',
                                        unsafe_allow_html=True)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Hata: {e}")

                # Otomatik sıralı yazım
                if oto_btn:
                    api_key_gerekli()
                    basla = aktif["no"]
                    bitis = min(basla + oto_sayi, len(bolumler_taslak) + 1)
                    prog = st.progress(0, text=f"Sıralı yazım: §{basla} → §{bitis-1}")
                    hata_var = False
                    for bi in range(basla, bitis):
                        b_taslak = bolumler_taslak[bi-1]
                        prog.progress((bi-basla)/(bitis-basla), text=f"✍️ §{bi} yazılıyor...")
                        try:
                            ozetler = st.session_state.rg_yazilan_ozetler
                            sonuc = bolum_yaz(
                                bi, b_taslak, ozetler,
                                incil, sinopsis, api_call, profil, anayasa, hedef_b
                            )
                            bolum_dosyasi_yaz(bolumler_klasor, sonuc)
                            if len(ozetler) < bi:
                                ozetler.extend([""] * (bi - len(ozetler)))
                            ozetler[bi-1] = sonuc.get("ozet","")
                            st.session_state.rg_yazilan_ozetler = ozetler
                            bolumler_taslak[bi-1]["yazildi"] = True
                            st.session_state.rg_taslak["bolumler"] = bolumler_taslak
                            st.session_state.rg_aktif_bolum = bi + 1
                        except Exception as e:
                            st.error(f"§{bi} hatası: {e}"); hata_var = True; break
                    prog.progress(1.0, text="Tamamlandı!")
                    if not hata_var:
                        st.success(f"✅ {oto_sayi} bölüm yazıldı!")
                    st.rerun()

    # ── KİTAP SEKME ──────────────────────────────────────────────────────────
    with tab_kitap:
        st.markdown('<p class="sec-label">ROMAN İSTATİSTİKLERİ</p>', unsafe_allow_html=True)
        yazilan = [b for b in bolumler_taslak if b.get("yazildi")]
        toplam_b = len(bolumler_taslak)
        yazilan_b = len(yazilan)
        yuzde_b = int(yazilan_b/toplam_b*100) if toplam_b else 0

        km1, km2, km3, km4 = st.columns(4)
        with km1: st.metric("Yazılan Bölüm", f"{yazilan_b}/{toplam_b}")
        with km2: st.metric("Toplam Kelime", f"{toplam_kelime:,}")
        with km3: st.metric("Hedef Kelime", f"{hedef_kelime:,}")
        with km4: st.metric("Tamamlanma", f"%{yuzde_b}")

        st.progress(yuzde_b/100)

        st.divider()
        st.markdown('<p class="sec-label">EXPORT</p>', unsafe_allow_html=True)
        ek1, ek2 = st.columns(2)
        with ek1:
            if st.button("📚 Romanı Birleştir (TXT)", use_container_width=True, type="primary",
                         disabled=yazilan_b == 0):
                cikti = roman_birleştir(bolumler_klasor,
                                        proje.get("baslik","roman")[:30].replace(" ","_"))
                if cikti:
                    st.markdown(f'<div class="ok-box">📁 {cikti.name} — {cikti.stat().st_size//1024} KB</div>',
                                unsafe_allow_html=True)
                    if _KS_OK:
                        export_kaydet(cikti.read_text(encoding="utf-8"), profil, "txt")
        with ek2:
            if st.button("📦 DOCX Export", use_container_width=True, disabled=yazilan_b == 0):
                try:
                    from docx import Document
                    doc = Document()
                    doc.add_heading(proje.get("baslik","Roman"), 0)
                    for f in sorted(bolumler_klasor.glob("B*.txt")):
                        metin = f.read_text(encoding="utf-8", errors="replace")
                        satirlar = metin.split("\n")
                        doc.add_heading(satirlar[0], level=1)
                        doc.add_paragraph("\n".join(satirlar[3:]))
                    cikti = ROOT / "KAYITLAR" / "export" / profil / f"{profil}_roman.docx"
                    cikti.parent.mkdir(parents=True, exist_ok=True)
                    doc.save(str(cikti))
                    st.markdown(f'<div class="ok-box">📁 KAYITLAR/export/{profil}/{cikti.name}</div>',
                                unsafe_allow_html=True)
                except ImportError:
                    st.warning("python-docx kurulu değil")
                except Exception as e:
                    st.error(f"DOCX hatası: {e}")

        # Yazılan bölümler listesi
        if yazilan_b > 0:
            st.divider()
            st.markdown('<p class="sec-label">YAZILAN BÖLÜMLER</p>', unsafe_allow_html=True)
            for b in yazilan:
                st.markdown(
                    f'<div class="result-box" style="font-size:12px;padding:6px 12px">'
                    f'✅ §{b["no"]} — {b["baslik"]} · {b.get("kelime_sayisi",0):,} kelime</div>',
                    unsafe_allow_html=True
                )
