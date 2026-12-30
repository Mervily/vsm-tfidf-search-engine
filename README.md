# VSM & TF-IDF Arama Motoru (SMART Destekli)

Bu proje, **Vektör Uzayı Modeli (Vector Space Model - VSM)** ve **TF-IDF** ağırlıklandırma yaklaşımlarını **SMART (`ddd.qqq`)** notasyonu ile uygulayan, harici kütüphane bağımlılığı olmayan bir Python arama motorudur.

## Ekip Üyeleri

| Öğrenci Numarası | Ad Soyad |
| :--- | :--- |
| `2309111119` | Merve Beçit |
| `2309011021` | Yunus Emre Atlanel |

- **GitHub Deposu:** https://github.com/Mervily/vsm-tfidf-search-engine

## Özellikler

- **Ters İndeks ve Seyrek Matris (Sparse Matrix):** Yalnızca sıfır olmayan terim ağırlıklarını saklayarak bellek tasarrufu ve hızlı nokta çarpım hesaplaması sağlar.
- **SMART Ağırlıklandırma Desteği:** Doküman ve sorgu vektörleri için farklı bileşen kombinasyonlarını destekler (ör. `ltc.ntc`, `nnc.atc`, `ntn.ntn`):
  - **TF (Terim Frekansı):** `n` (Natural), `l` (Logarithmic), `a` (Augmented), `b` (Boolean)
  - **DF (Doküman Frekansı):** `n` (No IDF), `t` (Standard IDF)
  - **Normalizasyon:** `n` (None), `c` (Cosine / L2 Öklid Normu)
- **Türkçe Ön İşleme:** Küçük harfe dönüştürme, noktalama temizliği ve Türkçe stop-word eleme.
- **Şema Kıyaslama ve Raporlama:** Farklı SMART şemalarını aynı sorgu üzerinde karşılaştırır ve Markdown formatında (`benchmark_report.md`) rapor üretir.

## Gereksinimler

- **Python 3.10+** (Testler Python 3.13 ile çalıştırılmıştır.)
- Harici kütüphane bağımlılığı yoktur; proje yalnızca Python standart kütüphanesini kullanır (`requirements.txt` uyumluluk için dahildir).
- Veri seti (`data/sample_corpus.json`) depo içinde hazır olarak gelir; ek veri indirme veya `.env` yapılandırması gerekmez.

## Kurulum ve Çalıştırma

### 1. Depoyu Klonlama

```bash
git clone https://github.com/Mervily/vsm-tfidf-search-engine.git
cd vsm-tfidf-search-engine
```

### 2. Sanal Ortam Oluşturma ve Bağımlılıkları Yükleme

**Windows (PowerShell / CMD):**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Uygulamayı Başlatma

#### Seçenek A: Web Arayüzü (Önerilen)

Tarayıcı üzerinden arama yapmak, `ltc.ntc` / `nnc.atc` / `ntn.ntn` şemalarını yan yana kıyaslamak ve seyrek matris istatistiklerini görmek için:

```bash
python web_ui.py
```

Sunucu varsayılan olarak `http://127.0.0.1:8000` adresinde açılır (farklı port için `python web_ui.py --port 8080`, tarayıcıyı otomatik açmamak için `--no-browser` kullanabilirsiniz).

#### Seçenek B: Komut Satırı Arayüzü (CLI)

Etkileşimli komut satırı arayüzünü (CLI) başlatmak için:

```bash
python cli.py
```

Program açıldığında `data/sample_corpus.json` veri setini yükler ve varsayılan `ltc.ntc` şeması ile sorgu bekler.

### CLI Komutları

| Komut | Açıklama |
| :--- | :--- |
| `<sorgu metni>` | Aktif SMART şeması ile en yüksek skorlu ilk 10 dokümanı listeler |
| `:scheme <ddd.qqq>` | Aktif SMART şemasını değiştirir (ör. `:scheme nnc.atc`, `:scheme ntn.ntn`) |
| `:compare <sorgu>` | `ltc.ntc`, `nnc.atc` ve `ntn.ntn` şemalarının sonuçlarını yan yana kıyaslar |
| `:stats` | Seyrek matris boyutunu, sıfır olmayan hücre sayısını ve seyreklik oranını gösterir |
| `:report` | Varsayılan benchmark sorguları için `benchmark_report.md` dosyasını oluşturur |
| `:help` | Kullanılabilir komutların özetini gösterir |
| `:quit` | Programdan çıkar (`:q` veya `exit` de kullanılabilir) |

## Karşılaştırma Raporu

Varsayılan benchmark sorguları için `ltc.ntc`, `nnc.atc` ve `ntn.ntn` şemalarının Top-10 sonuç ve L2 uzunluk normalizasyonu karşılaştırmasını doğrudan [`benchmark_report.md`](benchmark_report.md) dosyasında inceleyebilirsiniz.

## Testleri Çalıştırma

Birim testlerini çalıştırmak için proje kök dizininde şu komutu kullanabilirsiniz:

```bash
python -m unittest discover -s tests -v
```

## Proje Yapısı

```text
.
├── cli.py                   # Etkileşimli komut satırı arayüzü
├── web_ui.py                # Harici bağımlılıksız tarayıcı tabanlı web arayüzü
├── requirements.txt         # Bağımlılık dosyası (yalnızca standart kütüphane)
├── benchmark_report.md      # Üretilmiş SMART şemaları karşılaştırma raporu
├── data/
│   └── sample_corpus.json   # Örnek Türkçe doküman koleksiyonu
├── src/
│   ├── evaluator.py         # Şema karşılaştırma ve Markdown rapor üretimi
│   ├── models.py            # Document, SearchResult ve rapor veri modelleri
│   ├── preprocessor.py      # Türkçe metin ön işleme ve stop-word temizliği
│   ├── smart_weighting.py   # SMART (ddd.qqq) TF, IDF ve L2 normalizasyon hesaplamaları
│   └── vsm_engine.py        # Ters indeks, seyrek matris ve kosinüs benzerliği motoru
└── tests/
    └── test_vsm.py          # Ön işleme, normalizasyon ve SMART şema testleri
```
