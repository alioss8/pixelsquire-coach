from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()  # .env dosyasındaki GOOGLE_API_KEY'i yükler

llm = ChatGoogleGenerativeAI(model="gemini-flash-lite-latest")
cevap = llm.invoke("Bana tek cümlelik motivasyon sözü söyle.")
print(cevap.text)
