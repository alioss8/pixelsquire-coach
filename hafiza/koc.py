"""python -m hafiza.koc "hangi şirket bana iş teklifi gönderdi?"

Koç, uydurma başvuru notlarına bakarak cevap verir. Asıl koçtan (ajan.py) şimdilik ayrı:
uydurma notlar gerçek haftayla karışmasın.
"""
import argparse
import asyncio
import os

from dotenv import load_dotenv
from google import genai
from langchain_core.messages import ToolMessage

from ajan import MODEL_HATALARI, MODELLER, koca_sor, modeli_ac
from hafiza.arac import hafiza_araci
from hafiza.ornek_notlar import NOTLAR

KURALLAR = """Kullanıcının iş başvurusu notlarına bakarak sorularını cevaplayan bir koçsun. Türkçe ve kısa yaz.

1. Cevap vermeden önce notlarda_ara aracını çağır.
2. Notta yazanı yorumlama, olduğu gibi getir.
3. Gelen notlar soruya yakın olabilir ama cevabı içermeyebilir. Cevap notta açıkça yazmıyorsa
   "Notlarında bu yazmıyor" de ve tahmin yürütme.

Örnek: Soru "hangi şirket beni işe aldı?", gelen not "Örnek AŞ: ilk görüşme iyi geçti".
Yanlış: "Örnek AŞ seni işe aldı."
Doğru: "Notlarında işe alındığın yazmıyor."
"""


async def main():
    secenekler = argparse.ArgumentParser(prog="python -m hafiza.koc")
    secenekler.add_argument("soru")
    soru = secenekler.parse_args().soru

    load_dotenv()
    arac = hafiza_araci(genai.Client(api_key=os.environ["GOOGLE_API_KEY"]), NOTLAR)

    for model_adi in MODELLER:
        try:
            print(f"⏳ {model_adi} deneniyor...")
            mesajlar = await koca_sor(modeli_ac(model_adi), [arac], KURALLAR, soru)
            break
        except MODEL_HATALARI as e:
            print(f"⚠️ {model_adi} başarısız ({type(e).__name__}), sıradakine geçiliyor...")
    else:
        raise RuntimeError("Hiçbir model cevap vermedi")

    getirilenler = [m.text for m in mesajlar if isinstance(m, ToolMessage)]
    if not getirilenler:
        print("\n⚠️ Koç notlara hiç bakmadı")
    for metin in getirilenler:
        print(f"\n📒 Koçun eline gelen:\n{metin}")
    print(f"\n🤖 Koç:\n{mesajlar[-1].text}")


if __name__ == "__main__":
    asyncio.run(main())
