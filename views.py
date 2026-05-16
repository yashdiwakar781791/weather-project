

import requests
from django.shortcuts import render, redirect
from .models import SearchHistory

API_KEY = "a46c38747a81c421428d09c529468d99"


def home(request):
    city = request.GET.get('city', 'delhi')

    city_clean = city.strip().lower()
    city_display = city_clean.title()

    weather_url = f"https://api.openweathermap.org/data/2.5/weather?q={city_clean}&appid={API_KEY}&units=metric"
    forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city_clean}&appid={API_KEY}&units=metric"

    try:
        weather_data = requests.get(weather_url, timeout=5).json()
    except:
        weather_data = {"cod": "404"}

    try:
        forecast_data = requests.get(forecast_url, timeout=5).json()
    except:
        forecast_data = {"cod": "404"}

    weather = {
        "city": city_display,
        "temp": "N/A",
        "desc": "N/A",
        "icon": "01d"
    }

    forecast_list = []

    # 🌤️ Current Weather
    if weather_data.get("cod") == 200:
        weather = {
            "city": city_display,
            "temp": weather_data["main"]["temp"],
            "desc": weather_data["weather"][0]["description"],
            "icon": weather_data["weather"][0]["icon"]
        }

        # 🕒 Save history (NO DUPLICATE)
        if not SearchHistory.objects.filter(city__iexact=city_clean).exists():
            SearchHistory.objects.create(city=city_display)

    # 📊 5 Days Forecast
    if forecast_data.get("cod") == "200":
        daily = {}

        for item in forecast_data["list"]:
            date = item["dt_txt"].split(" ")[0]
            temp = item["main"]["temp"]
            desc = item["weather"][0]["description"]

            if date not in daily:
                daily[date] = {"temps": [], "desc": desc}

            daily[date]["temps"].append(temp)

        daily = dict(sorted(daily.items()))  # order fix

        for i, (date, value) in enumerate(daily.items()):
            if i == 5:
                break

            avg_temp = sum(value["temps"]) / len(value["temps"])

            forecast_list.append({
                "date": date,
                "temp": round(avg_temp, 1),
                "desc": value["desc"]
            })

    history = SearchHistory.objects.all().order_by("-id")[:5]

    return render(request, "home.html", {
        "weather": weather,
        "forecast": forecast_list,
        "history": history
    })


# 🗑️ CLEAR HISTORY (FIXED)
def clear_history(request):
    SearchHistory.objects.all().delete()
    return redirect('home')