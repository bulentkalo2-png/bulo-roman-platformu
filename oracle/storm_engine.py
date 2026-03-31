"""
ORACLE - Komplo Araştırma Merkezi
storm_engine.py — Stanford STORM entegrasyon katmanı
"""
import os
import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, Callable


class _SafeDuckDuckGoRM:
    """DuckDuckGoSearchRM sarmalayıcısı — .message hatası yakalanır."""

    def __init__(self, inner):
        self._inner = inner

    def __getattr__(self, name):
        return getattr(self._inner, name)

    def __call__(self, query: str, **kwargs):
        try:
            return self._inner(query, **kwargs)
        except Exception as exc:
            msg = getattr(exc, "message", None) or str(exc)
            raise RuntimeError(f"DuckDuckGo arama hatası: {msg}") from exc

    def forward(self, *args, **kwargs):
        try:
            return self._inner.forward(*args, **kwargs)
        except Exception as exc:
            msg = getattr(exc, "message", None) or str(exc)
            raise RuntimeError(f"DuckDuckGo arama hatası: {msg}") from exc


class ProgressCallback:
    """STORM sürecinden ilerleme bildirimleri alır."""

    def __init__(self, update_fn: Callable):
        self._update = update_fn

    def on_information_gathering_start(self, **kwargs):
        self._update("Bilgi toplama başladı...", 0.20)

    def on_identify_perspective_start(self, **kwargs):
        self._update("Perspektifler belirleniyor...", 0.25)

    def on_identify_perspective_end(self, perspectives=None, **kwargs):
        n = len(perspectives) if perspectives else "?"
        self._update(f"{n} araştırma perspektifi bulundu", 0.35)

    def on_information_gathering_end(self, **kwargs):
        self._update("Bilgi toplama tamamlandı...", 0.55)

    def on_information_organization_start(self, **kwargs):
        self._update("Outline oluşturuluyor...", 0.60)

    def on_information_organization_end(self, **kwargs):
        self._update("Outline hazırlandı...", 0.65)

    def on_finish_outline_generation(self, **kwargs):
        self._update("Outline hazır — makale yazılıyor...", 0.70)

    def on_article_generation_start(self, **kwargs):
        self._update("Makale içeriği üretiliyor...", 0.78)

    def on_article_generation_end(self, **kwargs):
        self._update("Makale tamamlandı — cilalama başlıyor...", 0.88)

    def on_article_polishing_start(self, **kwargs):
        self._update("Makale cilalanıyor...", 0.92)

    def on_article_polishing_end(self, **kwargs):
        self._update("Cilalama tamamlandı...", 0.97)

    def __getattr__(self, name):
        """Bilinmeyen callback metodlarını sessizce yok say."""
        def _noop(**kwargs):
            pass
        return _noop


# Desteklenen arama motorları
SEARCH_ENGINES = {
    "duckduckgo":  "DuckDuckGo (Ücretsiz)",
    "serper":      "Serper / Google (API key gerekli)",
    "brave":       "Brave Search (API key gerekli)",
    "tavily":      "Tavily AI (API key gerekli)",
    "bing":        "Bing (API key gerekli)",
    "google":      "Google Custom Search (API key + CSE ID gerekli)",
    "searxng":     "SearXNG (kendi sunucunuz)",
}

# Desteklenen modeller
FAST_MODELS = [
    "claude-haiku-4-5-20251001",
    "claude-sonnet-4-20250514",
    "ollama/llama3.2",
    "ollama/mistral",
    "ollama/phi3",
]

STRONG_MODELS = [
    "claude-sonnet-4-20250514",
    "claude-opus-4-20250514",
    "claude-haiku-4-5-20251001",
    "ollama/llama3.2",
    "ollama/mistral",
]


