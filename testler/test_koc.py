import asyncio
from types import SimpleNamespace

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from ajan import koca_sor
from hafiza.arac import BULUNAMADI, ESIK, hafiza_araci
from hafiza.koc import KURALLAR

NOTLAR = ["eşiğin hemen üstünde", "eşiğin altında", "çok yakın"]


def birim_vektor(puan):
    """[1, 0] yönündeki soruyla benzerliği tam olarak `puan` olan vektör."""
    return [puan, (1 - puan**2) ** 0.5]


def sahte_client(soru_vektoru):
    not_vektorleri = [birim_vektor(ESIK + 0.001), birim_vektor(ESIK - 0.01), birim_vektor(0.9)]

    def embed_content(contents, **_):
        ilk = contents[0].parts[0].text
        vektorler = not_vektorleri if ilk.startswith("title:") else [soru_vektoru]
        return SimpleNamespace(embeddings=[SimpleNamespace(values=v) for v in vektorler])

    return SimpleNamespace(models=SimpleNamespace(embed_content=embed_content))


def test_arac_esigi_gecen_notlari_yakindan_uzaga_verir():
    arac = hafiza_araci(sahte_client([1.0, 0.0]), NOTLAR)
    assert arac.invoke({"soru": "?"}) == "- çok yakın\n- eşiğin hemen üstünde"


def test_yakin_not_yoksa_bos_donmez():
    arac = hafiza_araci(sahte_client([-1.0, 0.0]), NOTLAR)
    assert arac.invoke({"soru": "?"}) == BULUNAMADI


class SahteModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def test_koc_notu_aractan_alir():
    model = SahteModel(
        messages=iter(
            [
                AIMessage("", tool_calls=[{"name": "notlarda_ara", "args": {"soru": "?"}, "id": "1"}]),
                AIMessage("Notlarında bu yazmıyor."),
            ]
        )
    )
    arac = hafiza_araci(sahte_client([1.0, 0.0]), NOTLAR)
    mesajlar = asyncio.run(koca_sor(model, [arac], KURALLAR, "?"))
    assert mesajlar[-2].text == "- çok yakın\n- eşiğin hemen üstünde"
    assert mesajlar[-1].text == "Notlarında bu yazmıyor."
