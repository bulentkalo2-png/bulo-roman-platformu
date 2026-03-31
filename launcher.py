# -*- coding: utf-8 -*-
"""
BULO ROMAN PLATFORMU — Masaüstü Başlatıcı v1.2
Streamlit arka planda, önde Edge WebView2 native pencere.
"""

import subprocess, sys, time, socket, threading
from pathlib import Path

PORT   = 8520
HOST   = "localhost"
URL    = f"http://{HOST}:{PORT}"
BASLIK = "BULO ROMAN PLATFORMU v1.0"
GEN, YUK = 1400, 900
ROOT   = Path(__file__).parent
_proc  = None


# ── Yardımcılar ──────────────────────────────────────────────────────────────

def port_musait(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex((HOST, port)) != 0


def streamlit_hazir(port: int, timeout: int = 90) -> bool:
    t = time.time() + timeout
    while time.time() < t:
        try:
            with socket.socket() as s:
                s.settimeout(1)
                if s.connect_ex((HOST, port)) == 0:
                    return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


# ── Streamlit başlatıcı ───────────────────────────────────────────────────────

def streamlit_baslat():
    python = sys.executable
    cmd = [
        python, "-m", "streamlit", "run", str(ROOT / "app.py"),
        "--server.port",              str(PORT),
        "--server.headless",          "true",
        "--server.runOnSave",         "false",
        "--browser.gatherUsageStats", "false",
        "--theme.base",               "dark",
        "--theme.backgroundColor",    "#07090f",
        "--theme.secondaryBackgroundColor", "#0d1117",
        "--theme.primaryColor",       "#58a6ff",
        "--theme.textColor",          "#c9d1d9",
    ]
    si = None
    if sys.platform == "win32":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
    return subprocess.Popen(
        cmd, cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        startupinfo=si,
    )


def temizlik():
    global _proc
    if _proc and _proc.poll() is None:
        _proc.terminate()
        try:
            _proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            _proc.kill()
        _proc = None


# ── Splash ekranı ────────────────────────────────────────────────────────────

SPLASH = """<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{
  background:#07090f;color:#c9d1d9;
  font-family:'Segoe UI',monospace;
  display:flex;flex-direction:column;
  align-items:center;justify-content:center;
  height:100vh;user-select:none;
}
.ic{font-size:60px;margin-bottom:14px;animation:pulse 2s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.7}}
h1{font-size:20px;font-weight:700;color:#58a6ff;letter-spacing:3px;margin-bottom:6px}
.sub{font-size:11px;color:#8b949e;letter-spacing:2px}
.bar-wrap{width:280px;height:3px;background:#161b22;border-radius:2px;margin:30px auto 12px;overflow:hidden}
.bar{height:100%;width:0;background:linear-gradient(90deg,#1f6feb,#58a6ff);
     animation:fill 5s ease-out forwards;border-radius:2px}
@keyframes fill{0%{width:0}60%{width:80%}100%{width:95%}}
.status{font-size:10px;color:#8b949e;letter-spacing:1px}
.tags{margin-top:20px;display:flex;gap:8px;flex-wrap:wrap;justify-content:center}
.tag{background:#161b22;border:1px solid #21262d;border-radius:4px;
     padding:3px 8px;font-size:10px;color:#8b949e}
</style>
</head>
<body>
  <div class="ic">📖</div>
  <h1>BULO ROMAN PLATFORMU</h1>
  <div class="sub">v1.0 — Yazarlık Merkezi</div>
  <div class="bar-wrap"><div class="bar"></div></div>
  <div class="status">Platform başlatılıyor, lütfen bekleyin...</div>
  <div class="tags">
    <span class="tag">🔥 Fikir Motoru</span>
    <span class="tag">✍️ Yaratıcı Atölye</span>
    <span class="tag">🔮 ORACLE</span>
    <span class="tag">🏛️ Canon Engine</span>
    <span class="tag">⚙️ Pipeline</span>
  </div>
</body>
</html>"""


# ── Ana akış ─────────────────────────────────────────────────────────────────

def main():
    global _proc

    try:
        import webview
    except ImportError:
        print("[HATA] pywebview kurulu değil → pip install pywebview")
        sys.exit(1)

    # Streamlit henüz çalışmıyorsa başlat
    if port_musait(PORT):
        _proc = streamlit_baslat()
    else:
        print(f"[BRP] Port {PORT} zaten açık — mevcut sunucu kullanılıyor")

    # Splash penceresi oluştur
    win = webview.create_window(
        title=BASLIK,
        html=SPLASH,
        width=GEN,
        height=YUK,
        resizable=True,
        min_size=(1000, 650),
        background_color="#07090f",
        on_top=False,
    )

    # Streamlit hazır olunca pencereye yükle
    def yukle_app():
        if streamlit_hazir(PORT, timeout=90):
            time.sleep(0.5)
            win.load_url(URL)
            # Başlık güncelle — sayfa yüklendikten sonra
            time.sleep(2)
            try:
                win.set_title(BASLIK)
            except Exception:
                pass
        else:
            # Zaman aşımı: fallback mesajı
            win.load_html("""
            <body style='background:#07090f;color:#f85149;font-family:monospace;
                         display:flex;align-items:center;justify-content:center;height:100vh'>
            <div style='text-align:center'>
                <div style='font-size:40px;margin-bottom:16px'>⚠️</div>
                <div style='font-size:16px'>Streamlit başlatılamadı.</div>
                <div style='font-size:12px;color:#8b949e;margin-top:8px'>
                    Konsol penceresi açıp BASLAT.bat çalıştırmayı dene.
                </div>
            </div></body>""")

    threading.Thread(target=yukle_app, daemon=True).start()

    # Pencere kapat → cleanup
    def on_closing():
        temizlik()

    # PyWebView başlat — Windows'ta Edge WebView2 otomatik seçilir
    try:
        webview.start(debug=False)
    except Exception as e:
        print(f"[HATA] Pencere açılamadı: {e}")
        # Fallback: sistemin tarayıcısında aç
        import webbrowser
        if _proc:
            streamlit_hazir(PORT, timeout=30)
        webbrowser.open(URL)
        if _proc:
            _proc.wait()

    temizlik()
    print("[BRP] Kapatıldı.")


if __name__ == "__main__":
    main()
