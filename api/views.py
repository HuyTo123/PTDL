from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import requests
import os

from .serializers import airquality_reading_serializer
from .models import airquality_reading
KEY_FILE_PATH = 'api/key.txt' 
import time
from datetime import datetime, timezone

# Dữ liệu mẫu (mock data)


def get_key():
    key_list = []
    with open(KEY_FILE_PATH, 'r') as file:
        for line in file:
            key_list.append(line.strip())
    return key_list
def write_api_keys(keys):
    """Ghi đè danh sách các API key vào file."""
    print('ghi đè')
    try:
        # Đảm bảo thư mục 'api' tồn tại
        os.makedirs(os.path.dirname(KEY_FILE_PATH), exist_ok=True)
        with open(KEY_FILE_PATH, 'w', encoding='utf-8') as f:
            for key in keys:
                f.write(key + '\n')
        return True
    except Exception as e:
        print(f"Lỗi: Không thể ghi file key: {e}")
        return False
class AirQualityDataView(APIView):
    """
    API view để lấy dữ liệu chất lượng không khí theo thành phố.
    """
    def call_single_api(self, lat, lon, api_key):
        """
        Thực hiện một lần gọi API duy nhất.
        Trả về dữ liệu JSON nếu thành công, ngược lại ném ra lỗi (Exception).
        """
        print(api_key)
        openweathermap_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={api_key}"
        
        # requests.get sẽ tự ném ra lỗi nếu có vấn đề mạng hoặc timeout
        response = requests.get(openweathermap_url, timeout=10) # Thêm timeout để tránh chờ quá lâu
        
        # Ném ra lỗi HTTPError nếu status code là 4xx hoặc 5xx
        response.raise_for_status()
        
        return response.json()
    def get(self, request, format=None):
        # Lấy dữ liệu từ mock data
        api_key = get_key()
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        for key in api_key:
            try:
                data = self.call_single_api(lat, lon, key)
                # data_to_save = {
                #     'aqi': api_data['list'][0]['main']['aqi'],
                #     'co': api_data['list'][0]['components']['co'],
                #     'pm2_5': api_data['list'][0]['components']['pm2_5'],
                #     'lat': lat,
                #     'lon': lon
                # }

                # # Dùng serializer để xác thực và lưu
                # serializer = AirQualityReadingSerializer(data=data_to_save)
                # if serializer.is_valid():
                #     serializer.save()
                #     print("Đã lưu dữ liệu mới vào database.")
                #     return Response(serializer.data, status=status.HTTP_201_CREATED)
                # else:
                #     # Nếu dữ liệu từ API không hợp lệ với model
                #     return Response(serializer.errors, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                return Response(data, status=status.HTTP_200_OK)
            except requests.exceptions.HTTPError as http_err:
                last_error = {"error": f"Lỗi với API key: {http_err}"}
                print(f"HTTP error occurred: {http_err}")
                updated_keys = list(api_key) # Tạo bản sao
                if key in updated_keys:
                    updated_keys.remove(key)
                    updated_keys.append(key)
                # 2. Ghi đè lại file key.txt
                write_api_keys(updated_keys)
                continue
            except Exception as err:
                last_error = {"error": f"Lỗi hệ thống: {err}"}
                break
        return Response(last_error, status=status.HTTP_503_SERVICE_UNAVAILABLE)
