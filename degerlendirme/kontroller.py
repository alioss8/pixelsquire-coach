"""Koçun cevabını veriyle karşılaştıran kontroller. Model çağırmaz: hızlı, bedava, hep aynı sonuç."""
import re
from dataclasses import dataclass

# "Başlık (DAILY, eklendi: ...): ilerleme [etiket] — günler"
SATIR = re.compile(r"^(?P<baslik>.+) \((?:DAILY|WEEKLY|ONCE), eklendi: [\d-]+\): (?P<ilerleme>.*?) \[(?P<etiket>[^\]]+)\] — ")
ORAN = re.compile(r"(\d+)\s*/\s*(\d+)")
# Koç oranı çoğu zaman yazıyla söylüyor: "7 günde yalnızca 1 kez" = 1/7, "15 birimden 3'ündesin" = 3/15
YAZIYLA = re.compile(
    r"(\d+) (?:günde|günün|günden|birimde|birimin|birimden) (?:(?:yalnızca|sadece|toplam|toplamda|ancak) )?(\d+)"
)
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
    return oranlar | {(int(a), int(b)) for b, a in YAZIYLA.findall(metin)}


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


def _parcalar(cumle: str, gorevler: list[Gorev], anahtarlar: dict[str, list[str]]):
    """Cümleyi noktalama ve bağlaçlardan böler, her parçayı söz ettiği görevlerle eşler.

    Bölmezsek "İngilizcede 6/7, Kariyer bloğunda 1/7" yer değiştirmiş sayıları doğru sanılır:
    iki görevin sayıları aynı torbaya düşer.
    """
    ilgili: list[Gorev] = []
    onceki_sayisiz = False
    for parca in re.split(r"[,;:–—]\s+|\s+(?:ve|ama|fakat|ancak)\s+", cumle):
        gecen = _gecenler(parca, gorevler, anahtarlar)
        if gecen:
            # "İngilizce ve başvurularda 1/7 ve 3/15": ilk parçada sayı yok, görevi sonrakine taşı.
            ilgili = ilgili + gecen if onceki_sayisiz else gecen
        onceki_sayisiz = not (oranlari_bul(parca) or yuzdeleri_bul(kucult(parca)))
        yield parca, ilgili


def uydurma_sayilar(cevap: str, gorevler: list[Gorev], anahtarlar: dict[str, list[str]]) -> list[str]:
    """Verideki sayıyla uyuşmayan oran ve yüzdeleri bulur.

    Sayının veride geçmesi yetmez, sözü edilen göreve ait olmalı: 6/7 Kariyer bloğununsa
    "İngilizcede 6/7" yanlıştır.
    """
    hatalar = []
    for cumle in re.split(r"(?<=[.!?])\s+|\n+", cevap):
        for parca, ilgili in _parcalar(cumle, gorevler, anahtarlar):
            # Görev adı yoksa ("6/7 ile harika!") sayı herhangi bir göreve ait olabilir.
            adaylar = ilgili or gorevler
            gecerli_oranlar = set().union(*(g.oranlar for g in adaylar))
            gecerli_yuzdeler = {g.yuzde for g in adaylar}
            for a, b in sorted(oranlari_bul(parca) - gecerli_oranlar):
                hatalar.append(f"{a}/{b} uyuşmuyor: {cumle.strip()}")
            for y in sorted(yuzdeleri_bul(kucult(parca)) - gecerli_yuzdeler):
                hatalar.append(f"%{y} uyuşmuyor: {cumle.strip()}")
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
