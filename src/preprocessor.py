import re
from typing import List, Set


class TextPreprocessor:
    """Metinleri normalize eder, tokenize eder ve etkisiz kelimeleri (stop-words) temizler."""

    TR_STOPWORDS: Set[str] = {
        "acaba", "ama", "ancak", "artık", "aslında", "az", "bana", "bazen",
        "bazı", "belki", "ben", "beni", "benim", "beri", "beş", "bile", "bir",
        "birçok", "biri", "birkaç", "birkez", "birşey", "birşeyi", "biz", "bize",
        "bizi", "bizim", "böyle", "böylece", "bu", "buna", "bunda", "bundan",
        "bunlar", "bunları", "bunların", "bunu", "bunun", "burada", "çok",
        "çünkü", "da", "daha", "dahi", "de", "defa", "diye", "dokuz", "dolayı",
        "dört", "elbette", "en", "fakat", "falan", "felan", "filan", "gene",
        "gibi", "hangi", "hangisi", "hani", "hatta", "hem", "henüz", "hep",
        "hepsi", "her", "herkes", "hiç", "hiçbir", "için", "ile", "ise", "işte",
        "kadar", "karşın", "katrilyon", "kendi", "kendine", "kendini", "kendisi",
        "ki", "kim", "kime", "kimi", "kimin", "kimisi", "madem", "mı", "mi",
        "mu", "mü", "nasıl", "ne", "neden", "nedir", "nerde", "nerede", "nereden",
        "nereye", "nesi", "neyse", "niçin", "niye", "o", "olan", "olarak", "oldu",
        "olduğu", "olduğunu", "olduklarını", "olmadı", "olmadığı", "olmak",
        "olması", "olmayan", "olmaz", "olsa", "olsun", "olup", "olur", "olursa",
        "oluyor", "on", "ona", "ondan", "onlar", "onları", "onların", "onu",
        "onun", "oysa", "öyle", "pek", "rağmen", "sadece", "sanki", "sen",
        "senden", "seni", "senin", "siz", "sizden", "size", "sizi", "sizin",
        "sonra", "şayet", "şey", "şeyden", "şeyi", "şeyler", "şimdi", "şöyle",
        "şu", "şuna", "şunda", "şundan", "şunlar", "şunu", "şunun", "tabi",
        "tamam", "tüm", "tümü", "üzere", "var", "ve", "veya", "ya", "yani",
        "yapacak", "yapılan", "yapılması", "yapıyor", "yapmak", "yaptı",
        "yaptığı", "yaptığını", "yaptıkları", "yerine", "yine", "yoksa", "zaten"
    }

    @staticmethod
    def turkish_lower(text: str) -> str:
        """Türkçe İ/I dönüşümünü kayıpsız yapar."""
        return text.replace("İ", "i").replace("I", "ı").lower()

    @classmethod
    def tokenize(cls, text: str) -> List[str]:
        """Metni küçük harfe çevirir, noktalama işaretlerini atar ve stop-word'leri eler."""
        if not text:
            return []
        normalized = cls.turkish_lower(text)
        tokens = re.findall(r"[a-zçğıöşü0-9]+", normalized)
        return [
            token for token in tokens
            if token not in cls.TR_STOPWORDS and len(token) > 1
        ]