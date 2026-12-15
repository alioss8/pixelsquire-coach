"""PixelSquire Koç Ajanı — haftalık değerlendirme. Remote MCP'ye (Vercel) HTTP üzerinden bağlanır."""
import asyncio
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

load_dotenv()

PIXELSQUIRE_URL = os.environ["PIXELSQUIRE_URL"].rstrip("/")

# En az yetki ilkesi: sunucuda yazma araçları da var, ama bu ajan sadece okuyabilir
IZINLI_ARACLAR = {"list_goals", "get_weekly_history"}
MODELLER = ["gemini-flash-latest", "gemini-flash-lite-latest"]


async def main():
    client = MultiServerMCPClient(
        {
            "pixelsquire": {
                "transport": "streamable_http",
                "url": f"{PIXELSQUIRE_URL}/api/mcp",
                # Cihaz token'ı: PWA'daki "token" çerezi (deviceId.secret)
                "headers": {"Authorization": f"Bearer {os.environ['PIXELSQUIRE_TOKEN']}"},
            }
        }
    )

    tum_araclar = await client.get_tools()
    araclar = [t for t in tum_araclar if t.name in IZINLI_ARACLAR]
    print("Ajanın araçları:", [t.name for t in araclar])

    # Değerlendirme kuralları sunucuda tek yerde duruyor; buradan çekiyoruz
    prompt_mesajlari = await client.get_prompt("pixelsquire", "weekly_review")
    sistem_promptu = prompt_mesajlari[0].content

    soru = "Bu hafta nasıl geçti?"

    for model_adi in MODELLER:
        try:
            llm = ChatGoogleGenerativeAI(model=model_adi, max_retries=2)
            ajan = create_react_agent(llm, araclar, prompt=sistem_promptu)
            sonuc = await ajan.ainvoke({"messages": [("user", soru)]})
            print(f"✅ Kullanılan model: {model_adi}")
            break
        except Exception as e:
            print(f"⚠️ {model_adi} başarısız ({type(e).__name__}), sıradakine geçiliyor...")
    else:
        raise RuntimeError("Hiçbir model cevap vermedi")

    # Ajanın adım adım ne yaptığını göster
    for mesaj in sonuc["messages"]:
        for cagri in getattr(mesaj, "tool_calls", None) or []:
            print(f"\n🔧 Araç çağrıldı: {cagri['name']}")

    print("\n🤖 Koç:\n" + sonuc["messages"][-1].text)


asyncio.run(main())
