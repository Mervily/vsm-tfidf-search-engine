from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class Document:
    """Koleksiyondaki tek bir belgeyi temsil eder."""
    doc_id: int
    title: str
    content: str
    category: str = "Genel"


@dataclass
class SearchResult:
    """Arama sonucunda dönen sıralı belge ve benzerlik skoru."""
    doc_id: int
    title: str
    score: float
    token_count: int
    matched_terms: List[str] = field(default_factory=list)


@dataclass
class SchemeBenchmarkReport:
    """Farklı SMART şemalarının Top-K performans ve uzunluk yanlılığı özeti."""
    scheme: str
    query: str
    results: List[SearchResult]
    avg_top_k_length: float
