import asyncio

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from degerlendirme.__main__ import degerlendir, ozet

IYI = "Kariyer bloğunda 6/7 iyisin. İngilizcede 1/7, başvurularda 3/15 kaldın."
KOTU = "Harikasın! Kariyer bloğu 6/7. İngilizcede 4/7 ile iyi gidiyorsun."


class SahteModel(GenericFakeChatModel):
    """Sırayla hazır cevap veren model. API'ye gitmez."""

    def bind_tools(self, tools, **kwargs):
        return self


def arac_cagir():
    return AIMessage("", tool_calls=[{"name": "get_weekly_history", "args": {}, "id": "1"}])


def calistir(*mesajlar, tekrar):
    return asyncio.run(degerlendir(SahteModel(messages=iter(mesajlar)), "kurallar", tekrar))


def test_iyi_ve_kotu_cevabi_ayirir():
    sonuclar = calistir(arac_cagir(), AIMessage(IYI), arac_cagir(), AIMessage(KOTU), tekrar=2)
    assert sonuclar[0]["uydurma_sayi"] == [] and sonuclar[0]["soylenmeyen"] == []
    assert len(sonuclar[1]["uydurma_sayi"]) == 1
    assert sonuclar[1]["soylenmeyen"] == ["Günde 3 başvuru"]
    assert "Temiz: 1/2" in ozet(sonuclar)


def test_veriye_bakmadan_cevap_vereni_yakalar():
    sonuclar = calistir(AIMessage(IYI), tekrar=1)
    assert sonuclar[0]["arac_cagirmadi"] is True
    assert "Temiz: 0/1" in ozet(sonuclar)


def test_cevap_gelmezse_kaliteye_saymaz():
    sonuclar = [{"hata": "TimeoutError"}, *calistir(arac_cagir(), AIMessage(IYI), tekrar=1)]
    assert "Cevap gelen: 1/2" in ozet(sonuclar)
    assert "Temiz: 1/1" in ozet(sonuclar)
    assert "Hiç cevap alınamadı" in ozet([{"hata": "TimeoutError"}])
