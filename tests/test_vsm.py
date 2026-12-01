import math
import unittest
from pathlib import Path

from src.preprocessor import TextPreprocessor
from src.smart_weighting import SmartWeighting
from src.vsm_engine import VectorSpaceEngine


class TestVSMSearchEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        corpus_path = Path("data/sample_corpus.json")
        cls.engine = VectorSpaceEngine.from_json(str(corpus_path))

    def test_turkish_preprocessing(self):
        tokens = TextPreprocessor.tokenize("İSTANBUL ve IĞDIR'da Vektör Uzayı!")
        self.assertIn("istanbul", tokens)
        self.assertIn("ığdır", tokens)
        self.assertNotIn("ve", tokens)  # stop-word elenmeli

    def test_l2_normalization_produces_unit_vectors(self):
        sparse_matrix = self.engine.get_sparse_matrix("ltc")
        for doc_id, vector in sparse_matrix.items():
            norm = math.sqrt(sum(w * w for w in vector.values()))
            self.assertAlmostEqual(norm, 1.0, places=6, msg=f"Doc {doc_id} birim vektör değil")

    def test_sparse_matrix_excludes_zero_weights(self):
        sparse_matrix = self.engine.get_sparse_matrix("ltc")
        for vector in sparse_matrix.values():
            for weight in vector.values():
                self.assertGreater(weight, 0.0)

    def test_ltc_ntc_mitigates_length_bias_over_simple_tfidf(self):
        """
        Deney doğrulaması:
        Basit tf*idf (ntn.ntn) tekrarlı uzun belgeyi (ID:3) 1. sıraya taşırken,
        ltc.ntc şeması L2 norm ve logaritmik TF ile kısa/odaklı belgeyi (ID:1) 1. sıraya almalı.
        """
        query = "vektör uzayı modeli kosinüs benzerliği"
        simple_results = self.engine.search(query, scheme="ntn.ntn", top_k=5)
        ltc_results = self.engine.search(query, scheme="ltc.ntc", top_k=5)

        self.assertEqual(simple_results[0].doc_id, 3)
        self.assertEqual(ltc_results[0].doc_id, 1)

    def test_nnc_atc_scheme_returns_valid_cosine_range(self):
        results = self.engine.search("vektör uzayı modeli", scheme="nnc.atc", top_k=10)
        self.assertGreater(len(results), 0)
        for res in results:
            self.assertGreaterEqual(res.score, 0.0)
            self.assertLessEqual(res.score, 1.0001)

    def test_invalid_smart_scheme_raises_error(self):
        with self.assertRaises(ValueError):
            SmartWeighting.parse_scheme("xyz.123")

    def test_unknown_query_returns_empty(self):
        results = self.engine.search("qwertyuiopasdfgh", scheme="ltc.ntc")
        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()