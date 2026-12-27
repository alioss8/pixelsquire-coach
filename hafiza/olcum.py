"""python -m hafiza.olcum

"Bu puanın altındaysa notlarda yok de" kuralındaki puanı (eşiği) seçmek için ölçüm.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv
from google import genai

from hafiza.arama import en_yakinlar, not_metni, soru_metni, vektorlere_cevir
from hafiza.ornek_notlar import NOTLAR
from hafiza.ornek_sorular import CEVABI_OLAN, CEVABI_OLMAYAN

ESIKLER = [e / 100 for e in range(56, 84, 2)]


@dataclass
class Sonuc:
    soru: str
    puan: float  # birinci sıradaki notun puanı
    bulunan: int  # birinci sıradaki not
    beklenen: int | None  # None: cevap notlarda yok


def dogru_cevaplanan(sonuclar: list[Sonuc], esik: float) -> int:
    """Eşiği geçen ve birinci sıradaki notu doğru olan sorular. Yüksek olsun isteriz."""
    return sum(s.beklenen is not None and s.bulunan == s.beklenen and s.puan >= esik for s in sonuclar)


def bosuna_getirilen(sonuclar: list[Sonuc], esik: float) -> int:
    """Cevabı olmadığı halde eşiği geçen sorular: koç bunlarda uydurabilir. Düşük olsun isteriz."""
    return sum(s.beklenen is None and s.puan >= esik for s in sonuclar)


def olc(client: genai.Client) -> list[Sonuc]:
    beklenenler = {**CEVABI_OLAN, **dict.fromkeys(CEVABI_OLMAYAN)}
    vektorler = vektorlere_cevir(client, [not_metni(n) for n in NOTLAR] + [soru_metni(s) for s in beklenenler])
    not_vektorleri, soru_vektorleri = vektorler[: len(NOTLAR)], vektorler[len(NOTLAR) :]

    sonuclar = []
    for (soru, beklenen), vektor in zip(beklenenler.items(), soru_vektorleri, strict=True):
        [(bulunan, puan)] = en_yakinlar(vektor, not_vektorleri, k=1)
        sonuclar.append(Sonuc(soru, puan, bulunan, beklenen))
    return sonuclar


def main():
    load_dotenv()
    sonuclar = olc(genai.Client(api_key=os.environ["GOOGLE_API_KEY"]))

    print("Birinci sıradaki notun puanı, yüksekten düşüğe:\n")
    for s in sorted(sonuclar, key=lambda s: s.puan, reverse=True):
        if s.beklenen is None:
            durum = "⚪ cevabı yok  "
        elif s.bulunan == s.beklenen:
            durum = "✅ doğru not   "
        else:
            durum = "❌ yanlış not  "
        print(f"   {s.puan:.3f}  {durum}  {s.soru}")

    print(f"\nEşik   Doğru cevap (/{len(CEVABI_OLAN)})   Boşuna getirilen (/{len(CEVABI_OLMAYAN)})")
    for esik in ESIKLER:
        print(f"{esik:.2f}   {dogru_cevaplanan(sonuclar, esik):^16}   {bosuna_getirilen(sonuclar, esik):^21}")


if __name__ == "__main__":
    main()