class STORMEngine:
    """Stanford STORM'u ORACLE için saran güvenli katman."""

    def __init__(self, output_dir: str = "araştırmalar"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._progress_fn: Optional[Callable] = None

    def set_progress_callback(self, fn: Callable):
        self._progress_fn = fn

    def _progress(self, msg: str, val: float = None):
        if self._progress_fn:
            self._progress_fn(msg, val)

    # ──────────────────────────────────────────────
    # Ana araştırma metodu
    # ──────────────────────────────────────────────
    def research(
        self,
        topic: str,
        api_key: str,
        model: str = "claude-sonnet-4-20250514",
        fast_model: str = "",
        search_engine: str = "duckduckgo",
        max_perspectives: int = 3,
        max_conv_turns: int = 3,
        project: str = "Genel",
        category: str = "Genel",
        # Arama motoru API anahtarları
        bing_api_key: str = "",
        tavily_api_key: str = "",
        serper_api_key: str = "",
        brave_api_key: str = "",
        google_search_api_key: str = "",
        google_cse_id: str = "",
        searxng_url: str = "",
        # Ollama
        ollama_url: str = "http://localhost:11434",
    ) -> dict:
        """STORM ile tam araştırma döngüsü çalıştır."""

        safe_topic = "".join(
            c for c in topic if c.isalnum() or c in (" ", "-", "_")
        ).strip()[:50]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_id = f"{timestamp}_{safe_topic.replace(' ', '_')}"
        session_dir = self.output_dir / session_id
        session_dir.mkdir(parents=True, exist_ok=True)

        # Ortam değişkenleri
        os.environ["ANTHROPIC_API_KEY"] = api_key
        if bing_api_key:
            os.environ["BING_SEARCH_API_KEY"] = bing_api_key
        if tavily_api_key:
            os.environ["TAVILY_API_KEY"] = tavily_api_key
        if serper_api_key:
            os.environ["SERPER_API_KEY"] = serper_api_key
        if brave_api_key:
            os.environ["BRAVE_API_KEY"] = brave_api_key
        if google_search_api_key:
            os.environ["GOOGLE_SEARCH_API_KEY"] = google_search_api_key
        if google_cse_id:
            os.environ["GOOGLE_CSE_ID"] = google_cse_id

        try:
            self._progress("STORM modülleri yükleniyor...", 0.05)
            from knowledge_storm import (
                STORMWikiRunnerArguments,
                STORMWikiRunner,
                STORMWikiLMConfigs,
            )
            from knowledge_storm.lm import LitellmModel

            self._progress("Dil modeli yapılandırılıyor...", 0.12)
            lm_configs = STORMWikiLMConfigs()

            # Ollama için özel API base
            is_ollama_strong = model.startswith("ollama/")
            is_ollama_fast = (fast_model or model).startswith("ollama/")

            strong_kwargs = {
                "temperature": 0.9,
                "top_p": 0.9,
            }
            fast_kwargs = dict(strong_kwargs)

            if not is_ollama_strong:
                strong_kwargs["api_key"] = api_key

            if is_ollama_strong:
                strong_kwargs["api_base"] = ollama_url
                strong_kwargs["stop"] = ["\n\n---"]

            # fast_model belirtilmemişse strong model kullan
            effective_fast = fast_model if fast_model else model
            if not is_ollama_fast:
                fast_kwargs["api_key"] = api_key
            else:
                fast_kwargs["api_base"] = ollama_url
                fast_kwargs["stop"] = ["\n\n---"]

            lm_strong_name = f"anthropic/{model}" if not is_ollama_strong else model
            lm_fast_name = (
                f"anthropic/{effective_fast}"
                if not effective_fast.startswith("ollama/")
                else effective_fast
            )

            fast_lm  = LitellmModel(model=lm_fast_name,   max_tokens=500,  **fast_kwargs)
            strong_lm = LitellmModel(model=lm_strong_name, max_tokens=3000, **strong_kwargs)

            lm_configs.set_conv_simulator_lm(fast_lm)
            lm_configs.set_question_asker_lm(fast_lm)
            lm_configs.set_outline_gen_lm(strong_lm)
            lm_configs.set_article_gen_lm(strong_lm)
            lm_configs.set_article_polish_lm(strong_lm)

            self._progress("Arama motoru başlatılıyor...", 0.18)
            rm = self._build_rm(
                engine=search_engine,
                bing_key=bing_api_key,
                tavily_key=tavily_api_key,
                serper_key=serper_api_key,
                brave_key=brave_api_key,
                google_key=google_search_api_key,
                google_cse=google_cse_id,
                searxng_url=searxng_url,
            )

            engine_args = STORMWikiRunnerArguments(
                output_dir=str(session_dir),
                max_conv_turn=max_conv_turns,
                max_perspective=max_perspectives,
                search_top_k=3,
                max_thread_num=3,
            )

            runner = STORMWikiRunner(engine_args, lm_configs, rm)

            self._progress("Araştırma başlıyor — perspektifler keşfediliyor...", 0.22)

            cb = ProgressCallback(self._progress)
            runner.run(
                topic=topic,
                do_research=True,
                do_generate_outline=True,
                do_generate_article=True,
                do_polish_article=True,
                callback_handler=cb,
            )

            self._progress("Çıktı dosyaları işleniyor...", 0.95)
            runner.post_run()

            result = self._read_output(session_dir, topic, session_id, project, category)

            meta = {
                "session_id": session_id,
                "topic": topic,
                "model": model,
                "fast_model": effective_fast,
                "search_engine": search_engine,
                "project": project,
                "category": category,
                "timestamp": datetime.now().isoformat(),
                "status": "completed",
                "max_perspectives": max_perspectives,
                "max_conv_turns": max_conv_turns,
                "article_length": len(result.get("article", "")),
                "ref_count": len(result.get("references", [])),
            }
            with open(session_dir / "metadata.json", "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)

            result.update(meta)
            self._progress("Araştırma başarıyla tamamlandı!", 1.0)
            return result

        except ImportError as e:
            return {
                "error": f"Gerekli paket eksik: {e}",
                "install_hint": "pip install knowledge-storm litellm duckduckgo-search",
                "session_id": None,
            }
        except Exception as e:
            error_msg = getattr(e, "message", None) or str(e) or repr(e)
            try:
                with open(session_dir / "metadata.json", "w", encoding="utf-8") as f:
                    json.dump(
                        {
                            "session_id": session_id,
                            "topic": topic,
                            "status": "error",
                            "error": error_msg,
                            "timestamp": datetime.now().isoformat(),
                            "project": project,
                            "category": category,
                        },
                        f,
                        ensure_ascii=False,
                        indent=2,
                    )
            except Exception:
                pass
            return {"error": error_msg, "session_id": session_id}

    # ──────────────────────────────────────────────
    # Arama motoru seçici (genişletilmiş)
    # ──────────────────────────────────────────────
    def _build_rm(
        self,
        engine: str,
        bing_key: str,
        tavily_key: str,
        serper_key: str = "",
        brave_key: str = "",
        google_key: str = "",
        google_cse: str = "",
        searxng_url: str = "",
    ):
        # Serper (Google sonuçları, uygun fiyat)
        if engine == "serper" and serper_key:
            from knowledge_storm.rm import SerperRM
            return SerperRM(serper_search_api_key=serper_key, k=5)

        # Brave Search
        if engine == "brave" and brave_key:
            from knowledge_storm.rm import BraveRM
            return BraveRM(brave_search_api_key=brave_key, k=5)

        # Google Custom Search
        if engine == "google" and google_key and google_cse:
            from knowledge_storm.rm import GoogleSearch
            return GoogleSearch(api_key=google_key, search_engine_id=google_cse, k=5)

        # Tavily AI (tam içerik döndürür)
        if engine == "tavily" and tavily_key:
            from knowledge_storm.rm import TavilySearchRM
            return TavilySearchRM(
                tavily_search_api_key=tavily_key,
                k=5,
                include_raw_content=True,
            )

        # Bing
        if engine == "bing" and bing_key:
            from knowledge_storm.rm import BingSearch
            return BingSearch(bing_search_api_key=bing_key, k=5)

        # SearXNG (kendi sunucusu, gizlilik odaklı)
        if engine == "searxng" and searxng_url:
            from knowledge_storm.rm import SearXNG
            return SearXNG(searxng_api_url=searxng_url, k=5)

        # Varsayılan: DuckDuckGo (ücretsiz)
        try:
            from knowledge_storm.rm import DuckDuckGoSearchRM
            return _SafeDuckDuckGoRM(DuckDuckGoSearchRM(k=5))
        except Exception as exc:
            raise RuntimeError(
                f"Hiçbir arama motoru başlatılamadı. "
                f"DuckDuckGo hatası: {exc}. "
                f"'pip install duckduckgo-search' komutunu deneyin."
            )

    # ──────────────────────────────────────────────
    # Kalite analizi (NovelWriter'dan esinlendi)
    # ──────────────────────────────────────────────
    def analyze_quality(self, article: str, topic: str, api_key: str, model: str = "claude-haiku-4-5-20251001") -> dict:
        """Makaleyi 6 boyutta puanla ve açık soruları tespit et."""
        if not article or not api_key:
            return {}

        try:
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)

            prompt = f"""Sen bir araştırma kalite değerlendirme uzmanısın. Aşağıdaki araştırma makalesini analiz et.

KONU: {topic}

MAKALE (ilk 3000 karakter):
{article[:3000]}

Aşağıdaki JSON formatında yanıt ver (başka hiçbir şey yazma):
{{
  "scores": {{
    "Kaynak Yoğunluğu": <1-10 arası puan>,
    "Argüman Tutarlılığı": <1-10 arası puan>,
    "Gerçek Derinliği": <1-10 arası puan>,
    "Yapısal Netlik": <1-10 arası puan>,
    "Kapsam Genişliği": <1-10 arası puan>,
    "Tarafsızlık": <1-10 arası puan>
  }},
  "open_questions": [
    {{"soru": "<cevaplanmamış soru>", "önem": <1-10>, "konum": "<ilgili bölüm>"}},
    {{"soru": "<cevaplanmamış soru>", "önem": <1-10>, "konum": "<ilgili bölüm>"}}
  ],
  "guclu_yanlar": ["<güçlü yön 1>", "<güçlü yön 2>"],
  "zayif_yanlar": ["<zayıf yön 1>", "<zayıf yön 2>"],
  "genel_puan": <1-10 arası genel puan>,
  "ozet": "<2-3 cümle değerlendirme>"
}}"""

            msg = client.messages.create(
                model=model,
                max_tokens=1200,
                messages=[{"role": "user", "content": prompt}],
            )
            raw = msg.content[0].text.strip()
            # JSON bloğu varsa çıkar
            if "```" in raw:
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw)
        except Exception as e:
            return {"error": str(e)}

    # ──────────────────────────────────────────────
    # Çıktı okuyucu
    # ──────────────────────────────────────────────
    def _read_output(self, session_dir: Path, topic: str, session_id: str, project: str, category: str) -> dict:
        result = {
            "session_id": session_id,
            "topic": topic,
            "project": project,
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "article": "",
            "outline": "",
            "references": [],
            "error": None,
        }

        for fname in ["storm_gen_article_polished.txt", "storm_gen_article.txt"]:
            p = session_dir / fname
            if p.exists():
                result["article"] = p.read_text(encoding="utf-8")
                break

        op = session_dir / "storm_gen_outline.txt"
        if op.exists():
            result["outline"] = op.read_text(encoding="utf-8")

        rp = session_dir / "url_to_info.json"
        if rp.exists():
            try:
                with open(rp, encoding="utf-8") as f:
                    data = json.load(f)
                result["references"] = list(data.keys()) if isinstance(data, dict) else []
            except Exception:
                pass

        return result

    # ──────────────────────────────────────────────
    # Oturum yönetimi
    # ──────────────────────────────────────────────
    def list_sessions(self) -> list:
        sessions = []
        for d in sorted(self.output_dir.iterdir(), reverse=True):
            if d.is_dir():
                mf = d / "metadata.json"
                if mf.exists():
                    try:
                        with open(mf, encoding="utf-8") as f:
                            sessions.append(json.load(f))
                    except Exception:
                        pass
        return sessions

    def load_session(self, session_id: str) -> Optional[dict]:
        session_dir = self.output_dir / session_id
        if not session_dir.exists():
            return None
        mf = session_dir / "metadata.json"
        meta = {}
        if mf.exists():
            with open(mf, encoding="utf-8") as f:
                meta = json.load(f)
        for fname in ["storm_gen_article_polished.txt", "storm_gen_article.txt"]:
            p = session_dir / fname
            if p.exists():
                meta["article"] = p.read_text(encoding="utf-8")
                break
        op = session_dir / "storm_gen_outline.txt"
        if op.exists():
            meta["outline"] = op.read_text(encoding="utf-8")
        rp = session_dir / "url_to_info.json"
        if rp.exists():
            try:
                with open(rp, encoding="utf-8") as f:
                    data = json.load(f)
                meta["references"] = list(data.keys()) if isinstance(data, dict) else []
            except Exception:
                meta["references"] = []
        else:
            meta.setdefault("references", [])
        return meta

    def delete_session(self, session_id: str) -> bool:
        d = self.output_dir / session_id
        if d.exists():
            shutil.rmtree(d)
            return True
        return False
