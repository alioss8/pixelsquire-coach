import asyncio
import socket
import threading
import time

import pytest
from langchain_core.messages import AIMessage

import ajan
from hafiza import arama


class Ajan:
    """create_react_agent yerine geçer: verilen saniye kadar bekleyip cevap verir."""

    def __init__(self, bekleme):
        self.bekleme = bekleme

    async def ainvoke(self, _):
        await asyncio.sleep(self.bekleme)
        return {"messages": [AIMessage(f"{self.bekleme}")]}


@pytest.fixture(autouse=True)
def sahte_ajan(monkeypatch):
    monkeypatch.setattr(ajan, "modeli_ac", lambda ad: {"yavaş": 30, "hızlı": 0}[ad])
    monkeypatch.setattr(ajan, "create_react_agent", lambda llm, araclar, prompt: Ajan(llm))


def test_takilan_modelden_siradakine_gecer(capsys):
    basla = time.monotonic()
    mesajlar = asyncio.run(ajan.yedekli_sor([], "", "?", sure=0.1, modeller=["yavaş", "hızlı"]))
    assert mesajlar[-1].text == "0"
    assert time.monotonic() - basla < 5
    assert "yavaş olmadı (TimeoutError" in capsys.readouterr().out


def test_hepsi_takilirsa_anlasilir_mesajla_durur():
    with pytest.raises(SystemExit, match="Hiçbir model cevap vermedi"):
        asyncio.run(ajan.yedekli_sor([], "", "?", sure=0.1, modeller=["yavaş"]))


def test_not_aramasi_takilinca_tekrar_dener_ve_hatasi_yakalanir(monkeypatch):
    # Bağlantıyı kabul edip hiç cevap vermeyen sunucu
    baglantilar = []
    sunucu = socket.create_server(("127.0.0.1", 0))

    def kabul_et():
        while True:
            try:
                baglantilar.append(sunucu.accept()[0])
            except OSError:
                return

    threading.Thread(target=kabul_et, daemon=True).start()
    monkeypatch.setenv("GOOGLE_API_KEY", "sahte")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("GOOGLE_GEMINI_BASE_URL", f"http://127.0.0.1:{sunucu.getsockname()[1]}")
    monkeypatch.setattr(arama, "SURE_MS", 200)

    with sunucu, pytest.raises(ajan.MODEL_HATALARI):
        arama.vektorlere_cevir(arama.gemini_ac(), ["bir"])
    assert len(baglantilar) == 2
