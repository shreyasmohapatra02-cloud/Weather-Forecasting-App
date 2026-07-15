import requests
from io import BytesIO
from PIL import Image


class WeatherAPI:

    def __init__(self, api_key):
        self.api_key = api_key
        self.current_url = "https://api.openweathermap.org/data/2.5/weather"
        self.forecast_url = "https://api.openweathermap.org/data/2.5/forecast"
        self.icon_url = "https://openweathermap.org/img/wn/"

    #Current Weather
    def get_current_weather(self, city):
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            }

            response = requests.get(
                self.current_url,
                params=params,
                timeout=10
            )

            if response.status_code == 401:
                return {"success": False, "message": "Invalid API Key"}

            if response.status_code == 404:
                return {"success": False, "message": "City Not Found"}

            response.raise_for_status()
            return {"success": True, "data": response.json()}

        except requests.exceptions.ConnectionError:
            return {"success": False, "message": "No Internet Connection"}
        except requests.exceptions.Timeout:
            return {"success": False, "message": "Request Timeout"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    #Forecast
    def get_forecast(self, city):
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            }

            response = requests.get(
                self.forecast_url,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except Exception as e:
            return {"success": False, "message": str(e)}

    # Weather Icon
    def get_weather_icon(self, icon_code):
        try:
            url = f"{self.icon_url}{icon_code}@2x.png"
            response = requests.get(url, timeout=5)
            image = Image.open(BytesIO(response.content))
            return image
        except:
            return None

    #Icons
    def get_weather_emoji(self, condition):
        emoji = {
            "Clear": "☀️",
            "Clouds": "☁️",
            "Rain": "🌧️",
            "Drizzle": "🌦️",
            "Thunderstorm": "⛈️",
            "Snow": "❄️",
            "Mist": "🌫️",
            "Fog": "🌫️",
            "Haze": "🌤️"
        }
        return emoji.get(condition, "🌍")
    # Celsius to Fahrenheit
    def celsius_to_fahrenheit(self, celsius):
        return round((celsius * 9 / 5) + 32, 2)
    #Next 6 Hours (1-Hour Gaps)
    def get_six_hour_forecast(self, forecast):
        if forecast is None or "list" not in forecast or len(forecast["list"]) < 3:
            return []

        f_list = forecast["list"]
        hourly_report = []
        
        t0 = f_list[0]["main"]["temp"]
        t1 = f_list[1]["main"]["temp"]
        step = (t1 - t0) / 3
        for h in range(1, 7):
            if h <= 3:
                calculated_temp = t0 - (step * (3 - h))
                condition = f_list[0]["weather"][0]["main"]
            else:
                calculated_temp = t0 + (step * (h - 3))
                condition = f_list[1]["weather"][0]["main"]

            hourly_report.append({
                "hour_offset": h,
                "temp": calculated_temp,
                "main": condition
            })

        return hourly_report
    #Next 5 Days
    def get_five_day_forecast(self, forecast):
        result = []
        if forecast is None or "list" not in forecast:
            return result

        for item in forecast["list"]:
            if "12:00:00" in item["dt_txt"]:
                result.append(item)

        return result[:5]