# ⛅ Terminal Weather Art

Herhangi bir şehrin güncel hava durumunu **ücretsiz ve API anahtarı
gerektirmeyen** Open-Meteo API'sinden çekip terminalde renkli ASCII
sanat ile gösteren araç.

## Özellikler

- 🌍 Dünyadaki herhangi bir şehir için anlık hava durumu
- 🎨 Hava durumuna özel renkli ASCII art (güneşli, bulutlu, yağmurlu, karlı, fırtınalı...)
- 📅 İsteğe bağlı 5 günlük tahmin
- 🌡️ Metrik veya imperial birim desteği
- 🔑 API anahtarı gerektirmez

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
# Temel kullanım
python3 weather_art.py Istanbul

# Boşluklu şehir adları için tırnak kullanın
python3 weather_art.py "New York"

# Imperial birimler (Fahrenheit, mph)
python3 weather_art.py Miami --units imperial

# 5 günlük tahmin ile birlikte
python3 weather_art.py Ankara --forecast
```

## Örnek çıktı

```
Bursa, Türkiye

   \  /
 _ /"".-.
   \_(   ).
   /(___(__)

Parçalı Bulutlu
Sıcaklık:      24.5°C  (hissedilen: 25.0°C)
Nem:           %60
Rüzgar:        12.3 km/sa
```

## Nasıl çalışır?

1. Şehir adı, [Open-Meteo Geocoding API](https://open-meteo.com/) ile
   enlem/boylam koordinatlarına çevrilir.
2. Bu koordinatlarla güncel hava durumu verisi çekilir.
3. WMO (Dünya Meteoroloji Örgütü) hava durumu kodu, yedi kategoriden
   birine (açık, parçalı bulutlu, bulutlu, sisli, yağmurlu, karlı,
   fırtınalı) eşlenir ve karşılık gelen ASCII art gösterilir.

## Lisans

MIT


---

> Made in [discord.gg/codeshare](https://discord.gg/codeshare) · [astra-dev.com.tr](https://astra-dev.com.tr)
