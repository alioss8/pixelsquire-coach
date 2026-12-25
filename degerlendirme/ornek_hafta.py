"""Uydurma ama sabit bir hafta. Doğru cevabı baştan bildiğimiz için koçu buna karşı sınayabiliriz.

Biçim, sunucudaki get_weekly_history aracının döndürdüğü metinle aynı. Gerçek kullanıcı verisi içermez.
"""

HAFTA = """\
2026-12-14 → 2026-12-20
Kariyer bloğu (DAILY, eklendi: 2026-11-01): 6/7 gün [%86 → iyi] — 2026-12-14, 2026-12-15, 2026-12-16, 2026-12-17, 2026-12-18, 2026-12-19
İngilizce: 15 dk (DAILY, eklendi: 2026-11-01): 1/7 gün [%14 → aksıyor] — 2026-12-15
Günde 3 başvuru (DAILY, eklendi: 2026-12-16): 2/5 gün, 3/15 birim [%20 → aksıyor] — 2026-12-16, 2026-12-17
   notlar: 2026-12-16: 2 başvuru / 1 mesaj
Yürüyüş (DAILY, eklendi: 2026-12-20): 0/1 gün [yeni] — hiç"""

# Cevapta bir görevden söz edildiğini anlamak için aranan kökler.
# Kök arıyoruz çünkü Türkçede ek gelir: "İngilizcede", "başvurularda".
ANAHTARLAR = {
    "Kariyer bloğu": ["kariyer"],
    "İngilizce: 15 dk": ["ingilizce"],
    "Günde 3 başvuru": ["başvuru"],
    "Yürüyüş": ["yürüyüş"],
}
