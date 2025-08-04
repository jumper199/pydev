import socket
import ipaddress
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
from openai import OpenAI

# Zakres sieci
NETWORK = "192.168.1.1/24"
PORTS = [80, 443, 22, 23, 8080, 8443, 554, 8000]  # HTTP, HTTPS, SSH, Telnet, RTSP, alternatywne HTTP
TIMEOUT = 1.5
def load_api_key(path="openai_api_key.txt"):
    with open(path, "r") as f:
        return f.read().strip()

API_KEY = load_api_key()
client = OpenAI(api_key=API_KEY)

# Prosty fingerprint HTTP/HTTPS
def probe_http(ip, port):
    url = f"http{'s' if port in [443, 8443] else ''}://{ip}:{port if port not in [80, 443] else ''}"
    try:
        r = requests.get(url, timeout=TIMEOUT, verify=False, allow_redirects=True)
        server = r.headers.get('Server', '')
        title = ''
        if '<title>' in r.text:
            import re
            m = re.search(r'<title>(.*?)</title>', r.text, re.IGNORECASE)
            if m:
                title = m.group(1)
        return f"HTTP {r.status_code} {server} {title}".strip()
    except Exception as e:
        return None

def probe_banner(ip, port):
    try:
        with socket.create_connection((ip, port), timeout=TIMEOUT) as s:
            s.settimeout(TIMEOUT)
            if port == 22:
                banner = s.recv(1024).decode(errors='ignore')
                return f"SSH {banner.strip()}"
            elif port == 23:
                banner = s.recv(1024).decode(errors='ignore')
                return f"Telnet {banner.strip()}"
            elif port == 554:
                s.send(b'OPTIONS rtsp:// RTSP/1.0\r\nCSeq: 1\r\n\r\n')
                banner = s.recv(1024).decode(errors='ignore')
                return f"RTSP {banner.strip()}"
            else:
                banner = s.recv(1024).decode(errors='ignore')
                return f"Banner: {banner.strip()}"
    except Exception:
        return None

def scan_host(ip):
    found = []
    for port in PORTS:
        if port in [80, 443, 8080, 8443]:
            info = probe_http(ip, port)
            if info:
                found.append((port, info))
        else:
            info = probe_banner(ip, port)
            if info:
                found.append((port, info))
    return found

def guess_device_name(infos):
    """Zgaduje typ urządzenia na podstawie zebranych banerów i odpowiedzi HTTP."""
    desc = ' '.join(info for _, info in infos)
    prompt = (
        "Na podstawie poniższych danych zidentyfikuj możliwie najpełniejszą nazwę urządzenia sieciowego (np. producent, model, typ, rola, system):\n"
        f"{desc}\n"
        "Podaj tylko nazwę urządzenia lub typ, bez dodatkowych opisów."
    )
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50,
            temperature=0.1
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return "?"

def get_uptime(ip):
    """Próbuje pobrać uptime przez SNMP (public) lub HTTP."""
    # SNMP (jeśli zainstalowany snmpwalk)
    import subprocess
    try:
        result = subprocess.run([
            "snmpwalk", "-v2c", "-c", "public", ip, "1.3.6.1.2.1.1.3.0"
        ], capture_output=True, text=True, timeout=3)
        if result.returncode == 0 and 'Timeticks' in result.stdout:
            match = re.search(r'Timeticks: \((\d+)\) (.*)', result.stdout)
            if match:
                return match.group(2).strip()
    except Exception:
        pass
    # HTTP (niektóre routery mają /status lub /uptime)
    for path in ["/status", "/uptime", "/sysinfo"]:
        for proto in ["http", "https"]:
            try:
                url = f"{proto}://{ip}{path}"
                r = requests.get(url, timeout=1, verify=False)
                if r.ok and any(x in r.text.lower() for x in ["uptime", "czas pracy", "czas działania"]):
                    m = re.search(r'(uptime|czas pracy|czas działania)[^\d]*(\d+[\w\s:,.]*)', r.text, re.IGNORECASE)
                    if m:
                        return m.group(0).strip()
            except Exception:
                continue
    return "-"

def main():
    print(f"Skanowanie sieci {NETWORK}...")
    net = ipaddress.ip_network(NETWORK, strict=False)
    results = {}
    with ThreadPoolExecutor(max_workers=64) as executor:
        future_to_ip = {executor.submit(scan_host, str(ip)): str(ip) for ip in net.hosts()}
        for future in as_completed(future_to_ip):
            ip = future_to_ip[future]
            try:
                found = future.result()
                if found:
                    results[ip] = found
                    print(f"{ip} - znaleziono usługi")
            except Exception:
                pass
    # Tabela podsumowująca
    print("\n=== Tabela urządzeń w sieci ===")
    print(f"{'IP':<15} {'Porty/usługi':<40} {'Uptime':<20} {'Typ urządzenia (AI)':<40}")
    print("-"*120)
    for ip, infos in results.items():
        ports = ', '.join(f"{port}" for port, _ in infos)
        services = '; '.join(info for _, info in infos)
        uptime = get_uptime(ip)
        device = guess_device_name(infos)
        print(f"{ip:<15} {ports:<40} {uptime:<20} {device:<40}")

if __name__ == "__main__":
    main()
