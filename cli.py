import sys
from pathlib import Path

from src.evaluator import VSMEvaluator
from src.vsm_engine import VectorSpaceEngine

CORPUS_PATH = Path("data/sample_corpus.json")
DEFAULT_BENCHMARK_QUERIES = [
    "vektör uzayı modeli kosinüs benzerliği",
    "seyrek matris ters indeks bellek",
    "smart şeması l2 öklid normalizasyonu uzun doküman",
]


def print_help() -> None:
    print(
        """
Kullanılabilir Komutlar:
  <sorgu metni>        : Aktif SMART şeması ile ilk 10 sonucu listeler
  :scheme <ddd.qqq>    : Aktif şemayı değiştirir (örn: :scheme nnc.atc, :scheme ntn.ntn)
  :compare <sorgu>     : ltc.ntc, nnc.atc ve basit tf*idf (ntn.ntn) şemalarını kıyaslar
  :stats               : Seyrek matris boyut ve bellek tasarrufu istatistiklerini gösterir
  :report              : benchmark_report.md karşılaştırma raporunu oluşturur
  :help                : Bu yardım menüsünü gösterir
  :quit                : Programdan çıkar
"""
    )


def main() -> None:
    if not CORPUS_PATH.exists():
        print(f"Hata: Veri dosyası bulunamadı -> {CORPUS_PATH}")
        sys.exit(1)

    engine = VectorSpaceEngine.from_json(str(CORPUS_PATH))
    evaluator = VSMEvaluator(engine)
    active_scheme = "ltc.ntc"

    print("=" * 65)
    print("  VSM & TF-IDF ARAMA MOTORU (SMART Destekli CLI)")
    print("=" * 65)
    print(f"Yüklü Doküman: {engine.total_docs} | Sözlük Boyutu: {len(engine.inverted_index)} terim")
    print("Komutları görmek için ':help', çıkmak için ':quit' yazın.")

    while True:
        try:
            user_input = input(f"\n[{active_scheme}] Sorgu > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nÇıkış yapılıyor...")
            break

        if not user_input:
            continue

        if user_input.lower() in {":quit", ":q", "exit"}:
            print("Görüşmek üzere!")
            break

        if user_input.lower() == ":help":
            print_help()
            continue

        if user_input.lower() == ":stats":
            stats = engine.get_sparsity_stats(active_scheme.split(".")[0])
            print("\n--- Seyrek Matris (Sparse Matrix) İstatistikleri ---")
            print(f"  Doküman Sayısı (N)     : {stats['total_docs']}")
            print(f"  Sözlük Boyutu (|V|)    : {stats['vocab_size']}")
            print(f"  Yoğun Matris Hücresi   : {stats['dense_cells']}")
            print(f"  Sıfır Olmayan Ağırlık  : {stats['non_zero_cells']}")
            print(f"  Seyreklik Oranı        : %{stats['sparsity_percent']}")
            continue

        if user_input.lower() == ":report":
            out = evaluator.export_markdown_report(DEFAULT_BENCHMARK_QUERIES)
            print(f"Karşılaştırma raporu oluşturuldu: {out.resolve()}")
            continue

        if user_input.lower().startswith(":scheme "):
            new_scheme = user_input.split(maxsplit=1)[1].strip()
            try:
                engine.search("test", scheme=new_scheme, top_k=1)
                active_scheme = new_scheme.lower()
                print(f"Aktif SMART şeması güncellendi -> {active_scheme}")
            except ValueError as err:
                print(f"Hata: {err}")
            continue

        if user_input.lower().startswith(":compare"):
            parts = user_input.split(maxsplit=1)
            query = parts[1].strip() if len(parts) > 1 else DEFAULT_BENCHMARK_QUERIES[0]
            print(evaluator.format_comparison_text(query))
            continue

        # Normal arama sorgusu
        results = engine.search(user_input, scheme=active_scheme, top_k=10)
        if not results:
            print("Eşleşen doküman bulunamadı.")
            continue

        print(f"\n--- Top-{len(results)} Sonuç ({active_scheme.upper()}) ---")
        for rank, res in enumerate(results, start=1):
            terms_str = ", ".join(res.matched_terms)
            print(
                f"  {rank:>2}. [ID:{res.doc_id:<2}] {res.title} "
                f"| Skor: {res.score:.4f} | Uzunluk: {res.token_count} | Eşleşen: [{terms_str}]"
            )


if __name__ == "__main__":
    main()