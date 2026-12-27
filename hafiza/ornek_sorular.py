"""Eşiği ölçmek için sorular. Notlar gibi bunlar da uydurma."""

# soru -> cevabın yazdığı notun NOTLAR içindeki sırası. Notla aynı kelimeleri bilerek kullanmıyoruz.
CEVABI_OLAN = {
    "hangi sınavda zorlandım?": 0,
    "deneyim yüzünden nereden red yedim?": 1,
    "CV'm hangi şirkette değerlendiriliyor?": 2,
    "hangi mülakat olumlu sonuçlandı?": 3,
    "telefon uygulaması diye hangi ilanı pas geçtim?": 4,
    "kim maaş sorup ortadan kayboldu?": 5,
    "hangi patron yaptığım işi sevdi?": 6,
    "uzaktan çalışmaya izin vermeyen yer hangisi?": 7,
}

CEVABI_OLMAYAN = [
    # konuyla ilgisi yok
    "en sevdiğim yemek ne?",
    "yarın hava nasıl olacak?",
    "kedimin adı ne?",
    "arabanın lastiklerini ne zaman değiştirdim?",
    # iş aramayla ilgili, ama notlarda yazmıyor: asıl zor olanlar
    "hangi şirket bana iş teklifi gönderdi?",
    "stajımı nerede yaptım?",
    "hangi şirketin merkezi yurt dışında?",
    "hangi ilan Java bilen birini arıyordu?",
]

# Kuralı ilk 16 soruya bakarak düzelttik, yani onlarda iyi çıkması ezber olabilir.
# Bunlar kural değiştikten sonra eklendi: kural yeni sorularda da tutuyor mu?
YENI_CEVABI_OLAN = {
    "yabancı dil yüzünden nerede tıkandım?": 0,
    "özgeçmişimi içeride ilgili birime yönlendiren şirket hangisi?": 2,
    "para konusunu açıp sonra sessizliğe gömülen şirket hangisi?": 5,
    "hangi iş için şehir değiştirmem lazım?": 7,
}

# Notlarda konusu geçen ama cevabı yazmayan tuzaklar
YENI_CEVABI_OLMAYAN = [
    "hangi şirketle sözleşme imzaladım?",
    "Yelken AI ne kadar maaş teklif etti?",
    "Mavi Bulut'ta benimle kim görüştü?",
    "Atlas Fintek ile ikinci görüşmem hangi gün?",
]
