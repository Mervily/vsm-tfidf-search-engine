# VSM & TF-IDF SMART Şemaları Karşılaştırma Raporu

## 1. Koleksiyon ve Seyrek Matris İstatistikleri
- **Toplam Doküman Sayısı ($N$):** 14
- **Benzersiz Terim Sayısı ($|V|$):** 272
- **Yoğun Matris Hücre Sayısı ($N \times |V|$):** 3808
- **Sıfır Olmayan Ağırlık Sayısı:** 359
- **Seyreklik (Sparsity) Oranı:** %90.57

## 2. Şema Bazlı Top-10 Deney Sonuçları

### Sorgu: `vektör uzayı modeli kosinüs benzerliği`

#### Şema: `ltc.ntc` (Ort. Belge Uzunluğu: 39.14 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 1 | Vektör Uzayı Modeli ve Kosinüs Benzerliği | 0.3186 | 25 |
| 2 | 3 | Uzun ve Tekrarlı Doküman (Spam / Verbose Test) | 0.2384 | 114 |
| 3 | 14 | Kapsamlı Bilgi Erişimi Ders Notları (Çok Uzun Belge) | 0.1814 | 46 |
| 4 | 12 | Kosinüs Benzerliği ile Öklid Mesafesi Farkı | 0.1593 | 19 |
| 5 | 10 | BM25 ve Olasılıksal Erişim Modelleri | 0.0657 | 22 |
| 6 | 6 | L2 Öklid Normalizasyonu ve Doküman Uzunluğu | 0.0584 | 26 |
| 7 | 13 | Python ile Yüksek Performanslı Metin İşleme | 0.0253 | 22 |

#### Şema: `nnc.atc` (Ort. Belge Uzunluğu: 39.14 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 3 | Uzun ve Tekrarlı Doküman (Spam / Verbose Test) | 0.8775 | 114 |
| 2 | 1 | Vektör Uzayı Modeli ve Kosinüs Benzerliği | 0.6383 | 25 |
| 3 | 12 | Kosinüs Benzerliği ile Öklid Mesafesi Farkı | 0.3446 | 19 |
| 4 | 14 | Kapsamlı Bilgi Erişimi Ders Notları (Çok Uzun Belge) | 0.3166 | 46 |
| 5 | 10 | BM25 ve Olasılıksal Erişim Modelleri | 0.1419 | 22 |
| 6 | 6 | L2 Öklid Normalizasyonu ve Doküman Uzunluğu | 0.1314 | 26 |
| 7 | 13 | Python ile Yüksek Performanslı Metin İşleme | 0.0669 | 22 |

#### Şema: `ntn.ntn` (Ort. Belge Uzunluğu: 39.14 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 3 | Uzun ve Tekrarlı Doküman (Spam / Verbose Test) | 10.9996 | 114 |
| 2 | 1 | Vektör Uzayı Modeli ve Kosinüs Benzerliği | 2.4287 | 25 |
| 3 | 14 | Kapsamlı Bilgi Erişimi Ders Notları (Çok Uzun Belge) | 1.3749 | 46 |
| 4 | 12 | Kosinüs Benzerliği ile Öklid Mesafesi Farkı | 1.1840 | 19 |
| 5 | 6 | L2 Öklid Normalizasyonu ve Doküman Uzunluğu | 0.3354 | 26 |
| 6 | 10 | BM25 ve Olasılıksal Erişim Modelleri | 0.3354 | 22 |
| 7 | 13 | Python ile Yüksek Performanslı Metin İşleme | 0.1354 | 22 |

### Sorgu: `seyrek matris ters indeks bellek`

#### Şema: `ltc.ntc` (Ort. Belge Uzunluğu: 22.6 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 5 | Seyrek Matris ve Ters İndeks Yapıları | 0.5389 | 26 |
| 2 | 11 | İlişkisel Veritabanı İndeksleme Teknikleri | 0.1051 | 20 |
| 3 | 13 | Python ile Yüksek Performanslı Metin İşleme | 0.0749 | 22 |
| 4 | 8 | nnc.atc Şeması ve Artırılmış Terim Frekansı | 0.0329 | 24 |
| 5 | 2 | TF-IDF Ağırlıklandırma Matematiği | 0.0312 | 21 |

#### Şema: `nnc.atc` (Ort. Belge Uzunluğu: 22.6 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 5 | Seyrek Matris ve Ters İndeks Yapıları | 0.6500 | 26 |
| 2 | 11 | İlişkisel Veritabanı İndeksleme Teknikleri | 0.1489 | 20 |
| 3 | 13 | Python ile Yüksek Performanslı Metin İşleme | 0.0864 | 22 |
| 4 | 2 | TF-IDF Ağırlıklandırma Matematiği | 0.0502 | 21 |
| 5 | 8 | nnc.atc Şeması ve Artırılmış Terim Frekansı | 0.0393 | 24 |

