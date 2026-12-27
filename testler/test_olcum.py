from types import SimpleNamespace

from hafiza.olcum import Sonuc, bosuna_getirilen, dogru_cevaplanan, olc
from hafiza.ornek_notlar import NOTLAR
from hafiza.ornek_sorular import CEVABI_OLAN, CEVABI_OLMAYAN

SONUCLAR = [
    Sonuc("doğru not", 0.80, bulunan=1, beklenen=1),
    Sonuc("yanlış not", 0.75, bulunan=2, beklenen=3),
    Sonuc("cevabı yok", 0.70, bulunan=0, beklenen=None),
]


def test_esik_yukselince_uydurma_da_dogru_cevap_da_azalir():
    assert (dogru_cevaplanan(SONUCLAR, 0.60), bosuna_getirilen(SONUCLAR, 0.60)) == (1, 1)
    assert (dogru_cevaplanan(SONUCLAR, 0.78), bosuna_getirilen(SONUCLAR, 0.78)) == (1, 0)
    assert (dogru_cevaplanan(SONUCLAR, 0.90), bosuna_getirilen(SONUCLAR, 0.90)) == (0, 0)


def test_esige_esit_puan_gecer():
    assert dogru_cevaplanan(SONUCLAR, 0.80) == 1


def test_sorular_dogru_notla_eslesir():
    # Her nota kendi yönünü veriyoruz; cevabı olan soru, beklenen notun yönüne bakıyor.
    def yon(i):
        return [1.0 if j == i else 0.0 for j in range(len(NOTLAR))]

    vektorler = [yon(i) for i in range(len(NOTLAR))]
    vektorler += [yon(i) for i in CEVABI_OLAN.values()] + [[1.0] * len(NOTLAR) for _ in CEVABI_OLMAYAN]
    cevap = SimpleNamespace(embeddings=[SimpleNamespace(values=v) for v in vektorler])
    client = SimpleNamespace(models=SimpleNamespace(embed_content=lambda **_: cevap))

    sonuclar = olc(client)
    assert dogru_cevaplanan(sonuclar, 0.9) == len(CEVABI_OLAN)
    assert bosuna_getirilen(sonuclar, 0.9) == 0
