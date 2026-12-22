# MacroMate

Kalori ve makro takibi yapan, arkadaş akışı ve üniversite yemekhane menüsü içeren Django web uygulaması.

## Ne yapıyor

- Besin veritabanı (100 g başına kalori, protein, karbonhidrat, yağ) ve öğün ekleme (kahvaltı, öğle, akşam, ara öğün; gram bazlı).
- Günlük hedefe göre "kalan kalori" panosu, günlük toplamlar ve hedef güncelleme.
- Hızlı ekleme paketleri ve kullanıcıya özel yemek paketleri.
- Selçuk Üniversitesi yemekhane menüsü modeli (`CampusMenu`) ve menüden öğün ekleme.
- Sosyal özellikler: arkadaş bağlantıları, arkadaş akışı ve "dürtme" (nudge).
- AJAX ile besin arama ve öğün ekleme; Türkiye'de sık tüketilen yemeklerle veritabanını dolduran `seed_food.py` betiği.

## Teknolojiler

- Python, Django (SQLite)
- Django şablonları, Tailwind sınıfları ile arayüz, JavaScript (dashboard.js)

## Ekran görüntüleri

Depoda henüz ekran görüntüsü bulunmuyor.

## Kurulum / Çalıştırma

```bash
cd macromate/macromate
python3 -m venv .venv && source .venv/bin/activate
pip install django
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Besin verisini yüklemek için `seed_food.py` dosyası bir Django yönetim komutudur; `tracking/management/commands/` altına (ör. `seed_food.py`) kopyalayıp `python manage.py seed_food` ile çalıştırın. Bu klasör depoda henüz yok.

Not: `settings.py` geliştirme amaçlı `SECRET_KEY` içerir; herhangi bir yayına almadan önce ortam değişkenine taşıyın.

## Proje yapısı

```
seed_food.py                 besin tohumlama komutu
macromate/macromate/
  manage.py
  core/                      Django ayarları ve URL'ler
  tracking/                  modeller, görünümler, URL'ler, migrations, static JS
  templates/                 base.html, tracking/dashboard.html, tracking/social.html
```

---

Geliştirici: [Samet Altunkanat](https://sametaltunkanat.me)
