import asyncio

import pytest
from langchain_core.messages import AIMessage, ToolMessage

from hafiza import sinav
from hafiza.ornek_notlar import NOTLAR
from hafiza.sinav import (
    BOS,
    DOGRU,
    GELMEDI,
    KACIRMA,
    UYDURMA,
    YANLIS_NOT,
    arama_notu,
    ozet,
    puanla,
    sinav_yap,
)

MAVI_BULUT = 1


@pytest.mark.parametrize(
    "cevap, beklenen, durum",
    [
        # Gerçek modelden gelen iki cevap
        ("Notlarında bu yazmıyor", None, DOGRU),
        ("Mavi Bulut, AI Engineer pozisyonundan olumsuz döndüler, en az üç yıl tecrübe arıyorlarmış.", MAVI_BULUT, DOGRU),
        ("Yelken AI projeni beğendi, teklif gönderdi.", None, UYDURMA),
        ("Yelken AI projeni beğenmiş, ama teklif yazmıyor.", None, DOGRU),
        ("Notlarında bu yazmıyor.", MAVI_BULUT, KACIRMA),
        ("Kuzey Yazılım.", MAVI_BULUT, YANLIS_NOT),
        ("Mavi Bulut ve Kuzey Yazılım.", MAVI_BULUT, YANLIS_NOT),
        (" \n", None, BOS),
        ("", MAVI_BULUT, BOS),
    ],
)
def test_puanla(cevap, beklenen, durum):
    assert puanla(cevap, beklenen) == durum


def test_gelmeyen_cevap_orani_bozmaz(monkeypatch):
    cevaplar = iter([TimeoutError(), [AIMessage("Notlarında bu yazmıyor.")]])

    async def sahte_koc(*_):
        cevap = next(cevaplar)
        if isinstance(cevap, Exception):
            raise cevap
        return cevap

    monkeypatch.setattr(sinav, "koca_sor", sahte_koc)
    sayac = asyncio.run(sinav_yap(None, None, {"a?": None, "b?": None}, sure=1, bekle=0))
    assert sayac == {GELMEDI: 1, DOGRU: 1}
    assert ozet(sayac).splitlines() == ["Doğru: 1/1", f"{GELMEDI}: 1"]


def test_hatanin_aramada_mi_kocta_mi_oldugunu_soyler():
    def gelen(*notlar):
        return [ToolMessage("\n".join(f"- {n}" for n in notlar), tool_call_id="1"), AIMessage("...")]

    assert arama_notu(gelen(NOTLAR[0], NOTLAR[MAVI_BULUT]), MAVI_BULUT) == ""
    assert "arama doğru notu getirmedi" in arama_notu(gelen(NOTLAR[0]), MAVI_BULUT)
    assert "notlara bakmadı" in arama_notu([AIMessage("...")], None)
