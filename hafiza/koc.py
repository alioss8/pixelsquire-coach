"""python -m hafiza.koc "hangi şirket bana iş teklifi gönderdi?"

Koç, uydurma başvuru notlarına bakarak cevap verir. Asıl koçtan (ajan.py) şimdilik ayrı:
uydurma notlar gerçek haftayla karışmasın.
"""
import argparse
import asyncio

from dotenv import load_dotenv
from langchain_core.messages import ToolMessage

from ajan import MODEL_HATALARI, MODELLER, yedekli_sor
from hafiza.arac import hafiza_araci
from hafiza.arama import gemini_ac
from hafiza.ornek_notlar import NOTLAR

KURALLAR = """Kullanıcının iş başvurusu notlarına bakarak sorularını cevaplayan bir koçsun. Türkçe ve kısa yaz.

1. Cevap vermeden önce notlarda_ara aracını çağır.
2. Notu anlam kaybı olmadan yorumla: soru ile not aynı şeyi farklı kelimelerle söylüyorsa cevap odur.
   Ama notta olmayan yeni bir bilgi ekleme.
3. Gelen notlar soruya yakın olabilir ama cevabı içermeyebilir. Cevap notta açıkça yazmıyorsa
   "Notlarında bu yazmıyor" de ve tahmin yürütme.

Örnek: Soru "hangi kursa yazıldım?", gelen not "Örnek Akademi: eğitime kayıt oldum".
Doğru: "Örnek Akademi." (kurs ve eğitim burada aynı şey)

Örnek: Soru "hangi şirket beni işe aldı?", gelen not "Örnek AŞ: ilk görüşme iyi geçti".
Yanlış: "Örnek AŞ seni işe aldı." (iyi geçmesi işe alındığın anlamına gelmez, bu yeni bilgi)
Doğru: "Notlarında işe alındığın yazmıyor."
"""


async def main():
    secenekler = argparse.ArgumentParser(prog="python -m hafiza.koc")
    secenekler.add_argument("soru")
    secenekler.add_argument("--sure", type=float, default=30, help="model başına en fazla kaç saniye")
    secenekler.add_argument("--model", help=f"sadece bu modeli dene, örn. {MODELLER[-1]}")
    girdi = secenekler.parse_args()

    load_dotenv()
    try:
        arac = hafiza_araci(gemini_ac(), NOTLAR)
    except MODEL_HATALARI as e:
        raise SystemExit(f"Notlar aranamadı ({type(e).__name__}). Biraz bekleyip tekrar dene.") from e

    modeller = [girdi.model] if girdi.model else MODELLER
    mesajlar = await yedekli_sor([arac], KURALLAR, girdi.soru, girdi.sure, modeller)

    getirilenler = [m.text for m in mesajlar if isinstance(m, ToolMessage)]
    if not getirilenler:
        print("\n⚠️ Koç notlara hiç bakmadı")
    for metin in getirilenler:
        print(f"\n📒 Koçun eline gelen:\n{metin}")
    print(f"\n🤖 Koç:\n{mesajlar[-1].text}")


if __name__ == "__main__":
    asyncio.run(main())
