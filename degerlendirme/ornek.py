"""Sayı kontrolünü anahtarsız gösterir: python -m degerlendirme.ornek

Model çağırmaz. İki cevap da elle yazıldı, kontrol ise gerçek değerlendirmenin kullandığı kodun aynısı.
"""
import sys

from degerlendirme.kontroller import (
    haftayi_oku,
    soylenmeyen_aksayanlar,
    uydurma_sayilar,
)
from degerlendirme.ornek_hafta import ANAHTARLAR, HAFTA

DOGRU = (
    "Kariyer bloğunda 6/7 gün, çok iyi gitmişsin. "
    "İngilizce 1/7 günde kaldı, başvurularda da 3/15 birimdesin."
)
# 6/7 veride var ama Kariyer bloğunun sayısı. Başvurular da aksadığı hâlde hiç geçmiyor.
YANLIS = "İngilizcede 6/7 gün, harika bir hafta. Kariyer bloğu da %86 ile iyi."


def kontrol_et(cevap: str) -> list[str]:
    gorevler = haftayi_oku(HAFTA)
    return [f"yanlış sayı: {h}" for h in uydurma_sayilar(cevap, gorevler, ANAHTARLAR)] + [
        f"atlanan görev: {g}" for g in soylenmeyen_aksayanlar(cevap, gorevler, ANAHTARLAR)
    ]


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # eski Windows terminali ✅ basarken hata vermesin
    print("Haftanın gerçek rakamları")
    for g in haftayi_oku(HAFTA):
        oranlar = ", ".join(f"{a}/{b}" for a, b in sorted(g.oranlar, key=lambda o: o[1]))
        print(f"  {g.baslik:<18} {oranlar:<11} {g.durum}")
    for ad, cevap in (("Cevap 1", DOGRU), ("Cevap 2", YANLIS)):
        sorunlar = kontrol_et(cevap)
        print(f"\n{ad}: {cevap}")
        print("  ✅ temiz" if not sorunlar else "\n".join(f"  ❌ {s}" for s in sorunlar))


if __name__ == "__main__":
    main()
