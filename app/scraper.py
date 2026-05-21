import time
import json
import os
import requests
from bs4 import BeautifulSoup

class IngestionEngine:
    def __init__(self, state_manager):
        self.state = state_manager
        self.running = False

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
            time.sleep(2)  # Pause to simulate a live delivery update

    def scrape_live_scores(self):
        # Fallback scraping scaffold
        try:
            url = "https://www.cricbuzz.com/cricket-match/live-scores"
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, 'html.parser')
                # Since Cricbuzz structure is proprietary and dynamic,
                # we have it return False (defaulting to the replayer).
                # This provides a clean interface for educational scraping.
                return False
        except Exception:
            return False
        return False
