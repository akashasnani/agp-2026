import time
import json
import os
import requests
import re
from bs4 import BeautifulSoup

def parse_cricbuzz_match_page(html_text):
    soup = BeautifulSoup(html_text, "html.parser")
    data = {}
    
    # 1. Parse Title and Teams
    title = soup.title.text if soup.title else ""
    match_teams = []
    match_desc = ""
    if "|" in title:
        parts = title.split("|")
        commentary_part = parts[1].strip() if len(parts) > 1 else parts[0]
        teams_match = re.search(r'([A-Z\s]+)\svs\s([A-Z\s]+)', commentary_part)
        if teams_match:
            match_teams = [teams_match.group(1).strip(), teams_match.group(2).strip()]
        
        desc_match = re.search(r'vs\s[^,]+,\s*(.*)', commentary_part)
        if desc_match:
            match_desc = desc_match.group(1).strip()
            
    data["match_description"] = match_desc
    
    # 2. Parse Score and Batting Team
    bat_team = None
    runs = 0
    wickets = 0
    overs = 0.0
    
    score_div = soup.find("div", class_=lambda c: c and "text-xl" in c and "flex-row" in c)
    if score_div:
        team_el = score_div.find("div", class_="mr-2")
        if team_el:
            bat_team = team_el.text.strip()
            
        score_text = ""
        for div in score_div.find_all("div"):
            if div != team_el and "text-cbTxtSec" not in div.get("class", []):
                score_text = div.text.strip()
                break
                
        score_match = re.search(r'(\d+)\s*[\-/]\s*(\d+)\s*\(\s*(\d+(?:\.\d+)?)\s*\)', score_text)
        if score_match:
            runs = int(score_match.group(1))
            wickets = int(score_match.group(2))
            overs = float(score_match.group(3))
        else:
            rw_match = re.search(r'(\d+)\s*[\-/]\s*(\d+)', score_text)
            if rw_match:
                runs = int(rw_match.group(1))
                wickets = int(rw_match.group(2))
            o_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*\)', score_text)
            if o_match:
                overs = float(o_match.group(1))
                
    data["batting_team"] = bat_team
    data["runs"] = runs
    data["wickets"] = wickets
    data["overs"] = overs
    
    # Identify bowling team
    bowl_team = None
    if match_teams and bat_team:
        for t in match_teams:
            if t != bat_team:
                bowl_team = t
                break
    data["bowling_team"] = bowl_team or ("CSK" if bat_team == "GT" else "GT")
    
    # 3. Parse Match Status/Toss
    status = ""
    status_el = soup.find("div", class_="text-cbTxtLive") or soup.find("div", class_="text-cbLive")
    if status_el:
        status = status_el.text.strip()
    data["status"] = status
    
    # 4. Parse Batters and Bowlers from grids
    batters = []
    bowlers = []
    
    grids = soup.find_all("div", class_=lambda c: c and "scorecard-bat-grid" in c)
    mode = None
    
    for grid in grids:
        children = [c.text.strip() for c in grid.children if c.name]
        if not children:
            continue
            
        header = children[0]
        if header == "Batter":
            mode = "bat"
            continue
        elif header == "Bowler":
            mode = "bowl"
            continue
        elif header == "Key Stats":
            mode = None
            continue
            
        if mode == "bat" and len(children) >= 6:
            name = children[0]
            is_striker = False
            if name.endswith("*"):
                name = name[:-1].strip()
                is_striker = True
            try:
                b_runs = int(children[1])
                b_balls = int(children[2])
                b_fours = int(children[3])
                b_sixes = int(children[4])
                b_sr = float(children[5])
            except ValueError:
                b_runs, b_balls, b_fours, b_sixes, b_sr = 0, 0, 0, 0, 0.0
                
            batters.append({
                "name": name,
                "runs": b_runs,
                "balls": b_balls,
                "fours": b_fours,
                "sixes": b_sixes,
                "sr": b_sr,
                "is_striker": is_striker
            })
            
        elif mode == "bowl" and len(children) >= 6:
            name = children[0]
            is_active = False
            if name.endswith("*"):
                name = name[:-1].strip()
                is_active = True
            try:
                o_ovs = float(children[1])
                o_maidens = int(children[2])
                o_runs = int(children[3])
                o_wickets = int(children[4])
                o_eco = float(children[5])
            except ValueError:
                o_ovs, o_maidens, o_runs, o_wickets, o_eco = 0.0, 0, 0, 0, 0.0
                
            bowlers.append({
                "name": name,
                "overs": o_ovs,
                "maidens": o_maidens,
                "runs": o_runs,
                "wickets": o_wickets,
                "economy": o_eco,
                "is_active": is_active
            })
            
    data["batters"] = batters
    data["bowlers"] = bowlers
    
    # 5. Get latest commentary text
    latest_comm = ""
    comm_el = soup.find("p", class_=re.compile("cb-col-comm")) or soup.find("div", class_=lambda c: c and "cb-col-comm" in c)
    if not comm_el:
        for div in soup.find_all("div"):
            if div.text and re.search(r'^[A-Za-z\s]+ to [A-Za-z\s]+,', div.text.strip()):
                latest_comm = div.text.strip()
                break
    else:
        latest_comm = comm_el.text.strip()
        
    data["latest_commentary"] = latest_comm
    return data


