from django.core.management.base import BaseCommand
from tracking.models import Food

class Command(BaseCommand):
    help = 'Veritabanına Türkiye\'de çok tüketilen yemekleri ve makro değerlerini ekler (100g üzerinden hesaplanmıştır).'

    def handle(self, *args, **kwargs):
        foods = [
            {"name": "Tavuk Pilav", "calories": 160, "protein": 8.0, "carbs": 20.0, "fat": 5.0},
            {"name": "Et Dürüm", "calories": 220, "protein": 12.0, "carbs": 25.0, "fat": 8.0},
            {"name": "Tavuk Dürüm", "calories": 180, "protein": 11.0, "carbs": 23.0, "fat": 5.0},
            {"name": "Kuzu Pirzola", "calories": 250, "protein": 16.0, "carbs": 0.0, "fat": 20.0},
            {"name": "Yaprak Sarma (Zeytinyağlı)", "calories": 140, "protein": 2.0, "carbs": 20.0, "fat": 6.0},
            {"name": "Etli Yaprak Sarma", "calories": 160, "protein": 7.0, "carbs": 12.0, "fat": 8.0},
            {"name": "Mercimek Çorbası", "calories": 50, "protein": 2.5, "carbs": 7.0, "fat": 1.5},
            {"name": "Noodle (Hazır)", "calories": 400, "protein": 8.0, "carbs": 60.0, "fat": 15.0},
            {"name": "Adana Kebap", "calories": 230, "protein": 14.0, "carbs": 2.0, "fat": 18.0},
            {"name": "Urfa Kebap", "calories": 220, "protein": 14.0, "carbs": 2.0, "fat": 16.0},
            {"name": "İskender Kebap", "calories": 210, "protein": 12.0, "carbs": 15.0, "fat": 12.0},
            {"name": "Lahmacun", "calories": 180, "protein": 8.0, "carbs": 25.0, "fat": 5.0},
            {"name": "Kıymalı Pide", "calories": 220, "protein": 10.0, "carbs": 30.0, "fat": 6.0},
            {"name": "Kuşbaşılı Pide", "calories": 230, "protein": 12.0, "carbs": 28.0, "fat": 8.0},
            {"name": "Mantı", "calories": 190, "protein": 6.0, "carbs": 25.0, "fat": 7.0},
            {"name": "Kuru Fasulye", "calories": 130, "protein": 7.0, "carbs": 18.0, "fat": 3.0},
            {"name": "Nohut Yemeği", "calories": 140, "protein": 7.0, "carbs": 20.0, "fat": 3.0},
            {"name": "Karnıyarık", "calories": 110, "protein": 5.0, "carbs": 6.0, "fat": 7.0},
            {"name": "İzmir Köfte", "calories": 150, "protein": 9.0, "carbs": 8.0, "fat": 9.0},
            {"name": "Tas Kebabı", "calories": 170, "protein": 12.0, "carbs": 6.0, "fat": 10.0},
            {"name": "Hünkar Beğendi", "calories": 160, "protein": 9.0, "carbs": 5.0, "fat": 11.0},
            {"name": "Ali Nazik", "calories": 140, "protein": 10.0, "carbs": 4.0, "fat": 9.0},
            {"name": "Çiğ Köfte (Etsiz)", "calories": 180, "protein": 4.0, "carbs": 35.0, "fat": 2.0},
            {"name": "İçli Köfte", "calories": 250, "protein": 10.0, "carbs": 22.0, "fat": 13.0},
            {"name": "Su Böreği", "calories": 280, "protein": 8.0, "carbs": 28.0, "fat": 15.0},
            {"name": "Sigara Böreği", "calories": 320, "protein": 7.0, "carbs": 35.0, "fat": 17.0},
            {"name": "Peynirli Gözleme", "calories": 260, "protein": 8.0, "carbs": 35.0, "fat": 10.0},
            {"name": "Menemen", "calories": 80, "protein": 4.0, "carbs": 3.0, "fat": 6.0},
            {"name": "Patates Kızartması", "calories": 310, "protein": 3.0, "carbs": 40.0, "fat": 15.0},
            {"name": "Hamburger", "calories": 250, "protein": 12.0, "carbs": 24.0, "fat": 12.0},
            {"name": "Karışık Pizza", "calories": 260, "protein": 11.0, "carbs": 30.0, "fat": 10.0},
            {"name": "Salçalı Makarna", "calories": 160, "protein": 5.0, "carbs": 30.0, "fat": 2.0},
            {"name": "Kısır", "calories": 170, "protein": 4.0, "carbs": 30.0, "fat": 3.0},
            {"name": "Mücver", "calories": 150, "protein": 4.0, "carbs": 12.0, "fat": 9.0},
            {"name": "Şakşuka", "calories": 120, "protein": 2.0, "carbs": 8.0, "fat": 9.0},
            {"name": "Zeytinyağlı Taze Fasulye", "calories": 50, "protein": 2.0, "carbs": 5.0, "fat": 3.0},
            {"name": "Zeytinyağlı Enginar", "calories": 60, "protein": 2.0, "carbs": 6.0, "fat": 3.0},
            {"name": "Zeytinyağlı Barbunya", "calories": 140, "protein": 5.0, "carbs": 20.0, "fat": 4.0},
            {"name": "Ezogelin Çorbası", "calories": 60, "protein": 3.0, "carbs": 9.0, "fat": 1.5},
            {"name": "Tarhana Çorbası", "calories": 55, "protein": 2.0, "carbs": 8.0, "fat": 1.5},
            {"name": "Yayla Çorbası", "calories": 45, "protein": 2.0, "carbs": 5.0, "fat": 1.5},
            {"name": "Kelle Paça Çorbası", "calories": 120, "protein": 10.0, "carbs": 2.0, "fat": 8.0},
            {"name": "İşkembe Çorbası", "calories": 90, "protein": 8.0, "carbs": 2.0, "fat": 5.0},
            {"name": "Cacık", "calories": 45, "protein": 3.0, "carbs": 3.0, "fat": 2.0},
            {"name": "Haydari", "calories": 120, "protein": 4.0, "carbs": 4.0, "fat": 10.0},
            {"name": "Humus", "calories": 170, "protein": 8.0, "carbs": 15.0, "fat": 9.0},
            {"name": "Fava", "calories": 130, "protein": 7.0, "carbs": 18.0, "fat": 3.0},
            {"name": "Babagannuş", "calories": 70, "protein": 2.0, "carbs": 6.0, "fat": 4.0},
            {"name": "Sütlaç", "calories": 110, "protein": 3.0, "carbs": 20.0, "fat": 2.0},
            {"name": "Tavuk Göğsü (Tatlı)", "calories": 130, "protein": 4.0, "carbs": 22.0, "fat": 3.0},
            {"name": "Kazandibi", "calories": 140, "protein": 3.0, "carbs": 25.0, "fat": 3.0},
            {"name": "Güllaç", "calories": 150, "protein": 4.0, "carbs": 26.0, "fat": 3.0},
            {"name": "Aşure", "calories": 160, "protein": 4.0, "carbs": 32.0, "fat": 1.0},
            {"name": "Baklava", "calories": 420, "protein": 5.0, "carbs": 55.0, "fat": 20.0},
            {"name": "Künefe", "calories": 380, "protein": 8.0, "carbs": 45.0, "fat": 18.0},
            {"name": "Profiterol", "calories": 280, "protein": 5.0, "carbs": 30.0, "fat": 15.0},
            {"name": "Trileçe", "calories": 240, "protein": 6.0, "carbs": 30.0, "fat": 10.0},
            {"name": "Su", "calories": 0, "protein": 0.0, "carbs": 0.0, "fat": 0.0},
            {"name": "Ayran", "calories": 35, "protein": 2.0, "carbs": 2.5, "fat": 1.8},
            {"name": "Çay (Şekersiz)", "calories": 1, "protein": 0.0, "carbs": 0.0, "fat": 0.0},
        ]

        for food_data in foods:
            food, created = Food.objects.update_or_create(
                name=food_data['name'],
                defaults={
                    'calories': food_data['calories'],
                    'protein': food_data['protein'],
                    'carbs': food_data['carbs'],
                    'fat': food_data['fat'],
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Eklendi: {food.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Güncellendi: {food.name}'))
        
        self.stdout.write(self.style.SUCCESS('--- Tüm yemekler başarıyla veritabanına eklendi! ---'))