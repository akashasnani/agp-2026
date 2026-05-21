import requests
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
url = "https://www.cricbuzz.com/live-cricket-scores/152229/gt-vs-csk-66th-match-indian-premier-league-2026"
res = requests.get(url, headers=headers, timeout=10)
soup = BeautifulSoup(res.text, "html.parser")

score_div = soup.find("div", class_=lambda c: c and "text-xl" in c and "flex-row" in c)
if score_div:
    print("score_div html:")
    print(score_div.prettify())
    team_el = score_div.find("div", class_="mr-2")
    if team_el:
        print("team_el text:", team_el.text.strip())
    for div in score_div.find_all("div"):
        print(f"Div text: {div.text.strip()} | Classes: {div.get('class')}")
else:
    print("score_div not found")
