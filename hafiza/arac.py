"""Koçun kullandığı hafıza aracı: soruya yakın notları getirir, yakın not yoksa bunu açıkça söyler."""
from google import genai
from langchain_core.tools import BaseTool, tool

from hafiza.arama import en_yakinlar, not_metni, soru_metni, vektorlere_cevir

# python -m hafiza.olcum ile seçildi (16 soru): cevabı olan 8 sorunun 8'i kalıyor, olmayan 8'in 3'ü geçiyor.
# Bilerek gevşek: elenen doğru notu koç hiç göremez, geçen alakasız notu ise okuyup eleyebilir.
ESIK = 0.68

BULUNAMADI = "Notlarda bu soruya yakın bir şey yok."


def hafiza_araci(client: genai.Client, notlar: list[str], k: int = 3) -> BaseTool:
    not_vektorleri = vektorlere_cevir(client, [not_metni(n) for n in notlar])

    @tool
    def notlarda_ara(soru: str) -> str:
        """Kullanıcının iş başvurusu notlarında arama yapar.
        soru: kullanıcının sorusu, kelimeleri değiştirilmeden."""
        [vektor] = vektorlere_cevir(client, [soru_metni(soru)])
        bulunan = [notlar[i] for i, puan in en_yakinlar(vektor, not_vektorleri, k) if puan >= ESIK]
        return "\n".join(f"- {n}" for n in bulunan) or BULUNAMADI

    return notlarda_ara
