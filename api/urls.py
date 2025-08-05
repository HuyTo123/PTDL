# quality_api/urls.py
from django.urls import path
from .views import AirQualityDataView, AirQualityHistoryView

urlpatterns = [
    path('air-quality/', AirQualityDataView.as_view(), name='air-quality-data'),
    path('air-history/', AirQualityHistoryView.as_view(), name='air-quality-history'),
]