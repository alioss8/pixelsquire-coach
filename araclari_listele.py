"""Adım 1: PixelSquire MCP server'ını başlat ve araçlarını listele."""
import asyncio
import os

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()  # .env -> GOOGLE_API_KEY, PIXELSQUIRE_URL, MCP_API_KEY

# Claude masaüstü uygulamasının çalıştırdığı MCP server'ın aynısı
MCP_SERVER = r"C:\pixelSquire\pixelsquire\apps\mcp\dist\index.js"


async def main():
    client = MultiServerMCPClient(
        {
            "pixelsquire": {
                "transport": "stdio",       # server'ı alt süreç olarak başlat, stdin/stdout ile konuş
                "command": "node",
                "args": [MCP_SERVER],
                "env": {                    # MCP server'ın istediği ortam değişkenleri
                    "PIXELSQUIRE_URL": os.environ["PIXELSQUIRE_URL"],
                    "MCP_API_KEY": os.environ["MCP_API_KEY"],
                    "PATH": os.environ["PATH"],
                },
            }
        }
    )

    tools = await client.get_tools()  # MCP araçları -> LangChain araçları
    for tool in tools:
        print(f"- {tool.name}: {tool.description[:70]}...")


asyncio.run(main())
