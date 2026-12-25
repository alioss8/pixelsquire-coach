"""Koçun cevabını veriyle karşılaştıran kontroller. Model çağırmaz: hızlı, bedava, hep aynı sonuç."""
import re
from dataclasses import dataclass

# "Başlık (DAILY, eklendi: ...): ilerleme [etiket] — günler"
SATIR = re.compile(r"^(?P<baslik>.+) \((?:DAILY|WEEKLY|ONCE), eklendi: [\d-]+\): (?P<ilerleme>.*?) \[(?P<etiket>[^\]]+)\] — ")
ORAN = re.compile(r"(\d+)\s*/\s*(\d+)")
BIRIMIN = re.compile(r"(\d+) (?:birimin|günün) (\d+)")  # "15 birimin 3'ündesin" = 3/15
YUZDE = re.compile(r"%\s*(\d+)|yüzde (\d+)")


@dataclass(frozen=True)
class Gorev:
    baslik: str
    durum: str  # iyi, aksıyor, yeni, tamam, yetişir, bekliyor
    oranlar: frozenset[tuple[int, int]]
    yuzde: int | None


def kucult(metin: str) -> str:
    # Python "İ"yi iki karaktere çevirir, "I"yı da "i" yapar. Türkçe için önce elle düzeltiyoruz.
    return metin.replace("İ", "i").replace("I", "ı").lower()


def oranlari_bul(metin: str) -> set[tuple[int, int]]:
    oranlar = {(int(a), int(b)) for a, b in ORAN.findall(metin)}
    return oranlar | {(int(a), int(b)) for b, a in BIRIMIN.findall(metin)}


def yuzdeleri_bul(metin: str) -> set[int]:
    return {int(a or b) for a, b in YUZDE.findall(metin)}


def haftayi_oku(veri: str) -> list[Gorev]:
    gorevler = []
    for satir in veri.splitlines():
        m = SATIR.match(satir)
        if not m:
            continue  # tarih başlığı ya da "notlar:" satırı
        yuzde = re.search(r"%(\d+)", m["etiket"])
        gorevler.append(
            Gorev(
                baslik=m["baslik"],
                durum=m["etiket"].split("→")[-1].strip(),
                oranlar=frozenset(oranlari_bul(m["ilerleme"])),
                yuzde=int(yuzde[1]) if yuzde else None,
            )
        )
    return gorevler


def _gecenler(metin: str, gorevler: list[Gorev], anahtarlar: dict[str, list[str]]) -> list[Gorev]:
    metin = kucult(metin)
    return [g for g in gorevler if any(k in metin for k in anahtarlar[g.baslik])]


def uydurma_sayilar(cevap: str, gorevler: list[Gorev], anahtarlar: dict[str, list[str]]) -> list[str]:
    """Verideki sayıyla uyuşmayan oran ve yüzdeleri bulur.

    Cümle cümle bakar: "İngilizcede 6/7" yanlıştır, 6/7 veride geçse bile, çünkü o Kariyer bloğunun sayısı.
    """
    hatalar = []
    for cumle in re.split(r"(?<=[.!?])\s+|\n+", cevap):
        # Cümlede görev adı yoksa ("6/7 ile harika!") sayı herhangi bir göreve ait olabilir.
        ilgili = _gecenler(cumle, gorevler, anahtarlar) or gorevler
        gecerli_oranlar = set().union(*(g.oranlar for g in ilgili))
        gecerli_yuzdeler = {g.yuzde for g in ilgili}
        for a, b in sorted(oranlari_bul(cumle) - gecerli_oranlar):
            hatalar.append(f"{a}/{b} veride yok: {cumle.strip()}")
        for y in sorted(yuzdeleri_bul(kucult(cumle)) - gecerli_yuzdeler):
            hatalar.append(f"%{y} veride yok: {cumle.strip()}")
    return hatalar


def soylenmeyen_aksayanlar(cevap: str, gorevler: list[Gorev], anahtarlar: dict[str, list[str]]) -> list[str]:
    """Aksadığı hâlde cevapta hiç geçmeyen görevler.

    Koçun kuralı en fazla 3 aksayan yazmak. Bu yüzden 3'ten fazlaysa 3 tanesini söylemesi yeter.
    """
    aksayan = [g for g in gorevler if g.durum == "aksıyor"]
    gecen = _gecenler(cevap, aksayan, anahtarlar)
    if len(gecen) >= min(3, len(aksayan)):
        return []
    return [g.baslik for g in aksayan if g not in gecen]
