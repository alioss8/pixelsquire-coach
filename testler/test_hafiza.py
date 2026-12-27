from types import SimpleNamespace

import pytest

from hafiza.arama import benzerlik, en_yakinlar, kelimeyle_ara, vektorlere_cevir
from hafiza.ornek_notlar import NOTLAR


def sahte_client(vektorler):
    istekler = []

    def embed_content(**istek):
        istekler.append(istek)
        return SimpleNamespace(embeddings=[SimpleNamespace(values=v) for v in vektorler])

    return SimpleNamespace(models=SimpleNamespace(embed_content=embed_content), istekler=istekler)


def test_benzerlik_yone_bakar_uzunluga_degil():
    assert benzerlik([1, 0], [5, 0]) == pytest.approx(1)
    assert benzerlik([1, 0], [0, 3]) == pytest.approx(0)


def test_en_yakinlar_puana_gore_siralar_ve_k_tane_verir():
    notlar = [[0, 1], [1, 0], [1, 1]]
    assert [i for i, _ in en_yakinlar([1, 0.1], notlar, k=2)] == [1, 2]


def test_her_metin_ayri_gonderilir():
    client = sahte_client([[1.0], [2.0]])
    assert vektorlere_cevir(client, ["bir", "iki"]) == [[1.0], [2.0]]
    assert [c.parts[0].text for c in client.istekler[0]["contents"]] == ["bir", "iki"]


def test_vektor_sayisi_tutmazsa_susmaz():
    with pytest.raises(RuntimeError, match="2 metin gönderildi, 1 vektör geldi"):
        vektorlere_cevir(sahte_client([[1.0]]), ["bir", "iki"])


def test_kelimeyle_arama_es_anlamliyi_kacirir():
    # Notta "olumsuz döndüler" ve "tecrübe" yazıyor, soruda "red" ve "deneyim".
    assert kelimeyle_ara("deneyim yüzünden nereden red yedim?", NOTLAR) == []


def test_kelimeyle_arama_turkce_buyuk_harfi_tanir():
    assert kelimeyle_ara("İNGİLİZCE", NOTLAR) == [0]
