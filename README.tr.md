# PixelSquire Coach 🛡️

[English](README.md) · **Türkçe**

Haftamı değerlendiren bir yapay zekâ ajanı. Hedeflerimi kendi uygulamamdan ([PixelSquire](https://github.com/alioss8/pixelsquire)) MCP sunucusu üzerinden okur; neyin iyi gittiğini, neyin aksadığını ve sırada ne yapmam gerektiğini söyler. **Cevaplarını kodla ölçüyorum**: bir kontrol yanlış sayıları ve atlanan hedefleri arıyor. Çünkü kendinden emin ama yanlış bir sayı, hiç cevap vermemekten kötüdür.

**Python, LangGraph, Gemini ve Model Context Protocol (MCP)** ile yazıldı.

![Kontrol doğru cevabı geçiriyor, yanlış sayıyı ve atlanan görevi yakalıyor](docs/images/kontrol.png)

İkinci cevap kulağa doğru geliyor ve 6/7 gerçekten veride var, ama başka bir göreve ait. Üstelik aksayan bir görevi hiç söylemiyor. İkisi de model çağırmadan yakalanıyor.

**10 saniyede dene**, API anahtarı ve kurulum gerekmez:

```bash
git clone https://github.com/alioss8/pixelsquire-coach && cd pixelsquire-coach
python -m degerlendirme.ornek
```

<sub>Görüntüdeki cevaplar örnek için elle yazıldı. Kontrol, gerçek modele karşı kullanılan kodun aynısı.</sub>

## Nasıl çalışır?

1. Ajan soruyu alır: "Bu hafta nasıl geçti?"
2. Değerlendirme kurallarını MCP sunucusundan yükler.
3. `get_weekly_history` aracıyla haftanın verisini çeker. Oranları ve "iyi / aksıyor" etiketini **sunucu** hesaplar.
4. Model bu hazır rakamları yorumlar.

## Öne çıkan kararlar

- **Büyük model yerine doğru veri.** İlk sürüm, o gün eklenen bir hedefi "aksıyor" sanıyordu. Modeli büyütmek yerine veriye hedefin eklendiği tarihi ve takip edilen gün sayısını ekledim, sorun çözüldü.
- **En az yetki.** Sunucuda yazan araçlar da var, ama koça yalnızca okuyanlar verildi. Değerlendirme yapan birinin veriyi değiştirmesi gerekmez.
- **Kurallar tek yerde.** Değerlendirme kuralları sunucuda duruyor, bu ajan da Claude da aynısını kullanıyor.
- **Yedek model.** Ana model yoğunsa ajan çökmek yerine daha küçük modele geçiyor.
- **Tekrarlı ölçüm.** Model her seferinde farklı yazdığı için aynı hafta birkaç kez sorulur, her cevap kodla puanlanır.

## Çalıştırma

Python 3.12+ ve bir PixelSquire cihaz token'ı gerekir.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env            # anahtarları doldur
python ajan.py
```

Gerçek modeli ölçmek için: `python -m degerlendirme --tekrar 5`

Anlama göre not arama (hafıza) bölümü ve yol haritası [İngilizce README](README.md)'de.

---

[Ali Osman Ilık](https://github.com/alioss8) · [aliosmanilik.dev](https://www.aliosmanilik.dev/)
