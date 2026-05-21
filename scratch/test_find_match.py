import requests
from bs4 import BeautifulSoup

def find_live_ipl_match():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    url = "https://www.cricbuzz.com/cricket-match/live-scores"
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code != 200:
            print("Failed to get page, status:", res.status_code)
            return None
        soup = BeautifulSoup(res.text, "html.parser")
        
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            links.append((href, a.text.strip()))
            
        print(f"Total links: {len(links)}")
        ipl_links = [l for l in links if "indian-premier-league" in l[0] or "ipl" in l[0] or "t20" in l[0]]
        print(f"IPL/T20 links found: {ipl_links}")
        
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "/live-cricket-scores/" in href and ("indian-premier-league" in href or "ipl" in href):
                parent_text = a.text.strip()
                print(f"Evaluating link: {href} | text: {parent_text}")
                # Check if it's active and not completed or preview
                if "Preview" not in parent_text and "won" not in parent_text and "lost" not in parent_text and "abandoned" not in parent_text:
                    return f"https://www.cricbuzz.com{href}"
    except Exception as e:
        print(f"Error finding live IPL match: {e}")
    return None

print("Result of find_live_ipl_match():", find_live_ipl_match())
