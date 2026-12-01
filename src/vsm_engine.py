import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

from src.models import Document, SearchResult
from src.preprocessor import TextPreprocessor
from src.smart_weighting import SmartWeighting


class VectorSpaceEngine:
    """
    Seyrek Matris (Sparse Matrix) ve Ters İndeks (Inverted Index) tabanlı
    Vektör Uzayı Modeli (VSM) arama motoru.
    """

    def __init__(self, documents: List[Document]):
        self.documents: Dict[int, Document] = {doc.doc_id: doc for doc in documents}
        self.total_docs: int = len(documents)

        # Ters İndeks: term -> {doc_id: raw_tf}
        self.inverted_index: Dict[str, Dict[int, int]] = defaultdict(dict)
        self.doc_token_counts: Dict[int, int] = {}
        self.doc_max_tf: Dict[int, int] = {}

        # Seyrek Matris Önbelleği: doc_scheme -> {doc_id: {term: weight}}
        self._sparse_matrix_cache: Dict[str, Dict[int, Dict[str, float]]] = {}

        self._build_index()

    @classmethod
    def from_json(cls, filepath: str) -> "VectorSpaceEngine":
        """JSON dosyasından doküman koleksiyonunu yükleyerek motoru başlatır."""
        path = Path(filepath)
        with path.open("r", encoding="utf-8") as file:
            raw_docs = json.load(file)
        documents = [Document(**item) for item in raw_docs]
        return cls(documents)

    def _build_index(self) -> None:
        """Tüm dokümanları tarayarak Ters İndeks ve terim istatistiklerini kurar."""
        for doc_id, doc in self.documents.items():
            full_text = f"{doc.title} {doc.content}"
            tokens = TextPreprocessor.tokenize(full_text)
            self.doc_token_counts[doc_id] = len(tokens)

            tf_counts = Counter(tokens)
            if tf_counts:
                self.doc_max_tf[doc_id] = max(tf_counts.values())
                for term, raw_tf in tf_counts.items():
                    self.inverted_index[term][doc_id] = raw_tf
            else:
                self.doc_max_tf[doc_id] = 1

    def get_sparse_matrix(self, doc_scheme: str) -> Dict[int, Dict[str, float]]:
        """
        Verilen 3 harfli SMART doküman şemasına (örn. 'ltc', 'nnc', 'ntn') göre
        yalnızca sıfır olmayan (non-zero) ağırlıkları içeren seyrek matris üretir.
        """
        if doc_scheme in self._sparse_matrix_cache:
            return self._sparse_matrix_cache[doc_scheme]

        tf_mode, df_mode, norm_mode = doc_scheme[0], doc_scheme[1], doc_scheme[2]
        sparse_matrix: Dict[int, Dict[str, float]] = defaultdict(dict)

        for term, postings in self.inverted_index.items():
            df = len(postings)
            idf_weight = SmartWeighting.compute_idf(df, self.total_docs, df_mode)
            if idf_weight == 0.0:
                continue

            for doc_id, raw_tf in postings.items():
                tf_weight = SmartWeighting.compute_tf(raw_tf, self.doc_max_tf[doc_id], tf_mode)
                weight = tf_weight * idf_weight
                if weight > 0.0:
                    sparse_matrix[doc_id][term] = weight

        # Doküman normalizasyonunu (L2 Öklid Normu vb.) uygula
        normalized_matrix: Dict[int, Dict[str, float]] = {}
        for doc_id, vector in sparse_matrix.items():
            normalized_matrix[doc_id] = SmartWeighting.apply_normalization(vector, norm_mode)

        self._sparse_matrix_cache[doc_scheme] = normalized_matrix
        return normalized_matrix

    def build_query_vector(self, query: str, query_scheme: str) -> Dict[str, float]:
        """Kullanıcı sorgusunu SMART sorgu şemasına göre seyrek vektöre dönüştürür."""
        tf_mode, df_mode, norm_mode = query_scheme[0], query_scheme[1], query_scheme[2]
        tokens = TextPreprocessor.tokenize(query)
        if not tokens:
            return {}

        tf_counts = Counter(tokens)
        max_tf = max(tf_counts.values())
        query_vector: Dict[str, float] = {}

        for term, raw_tf in tf_counts.items():
            df = len(self.inverted_index.get(term, {}))
            if df == 0:
                continue  # Koleksiyonda hiç geçmeyen terimleri (OOV) atla

            tf_weight = SmartWeighting.compute_tf(raw_tf, max_tf, tf_mode)
            idf_weight = SmartWeighting.compute_idf(df, self.total_docs, df_mode)
            weight = tf_weight * idf_weight
            if weight > 0.0:
                query_vector[term] = weight

        return SmartWeighting.apply_normalization(query_vector, norm_mode)

    @staticmethod
    def dot_product(
        query_vector: Dict[str, float], doc_vector: Dict[str, float]
    ) -> Tuple[float, List[str]]:
        """
        İki seyrek vektör arasındaki nokta çarpımını (dot product) ve eşleşen terimleri hesaplar.
        Her iki vektör L2 normalize ise sonuç doğrudan Kosinüs Benzerliğidir.
        """
        score = 0.0
        matched_terms: List[str] = []

        for term, q_weight in query_vector.items():
            d_weight = doc_vector.get(term)
            if d_weight is not None:
                score += q_weight * d_weight
                matched_terms.append(term)

        return score, matched_terms

    def search(self, query: str, scheme: str = "ltc.ntc", top_k: int = 10) -> List[SearchResult]:
        """Sorguyu belirtilen SMART şemasıyla değerlendirir ve ilk K sonucu döner."""
        doc_scheme, query_scheme = SmartWeighting.parse_scheme(scheme)
        doc_matrix = self.get_sparse_matrix(doc_scheme)
        query_vector = self.build_query_vector(query, query_scheme)

        if not query_vector:
            return []

        # Ters indeks optimizasyonu: sadece sorgu terimlerinden en az birini içeren adaylar
        candidate_doc_ids: Set[int] = set()
        for term in query_vector:
            candidate_doc_ids.update(self.inverted_index.get(term, {}).keys())

        scored_results: List[SearchResult] = []
        for doc_id in candidate_doc_ids:
            doc_vector = doc_matrix.get(doc_id, {})
            score, matched = self.dot_product(query_vector, doc_vector)
            if score > 0.0:
                scored_results.append(
                    SearchResult(
                        doc_id=doc_id,
                        title=self.documents[doc_id].title,
                        score=round(score, 4),
                        token_count=self.doc_token_counts[doc_id],
                        matched_terms=sorted(matched),
                    )
                )

        scored_results.sort(key=lambda r: r.score, reverse=True)
        return scored_results[:top_k]

    def get_sparsity_stats(self, doc_scheme: str = "ltc") -> Dict[str, float]:
        """Seyrek matrisin boyut ve bellek tasarrufu (seyreklik oranı) istatistiklerini döner."""
        matrix = self.get_sparse_matrix(doc_scheme)
        vocab_size = len(self.inverted_index)
        dense_cells = self.total_docs * vocab_size
        non_zero_cells = sum(len(vec) for vec in matrix.values())
        sparsity_ratio = (1.0 - (non_zero_cells / dense_cells)) * 100 if dense_cells > 0 else 0.0

        return {
            "total_docs": self.total_docs,
            "vocab_size": vocab_size,
            "dense_cells": dense_cells,
            "non_zero_cells": non_zero_cells,
            "sparsity_percent": round(sparsity_ratio, 2),
        }
