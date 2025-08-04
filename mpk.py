import requests
from datetime import datetime, timedelta
import unicodedata

API_STOP_SEARCH = "https://www.peka.poznan.pl/vm/method.vm"
API_STOP_LIST = "https://www.peka.poznan.pl/vm/method.vm"

def strip_accents(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text)
                   if unicodedata.category(c) != 'Mn')

def find_stops_peka(name):
    payload = {
        "method": "getStopPoint",
        "params": {"name": name},
        "id": 1
    }
    r = requests.post(API_STOP_SEARCH, json=payload)
    if r.status_code == 200:
        data = r.json()
        return data.get('result', [])
    return []

def get_all_stops():
    payload = {"method": "getStopPoints", "params": {}, "id": 1}
    r = requests.post(API_STOP_LIST, json=payload)
    if r.status_code == 200:
        data = r.json()
        return data.get('result', [])
    return []

def get_departures_peka(stop_point_id):
    payload = {
        "method": "getDepartures",
        "params": {"stopPointId": stop_point_id},
        "id": 1
    }
    r = requests.post(API_STOP_SEARCH, json=payload)
    if r.status_code == 200:
        return r.json().get('result', [])
    return []

def main():
    print("Pobieram listę przystanków...")
    all_stops = get_all_stops()
    if not all_stops:
        print("Nie udało się pobrać listy przystanków z PEKA.")
        return
    while True:
        stop_name = input("Podaj fragment nazwy przystanku początkowego: ").strip()
        if len(stop_name) < 2:
            print("Wpisz co najmniej 2 znaki.")
            continue
        # Szukaj lokalnie po fragmencie, bez polskich znaków i wielkości liter
        norm = lambda s: strip_accents(s).lower()
        matches = [s for s in all_stops if norm(stop_name) in norm(s['name'])]
        if not matches:
            print("Nie znaleziono przystanków o tej nazwie.")
            continue
        print("\nWybierz przystanek:")
        for i, s in enumerate(matches[:20]):
            print(f"{i+1}. {s['name']} [{s['stopPointId']}] {s.get('desc','')}")
        try:
            idx = int(input("Podaj numer przystanku: ")) - 1
            if not (0 <= idx < len(matches[:20])):
                print("Nieprawidłowy numer.")
                continue
        except ValueError:
            print("Podaj liczbę.")
            continue
        stop = matches[idx]
        break
    print(f"\nNajbliższe odjazdy z przystanku: {stop['name']}")
    departures = get_departures_peka(stop['stopPointId'])
    now = datetime.now()
    hour_later = now + timedelta(hours=1)
    results = []
    for dep in departures:
        dep_time = datetime.strptime(dep['departureTime'], '%Y-%m-%dT%H:%M:%S')
        if now <= dep_time <= hour_later:
            results.append({
                'linia': dep['line'],
                'kierunek': dep['direction'],
                'odjazd': dep_time.strftime('%H:%M')
            })
    if not results:
        print("Brak odjazdów w najbliższej godzinie.")
        return
    print(f"{'Linia':<6} {'Kierunek':<30} {'Odjazd':<6}")
    print("-"*45)
    for r in results:
        print(f"{r['linia']:<6} {r['kierunek']:<30} {r['odjazd']:<6}")

if __name__ == "__main__":
    main()
