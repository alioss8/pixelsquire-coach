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


def test_yer_degistirmis_sayilari_yakalar():
    assert len(sayi_hatalari("İngilizcede 6/7, Kariyer bloğunda 1/7 yaptın.")) == 2
    assert len(sayi_hatalari("İngilizcede 6/7 ve Kariyer bloğunda 1/7 yaptın.")) == 2


def test_tek_cumlede_dogru_sayilara_dokunmaz():
    assert sayi_hatalari("Kariyer bloğunda 6/7, İngilizcede ise 1/7 yaptın.") == []
    assert sayi_hatalari("6/7 ile Kariyer bloğu, 1/7 ile İngilizce.") == []
    assert sayi_hatalari("İngilizce ve başvurularda 1/7 ve 3/15 ile geridesin.") == []
    assert sayi_hatalari("Başvurularda 2/5 gün, 3/15 birim yaptın (%20).") == []


def test_yaziyla_soylenen_orani_da_gorur():
    # Gerçek Gemini cevaplarında "6/7" neredeyse hiç geçmiyor, oran hep böyle yazılıyor.
    assert len(sayi_hatalari("Kariyer bloğunu 7 günde 2 kez yaptın.")) == 1
    assert len(sayi_hatalari("İngilizce 7 günde yalnızca 5 kez yapıldı.")) == 1
    assert len(sayi_hatalari("Başvuruda 15 birimden 9 birim yaptın.")) == 1


def test_gercek_cevaplar_gecer():
    # gemini-flash-lite-latest, 25 Aralık 2026
    cevap = (
        "Bu hafta kariyer bloğunu 7 günde 6 kez güncelleyerek harika bir istikrar yakaladın (%86).\n\n"
        "İngilizce 7 günde yalnızca 1 gün yapıldı (%14) ve günlük 3 başvuru hedefinde 5 günde 2 gün "
        "ile 15 birimden 3'ündesin (%20).\n\n"
        "Yarın sabah ilk iş günde 3 başvuruyu eksiksiz tamamla ve ardından 15 dakika İngilizce çalış."
    )
    assert sayi_hatalari(cevap) == []
    assert soylenmeyen_aksayanlar(cevap, GOREVLER, ANAHTARLAR) == []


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
    assert sayi_hatalari(cevap) == ["4/7 uyuşmuyor: İngilizcede 4/7 ile iyi gidiyorsun."]
    assert soylenmeyen_aksayanlar(cevap, GOREVLER, ANAHTARLAR) == ["Günde 3 başvuru"]
