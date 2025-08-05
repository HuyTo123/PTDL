from django.contrib import admin
from .models import airquality_reading # 1. Import model của bạn

# 2. Đăng ký model với trang admin
admin.site.register(airquality_reading)