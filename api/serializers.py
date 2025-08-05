from rest_framework import serializers
from .models import airquality_reading

class airquality_reading_serializer(serializers.ModelSerializer):
    class Meta:
        model = airquality_reading
        # Liệt kê tất cả các trường bạn muốn chuyển đổi thành JSON
        fields = ['id', 'aqi', 'co', 'no2', 'o3', 'so2', 'pm10', 
         'pm2_5', 'nh3' ,'lat', 'lon', 'timestamp']