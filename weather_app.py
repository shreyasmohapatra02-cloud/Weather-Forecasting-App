"""
Weather App Application
Author : Shreyas Mohapatra
File : weather_app.py
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
import json
import urllib.request
from PIL import ImageTk, Image
from weather_utils import WeatherAPI


class WeatherApp:
    def __init__(self):
        self.API_KEY = "964473f339e71bbaf6d6b7d7e8a66e11"#API Key
        self.weather = WeatherAPI(self.API_KEY)

        self.current_weather_data = None
        self.forecast_data = None
        self.is_fahrenheit = False
        self.icon_image = None

        self.bg_main = "#EAF6FF"       
        self.bg_card = "#D7B062"       
        self.text_dark = "#333333"
        self.text_brand = "#56940B"

        #Window
        self.root = tk.Tk()
        self.root.title("Weather App")
        
        #Screen dimension
        self.root.geometry("600x900") #Resolution
        self.root.configure(bg=self.bg_main)
        self.root.resizable(False, False)


        #Heading & Clock
        tk.Label(
            self.root,
            text="Weather App",
            font=("Segoe UI", 16, "bold"),
            bg=self.bg_main,
            fg=self.text_brand
        ).pack(pady=(10, 2))

        self.day_label = tk.Label(
            self.root,
            font=("Segoe UI", 11, "bold"),
            bg=self.bg_main,
            fg=self.text_dark
        )
        self.day_label.pack()

        self.date_label = tk.Label(
            self.root,
            font=("Segoe UI", 10),
            bg=self.bg_main,
            fg="#555555"
        )
        self.date_label.pack()

        self.time_label = tk.Label(
            self.root,
            font=("Segoe UI", 12, "bold"),
            fg=self.text_brand,
            bg=self.bg_main
        )
        self.time_label.pack(pady=(0, 5))

        #Search box
        search_frame = tk.Frame(self.root, bg=self.bg_main)
        search_frame.pack(pady=2)

        tk.Label(
            search_frame,
            text="City Name",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_main,
            fg=self.text_dark
        ).pack(anchor="w", padx=5, pady=(0, 1))

        self.city_entry = tk.Entry(
            search_frame,
            width=32,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid"
        )
        self.city_entry.pack(padx=5, pady=2)

        btn_frame = tk.Frame(search_frame, bg=self.bg_main)
        btn_frame.pack(pady=2)

        self.search_btn = tk.Button(
            btn_frame,
            text="Get Weather",
            width=12,
            bg="#28A745",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            command=self.get_weather,
            relief="flat"
        )
        self.search_btn.pack(side="left", padx=4)

        self.toggle_btn = tk.Button(
            btn_frame,
            text="Show °F",
            width=8,
            font=("Segoe UI", 9, "bold"),
            command=self.toggle_temperature
        )
        self.toggle_btn.pack(side="left", padx=4)

        #In-GUI Error Presentation Label
        self.error_label = tk.Label(
            self.root,
            fg="red",
            bg=self.bg_main,
            font=("Segoe UI", 10, "bold")
        )
        self.error_label.pack(pady=2)

        #Result card
        self.card = tk.Frame(
            self.root,
            bg=self.bg_card,
            relief="ridge",
            bd=1
        )
        self.card.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15)
        )

        #Weather Icon change
        self.icon_label = tk.Label(self.card, bg=self.bg_card)
        self.icon_label.pack(pady=(5, 2))

        self.info_label = tk.Label(
            self.card,
            bg=self.bg_card,
            justify="left",
            anchor="w",
            font=("Consolas", 10)
        )
        self.info_label.pack(anchor="center", padx=30, pady=2)

        self.sep_style = ttk.Style()
        self.sep_style.configure("TSeparator", background=self.bg_main)

        ttk.Separator(self.card, orient="horizontal").pack(fill="x", padx=20, pady=6)

        #Added a horizontal container
        self.forecast_container = tk.Frame(self.card, bg=self.bg_card)
        self.forecast_container.pack(fill="both", expand=True, padx=10, pady=5)

        #Next 6 Hours
        self.left_column = tk.Frame(self.forecast_container, bg=self.bg_card)
        self.left_column.pack(side="left", fill="both", expand=True, padx=10)

        self.hour_title = tk.Label(
            self.left_column,
            text="Next 6 Hours",
            bg=self.bg_card,
            font=("Segoe UI", 11, "bold"),
            fg=self.text_dark
        )
        self.hour_title.pack(anchor="w")

        self.hour_frame = tk.Frame(self.left_column, bg=self.bg_card)
        self.hour_frame.pack(fill="x", pady=5)

        #Next 5 Days
        self.right_column = tk.Frame(self.forecast_container, bg=self.bg_card)
        self.right_column.pack(side="right", fill="both", expand=True, padx=10)

        self.day_title = tk.Label(
            self.right_column,
            text="Next 5 Days",
            bg=self.bg_card,
            font=("Segoe UI", 11, "bold"),
            fg=self.text_dark
        )
        self.day_title.pack(anchor="w")

        self.day_frame = tk.Frame(self.right_column, bg=self.bg_card)
        self.day_frame.pack(fill="x", pady=5)

        #Start Dynamic Updaters
        self.update_clock()
        self.root.after(100, self.detect_location_and_load)

    
    #Auto IP-Location Detection
    def detect_location_and_load(self):
        self.error_label.config(text="Detecting location via IP...", fg=self.text_brand)
        try:
            req = urllib.request.Request(
                "https://ipinfo.io/json", 
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            with urllib.request.urlopen(req, timeout=4) as response:
                location_data = json.loads(response.read().decode())
                detected_city = location_data.get("city", "")
                
                if detected_city:
                    self.city_entry.delete(0, tk.END)
                    self.city_entry.insert(0, detected_city)
                    self.error_label.config(text="")
                    self.get_weather()
                else:
                    self.error_label.config(text="IP location missing city name.", fg="orange")
        except Exception:
            self.error_label.config(text="Auto-location failed. Type city manually.", fg="orange")

    #Get Weather
    def get_weather(self):
        self.error_label.config(text="", fg="red")
        city = self.city_entry.get().strip()

        if city == "":
            self.error_label.config(text="Please enter city name.")
            return

        result = self.weather.get_current_weather(city)

        if not result["success"]:
            self.error_label.config(text=result["message"], fg="red")
            return

        self.current_weather_data = result["data"]
        
        #Weather Icon
        icon_code = self.current_weather_data["weather"][0]["icon"]
        icon = self.weather.get_weather_icon(icon_code)
        if icon:
            icon = icon.resize((90, 90)) # Legible, medium icon scaling
            self.icon_image = ImageTk.PhotoImage(icon)
            self.icon_label.config(image=self.icon_image)
        else:
            self.icon_label.config(image="")

        #Update forecast data
        forecast_result = self.weather.get_forecast(city)
        if forecast_result["success"]:
            self.forecast_data = forecast_result["data"]
        else:
            self.forecast_data = None
            self.error_label.config(text="Forecast tracking unavailable.", fg="orange")

        self.update_weather_display()

    #Weather Displays
    def update_weather_display(self):
        if not self.current_weather_data:
            return

        data = self.current_weather_data
        condition = data["weather"][0]["main"]
        description = data["weather"][0]["description"].title()

        raw_temp = data["main"]["temp"]
        raw_feels = data["main"]["feels_like"]

        if self.is_fahrenheit:
            temp = self.weather.celsius_to_fahrenheit(raw_temp)
            feels_like = self.weather.celsius_to_fahrenheit(raw_feels)
            unit_str = "°F"
        else:
            temp = raw_temp
            feels_like = raw_feels
            unit_str = "°C"

        weather_text = f"""City: {data['name']}
