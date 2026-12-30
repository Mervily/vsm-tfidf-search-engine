import argparse
import json
import webbrowser
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from cli import CORPUS_PATH, DEFAULT_BENCHMARK_QUERIES
from src.evaluator import VSMEvaluator
from src.vsm_engine import VectorSpaceEngine

HTML_PAGE = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>VSM & TF-IDF Arama Motoru (SMART)</title>
  <style>
    :root {
      --bg: #0f172a;
      --panel: #1e293b;
      --panel-2: #0b1220;
      --border: #334155;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-2: #818cf8;
      --ok: #34d399;
      --warn: #fbbf24;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    .container { max-width: 1180px; margin: 0 auto; padding: 24px 18px 48px; }
    header {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 12px; padding-bottom: 18px; border-bottom: 1px solid var(--border);
    }
    h1 { margin: 0; font-size: 1.45rem; letter-spacing: -0.01em; }
    .subtitle { color: var(--muted); font-size: 0.9rem; margin-top: 2px; }
    .pill-row { display: flex; flex-wrap: wrap; gap: 8px; }
    .pill {
      background: var(--panel); border: 1px solid var(--border); border-radius: 999px;
      padding: 6px 12px; font-size: 0.82rem; color: var(--text);
    }
    .pill strong { color: var(--accent); }
    .search-box {
      margin-top: 20px; background: var(--panel); border: 1px solid var(--border);
      border-radius: 12px; padding: 16px;
    }
    .search-row { display: flex; flex-wrap: wrap; gap: 10px; }
    input[type="text"], select {
      background: var(--panel-2); color: var(--text); border: 1px solid var(--border);
      border-radius: 8px; padding: 10px 12px; font-size: 0.95rem;
    }
    input[type="text"] { flex: 1 1 320px; }
    select { min-width: 140px; }
    button {
      border: none; border-radius: 8px; padding: 10px 16px; font-size: 0.92rem;
      font-weight: 600; cursor: pointer; transition: opacity 0.15s;
    }
    button:hover { opacity: 0.9; }
    .btn-primary { background: var(--accent); color: #082f49; }
    .btn-secondary { background: var(--accent-2); color: #1e1b4b; }
    .btn-ghost {
      background: transparent; color: var(--text); border: 1px solid var(--border);
      padding: 6px 10px; font-size: 0.8rem; font-weight: 500;
    }
    .samples { margin-top: 10px; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .samples span { color: var(--muted); font-size: 0.82rem; }
    .actions-bar {
      margin-top: 14px; display: flex; flex-wrap: wrap; justify-content: space-between;
      align-items: center; gap: 10px;
    }
    .status { color: var(--muted); font-size: 0.86rem; }
    .grid-single { display: grid; gap: 12px; margin-top: 16px; }
    .grid-compare {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 14px; margin-top: 16px;
    }
    .col-card {
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 14px;
    }
    .col-header {
      display: flex; justify-content: space-between; align-items: center;
      padding-bottom: 10px; margin-bottom: 10px; border-bottom: 1px solid var(--border);
    }
    .scheme-badge {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      background: var(--panel-2); border: 1px solid var(--border);
      padding: 3px 8px; border-radius: 6px; color: var(--accent); font-weight: 700;
    }
    .result-card {
      background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
      padding: 14px;
    }
    .col-card .result-card { background: var(--panel-2); margin-bottom: 10px; }
    .result-top { display: flex; justify-content: space-between; gap: 12px; align-items: baseline; }
    .result-title { font-weight: 600; font-size: 1rem; }
    .doc-id { color: var(--accent); font-family: monospace; margin-right: 6px; }
    .score { font-family: monospace; font-weight: 700; color: var(--ok); white-space: nowrap; }
    .bar-wrap {
      height: 6px; background: #0b1220; border-radius: 999px; overflow: hidden; margin: 8px 0;
      border: 1px solid #1e293b;
    }
    .bar-fill { height: 100%; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
    .meta { display: flex; flex-wrap: wrap; gap: 10px; color: var(--muted); font-size: 0.82rem; }
    .terms { color: #cbd5e1; }
    .empty {
      margin-top: 18px; padding: 28px; text-align: center; color: var(--muted);
      background: var(--panel); border: 1px dashed var(--border); border-radius: 12px;
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>VSM &amp; TF-IDF Arama Motoru</h1>
        <div class="subtitle">SMART Ağırlıklandırma, Seyrek Matris ve L2 Uzunluk Normalizasyonu</div>
      </div>
      <div class="pill-row" id="statsPills">
        <div class="pill">Yükleniyor...</div>
      </div>
    </header>

    <section class="search-box">
      <div class="search-row">
        <input id="queryInput" type="text" placeholder="Arama sorgusu girin (ör. vektör uzayı modeli kosinüs benzerliği)" />
        <select id="schemeSelect" title="SMART Şeması">
          <option value="ltc.ntc" selected>ltc.ntc (SMART)</option>
          <option value="nnc.atc">nnc.atc (SMART)</option>
          <option value="ntn.ntn">ntn.ntn (Basit TF*IDF)</option>
          <option value="lnc.ltc">lnc.ltc</option>
          <option value="bnn.bnn">bnn.bnn (Boolean)</option>
        </select>
        <button class="btn-primary" onclick="runSearch()">Ara</button>
        <button class="btn-secondary" onclick="runCompare()">3 Şemayı Kıyasla</button>
      </div>
      <div class="samples">
        <span>Örnek sorgular:</span>
        <button class="btn-ghost" onclick="useQuery('vektör uzayı modeli kosinüs benzerliği')">vektör uzayı modeli kosinüs benzerliği</button>
        <button class="btn-ghost" onclick="useQuery('seyrek matris ters indeks bellek')">seyrek matris ters indeks bellek</button>
        <button class="btn-ghost" onclick="useQuery('smart şeması l2 öklid normalizasyonu uzun doküman')">smart şeması l2 öklid normalizasyonu</button>
      </div>
    </section>

    <div class="actions-bar">
      <div class="status" id="statusText">Sorgu girip Ara veya 3 Şemayı Kıyasla butonuna tıklayın.</div>
      <button class="btn-ghost" onclick="downloadReport()">benchmark_report.md İndir</button>
    </div>

    <div id="resultsArea"></div>
  </div>

  <script>
    const queryInput = document.getElementById('queryInput');
    const schemeSelect = document.getElementById('schemeSelect');
    const resultsArea = document.getElementById('resultsArea');
    const statusText = document.getElementById('statusText');

    queryInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') runSearch();
    });

    async function loadStats() {
      const res = await fetch('/api/stats');
      const s = await res.json();
      document.getElementById('statsPills').innerHTML = `
        <div class="pill">Doküman (N): <strong>${s.total_docs}</strong></div>
        <div class="pill">Sözlük (|V|): <strong>${s.vocab_size}</strong></div>
        <div class="pill">Sıfır Olmayan: <strong>${s.non_zero_cells} / ${s.dense_cells}</strong></div>
        <div class="pill">Seyreklik: <strong>%${s.sparsity_percent}</strong></div>
      `;
    }

    function useQuery(q) {
      queryInput.value = q;
      runSearch();
    }

    function renderResultCard(r, rank, maxScore) {
      const pct = maxScore > 0 ? Math.max(4, Math.round((r.score / maxScore) * 100)) : 0;
      const terms = (r.matched_terms || []).join(', ');
      return `
        <div class="result-card">
          <div class="result-top">
            <div class="result-title"><span class="doc-id">#${rank} [ID:${r.doc_id}]</span>${escapeHtml(r.title)}</div>
            <div class="score">${r.score.toFixed(4)}</div>
          </div>
          <div class="bar-wrap"><div class="bar-fill" style="width:${pct}%"></div></div>
          <div class="meta">
            <span>Kategori: <strong>${escapeHtml(r.category)}</strong></span>
            <span>Uzunluk: <strong>${r.token_count}</strong> terim</span>
            <span class="terms">Eşleşen: [${escapeHtml(terms)}]</span>
          </div>
        </div>
      `;
    }

    async function runSearch() {
      const q = queryInput.value.trim();
      const scheme = schemeSelect.value;
      if (!q) return;
      statusText.textContent = 'Aranıyor...';
      const res = await fetch(`/api/search?q=${encodeURIComponent(q)}&scheme=${encodeURIComponent(scheme)}`);
      const data = await res.json();
      if (data.error) {
        statusText.textContent = 'Hata: ' + data.error;
        return;
      }
      const results = data.results || [];
      statusText.textContent = `Şema: ${scheme.toUpperCase()} — ${results.length} sonuç listelendi.`;
      if (!results.length) {
        resultsArea.innerHTML = '<div class="empty">Eşleşen doküman bulunamadı.</div>';
        return;
      }
      const maxScore = Math.max(...results.map(r => r.score));
      resultsArea.innerHTML = `<div class="grid-single">${results.map((r, i) => renderResultCard(r, i + 1, maxScore)).join('')}</div>`;
    }

    async function runCompare() {
      const q = queryInput.value.trim() || 'vektör uzayı modeli kosinüs benzerliği';
      queryInput.value = q;
      statusText.textContent = 'SMART şemaları kıyaslanıyor...';
      const res = await fetch(`/api/compare?q=${encodeURIComponent(q)}`);
      const data = await res.json();
      const schemes = data.schemes || {};
      statusText.textContent = `Kıyaslama tamamlandı: "${q}"`;
      const cols = Object.entries(schemes).map(([scheme, report]) => {
        const items = report.results || [];
        const maxScore = items.length ? Math.max(...items.map(r => r.score)) : 1;
        const cards = items.length
          ? items.map((r, i) => renderResultCard(r, i + 1, maxScore)).join('')
          : '<div class="empty">Sonuç yok</div>';
        return `
          <div class="col-card">
            <div class="col-header">
              <span class="scheme-badge">${scheme.toUpperCase()}</span>
              <span class="status">Ort. Uzunluk: ${report.avg_top_k_length} terim</span>
            </div>
            ${cards}
          </div>
        `;
      }).join('');
      resultsArea.innerHTML = `<div class="grid-compare">${cols}</div>`;
    }

    function downloadReport() {
      window.location.href = '/api/report';
    }

    function escapeHtml(str) {
      return String(str)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;')
        .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    loadStats();
    useQuery('vektör uzayı modeli kosinüs benzerliği');
  </script>
</body>
</html>
"""


def create_handler(engine: VectorSpaceEngine, evaluator: VSMEvaluator):
    class VSMHandler(BaseHTTPRequestHandler):
        def _send_json(self, payload: dict, status: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            params = parse_qs(parsed.query)

            if parsed.path == "/":
                body = HTML_PAGE.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if parsed.path == "/api/stats":
                self._send_json(engine.get_sparsity_stats("ltc"))
                return

            if parsed.path == "/api/search":
                query = params.get("q", [""])[0].strip()
                scheme = params.get("scheme", ["ltc.ntc"])[0].strip()
                try:
                    results = engine.search(query, scheme=scheme, top_k=10)
                    self._send_json(
                        {"query": query, "scheme": scheme, "results": [asdict(r) for r in results]}
                    )
                except ValueError as err:
                    self._send_json({"error": str(err)}, status=400)
                return

            if parsed.path == "/api/compare":
                query = params.get("q", [DEFAULT_BENCHMARK_QUERIES[0]])[0].strip()
                reports = evaluator.compare_schemes(query, top_k=10)
                payload = {
                    scheme: {
                        "avg_top_k_length": rep.avg_top_k_length,
                        "results": [asdict(r) for r in rep.results],
                    }
                    for scheme, rep in reports.items()
                }
                self._send_json({"query": query, "schemes": payload})
                return

            if parsed.path == "/api/report":
                report_path = evaluator.export_markdown_report(DEFAULT_BENCHMARK_QUERIES)
                body = Path(report_path).read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="benchmark_report.md"')
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            self.send_error(404, "Not Found")

        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return  # Terminal çıktısını temiz tut

    return VSMHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="VSM & TF-IDF Web Arayüzü")
    parser.add_argument("--host", default="127.0.0.1", help="Sunucu adresi (varsayılan: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port numarası (varsayılan: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Tarayıcıyı otomatik açma")
    args = parser.parse_args()

    if not CORPUS_PATH.exists():
        raise FileNotFoundError(f"Veri dosyası bulunamadı: {CORPUS_PATH}")

    engine = VectorSpaceEngine.from_json(str(CORPUS_PATH))
    evaluator = VSMEvaluator(engine)
    server = ThreadingHTTPServer((args.host, args.port), create_handler(engine, evaluator))
    url = f"http://{args.host}:{args.port}"

    print(f"VSM Web Arayüzü çalışıyor -> {url}")
    print("Durdurmak için Ctrl+C tuşlarına basın.")

    if not args.no_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nWeb arayüzü kapatılıyor...")
        server.server_close()


if __name__ == "__main__":
    main()
