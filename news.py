import json
import requests
from bs4 import BeautifulSoup
from openai import OpenAI
# Load API key from external file for security
def load_api_key(path="openai_api_key.txt"):
    with open(path, "r") as f:
        return f.read().strip()

API_KEY = load_api_key()
client = OpenAI(api_key=API_KEY)

def load_sources(path="news_sources.json"):
    with open(path, "r") as f:
        return json.load(f)

def fetch_headlines_and_articles(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        }
        resp = requests.get(url, timeout=10, headers=headers)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        headlines = []
        for tag in ["h1", "h2", "h3"]:
            for el in soup.find_all(tag):
                text = el.get_text(strip=True)
                if text and len(text) > 25:
                    a = el.find_parent("a") or el.find("a")
                    link = a["href"] if a and a.has_attr("href") else None
                    if link and any(x in str(link).lower() for x in ["video", "audio", "galeria", "gry"]):
                        continue
                    if link:
                        headlines.append({"title": text, "url": link})
        articles = []
        for h in headlines[:5]:
            article_text = None
            if h["url"] and h["url"].startswith("http"):
                try:
                    art_resp = requests.get(h["url"], timeout=10, headers=headers)
                    art_resp.raise_for_status()
                    art_soup = BeautifulSoup(art_resp.text, "html.parser")
                    article = art_soup.find("article")
                    if article:
                        paragraphs = article.find_all("p")
                        article_text = " ".join(p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 40)
                    if not article_text:
                        paragraphs = art_soup.find_all("p")
                        article_text = " ".join(p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 40)
                except Exception:
                    article_text = None
            h["content"] = article_text
            articles.append(h)
        return articles
    except Exception as e:
        return [{"title": f"Błąd pobierania: {e}", "url": None, "content": None}]

def analyze_headlines_with_openai(headlines, portal_name):
    prompt = (
        f"Oceń wiarygodność i stronniczość (bias) poniższych nagłówków i fragmentów artykułów z portalu '{portal_name}'. "
        "Podaj krótką analizę (2-3 zdania), ocenę wiarygodności w skali 1-10 oraz wskaż, które nagłówki lub artykuły mogą być fake newsami (i dlaczego).\n"
        "Dane:\n" + "\n".join(f"- {h['title']}\n{h['content'][:300] if h['content'] else ''}" for h in headlines)
    )
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.2
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Błąd analizy OpenAI: {e}"

def analyze_article_with_openai(title, content, portal_name):
    prompt = (
        f"Przeanalizuj poniższy artykuł z portalu '{portal_name}'. "
        "Podaj ocenę wiarygodności (1-10), ocenę użyteczności (1-10) oraz krótką analizę (2-3 zdania).\n"
        f"Tytuł: {title}\nTreść: {content[:3000]}"
    )
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.2
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Błąd analizy OpenAI: {e}"

