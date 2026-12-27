"""python -m hafiza.sinav

Not koçuna örnek soruları sorar, cevapları düz kodla puanlar: doğru notu buldu mu, cevap yokken uydurdu mu?
olcum.py aramayı ölçer, bu dosya koçun yazdığı cevabı.
"""
import argparse
import asyncio
import re
from collections import Counter

from dotenv import load_dotenv
from langchain_core.messages import ToolMessage

from ajan import MODEL_HATALARI, MODELLER, koca_sor, modeli_ac
from hafiza.arac import hafiza_araci
from hafiza.arama import gemini_ac
from hafiza.koc import KURALLAR
from hafiza.ornek_notlar import NOTLAR
from hafiza.ornek_sorular import (
    CEVABI_OLAN,
    CEVABI_OLMAYAN,
    YENI_CEVABI_OLAN,
    YENI_CEVABI_OLMAYAN,
)

DOGRU = "✅ doğru"
UYDURMA = "❌ uydurma"  # cevap notlarda yok, koç yine de cevap verdi
KACIRMA = "❌ kaçırma"  # cevap notlarda var, koç "yazmıyor" dedi
YANLIS_NOT = "❌ yanlış not"
BOS = "❌ boş cevap"
GELMEDI = "⚠️ cevap gelmedi"  # süre, kota, ağ: koçun hatası değil, orana katmıyoruz
DURUMLAR = [DOGRU, UYDURMA, KACIRMA, YANLIS_NOT, BOS, GELMEDI]

SIRKETLER = [n.split(",")[0] for n in NOTLAR]
YOK_DIYOR = re.compile(r"yazmıyor|yer almıyor|bulunmuyor|geçmiyor|bilgi yok|bir şey yok|bilgi bulamadım", re.IGNORECASE)


def puanla(cevap: str, beklenen: int | None) -> str:
    """beklenen: cevabın yazdığı notun sırası, None ise cevap notlarda yok."""
    if not cevap.strip():
        return BOS
    yok_diyor = bool(YOK_DIYOR.search(cevap))
    if beklenen is None:
        return DOGRU if yok_diyor else UYDURMA
    if yok_diyor:
        return KACIRMA
    gecen = [s for s in SIRKETLER if s in cevap]
    return DOGRU if gecen == [SIRKETLER[beklenen]] else YANLIS_NOT


def arama_notu(mesajlar: list, beklenen: int | None) -> str:
    """Hata aramada mı, koçta mı? Doğru not koçun eline hiç gelmediyse suç aramadadır."""
    gelenler = [m.text for m in mesajlar if isinstance(m, ToolMessage)]
    if not gelenler:
        return "  (notlara bakmadı)"
    if beklenen is not None and not any(NOTLAR[beklenen] in g for g in gelenler):
        return "  (arama doğru notu getirmedi)"
    return ""


async def sinav_yap(llm, arac, sorular: dict[str, int | None], sure: float, bekle: float) -> Counter:
    sayac = Counter()
    for i, (soru, beklenen) in enumerate(sorular.items()):
        if i:
            await asyncio.sleep(bekle)
        try:
            mesajlar = await koca_sor(llm, [arac], KURALLAR, soru, sure)
        except MODEL_HATALARI as e:
            sayac[GELMEDI] += 1
            print(f"{GELMEDI}  {soru}\n      {type(e).__name__}", flush=True)
            continue
        cevap = mesajlar[-1].text.strip()
        durum = puanla(cevap, beklenen)
        sayac[durum] += 1
        print(f"{durum}  {soru}{arama_notu(mesajlar, beklenen)}\n      {' '.join(cevap.split())}", flush=True)
    return sayac


def ozet(sayac: Counter) -> str:
    gelen = sayac.total() - sayac[GELMEDI]
    satirlar = [f"Doğru: {sayac[DOGRU]}/{gelen}"]
    satirlar += [f"{d}: {sayac[d]}" for d in DURUMLAR[1:] if sayac[d]]
    return "\n".join(satirlar)


async def main():
    p = argparse.ArgumentParser(prog="python -m hafiza.sinav")
    p.add_argument("--tekrar", type=int, default=1, help="sorular kaç tur sorulsun")
    # Burada yedek modele geçmiyoruz: hangi modeli ölçtüğümüz belli olmalı.
    p.add_argument("--model", default=MODELLER[-1])
    p.add_argument("--sure", type=float, default=20, help="soru başına en fazla kaç saniye")
    p.add_argument("--bekle", type=float, default=8, help="iki soru arasında kaç saniye beklensin (kota için)")
    girdi = p.parse_args()

    load_dotenv()
    try:
        arac = hafiza_araci(gemini_ac(), NOTLAR)
    except MODEL_HATALARI as e:
        raise SystemExit(f"Notlar aranamadı ({type(e).__name__}). Biraz bekleyip tekrar dene.") from e

    gruplar = {
        "İlk 16 soru": {**CEVABI_OLAN, **dict.fromkeys(CEVABI_OLMAYAN)},
        "Yeni 8 soru": {**YENI_CEVABI_OLAN, **dict.fromkeys(YENI_CEVABI_OLMAYAN)},
    }
    llm = modeli_ac(girdi.model)
    toplamlar = {ad: Counter() for ad in gruplar}
    for tur in range(1, girdi.tekrar + 1):
        for ad, sorular in gruplar.items():
            print(f"\n--- {ad}, {girdi.model}, tur {tur}/{girdi.tekrar} ---\n", flush=True)
            toplamlar[ad] += await sinav_yap(llm, arac, sorular, girdi.sure, girdi.bekle)
            await asyncio.sleep(girdi.bekle)
    for ad, sayac in toplamlar.items():
        print(f"\n{ad}\n{ozet(sayac)}")


if __name__ == "__main__":
    asyncio.run(main())
