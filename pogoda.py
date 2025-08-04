import os
import json
import requests
from datetime import datetime
import locale

LAST_CITY_FILE = "last_city.json"
API_KEY = "79a0bd1bc2a92a644ff09a65adbbbf97"  # Zarejestruj się na https://openweathermap.org/api i wstaw swój klucz

locale.setlocale(locale.LC_TIME, "pl_PL.UTF-8")

# Pobierz miasto od użytkownika, zapamiętaj ostatnie
def get_city():
    last = None
    if os.path.exists(LAST_CITY_FILE):
        try:
            with open(LAST_CITY_FILE, 'r') as f:
                last = json.load(f)
        except Exception:
            last = None
    city = input(f"Podaj miasto do prognozy pogody{' ['+last['city']+']' if last and 'city' in last else ''}: ").strip() or (last['city'] if last and 'city' in last else '')
    with open(LAST_CITY_FILE, 'w') as f:
        json.dump({'city': city}, f)
    return city

# Pobierz prognozę z OpenWeatherMap
def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric&lang=pl"
    r = requests.get(url)
    if r.status_code != 200:
        print("Nie udało się pobrać prognozy. Sprawdź nazwę miasta lub klucz API.")
        return None
    return r.json()

# Rozszerzona lista gwałtownych zjawisk wg OpenWeatherMap
GWAŁTOWNE_MAIN = [
    "Thunderstorm", "Snow", "Extreme", "Squall", "Tornado", "Rain", "Drizzle"
]
GWAŁTOWNE_DESC = [
    "burza", "ulewa", "śnieg", "tornado", "squall", "grad", "ulewny", "intensywny", "heavy", "hail", "storm", "thunder"
]

# Mapowanie ikon OpenWeatherMap na emoji
ICON_EMOJI = {
    '01d': '☀️', '01n': '🌙',
    '02d': '🌤️', '02n': '☁️',
    '03d': '☁️', '03n': '☁️',
    '04d': '☁️', '04n': '☁️',
    '09d': '🌧️', '09n': '🌧️',
    '10d': '🌦️', '10n': '🌧️',
    '11d': '⛈️', '11n': '⛈️',
    '13d': '❄️', '13n': '❄️',
    '50d': '🌫️', '50n': '🌫️',
}

def analyze_weather(data):
    print("\nPrognoza na najbliższe godziny:")
    print(f"{'Data':<16} {'Godzina':<7} {'Ikona':<2} {'Opis':<20} {'Temp':>8} {'Wiatr':>10}")
    print("-"*65)
    for entry in data['list'][:8]:  # 24h (co 3h)
        dt = datetime.fromtimestamp(entry['dt'])
        desc = entry['weather'][0]['description']
        temp = entry['main']['temp']
        wind = entry['wind']['speed']
        icon = entry['weather'][0].get('icon', '')
        emoji = ICON_EMOJI.get(icon, '')
        print(f"{dt:%Y-%m-%d} {dt:%H:%M} {emoji:<2} {desc:<20} {temp:8.1f}°C {wind:8.1f} m/s")
    print("\nPrognoza na kolejne dni:")
    days = {}
    for entry in data['list']:
        day = datetime.fromtimestamp(entry['dt']).date()
        hour = datetime.fromtimestamp(entry['dt']).hour
        if day not in days:
            days[day] = {'day': [], 'night': []}
        # Przyjmujemy dzień: 7-19, noc: 20-6
        if 7 <= hour <= 19:
            days[day]['day'].append(entry)
        else:
            days[day]['night'].append(entry)
    print(f"{'Dzień tyg.':<12} {'Data':<12} {'Ikona':<2} {'Dzień':>8} {'Noc':>8} {'Opis':<30}")
    print("-"*75)
    for i, (day, entries) in enumerate(days.items()):
        if i > 9:
            break
        daytemps = [e['main']['temp'] for e in entries['day']] if entries['day'] else []
        nighttemps = [e['main']['temp'] for e in entries['night']] if entries['night'] else []
        icons = [e['weather'][0].get('icon', '') for e in entries['day']+entries['night']]
        icon = max(set(icons), key=icons.count) if icons else ''
        emoji = ICON_EMOJI.get(icon, '')
        descs = [e['weather'][0]['description'] for e in entries['day']+entries['night']]
        dzien = f"{max(daytemps):.1f}°C" if daytemps else "-"
        noc = f"{min(nighttemps):.1f}°C" if nighttemps else "-"
        dzien_tyg = day.strftime('%A').capitalize()
        print(f"{dzien_tyg:<12} {day:%Y-%m-%d} {emoji:<2} {dzien:>8} {noc:>8} {', '.join(set(descs))[:30]}")
    print("\nGwałtowne zjawiska w prognozie:")
    found = False
    for entry in data['list']:
        main = entry['weather'][0]['main']
        desc = entry['weather'][0]['description'].lower()
        icon = entry['weather'][0].get('icon', '')
        emoji = ICON_EMOJI.get(icon, '')
        if main in GWAŁTOWNE_MAIN or any(word in desc for word in GWAŁTOWNE_DESC):
            dt = datetime.fromtimestamp(entry['dt'])
            print(f"{dt:%Y-%m-%d %H:%M}: {emoji} {main} - {desc}")
            found = True
    if not found:
        print("Brak gwałtownych zjawisk w prognozie.")

    # Dodaj informację o najbliższej burzy
    next_storm = None
    for entry in data['list']:
        main = entry['weather'][0]['main']
        desc = entry['weather'][0]['description'].lower()
        if main == "Thunderstorm" or "burza" in desc:
            next_storm = datetime.fromtimestamp(entry['dt'])
            break
    print("\nNajbliższa spodziewana burza:")
    if next_storm:
        print(next_storm.strftime('%A, %d.%m.%Y, godz. %H:%M').capitalize())
    else:
        print("Brak burzy w prognozie.")

    # SUMA OPADÓW (prognoza na przyszłość)
    print("\nSuma prognozowanych opadów (mm):")
    now = datetime.now()
    rain_1h = 0.0
    rain_24h = 0.0
    rain_7d = 0.0
    rain_30d = 0.0
    for entry in data['list']:
        dt = datetime.fromtimestamp(entry['dt'])
        rain = 0.0
        if 'rain' in entry and entry['rain']:
            rain = entry['rain'].get('3h', entry['rain'].get('1h', 0.0))
        delta = (dt - now).total_seconds()
        if 0 <= delta <= 3600:
            rain_1h += rain
        if 0 <= delta <= 86400:
            rain_24h += rain
        if 0 <= delta <= 86400*7:
            rain_7d += rain
        if 0 <= delta <= 86400*30:
            rain_30d += rain
    print(f"Najbliższa godzina:  {rain_1h:.1f} mm")
    print(f"Najbliższa doba:     {rain_24h:.1f} mm")
    print(f"Najbliższy tydzień:  {rain_7d:.1f} mm")
    print(f"Najbliższy miesiąc:  {rain_30d:.1f} mm")

if __name__ == "__main__":
    city = get_city()
    data = get_weather(city)
    if data:
        analyze_weather(data)
