from django.db import models

# Create your models here.

class airquality_reading(models.Model):
    # Dữ liệu chính
    aqi = models.IntegerField()  # Chỉ số AQI (1-5)
    co = models.FloatField()     # Nồng độ CO
    no2 = models.FloatField()    # Nồng độ NO2
    o3 = models.FloatField()     # Nồng độ O3
    so2 = models.FloatField()    # Nồng độ SO2
    pm10 = models.FloatField()   # Bụi mịn PM10
    pm2_5 = models.FloatField(db_column='pm2_5') # Bụi mịn PM2.5
    nh3 = models.FloatField()    # Nồng độ NH3

    # Thông tin vị trí để tra cứu
    lat = models.FloatField()
    lon = models.FloatField()

    # Thời gian ghi nhận, tự động thêm vào khi tạo
    timestamp = models.DateTimeField()

    def __str__(self):
        return f"AQI {self.aqi} at ({self.lat}, {self.lon}) on {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        ordering = ['-timestamp'] # Sắp xếp các bản ghi theo thời gian mới nhất
