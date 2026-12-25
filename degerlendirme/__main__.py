"""Gerçek modeli sabit haftaya karşı sınar: python -m degerlendirme --tekrar 5

Prompt ve model gerçek, sadece hafta verisi uydurma. Model her seferinde farklı yazdığı için
aynı soru birkaç kez sorulur; tek bir doğru cevap şans olabilir.
"""
import argparse
import asyncio
import json
import time
from datetime import datetime
from pathlib import Path

from langchain_core.tools import tool

from ajan import (
    MODEL_HATALARI,
    MODELLER,
    cagrilan_araclar,
    koca_sor,
    mcp_istemcisi,
    modeli_ac,
    sistem_promptunu_cek,
)
from degerlendirme.kontroller import (
    haftayi_oku,
    soylenmeyen_aksayanlar,
    uydurma_sayilar,
)
from degerlendirme.ornek_hafta import ANAHTARLAR, HAFTA

# Koç 3 dakika bekleyebilir, ama burada art arda soruyoruz: takılan soruyu çabuk geçelim.
SORU_SURESI = 60
SONUCLAR = Path(__file__).parent / "sonuclar"
GOREVLER = haftayi_oku(HAFTA)


@tool
def get_weekly_history() -> str:
    """Aktif görevlerin son 7 gündeki durumu: hangi günler yapıldı, birimler ve notlar.
    Kullanıcı haftasının nasıl geçtiğini, neleri aksattığını sorduğunda kullan."""
    return HAFTA


def puanla(cevap: str, araclar: list[str]) -> dict:
    return {
        "arac_cagirmadi": "get_weekly_history" not in araclar,
        "uydurma_sayi": uydurma_sayilar(cevap, GOREVLER, ANAHTARLAR),
        "soylenmeyen": soylenmeyen_aksayanlar(cevap, GOREVLER, ANAHTARLAR),
    }


def temiz(puan: dict) -> bool:
    return not any(puan.values())


async def degerlendir(llm, sistem_promptu: str, tekrar: int) -> list[dict]:
    sonuclar = []
    for i in range(1, tekrar + 1):
        print(f"[{i}/{tekrar}] soruluyor... ", end="", flush=True)
        basla = time.monotonic()
        try:
            mesajlar = await koca_sor(
                llm, [get_weekly_history], sistem_promptu, sure=SORU_SURESI
            )
        except MODEL_HATALARI as e:
            # Cevap gelmemesi kalite sorunu değil. Ayrı sayıyoruz ki oranı bozmasın.
            print(f"⚠️ cevap alınamadı ({type(e).__name__}, {time.monotonic() - basla:.0f} sn)")
            sonuclar.append({"hata": type(e).__name__})
            continue

        cevap = mesajlar[-1].text
        puan = puanla(cevap, cagrilan_araclar(mesajlar))
        print(f"{'✅ temiz' if temiz(puan) else '❌ sorun var'} ({time.monotonic() - basla:.0f} sn)")
        if puan["arac_cagirmadi"]:
            print("    veriye hiç bakmadan cevap verdi")
        for h in puan["uydurma_sayi"]:
            print(f"    uydurma sayı: {h}")
        for g in puan["soylenmeyen"]:
            print(f"    söylenmeyen görev: {g}")
        sonuclar.append({"cevap": cevap, **puan})
    return sonuclar


def ozet(sonuclar: list[dict]) -> str:
    gelen = [s for s in sonuclar if "hata" not in s]
    n = len(gelen)
    if not n:
        return "Hiç cevap alınamadı. Biraz bekle ya da --model ile başka bir model dene."
    satirlar = [
        f"Cevap gelen: {n}/{len(sonuclar)}",
        f"Temiz: {sum(temiz({k: s[k] for k in s if k != 'cevap'}) for s in gelen)}/{n}",
        f"Uydurma sayı olan: {sum(bool(s['uydurma_sayi']) for s in gelen)}/{n}",
        f"Aksayan görevi atlayan: {sum(bool(s['soylenmeyen']) for s in gelen)}/{n}",
        f"Veriye bakmayan: {sum(s['arac_cagirmadi'] for s in gelen)}/{n}",
    ]
    return "\n".join(satirlar)


async def main():
    p = argparse.ArgumentParser(prog="python -m degerlendirme")
    p.add_argument("--tekrar", type=int, default=5)
    # Burada yedek modele geçmiyoruz: hangi modeli ölçtüğümüz belli olmalı.
    p.add_argument("--model", default=MODELLER[0], help=f"örn. {', '.join(MODELLER)}")
    args = p.parse_args()

    prompt = await sistem_promptunu_cek(mcp_istemcisi())
    print(f"Model: {args.model}, tekrar: {args.tekrar}\n")
    sonuclar = await degerlendir(modeli_ac(args.model), prompt, args.tekrar)
    print("\n" + ozet(sonuclar))

    SONUCLAR.mkdir(exist_ok=True)
    dosya = SONUCLAR / f"{datetime.now():%Y-%m-%d_%H-%M-%S}_{args.model}.json"
    kayit = {"model": args.model, "sonuclar": sonuclar}
    dosya.write_text(json.dumps(kayit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nCevapların tamamı: {dosya}")


if __name__ == "__main__":
    asyncio.run(main())
