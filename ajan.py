"""PixelSquire Koç Ajanı — haftalık değerlendirme. Remote MCP'ye (Vercel) HTTP üzerinden bağlanır."""
import asyncio
import os
import time

import httpx
from dotenv import load_dotenv
from google.genai import errors as genai_hatalari
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

try:
    import httpx2  # google-genai kuruluysa bunu kullanıyor; hataları httpx'inkilerden ayrı
except ImportError:
    httpx2 = httpx

load_dotenv()

# En az yetki ilkesi: sunucuda yazma araçları da var, ama bu ajan sadece okuyabilir
IZINLI_ARACLAR = {"list_goals", "get_weekly_history"}
SORU = "Bu hafta nasıl geçti?"
MODELLER = ["gemini-flash-latest", "gemini-flash-lite-latest"]
MODEL_SURESI = 60  # saniye: model bu sürede bitiremezse sıradakine geçilir

# Sadece modelden kaynaklı hatalarda yedek modele geç (503, kota, ağ).
# Kendi kod hatalarımızı (TypeError vb.) yakalamıyoruz ki gizlenmesinler.
MODEL_HATALARI = (
    ChatGoogleGenerativeAIError,  # LangChain'in sardığı Gemini hataları (kota, 503...)
    genai_hatalari.APIError,  # Google SDK'nın ham hataları
    httpx.HTTPError,
    httpx2.HTTPError,
    TimeoutError,
)


def mcp_istemcisi() -> MultiServerMCPClient:
    return MultiServerMCPClient(
        {
            "pixelsquire": {
                "transport": "streamable_http",
                "url": f"{os.environ['PIXELSQUIRE_URL'].rstrip('/')}/api/mcp",
                # Cihaz token'ı: PWA'daki "token" çerezi (deviceId.secret)
                "headers": {"Authorization": f"Bearer {os.environ['PIXELSQUIRE_TOKEN']}"},
            }
        }
    )


async def sistem_promptunu_cek(client: MultiServerMCPClient) -> str:
    # Değerlendirme kuralları sunucuda tek yerde duruyor; buradan çekiyoruz
    mesajlar = await client.get_prompt("pixelsquire", "weekly_review")
    return mesajlar[0].content


async def koca_sor(llm, araclar, sistem_promptu: str, soru: str = SORU, sure: float = MODEL_SURESI) -> list:
    """Koçu bir tur çalıştırır, konuşmanın bütün mesajlarını döndürür. Son mesaj koçun cevabıdır."""
    ajan = create_react_agent(llm, araclar, prompt=sistem_promptu)
    # Tüm ajan turu için üst sınır: model ya da araç takılırsa sonsuza kadar beklemeyelim
    sonuc = await asyncio.wait_for(ajan.ainvoke({"messages": [("user", soru)]}), timeout=sure)
    return sonuc["messages"]


def modeli_ac(model_adi: str) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(model=model_adi, max_retries=2, timeout=60)


async def yedekli_sor(
    araclar, sistem_promptu: str, soru: str = SORU, sure: float = MODEL_SURESI, modeller: list[str] = MODELLER
) -> list:
    """Modelleri sırayla dener. Hata veren ya da süresi dolan modelden sıradakine geçer."""
    for model_adi in modeller:
        print(f"⏳ {model_adi} deneniyor (en fazla {sure:.0f} sn)...", flush=True)
        basla = time.monotonic()
        try:
            mesajlar = await koca_sor(modeli_ac(model_adi), araclar, sistem_promptu, soru, sure)
        except MODEL_HATALARI as e:
            print(f"⚠️ {model_adi} olmadı ({type(e).__name__}, {time.monotonic() - basla:.0f} sn)", flush=True)
            continue
        print(f"✅ {model_adi} cevapladı ({time.monotonic() - basla:.0f} sn)", flush=True)
        return mesajlar
    raise SystemExit("Hiçbir model cevap vermedi. Biraz bekleyip tekrar dene.")


def cagrilan_araclar(mesajlar: list) -> list[str]:
    return [c["name"] for m in mesajlar for c in getattr(m, "tool_calls", None) or []]


async def main():
    client = mcp_istemcisi()
    araclar = [t for t in await client.get_tools() if t.name in IZINLI_ARACLAR]
    print("Ajanın araçları:", [t.name for t in araclar])
    sistem_promptu = await sistem_promptunu_cek(client)

    mesajlar = await yedekli_sor(araclar, sistem_promptu)

    # Ajanın adım adım ne yaptığını göster
    for ad in cagrilan_araclar(mesajlar):
        print(f"\n🔧 Araç çağrıldı: {ad}")

    print("\n🤖 Koç:\n" + mesajlar[-1].text)


if __name__ == "__main__":
    asyncio.run(main())
