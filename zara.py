import requests
import re
import sys
import json
import os

def get_zara_price(product_url):
    # Jeśli istnieje plik cookie.txt, wczytaj cookie z pliku
    cookie = None
    if os.path.exists("cookie.txt"):
        with open("cookie.txt", "r") as f:
            cookie = f.read().strip()
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    }
    if cookie:
        headers["Cookie"] = cookie
    else:
        headers["Cookie"] = "MicrosoftApplicationsTelemetryDeviceId=0cffd1ca-7fb8-4d67-b8f5-cae00b6796c6; MicrosoftApplicationsTelemetryFirstLaunchTime=2025-05-05T17:02:44.753Z; MicrosoftApplicationsTelemetryDeviceId=19f66e14-0d7b-4341-8409-e1afcf55701f; MicrosoftApplicationsTelemetryFirstLaunchTime=2025-06-25T17:59:28.334Z; rid=b0a0c4ca-ae9d-4667-bc12-e86dc3bddd4c; _itxo11y_id.01fa=5ce345d0-69d6-4273-99ed-5e4f7048b881.1722975282.5.1746464628.1723057210.bad901f7-6a97-4e94-8cdf-03a9b679921e.06678625-e87b-4ab7-806b-61f19d6bebb4.b570a340-8e3a-448f-9c64-570c4c355451.1746464564176.20; IDROSTA=e626ef9535d5:148c29371855d4f5c077bdd88; ITXSESSIONID=573d7eacfea0b36ba88f95773207005d; wall=1.120.19.1.yuDyOZegB5Ay9baQ0lLzHjQDwAs7vcxAz31nAHHM3gM; bm_mi=99F5452F3F070FEC6F86F7E61F5B40ED~YAAQlfAQAo3y+ICXAQAAOaE+qBysebsCFPKzfufcRrilH/EP5YIuadpYgLQmZTJbdZ2zFB0B0Be9R9CGVRRgSvOtPDVkArpXwOHpou/8zrXcXLUz5UrKljR4ENMNtEobXRDUx3xdq3qukETfdvZdkV+D1mfaQDaMui1fxMKtkxBqwOSeP1NHcpVTkLLpaHiH0/1GS4RC2Cei5aCn9pkgMhgjapcTd8bCxxEpfY183PQh4CEyPjHxMLApQ868DRmvYVsoU63oexVLvdDRLsyDOQcRts2ArhiKIGKH3d6KNZvTBcimDaDJi9PPViUq+A==~1; bm_sv=9866DE0C7C3274B3856BFFE3ED496910~YAAQh/AQAkZLeISXAQAAmKg+qBwCjeugSaTCTPhsRQF8+l3ye2AoYeRve4GsTi5yUL83s1W5sp8bIbQcf9aypCiq1nZrMY2486j+mmMqxUzyMbgPGPo40vPwlrsPYM2Y/dYDZiZIyNexWyr4avC7ZxC/rqRzQAtrZUwDbo3A+kIIG1ejpIIePyi1gg5Zn5C97a6IYrp6toJ9bbmLMLqknelJwGwopBzOBpx8VK/ZqZiO7lq8n4ldczRhinlQMw==~1; cart-was-updated-in-standard=true; CookiesConsent=C0001; OptanonAlertBoxClosed=2025-06-25T18:12:19.422Z; storepath=de%2Fde; _abck=531E05DAC7F3EE788BD60E91AE9E2ED9~0~YAAQh/AQArg0e4SXAQAA7IdKqA7TnnDpaESUhkHAf3ZZ+J/LJ3Fo0qTY/xC2DOkDpMMHv2No8zsabb8oUjPyqQuwYkU3ZwllWPsknp5xIu6NhdnO3S9n6SYnakmyGKWtj+3vyFxBw5Pz0u/OWX1zJSBKbyNz8cYH9zWJfk6snKPgUkQ3op1+fqRy0g+6Xpa7mZmUr9Qm3LyzHJorR5Gcej/c8tATzan8WylyDE6Sc+JyAB9aRtwHxmZ0AcozvP97iSEmS3yO/OML6UBIhgYSkDwOPix3CS7fHzUhXE68OInIHUY2+a05/G7Rj61BwhDrZcVx/E/9BHpcr/i55XeN+FwB41T+htEqXcjCu7Z39rD3YTycKjtoovt3aIUNY9f4aOLgUtHOsTWuSNdXeasbSCKX9irYS6cK1g6I7FcXYizk/EwmE/4z9FVR74npwif2ci5yWk9KNh03HK2EAQKuF67ucobAqvmspfU2WxegBK16JXPf8meAo/qsjz9hvarJtXl11VfbVmIPzopOh65uxjsujkoZB7mqpqk/uAPnFEQpPxR9pxXze/oHM5ywzSi7MEBGi1P/kx/ZzhkSte9KBjQRt7cjq+peOI5h4nX32uxT1JvAZnMKtsWvJbfYCmQc2h6/KAjc+eAAlg5qdTdbAxAL95vUXg==~-1~-1~1750878746; _ga=GA1.2.695130480.1750875147; _gid=GA1.2.1603009172.1750875147; ak_bmsc=0241AF1D8842F235DFCE10806AEDCCD6~000000000000000000000000000000~YAAQBAxAF0vtdn6XAQAA0DhLqBwdFSzCnF0h/xM1nDzTQ/nDD3GUblOzRgHiVZX/ivg96fGb5fytWDOprwDfI4SoAq0MMSZg+1tkS+0T2RQmYWYHjmjoWy2z6x6oZD0V+EuYhuYegWW0XeoxPiXTXOFoMd2ngYmy9MLPAjVAB1oK/wfiLE8ywH4pp3l0pPn9UfeCOsGqJ0/z/JSzWzLI+ZtEQ4BetXGMsm5S+2TFgT09mpD0u8vDS9fkeBe6oRfRj/6D6UMFLnbCUs5QYB+FEcYPetLLsDzZ0wJfSkjsG0c48BpL7BBWkgrUpJEaqgRN6PML0xwS9kM3RvuyL4wIrjmnBTNYV0Qaaq5fcRmrRIFimJgcissJP7Xgxijj6APgesoelUcjCRN+9kysWxgYSdQyYWgNfihRe+sZxnl4F+pUtcdWUoa01Dhbn9vFt2XopjNfBmk2liTfQv1HL+nlIwlcYrlL8cZH0T2ja/U+okDz/K2GnwjNd3e2O9kEULTOLY4wSaUwtldk6k9DMw==; OptanonConsent=isGpcEnabled=0&datestamp=Wed+Jun+25+2025+20%3A20%3A47+GMT%2B0200+(czas+%C5%9Brodkowoeuropejski+letni)&version=202505.2.0&browserGpcFlag=0&isIABGlobal=false&hosts=&consentId=9bcad6ef-4e21-44cf-a5fc-0542b866ccbf&interactionCount=2&isAnonUser=1&landingPath=NotLandingPage&groups=C0001%3A1%2CC0002%3A0%2CC0003%3A0%2CC0004%3A0&AwaitingReconsent=false&intType=2&geolocation=PL%3B30; bm_sz=38B011CC347F65ECA50854FA6C5C30F8~YAAQHwxAF8nmm36XAQAAqp1UqBxOl+u6BdbyZ30VwL8t84ewRZyqYwtWzZ65G3FeHyhEVoWBtx9AlDuySEJNhXdywbmrXy6YZc7chyAQ+8bwl8H/IQcz1MKlyjx/RCPn1koQnnr6GxWYRFPLZoj1YAAO4QW5ivc2hiveriWekAl7CiHfGtARlfbEzgRU7GDhSwxtKZDVrUz6IjLNcXkfHShx2anZ4FJdLSb8OLCiCEYJUCXgBBTpJW2W5vAapULctWwdZ/x+Q2bC889rz/dknQnnWbIqvVID1mrK9s8oIgf0v7pO7zxbKzWOLHUtHoywneYwxDOyc5fHbFbYN22x1eMCfO9MNdwZPBv4XePfQph4StsOdh0A3yFaahEC8DEW/ptljN5abSmMzIjanTDfHk5VxDuZ7/t9FG6jMbntNtaTLcI6h4CN5DgpkJU4lZs3x3Z7ABxPwyz9Kyjr3QoBMZFPNaxZlgF8blaRDExfQyGAs7tpi/8tCYyecw6qmT6tTJMgApOjxPDcIzL7ThEs+Z6m5B0e~3355201~3490354; TS0122c9b6=01e7ba8b978e59c5ef9b0bfc6e609bc6de9edffcf6935c360839d285274db5a5e0d11e456439dbc5e9a9ff9c5b7e2456ee8e72b536"
    
    resp = requests.get(product_url, headers=headers, timeout=10)
    resp.raise_for_status()
    # Spróbuj pobrać przez API v1 jeśli jest w linku
    v1_match = re.search(r'v1=(\d+)', product_url)
    if v1_match:
        v1 = v1_match.group(1)
        api_url = f"https://www.zara.com/pl/pl/products/{v1}/product.json"
        api_resp = requests.get(api_url, headers=headers, timeout=10)
        if api_resp.ok:
            data = api_resp.json()
            try:
                price = data['product']['variants'][0]['price']
                print(f"Cena produktu: {price}")
                return price
            except Exception:
                pass
    # Spróbuj alternatywnego API (product-detail.json)
    if not v1_match:
        product_id_match = re.search(r'-p(\d+)\.html', product_url)
        if product_id_match:
            product_id = product_id_match.group(1)
            api_url = f"https://www.zara.com/pl/pl/product/{product_id}/product-detail.json"
            api_resp = requests.get(api_url, headers=headers, timeout=10)
            if api_resp.ok:
                data = api_resp.json()
                # Spróbuj znaleźć cenę w różnych miejscach JSON
                price = None
                try:
                    if 'product' in data and 'detail' in data['product']:
                        price = data['product']['detail']['colors'][0]['price']
                    elif 'product' in data and 'price' in data['product']:
                        price = data['product']['price']
                    elif 'product' in data and 'prices' in data['product']:
                        price = data['product']['prices'][0]['price']
                    elif 'product' in data and 'items' in data['product']:
                        price = data['product']['items'][0]['price']
                    elif 'product' in data and 'current' in data['product']:
                        price = data['product']['current']['price']
                    elif 'product' in data and 'detail' in data['product'] and 'price' in data['product']['detail']:
                        price = data['product']['detail']['price']
                    elif 'price' in data:
                        price = data['price']
                except Exception:
                    pass
                if price:
                    print(f"Cena produktu: {price}")
                    return price
                # Debug: pokaż fragment JSON jeśli nie znaleziono ceny
                print("Fragment danych produktu (JSON):")
                print(json.dumps(data, indent=2)[:2000])
    # Fallback: spróbuj znaleźć cenę w HTML
    price_m = re.search(r'<span[^>]*class="_price"[^>]*>([^<]+)</span>', resp.text)
    if price_m:
        price = price_m.group(1).strip()
        print(f"Cena produktu: {price}")
        return price
    # Jeśli nadal nie znaleziono ceny, pokaż fragment HTML
    print("Nie udało się znaleźć ceny produktu.")
    print("Fragment HTML:")
    print(resp.text[:2000])
    return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Użycie: python zara.py <link_do_produktu>")
        sys.exit(1)
    url = sys.argv[1]
    get_zara_price(url)