#### Şema: `ntn.ntn` (Ort. Belge Uzunluğu: 22.6 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 5 | Seyrek Matris ve Ters İndeks Yapıları | 7.3896 | 26 |
| 2 | 11 | İlişkisel Veritabanı İndeksleme Teknikleri | 1.0102 | 20 |
| 3 | 13 | Python ile Yüksek Performanslı Metin İşleme | 0.7142 | 22 |
| 4 | 2 | TF-IDF Ağırlıklandırma Matematiği | 0.2960 | 21 |
| 5 | 8 | nnc.atc Şeması ve Artırılmış Terim Frekansı | 0.2960 | 24 |

### Sorgu: `smart şeması l2 öklid normalizasyonu uzun doküman`

#### Şema: `ltc.ntc` (Ort. Belge Uzunluğu: 36.11 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 4 | SMART Notasyonu ve ltc.ntc Şeması | 0.4164 | 27 |
| 2 | 6 | L2 Öklid Normalizasyonu ve Doküman Uzunluğu | 0.2844 | 26 |
| 3 | 8 | nnc.atc Şeması ve Artırılmış Terim Frekansı | 0.0873 | 24 |
| 4 | 12 | Kosinüs Benzerliği ile Öklid Mesafesi Farkı | 0.0638 | 19 |
| 5 | 14 | Kapsamlı Bilgi Erişimi Ders Notları (Çok Uzun Belge) | 0.0269 | 46 |
| 6 | 3 | Uzun ve Tekrarlı Doküman (Spam / Verbose Test) | 0.0230 | 114 |
| 7 | 2 | TF-IDF Ağırlıklandırma Matematiği | 0.0117 | 21 |
| 8 | 10 | BM25 ve Olasılıksal Erişim Modelleri | 0.0094 | 22 |
| 9 | 5 | Seyrek Matris ve Ters İndeks Yapıları | 0.0087 | 26 |

#### Şema: `nnc.atc` (Ort. Belge Uzunluğu: 36.11 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 4 | SMART Notasyonu ve ltc.ntc Şeması | 0.5288 | 27 |
| 2 | 6 | L2 Öklid Normalizasyonu ve Doküman Uzunluğu | 0.3718 | 26 |
| 3 | 12 | Kosinüs Benzerliği ile Öklid Mesafesi Farkı | 0.1124 | 19 |
| 4 | 8 | nnc.atc Şeması ve Artırılmış Terim Frekansı | 0.0987 | 24 |
| 5 | 14 | Kapsamlı Bilgi Erişimi Ders Notları (Çok Uzun Belge) | 0.0710 | 46 |
| 6 | 2 | TF-IDF Ağırlıklandırma Matematiği | 0.0524 | 21 |
| 7 | 3 | Uzun ve Tekrarlı Doküman (Spam / Verbose Test) | 0.0314 | 114 |
| 8 | 10 | BM25 ve Olasılıksal Erişim Modelleri | 0.0278 | 22 |
| 9 | 5 | Seyrek Matris ve Ters İndeks Yapıları | 0.0233 | 26 |

#### Şema: `ntn.ntn` (Ort. Belge Uzunluğu: 36.11 terim)
| Sıra | Doc ID | Başlık | Skor | Uzunluk (Terim) |
| :---: | :---: | :--- | :---: | :---: |
| 1 | 4 | SMART Notasyonu ve ltc.ntc Şeması | 6.4088 | 27 |
| 2 | 6 | L2 Öklid Normalizasyonu ve Doküman Uzunluğu | 3.5762 | 26 |
| 3 | 8 | nnc.atc Şeması ve Artırılmış Terim Frekansı | 0.8954 | 24 |
| 4 | 12 | Kosinüs Benzerliği ile Öklid Mesafesi Farkı | 0.8951 | 19 |
| 5 | 3 | Uzun ve Tekrarlı Doküman (Spam / Verbose Test) | 0.6826 | 114 |
| 6 | 14 | Kapsamlı Bilgi Erişimi Ders Notları (Çok Uzun Belge) | 0.5920 | 46 |
| 7 | 2 | TF-IDF Ağırlıklandırma Matematiği | 0.1812 | 21 |
| 8 | 5 | Seyrek Matris ve Ters İndeks Yapıları | 0.0906 | 26 |
| 9 | 10 | BM25 ve Olasılıksal Erişim Modelleri | 0.0906 | 22 |