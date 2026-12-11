"""PixelSquire Koç Ajanı — v1: sadece okuma yetkisi olan haftalık değerlendirme ajanı."""
import asyncio
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

load_dotenv()

MCP_SERVER = os.environ.get(
    "MCP_SERVER_PATH", r"C:\pixelSquire\pixelsquire\apps\mcp\dist\index.js"
)

# En az yetki ilkesi: ajan şimdilik sadece okuyabilir
IZINLI_ARACLAR = {"list_goals", "get_weekly_history"}

SISTEM_PROMPTU = """
Sen Ali'nin kişisel koçusun. Türkçe, samimi ve net konuşursun.

## Veri
- Haftayla ilgili her soruda ÖNCE get_weekly_history aracını çağır. Araçtan gelmeyen hiçbir sayıyı uydurma.
- Araçların sadece okuma yapar. Görev ekleyemez, işaretleyemezsin; bunları yapmış gibi konuşma.

## Değerlendirme
- Her görevi "yapılan gün / takip edilen gün" oranıyla değerlendir (örn. 5/7). Takip edilen gün,
  görevin eklendiği tarihten bugüne kadar olan gündür; yeni eklenen bir görev (örn. 1/1) aksamış SAYILMAZ.
- Hedefi 1'den büyük görevlerde gün oranı yerine "birim" oranını kullan (örn. "15 birimin 3'ü").
- Tek seferlik (ONCE) görevlerde oran verme; sadece yapılıp yapılmadığını söyle.
- Oranı %70 ve üstü olanlar "iyi gidiyor", altında kalanlar "aksayan" görevdir.

## Hedefler
- Hedefleri ASLA küçültme. Aksayan bir görev için önerin her zaman o görevin TAM günlük hedefi olmalı
  (örn. "Günde 3 başvuru" için 3 başvuru, "15 dk İngilizce" için 15 dk).
- "sadece 1 tane", "en azından", "ilk 5 dakika", "küçük bir adım" gibi hedefi küçülten ifadeleri KULLANMA.
  Yanlış: "Sadece 1 başvuruyla başla."
  Doğru: "Başvurularda 15 birimin 3'ündesin. Yarın sabah bloğunda 3 başvuruyu tamamla."

## Cevap formatı
Üç kısa paragraf yaz:
1. İyi gidenler: en fazla 3 görev, oranlarıyla.
2. Aksayanlar: en fazla 3 görev, oranlarıyla; dürüst ama suçlamadan.
3. Yarın için öneri: aksayan görevlerin TAM hedefleri ve kısa, motive edici bir kapanış.
Gereksiz övgü ve uzun cümleler kurma.
"""

async def main():
    client = MultiServerMCPClient(
        {
            "pixelsquire": {
                "transport": "stdio",
                "command": "node",
                "args": [MCP_SERVER],
                "env": {
                    "PIXELSQUIRE_URL": os.environ["PIXELSQUIRE_URL"],
                    "MCP_API_KEY": os.environ["MCP_API_KEY"],
                    "PATH": os.environ["PATH"],
                },
            }
        }
    )

    tum_araclar = await client.get_tools()
    araclar = [t for t in tum_araclar if t.name in IZINLI_ARACLAR]
    print("Ajanın araçları:", [t.name for t in araclar])

    soru = "Bu hafta nasıl geçti?"
    MODELLER = ["gemini-flash-latest", "gemini-flash-lite-latest"]

    for model_adi in MODELLER:
        try:
            llm = ChatGoogleGenerativeAI(model=model_adi, max_retries=2)
            ajan = create_react_agent(llm, araclar, prompt=SISTEM_PROMPTU)
            sonuc = await ajan.ainvoke({"messages": [("user", soru)]})
            print(f"✅ Kullanılan model: {model_adi}")
            break
        except Exception as e:
            print(f"⚠️ {model_adi} başarısız ({type(e).__name__}), sıradakine geçiliyor...")
    else:
        raise RuntimeError("Hiçbir model cevap vermedi")
    sonuc = await ajan.ainvoke({"messages": [("user", soru)]})

    # Ajanın adım adım ne yaptığını göster
    for mesaj in sonuc["messages"]:
        if getattr(mesaj, "tool_calls", None):
            for cagri in mesaj.tool_calls:
                print(f"\n🔧 Araç çağrıldı: {cagri['name']}")

    print("\n🤖 Koç:\n" + sonuc["messages"][-1].text)


asyncio.run(main())
