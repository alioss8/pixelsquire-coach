from degerlendirme.ornek import DOGRU, YANLIS, kontrol_et


def test_dogru_cevap_temiz_cikar():
    assert kontrol_et(DOGRU) == []


def test_baska_gorevin_sayisi_ve_atlanan_gorev_yakalanir():
    sorunlar = kontrol_et(YANLIS)
    assert any("6/7" in s for s in sorunlar)
    assert any("başvuru" in s for s in sorunlar)
    assert not any("%86" in s for s in sorunlar)  # Kariyer bloğunun yüzdesi doğru
