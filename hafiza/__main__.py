"""python -m hafiza "deneyim yüzünden nereden red yedim?" """
import argparse
import os

from dotenv import load_dotenv
from google import genai

from hafiza.arama import (
    en_yakinlar,
    kelimeyle_ara,
    not_metni,
    soru_metni,
    vektorlere_cevir,
)
from hafiza.ornek_notlar import NOTLAR


def main():
    secenekler = argparse.ArgumentParser(prog="python -m hafiza")
    secenekler.add_argument("soru")
    secenekler.add_argument("--k", type=int, default=3, help="kaç not getirilsin")
    girdi = secenekler.parse_args()

    load_dotenv()
    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

    print("🔤 Kelimeyle arama:")
    bulunan = kelimeyle_ara(girdi.soru, NOTLAR)
    for i in bulunan:
        print(f"   {NOTLAR[i]}")
    if not bulunan:
        print("   (hiçbir şey bulamadı)")

    vektorler = vektorlere_cevir(client, [not_metni(n) for n in NOTLAR] + [soru_metni(girdi.soru)])
    print("\n🧠 Anlamla arama:")
    for i, puan in en_yakinlar(vektorler[-1], vektorler[:-1], girdi.k):
        print(f"   {puan:.2f}  {NOTLAR[i]}")


if __name__ == "__main__":
    main()
