import math
from typing import Dict, Tuple


class SmartWeighting:
    """
    SMART (ddd.qqq) ağırlıklandırma şemalarını hesaplar.
    Bileşenler:
      1. Terim Frekansı (TF): 'n' (Natural), 'l' (Logarithm), 'a' (Augmented), 'b' (Boolean)
      2. Doküman Frekansı (DF): 'n' (No IDF), 't' (Standard IDF)
      3. Normalizasyon (Norm): 'n' (None), 'c' (Cosine / L2 Öklid Normu)
    """

    VALID_TF = {"n", "l", "a", "b"}
    VALID_DF = {"n", "t"}
    VALID_NORM = {"n", "c"}

    @classmethod
    def parse_scheme(cls, scheme: str) -> Tuple[str, str]:
        """'ltc.ntc' formatındaki şemayı doğrular ve (doc_scheme, query_scheme) döner."""
        parts = scheme.strip().lower().split(".")
        if len(parts) != 2 or len(parts[0]) != 3 or len(parts[1]) != 3:
            raise ValueError(f"Geçersiz SMART şema formatı: '{scheme}'. Örnek: 'ltc.ntc'")

        for part in parts:
            if part[0] not in cls.VALID_TF or part[1] not in cls.VALID_DF or part[2] not in cls.VALID_NORM:
                raise ValueError(f"Desteklenmeyen SMART bileşeni: '{part}'")

        return parts[0], parts[1]

    @staticmethod
    def compute_tf(raw_tf: int, max_tf: int, mode: str) -> float:
        if raw_tf <= 0:
            return 0.0
        if mode == "n":  # Natural
            return float(raw_tf)
        if mode == "l":  # Logarithmic
            return 1.0 + math.log10(raw_tf)
        if mode == "a":  # Augmented
            denom = max_tf if max_tf > 0 else 1
            return 0.5 + (0.5 * raw_tf / denom)
        if mode == "b":  # Boolean
            return 1.0
        raise ValueError(f"Bilinmeyen TF modu: {mode}")

    @staticmethod
    def compute_idf(df: int, total_docs: int, mode: str) -> float:
        if mode == "n":  # No IDF
            return 1.0
        if mode == "t":  # Standard IDF
            if df <= 0 or total_docs <= 0:
                return 0.0
            return math.log10(total_docs / df)
        raise ValueError(f"Bilinmeyen DF modu: {mode}")

    @staticmethod
    def l2_normalize(vector: Dict[str, float]) -> Dict[str, float]:
        """Vektörü L2 Öklid Normu (birim uzunluk) ile normalize eder."""
        norm = math.sqrt(sum(weight * weight for weight in vector.values()))
        if norm == 0.0:
            return vector
        return {term: weight / norm for term, weight in vector.items()}

    @classmethod
    def apply_normalization(cls, vector: Dict[str, float], mode: str) -> Dict[str, float]:
        if mode == "n":
            return vector
        if mode == "c":
            return cls.l2_normalize(vector)
        raise ValueError(f"Bilinmeyen normalizasyon modu: {mode}")