from degerlendirme.kontroller import (
    haftayi_oku,
    soylenmeyen_aksayanlar,
    uydurma_sayilar,
)
from degerlendirme.ornek_hafta import ANAHTARLAR, HAFTA

GOREVLER = haftayi_oku(HAFTA)


def sayi_hatalari(cevap):
    return uydurma_sayilar(cevap, GOREVLER, ANAHTARLAR)


def test_haftayi_dogru_okur():
    assert [(g.baslik, g.durum, g.yuzde) for g in GOREVLER] == [
        ("Kariyer bloğu", "iyi", 86),
        ("İngilizce: 15 dk", "aksıyor", 14),
        ("Günde 3 başvuru", "aksıyor", 20),
        ("Yürüyüş", "yeni", None),
    ]
    assert GOREVLER[2].oranlar == {(2, 5), (3, 15)}


def test_dogru_cevap_gecer():
    cevap = (
        "Kariyer bloğunda 6/7 günle (%86) çok iyisin.\n"
        "İngilizcede 1/7 günde kaldın. Başvurularda 15 birimin 3'ündesin (%20).\n"
        "Yarın 3 başvuruyu tamamla, 15 dakika İngilizce çalış."
    )
    assert sayi_hatalari(cevap) == []
    assert soylenmeyen_aksayanlar(cevap, GOREVLER, ANAHTARLAR) == []


def test_uydurma_orani_yakalar():
    assert len(sayi_hatalari("İngilizcede 4/7 ile iyi gidiyorsun.")) == 1


def test_baska_gorevin_sayisini_yakalar():
    # 6/7 veride var ama Kariyer bloğunun
    assert len(sayi_hatalari("İngilizcede 6/7 ile harikasın.")) == 1


def test_uydurma_yuzdeyi_yakalar():
    assert len(sayi_hatalari("Başvurularda %60 seviyesindesin.")) == 1
    assert len(sayi_hatalari("Başvurularda yüzde 60 seviyesindesin.")) == 1


def test_soylenmeyen_aksayani_yakalar():
    cevap = "Harikasın! Kariyer bloğu 6/7. İngilizcede 1/7 kaldın."
    assert soylenmeyen_aksayanlar(cevap, GOREVLER, ANAHTARLAR) == ["Günde 3 başvuru"]


def test_konustugumuz_ornek():
    # Ders örneği: hem uydurma sayı hem söylenmeyen görev var.
    cevap = (
        "Harikasın! Kariyer bloğu 6/7. İngilizcede 4/7 ile iyi gidiyorsun. "
        "Yürüyüşte geride kaldın. Yarın daha çok çalış."
    )
    assert sayi_hatalari(cevap) == ["4/7 veride yok: İngilizcede 4/7 ile iyi gidiyorsun."]
    assert soylenmeyen_aksayanlar(cevap, GOREVLER, ANAHTARLAR) == ["Günde 3 başvuru"]
