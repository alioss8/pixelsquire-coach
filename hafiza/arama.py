"""Anlama göre arama: metni sayı listesine (vektöre) çevir, birbirine en yakın olanları bul."""
import math
import os
import re

from google import genai
from google.genai import types

MODEL = "gemini-embedding-2"
BOYUT = 768  # model 3072'ye kadar veriyor, birkaç yüz not için 768 yeter ve daha hafif

SURE_MS = 10_000  # Google 10 saniyeden kısa süreyi kabul etmiyor


def gemini_ac() -> genai.Client:
    # Burada yedek modele GEÇMİYORUZ: her modelin sayıları kendine göre, iki modelin vektörü karşılaştırılamaz.
    # Onun yerine süresinde cevap gelmezse aynı modeli bir kez daha deniyoruz.
    return genai.Client(
        api_key=os.environ["GOOGLE_API_KEY"],
        http_options=types.HttpOptions(timeout=SURE_MS, retry_options=types.HttpRetryOptions(attempts=2)),
    )


def vektorlere_cevir(client: genai.Client, metinler: list[str]) -> list[list[float]]:
    # Her metin ayrı Content içinde olmalı. Düz liste verirsek bu model hepsini TEK vektörde eritiyor
    # ve arama hata vermeden saçmalıyor.
    icerikler = [types.Content(parts=[types.Part(text=m)]) for m in metinler]
    cevap = client.models.embed_content(
        model=MODEL,
        contents=icerikler,
        config=types.EmbedContentConfig(output_dimensionality=BOYUT),
    )
    vektorler = [e.values for e in cevap.embeddings]
    if len(vektorler) != len(metinler):
        raise RuntimeError(f"{len(metinler)} metin gönderildi, {len(vektorler)} vektör geldi")
    return vektorler


# Model, sorunun soru, notun da not olduğunu bu öneklerden anlıyor.
def not_metni(metin: str) -> str:
    return f"title: none | text: {metin}"


def soru_metni(soru: str) -> str:
    return f"task: search result | query: {soru}"


def benzerlik(a: list[float], b: list[float]) -> float:
    """Kosinüs benzerliği: iki vektör aynı yöne bakıyorsa 1, ilgisizse 0'a yakın."""
    carpim = sum(x * y for x, y in zip(a, b, strict=True))
    return carpim / (math.hypot(*a) * math.hypot(*b))


def en_yakinlar(soru_vektoru: list[float], not_vektorleri: list[list[float]], k: int = 3) -> list[tuple[int, float]]:
    """En benzer k notun sırasını ve puanını döndürür (top-k)."""
    puanlar = [(i, benzerlik(soru_vektoru, v)) for i, v in enumerate(not_vektorleri)]
    return sorted(puanlar, key=lambda p: p[1], reverse=True)[:k]


def kelimeyle_ara(soru: str, notlar: list[str]) -> list[int]:
    """Karşılaştırma için düz arama: soruyla ortak kelimesi olan notlar."""
    aranan = kelimeler(soru)
    return [i for i, n in enumerate(notlar) if aranan & kelimeler(n)]


def kelimeler(metin: str) -> set[str]:
    # Python "I" harfini "i" yapıyor, Türkçede "ı" olmalı.
    kucuk = metin.replace("I", "ı").replace("İ", "i").lower()
    return {k for k in re.findall(r"\w+", kucuk) if len(k) > 2}