class IngestionEngine:
    def __init__(self, state_manager):
        self.state = state_manager
        self.running = False

    def find_live_ipl_match(self):
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        url = "https://www.cricbuzz.com/cricket-match/live-scores"
        try:
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code != 200:
                return None
            soup = BeautifulSoup(res.text, "html.parser")
            
            for a in soup.find_all("a", href=True):
                href = a["href"]
                if "/live-cricket-scores/" in href and ("indian-premier-league" in href or "ipl" in href):
                    parent_text = a.text.strip()
                    # Check if it's active and not completed or preview
                    if "Preview" not in parent_text and "won" not in parent_text and "lost" not in parent_text and "abandoned" not in parent_text:
                        return f"https://www.cricbuzz.com{href}"
        except Exception as e:
            print(f"Error finding live IPL match: {e}")
        return None

    def start_ingestion(self):
        self.running = True
        live_match_url = self.find_live_ipl_match()
        if live_match_url:
            print(f"Found live IPL match: {live_match_url}. Starting live scraper...")
            self.run_live_scraper(live_match_url)
        else:
            print("No active live IPL match found on Cricbuzz. Falling back to historical replayer...")
            self.start_replayer()

    def run_live_scraper(self, match_url):
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        # Initialize match state
        try:
            res = requests.get(match_url, headers=headers, timeout=10)
            if res.status_code == 200:
                parsed = parse_cricbuzz_match_page(res.text)
                
                if not parsed.get("batting_team") or parsed.get("overs") == 0.0:
                    print("Match page did not contain active scoring details. Falling back to replayer...")
                    self.start_replayer()
                    return
                
                with self.state.lock:
                    self.state.team_a = parsed["batting_team"]
                    self.state.team_b = parsed["bowling_team"]
                    self.state.venue = parsed.get("match_description") or "IPL Stadium"
                    self.state.pitch_type = "Balanced"
                    self.state.dew_factor = False
                    self.state.venue_avg_1st_innings = 175
                    self.state.toss_winner = parsed["bowling_team"] if "opt to bowl" in parsed["status"] else parsed["batting_team"]
                    self.state.toss_decision = "field" if "opt to bowl" in parsed["status"] else "bat"
                    
                    # Innings detection
                    if parsed.get("status") and "need" in parsed["status"].lower():
                        self.state.innings = 2
                        need_match = re.search(r'need\s+(\d+)\s+runs', parsed["status"], re.IGNORECASE)
                        if need_match:
                            runs_needed = int(need_match.group(1))
                            self.state.target = parsed["runs"] + runs_needed
                    else:
                        self.state.innings = 1
                        self.state.target = 0

                    self.state.score = parsed["runs"]
                    self.state.wickets = parsed["wickets"]
                    self.state.overs_completed = int(parsed["overs"])
                    self.state.balls_in_over = int(round((parsed["overs"] - int(parsed["overs"])) * 10))
                    
                    # Find active striker
                    striker_item = next((b for b in parsed["batters"] if b["is_striker"]), None)
                    if not striker_item and parsed["batters"]:
                        striker_item = parsed["batters"][0]
                    self.state.current_striker = striker_item["name"] if striker_item else ""
                    self.state.current_striker_sr = striker_item["sr"] if striker_item else 130.0

                    # Find active bowler
                    bowler_item = next((b for b in parsed["bowlers"] if b["is_active"]), None)
                    if not bowler_item and parsed["bowlers"]:
                        bowler_item = parsed["bowlers"][0]
                    self.state.current_bowler = bowler_item["name"] if bowler_item else ""
                    self.state.current_bowler_economy = bowler_item["economy"] if bowler_item else 8.0
                    
                    # Initial ball node
                    self.state.ball_history.append({
                        "innings": self.state.innings,
                        "over": self.state.overs_completed,
                        "ball": self.state.balls_in_over,
                        "batsman": self.state.current_striker,
                        "bowler": self.state.current_bowler,
                        "runs": 0,
                        "wicket": 0,
                        "wicket_type": None
                    })
        except Exception as e:
            print(f"Error initializing live match: {e}. Falling back to replayer...")
            self.start_replayer()
            return

        # Polling Scrape Loop
        while self.running:
            try:
                time.sleep(5)
                res = requests.get(match_url, headers=headers, timeout=10)
                if res.status_code != 200:
                    continue
                
                parsed = parse_cricbuzz_match_page(res.text)
                
                with self.state.lock:
                    scraped_runs = parsed["runs"]
                    scraped_wickets = parsed["wickets"]
                    scraped_overs = parsed["overs"]
                    
                    # Find active striker
                    striker_item = next((b for b in parsed["batters"] if b["is_striker"]), None)
                    if not striker_item and parsed["batters"]:
                        striker_item = parsed["batters"][0]
                    scraped_striker = striker_item["name"] if striker_item else ""
                    scraped_striker_sr = striker_item["sr"] if striker_item else 130.0

                    # Find active bowler
                    bowler_item = next((b for b in parsed["bowlers"] if b["is_active"]), None)
                    if not bowler_item and parsed["bowlers"]:
                        bowler_item = parsed["bowlers"][0]
                    scraped_bowler = bowler_item["name"] if bowler_item else ""
                    scraped_bowler_economy = bowler_item["economy"] if bowler_item else 8.0
                    
                    # Innings detection
                    if parsed.get("status") and "need" in parsed["status"].lower():
                        self.state.innings = 2
                        need_match = re.search(r'need\s+(\d+)\s+runs', parsed["status"], re.IGNORECASE)
                        if need_match:
                            runs_needed = int(need_match.group(1))
                            self.state.target = parsed["runs"] + runs_needed
                    else:
                        self.state.innings = 1
                        self.state.target = 0

                    last_total_balls = self.state.overs_completed * 6 + self.state.balls_in_over
                    current_total_balls = int(scraped_overs) * 6 + int(round((scraped_overs - int(scraped_overs)) * 10))
                    
                    if current_total_balls > last_total_balls:
                        runs_diff = max(0, scraped_runs - self.state.score)
                        wickets_diff = max(0, scraped_wickets - self.state.wickets)
                        
                        self.state.score = scraped_runs
                        self.state.wickets = scraped_wickets
                        self.state.overs_completed = int(scraped_overs)
                        self.state.balls_in_over = int(round((scraped_overs - int(scraped_overs)) * 10))
                        self.state.current_striker = scraped_striker
                        self.state.current_striker_sr = scraped_striker_sr
                        self.state.current_bowler = scraped_bowler
                        self.state.current_bowler_economy = scraped_bowler_economy
                        
                        self.state.ball_history.append({
                            "innings": self.state.innings,
                            "over": self.state.overs_completed,
                            "ball": self.state.balls_in_over,
                            "batsman": scraped_striker,
                            "bowler": scraped_bowler,
                            "runs": runs_diff,
                            "wicket": wickets_diff,
                            "wicket_type": "caught" if wickets_diff > 0 else None
                        })
                        print(f"[Scraper] Live ball parsed: {scraped_overs} ov, score {scraped_runs}/{scraped_wickets}. Comm: {parsed['latest_commentary']}")
            except Exception as e:
                print(f"Error in live scraper polling loop: {e}")

    def start_replayer(self):
        self.running = True
        json_path = os.path.join(os.path.dirname(__file__), "data", "sample_match.json")
        with open(json_path, "r") as f:
            data = json.load(f)
            
        m_info = data["match_info"]
        self.state.venue = m_info["venue"]
        self.state.pitch_type = m_info["pitch_type"]
        self.state.dew_factor = m_info["dew_factor"]
        self.state.team_a = m_info["team_a"]
        self.state.team_b = m_info["team_b"]
        self.state.toss_winner = m_info["toss_winner"]
        self.state.toss_decision = m_info["toss_decision"]
        self.state.venue_avg_1st_innings = m_info["venue_avg_1st_innings"]
        self.state.target = m_info.get("target", 0)
        
        for ball in data["balls"]:
            if not self.running:
                break
            self.state.update_ball(
                innings=ball["innings"],
                over=ball["over"],
                ball=ball["ball"],
                batsman=ball["batsman"],
                bowler=ball["bowler"],
                runs=ball["runs"],
                wicket=ball["wicket"],
                wicket_type=ball["wicket_type"]
            )
            time.sleep(2)