class AirQualityHistoryView(APIView):
    """
    API view để lấy dữ liệu lịch sử chất lượng không khí.
    """
    def call_single_api(self, lat, lon, start_timestamp, end_timestamp, api_key):
        """
        Thực hiện một lần gọi API duy nhất.
        Trả về dữ liệu JSON nếu thành công, ngược lại ném ra lỗi (Exception).
        """
        openweathermap_url = f"http://api.openweathermap.org/data/2.5/air_pollution/history?lat={lat}&lon={lon}&start={start_timestamp}&end={end_timestamp}&appid={api_key}"
        
        # requests.get sẽ tự ném ra lỗi nếu có vấn đề mạng hoặc timeout
        response = requests.get(openweathermap_url, timeout=10) # Thêm timeout để tránh chờ quá lâu
        
        # Ném ra lỗi HTTPError nếu status code là 4xx hoặc 5xx
        response.raise_for_status()
        
        return response.json()
    def delete(self, request, format=None):
        """
        Xử lý yêu cầu DELETE để xóa tất cả các bản ghi.
        """
        try:
            # Thực hiện lệnh xóa và lấy số lượng bản ghi đã xóa
            deleted_count, _ = airquality_reading.objects.all().delete()
            
            # Trả về thông báo thành công
            return Response(
                {"message": f"Đã xóa thành công {deleted_count} bản ghi."},
                status=status.HTTP_204_NO_CONTENT # 204 là status code chuẩn cho việc xóa thành công
            )
        except Exception as e:
            # Trả về lỗi nếu có sự cố
            return Response(
                {"error": f"Đã xảy ra lỗi khi xóa dữ liệu: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    def get(self, request, format=None):
        data = airquality_reading.objects.all().order_by('timestamp')
        serializer = airquality_reading_serializer(data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
       
    def post(self, request, format=None):
        lat = 10.7375481
        lon = 106.7302238

        if not lat or not lon:
            return Response(
                {"error": "Vui lòng cung cấp 'lat' và 'lon' trong query parameters."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 1. Tính toán Unix timestamp cho thời gian bắt đầu và kết thúc
        try:
            # Thời gian bắt đầu: 00:00:00 ngày 01/01/2026 UTC
            start_dt = datetime(2025, 7, 30, 0, 0, 0, tzinfo=timezone.utc)
            start_timestamp = int(start_dt.timestamp())

            # Thời gian kết thúc: Hiện tại
            end_timestamp = int(time.time())

        except Exception as e:
            return Response({"error": f"Lỗi khi tính toán thời gian: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


        # 2. Lấy API key và gọi API (logic tương tự view trước)
        api_keys = get_key() # Giả sử bạn đã có hàm này
        last_error = None
        for key in api_keys:
            try:
                # Xây dựng URL với các tham số thời gian
                data = self.call_single_api(lat, lon,start_timestamp, end_timestamp, key)
                records_to_save = []
                for entry in data.get('list', []):
                    record_time = datetime.fromtimestamp(entry['dt'], tz=timezone.utc)
                    record = {
                        'aqi': int(entry['main']['aqi']),
                        'co': entry['components']['co'],
                        'no2': entry['components']['no2'],
                        'o3': entry['components']['o3'],
                        'so2': entry['components']['so2'],
                        'pm10': entry['components']['pm10'],
                        'pm2_5': entry['components']['pm2_5'],
                        'nh3': entry['components']['nh3'],  
                        'lat': lat,
                        'lon': lon,
                        'timestamp': record_time # Sử dụng thời gian đã chuyển đổi
                    }
                    records_to_save.append(record)
                serializer = airquality_reading_serializer(data=records_to_save, many=True)
                if serializer.is_valid():
                    # Lưu tất cả các bản ghi hợp lệ vào database
                    serializer.save()
                    print(f"Đã lưu thành công {len(serializer.data)} bản ghi lịch sử vào database.")
                    # Trả về danh sách các bản ghi vừa được tạo
                    return Response({'message': 'Lưu thành công dữ liệu lịch sử'}, status=status.HTTP_201_CREATED)
                else:
                    # Nếu có lỗi validation, trả về chi tiết lỗi
                    print("Lỗi validation dữ liệu:", serializer.errors)
                    return Response({"message": "Lỗi validation dữ liệu"}, status=status.HTTP_400_BAD_REQUEST)

                        # Trả về dữ liệu lịch sử thành công
            except requests.exceptions.HTTPError as http_err:
                last_error = {"error": f"Lỗi với API key: {http_err}"}
                print(f"HTTP error occurred: {http_err}")
                updated_keys = list(api_keys) # Tạo bản sao
                if key in updated_keys:
                    updated_keys.remove(key)
                    updated_keys.append(key)
                # 2. Ghi đè lại file key.txt
                write_api_keys(updated_keys)
                continue
            except Exception as err:
                last_error = {"error": f"Lỗi hệ thống: {err}"}
                break
        return Response(last_error, status=status.HTTP_503_SERVICE_UNAVAILABLE)