def main():
    sources = load_sources()
    portal_ratings = []
    all_headlines = []
    import re
    for src in sources:
        print(f"\n=== {src['name']} ({src['url']}) ===")
        headlines = fetch_headlines_and_articles(src['url'])
        all_headlines.append({'name': src['name'], 'bias': src.get('bias', ''), 'headlines': headlines, 'url': src['url']})
        BOLD = '\033[1m'
        BLUE = '\033[94m'
        RED = '\033[91m'
        END = '\033[0m'
        for i, h in enumerate(headlines, 1):
            print(f"{i}. {BOLD}{h['title']}{END}")
        if headlines and not headlines[0]['title'].startswith("Błąd pobierania"):
            print("\nOcena AI:")
            analysis = analyze_headlines_with_openai(headlines, src['name'])
            colored_analysis = analysis
            fake_news_phrases = ['fake news', 'fałszyw', 'nieprawdziw', 'wprowadza w błąd']
            for phrase in fake_news_phrases:
                colored_analysis = re.sub(
                    f'({phrase}\\w*)',
                    f'{RED}\\1{END}',
                    colored_analysis,
                    flags=re.IGNORECASE
                )
            colored_analysis = re.sub(
                r'(\d(?:\.\d)?|10)\s*/\s*10',
                f'{BLUE}\\1/10{END}',
                colored_analysis
            )
            print(colored_analysis)
            match = re.search(r'(\d(?:\.\d)?|10)\s*/\s*10', analysis)
            rating = float(match.group(1)) if match and match.group(1) else None
            fake_news_count = len(re.findall(r'fake news|fałszyw|nieprawdziw', analysis, re.IGNORECASE))
            portal_ratings.append({
                'name': src['name'],
                'url': src['url'],
                'bias': src.get('bias', ''),
                'rating': rating,
                'analysis': analysis.split(". ")[0] if analysis else "",
                'fake_news_count': fake_news_count
            })
        else:
            portal_ratings.append({
                'name': src['name'],
                'url': src['url'],
                'bias': src.get('bias', ''),
                'rating': None,
                'analysis': 'Brak danych lub błąd pobierania.',
                'fake_news_count': None
            })
    print("\n\n=== RANKING PORTALI (wg AI) ===")
    print(f"{'Lp.':<4} {'Portal':<28} {'Bias':<12} {'Ocena':<7} {'FakeNews':<9} {'Analiza':<77}")
    print("-"*137)
    sorted_ratings = sorted(portal_ratings, key=lambda x: (x['rating'] is not None, x['rating']), reverse=True)
    for idx, portal in enumerate(sorted_ratings, 1):
        ocena = f"{portal['rating']}/10" if portal['rating'] is not None else "-"
        fake_news = str(portal['fake_news_count']) if portal['fake_news_count'] is not None else "-"
        GREEN = '\033[92m'
        RED = '\033[91m'
        END = '\033[0m'
        ocena_num = portal['rating'] if portal['rating'] is not None else 0
        if ocena_num >= 8:
            ocena_disp = f"{GREEN}{ocena}{END}"
        elif ocena_num > 0 and ocena_num <= 5:
            ocena_disp = f"{RED}{ocena}{END}"
        else:
            ocena_disp = ocena
        if fake_news != '-' and int(fake_news) > 0:
            fake_news_disp = f"{RED}{fake_news}{END}"
        elif fake_news != '-' and int(fake_news) == 0:
            fake_news_disp = f"{GREEN}{fake_news}{END}"
        else:
            fake_news_disp = fake_news
        analiza_short = (portal['analysis'].replace('\n',' ').replace('\r',' ')[:77] + '...') if len(portal['analysis']) > 80 else portal['analysis'].replace('\n',' ').replace('\r',' ')
        print(f"{idx:<4} {portal['name']:<28} {portal['bias']:<12} {ocena_disp:<7} {fake_news_disp:<9} {analiza_short:<77}")
    print("\n=== ŚREDNIA WIARYGODNOŚĆ WG PROFILU (AI) ===")
    from collections import defaultdict
    bias_ratings = defaultdict(list)
    for portal in portal_ratings:
        if portal['rating'] is not None:
            bias_ratings[portal['bias']].append(portal['rating'])
    for bias in sorted(bias_ratings.keys()):
        ratings = bias_ratings[bias]
        if ratings:
            avg = sum(ratings) / len(ratings)
            print(f"{bias.capitalize():<12}: {avg:.2f} (n={len(ratings)})")
        else:
            print(f"{bias.capitalize():<12}: brak danych")
    def pick_best_article(bias):
        best = None
        best_rating = -1
        for portal in portal_ratings:
            if portal['bias'] == bias and portal['rating'] is not None:
                idx = next((i for i, h in enumerate(all_headlines) if h['name'] == portal['name']), None)
                if idx is not None and all_headlines[idx]['headlines']:
                    for h in all_headlines[idx]['headlines']:
                        if h.get('content') and h.get('url'):
                            if portal['rating'] > best_rating:
                                best = {'portal': portal['name'], 'title': h['title'], 'url': h['url'], 'content': h['content'], 'rating': portal['rating']}
                                best_rating = portal['rating']
                        break
        return best
    liberal = pick_best_article('liberal')
    center = pick_best_article('center')
    conservative = pick_best_article('conservative')
    print("\n=== NAJLEPSZE ARTYKUŁY Z KAŻDEGO NURTU ===")
    for art, label in zip([liberal, center, conservative], ["Liberalny", "Centrowy", "Konserwatywny"]):
        if art:
            print(f"\n[{label}] {art['portal']}: {art['title']}\n{art['url']}")
            print("Analiza pełnego artykułu:")
            result = analyze_article_with_openai(art['title'], art['content'], art['portal'])
            print(result)
        else:
            print(f"\n[{label}] Brak wartościowego artykułu do analizy.")

if __name__ == "__main__":
    main()