Country       : {data['sys']['country']}
Temperature   : {temp:.1f}{unit_str}
Feels Like    : {feels_like:.1f}{unit_str}
Weather       : {condition}
Description   : {description}
Humidity      : {data['main']['humidity']}%
Pressure      : {data['main']['pressure']} hPa
Wind Speed    : {data['wind']['speed']} m/s"""
        
        self.info_label.config(text=weather_text) 
        if self.forecast_data:
            self.show_forecast()

    #Forecast Panel
    def show_forecast(self):
        for widget in self.hour_frame.winfo_children():
            widget.destroy()

        for widget in self.day_frame.winfo_children():
            widget.destroy()

        if self.forecast_data is None:
            return

        #Next 6 Hours (1-Hour Gaps)
        hours = self.weather.get_six_hour_forecast(self.forecast_data)
        current_hour = datetime.now().hour

        for item in hours:
            raw_temp = item["temp"]
            condition = item["main"]
            emoji = self.weather.get_weather_emoji(condition)
            
            target_hour = (current_hour + item["hour_offset"]) % 24
            am_pm = "PM" if target_hour >= 12 else "AM"
            display_hour = target_hour % 12
            display_hour = 12 if display_hour == 0 else display_hour
            time_str = f"{display_hour} {am_pm}"

            if self.is_fahrenheit:
                temp = self.weather.celsius_to_fahrenheit(raw_temp)
                unit_str = "°F"
            else:
                temp = raw_temp
                unit_str = "°C"

            tk.Label(
                self.hour_frame,
                text=f"{time_str:<8}{emoji:<5}{temp:>5.1f}{unit_str}",
                bg=self.bg_card,
                font=("Consolas", 10),
                anchor="w"
            ).pack(fill="x", pady=1)

        #Next 5 Days
        days = self.weather.get_five_day_forecast(self.forecast_data)
        for item in days:
            #Change weekday name format to "%a" (e.g., Wed, Thu)
            day = datetime.strptime(item["dt_txt"], "%Y-%m-%d %H:%M:%S").strftime("%a")

            raw_temp = item["main"]["temp"]
            condition = item["weather"][0]["main"]
            emoji = self.weather.get_weather_emoji(condition)

            if self.is_fahrenheit:
                temp = self.weather.celsius_to_fahrenheit(raw_temp)
                unit_str = "°F"
            else:
                temp = raw_temp
                unit_str = "°C"
            tk.Label(
                self.day_frame,
                text=f"{day:<8}{emoji:<5}{temp:>5.1f}{unit_str}",
                bg=self.bg_card,
                font=("Consolas", 10),
                anchor="w"
            ).pack(fill="x", pady=1)

    #Temperature Unit
    def toggle_temperature(self):
        if self.current_weather_data is None:
            return

        self.is_fahrenheit = not self.is_fahrenheit
        self.toggle_btn.config(text="Show °C" if self.is_fahrenheit else "Show °F")
        self.update_weather_display()

    #Live Clock
    def update_clock(self):
        now = datetime.now()
        self.day_label.config(text=now.strftime("%A"))
        self.date_label.config(text=now.strftime("%d %B %Y"))
        self.time_label.config(text=now.strftime("%I:%M:%S %p"))
        self.root.after(1000, self.update_clock)

if __name__ == "__main__":
    app = WeatherApp()
    app.root.mainloop()