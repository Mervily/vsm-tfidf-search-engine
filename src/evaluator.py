from pathlib import Path
from typing import Dict, List, Optional

from src.models import SchemeBenchmarkReport
from src.vsm_engine import VectorSpaceEngine


class VSMEvaluator:
    """
    Farklı SMART ağırlıklandırma şemalarını ilk 10 sonuç (Top-10) kalitesi
    ve L2 doküman uzunluk normalizasyonu adaleti açısından kıyaslar.
    """

    DEFAULT_SCHEMES = ["ltc.ntc", "nnc.atc", "ntn.ntn"]

    def __init__(self, engine: VectorSpaceEngine):
        self.engine = engine

    def evaluate_scheme(
        self, query: str, scheme: str, top_k: int = 10
    ) -> SchemeBenchmarkReport:
        results = self.engine.search(query, scheme=scheme, top_k=top_k)
        avg_length = (
            sum(r.token_count for r in results) / len(results) if results else 0.0
        )
        return SchemeBenchmarkReport(
            scheme=scheme,
            query=query,
            results=results,
            avg_top_k_length=round(avg_length, 2),
        )

    def compare_schemes(
        self,
        query: str,
        schemes: Optional[List[str]] = None,
        top_k: int = 10,
    ) -> Dict[str, SchemeBenchmarkReport]:
        target_schemes = schemes or self.DEFAULT_SCHEMES
        return {
            scheme: self.evaluate_scheme(query, scheme, top_k=top_k)
            for scheme in target_schemes
        }

    @staticmethod
    def _find_rank(report: SchemeBenchmarkReport, doc_id: int) -> str:
        for idx, res in enumerate(report.results, start=1):
            if res.doc_id == doc_id:
                return f"#{idx} (Skor: {res.score:.4f})"
        return "İlk 10 dışında"

    def format_comparison_text(
        self,
        query: str,
        schemes: Optional[List[str]] = None,
        top_k: int = 10,
    ) -> str:
        reports = self.compare_schemes(query, schemes=schemes, top_k=top_k)
        lines = [
            "=" * 82,
            f"DENEY SORGUSU: '{query}' (Top-{top_k})",
            "=" * 82,
        ]

        for scheme, report in reports.items():
            label = "Basit TF*IDF" if scheme == "ntn.ntn" else "SMART"
            lines.append(
                f"\n>>> Şema: {scheme.upper()} ({label}) | "
                f"İlk {len(report.results)} Ort. Uzunluk: {report.avg_top_k_length} kelime"
            )
            lines.append("-" * 82)
            lines.append(f"{'Sıra':<5} {'ID':<4} {'Başlık':<48} {'Skor':<10} {'Uzunluk'}")
            lines.append("-" * 82)
            for rank, res in enumerate(report.results, start=1):
                short_title = (
                    res.title[:45] + "..." if len(res.title) > 48 else res.title
                )
                lines.append(
                    f"{rank:<5} {res.doc_id:<4} {short_title:<48} {res.score:<10.4f} {res.token_count} terim"
                )

        # Uzunluk normalizasyonu adalet özeti (ID:1 kısa-odaklı vs ID:3 uzun-tekrarlı)
        if "ltc.ntc" in reports and "ntn.ntn" in reports:
            lines.append("\n" + "=" * 82)
            lines.append("L2 UZUNLUK NORMALİZASYONU ADALET ANALİZİ (Kısa ID:1 vs Uzun Spam ID:3)")
            lines.append("=" * 82)
            for scheme, report in reports.items():
                r1 = self._find_rank(report, 1)
                r3 = self._find_rank(report, 3)
                lines.append(
                    f"  • {scheme.upper():<8} -> Kısa Odaklı Belge (ID:1): {r1:<22} | Uzun Tekrarlı Belge (ID:3): {r3}"
                )

        return "\n".join(lines)

    def export_markdown_report(
        self, queries: List[str], output_path: str = "benchmark_report.md"
    ) -> Path:
        """Deney sonuçlarını teslim raporuna hazır Markdown tablosu olarak dışa aktarır."""
        stats = self.engine.get_sparsity_stats("ltc")
        md_lines = [
            "# VSM & TF-IDF SMART Şemaları Karşılaştırma Raporu",
            "",
            "## 1. Koleksiyon ve Seyrek Matris İstatistikleri",
            f"- **Toplam Doküman Sayısı ($N$):** {stats['total_docs']}",
            f"- **Benzersiz Terim Sayısı ($|V|$):** {stats['vocab_size']}",
            f"- **Yoğun Matris Hücre Sayısı ($N \\times |V|$):** {stats['dense_cells']}",
            f"- **Sıfır Olmayan Ağırlık Sayısı:** {stats['non_zero_cells']}",
            f"- **Seyreklik (Sparsity) Oranı:** %{stats['sparsity_percent']}",
            "",
            "## 2. Şema Bazlı Top-10 Deney Sonuçları",
        ]

        for query in queries:
            reports = self.compare_schemes(query, top_k=10)
            md_lines.append(f"\n### Sorgu: `{query}`")
            for scheme, report in reports.items():
                md_lines.append(
                    f"\n#### Şema: `{scheme}` (Ort. Belge Uzunluğu: {report.avg_top_k_length} terim)"
                )
                md_lines.append("| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |")
                md_lines.append("| :---: | :---: | :--- | :---: | :---: |")
                for rank, res in enumerate(report.results, start=1):
                    md_lines.append(
                        f"| {rank} | {res.doc_id} | {res.title} | {res.score:.4f} | {res.token_count} |"
                    )

        path = Path(output_path)
        path.write_text("\n".join(md_lines), encoding="utf-8")
        return path