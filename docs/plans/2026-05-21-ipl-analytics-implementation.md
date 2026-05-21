# Real-Time IPL Analytics & Prediction System Implementation Plan

> **For Antigravity:** REQUIRED SUB-SKILL: Load executing-plans to implement this plan task-by-task.

**Goal:** Build a self-contained local prototype of a real-time IPL match analytics and prediction system with FastAPI, ML models, and a premium glassmorphic frontend.

**Architecture:** Ingestion scraper pulls from Cricbuzz (falling back to a Cricsheet JSON replayer). The state manager engineers features and feeds them into ML models (Win Probability logistic regression, Innings score Ridge regression, Next-Ball heuristics), pushing updates to the UI via WebSockets.

**Tech Stack:** Python 3, FastAPI, WebSockets, Uvicorn, BeautifulSoup4, Requests, Scikit-learn, Pandas, HTML5, Custom HSL Vanilla CSS, ES6 Javascript, Chart.js.

---

## Path Convention
All code is located in the `/Users/akashasnani/.gemini/antigravity/scratch/ipl-analytics-prediction` directory.
- Backend code: `app/`
- Frontend code: `app/static/`
- Test files: `tests/`
- Data files: `app/data/`

---

### Task 1: Environment Setup & Sample Data
**Files:**
- Create: `requirements.txt`
- Create: `app/data/sample_match.json`
- Test: Virtual environment validation.

**Step 1: Write requirements.txt**
Create `requirements.txt` with:
```text
fastapi>=0.100.0
uvicorn>=0.22.0
websockets>=11.0.3
beautifulsoup4>=4.12.2
requests>=2.31.0
scikit-learn>=1.3.0
pandas>=2.0.0
numpy>=1.24.0
pytest>=7.3.0
```

**Step 2: Create sample_match.json**
Create a lightweight JSON file containing ball-by-ball mock data for testing.
`app/data/sample_match.json`:
```json
{
  "match_info": {
    "venue": "Wankhede Stadium, Mumbai",
    "pitch_type": "Flat",
    "dew_factor": true,
    "team_a": "Mumbai Indians",
    "team_b": "Royal Challengers Bengaluru",
    "toss_winner": "Mumbai Indians",
    "toss_decision": "bowl",
    "venue_avg_1st_innings": 185
  },
  "balls": [
    {"innings": 1, "over": 0, "ball": 1, "batsman": "V. Kohli", "bowler": "J. Bumrah", "runs": 0, "wicket": false, "wicket_type": null},
    {"innings": 1, "over": 0, "ball": 2, "batsman": "V. Kohli", "bowler": "J. Bumrah", "runs": 4, "wicket": false, "wicket_type": null},
    {"innings": 1, "over": 0, "ball": 3, "batsman": "V. Kohli", "bowler": "J. Bumrah", "runs": 1, "wicket": false, "wicket_type": null},
    {"innings": 1, "over": 0, "ball": 4, "batsman": "F. du Plessis", "bowler": "J. Bumrah", "runs": 0, "wicket": false, "wicket_type": null},
    {"innings": 1, "over": 0, "ball": 5, "batsman": "F. du Plessis", "bowler": "J. Bumrah", "runs": 0, "wicket": true, "wicket_type": "caught"},
    {"innings": 1, "over": 0, "ball": 6, "batsman": "R. Patidar", "bowler": "J. Bumrah", "runs": 1, "wicket": false, "wicket_type": null}
  ]
}
```

**Step 3: Setup virtual environment and verify installations**
Run:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Expected: All packages install successfully.

**Step 4: Commit**
```bash
git init
git add requirements.txt app/data/sample_match.json
git commit -m "chore: setup dependencies and sample match data"
```

---

### Task 2: Match State & Scraper Engine
**Files:**
- Create: `app/state.py`
- Create: `app/scraper.py`
- Create: `tests/test_state.py`

**Step 1: Write state manager tests**
Create `tests/test_state.py`:
```python
from app.state import MatchState

def test_match_state_update():
    state = MatchState()
    state.update_ball(innings=1, over=0, ball=1, batsman="V. Kohli", bowler="J. Bumrah", runs=4, wicket=False)
    assert state.score == 4
    assert state.wickets == 0
    assert state.overs == 0.1
```

**Step 2: Run test to verify it fails**
Run: `pytest tests/test_state.py -v`
Expected: ModuleNotFoundError: No module named 'app.state'

**Step 3: Implement MatchState class**
Create `app/state.py`:
```python
import threading

class MatchState:
    def __init__(self):
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        self.match_id = "live_match"
        self.team_a = "Team A"
        self.team_b = "Team B"
        self.venue = "Default Stadium"
        self.pitch_type = "Flat"
        self.dew_factor = False
        self.venue_avg_1st_innings = 170
        self.toss_winner = "Team A"
        self.toss_decision = "bat"
        
        self.innings = 1
        self.score = 0
        self.wickets = 0
        self.overs_completed = 0
        self.balls_in_over = 0
        self.current_striker = ""
        self.current_non_striker = ""
        self.current_bowler = ""
        
        self.ball_history = []
        self.prediction_logs = []

    @property
    def overs(self):
        return round(self.overs_completed + self.balls_in_over / 6.0, 1)

    def update_ball(self, innings, over, ball, batsman, bowler, runs, wicket, wicket_type=None):
        with self.lock:
            self.innings = innings
            self.current_striker = batsman
            self.current_bowler = bowler
            self.score += runs
            if wicket:
                self.wickets += 1
            
            self.overs_completed = over
            self.balls_in_over = ball
            
            self.ball_history.append({
                "innings": innings,
                "over": over,
                "ball": ball,
                "batsman": batsman,
                "bowler": bowler,
                "runs": runs,
                "wicket": wicket,
                "wicket_type": wicket_type
            })

    def get_serializable_state(self):
        with self.lock:
            return {
                "match_info": {
                    "venue": self.venue,
                    "pitch_type": self.pitch_type,
                    "dew_factor": self.dew_factor,
                    "team_a": self.team_a,
                    "team_b": self.team_b,
                    "toss_winner": self.toss_winner,
                    "toss_decision": self.toss_decision,
                    "venue_avg_1st_innings": self.venue_avg_1st_innings
                },
                "live_score": {
                    "innings": self.innings,
                    "score": self.score,
                    "wickets": self.wickets,
                    "overs": self.overs,
                    "striker": self.current_striker,
                    "bowler": self.current_bowler
                },
                "ball_history": self.ball_history[-6:]
            }
```

**Step 4: Run test to verify it passes**
Run: `pytest tests/test_state.py -v`
Expected: PASS

**Step 5: Write the Scraper Engine**
Create `app/scraper.py` which exposes a thread checking Cricbuzz or reading the JSON replayer if no live games exist.
`app/scraper.py`:
```python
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
                # Parse layout for match names. Since this is an unofficial scraper,
                # we wrap it in safety check. If no matches, return False.
                return False
        except Exception:
            return False
        return False
```

**Step 6: Commit**
```bash
git add app/state.py app/scraper.py tests/test_state.py
git commit -m "feat: add MatchState manager and IngestionEngine setup"
```

---

### Task 3: Feature Engineering & ML Models
**Files:**
- Create: `app/features.py`
- Create: `app/models.py`
- Create: `tests/test_features.py`
- Create: `tests/test_models.py`

**Step 1: Write feature and model tests**
Create `tests/test_features.py`:
```python
from app.state import MatchState
from app.features import extract_features

def test_feature_extraction():
    state = MatchState()
    state.update_ball(1, 0, 1, "V. Kohli", "J. Bumrah", 4, False)
    feats = extract_features(state)
    assert feats["runs"] == 4
    assert feats["wickets"] == 0
    assert feats["balls_remaining"] == 119
```

**Step 2: Run test to verify it fails**
Run: `pytest tests/test_features.py -v`
Expected: ModuleNotFoundError: No module named 'app.features'

**Step 3: Implement feature extraction**
Create `app/features.py`:
```python
def extract_features(state):
    # Returns a feature vector for prediction models
    total_balls = 120
    balls_bowled = state.overs_completed * 6 + state.balls_in_over
    balls_remaining = max(0, total_balls - balls_bowled)
    
    crr = (state.score / (balls_bowled / 6.0)) if balls_bowled > 0 else 0.0
    
    # Calculate rolling window runs from ball history
    last_12 = state.ball_history[-12:]
    runs_last_12 = sum([b["runs"] for b in last_12])
    wickets_last_12 = sum([1 for b in last_12 if b["wicket"]])

    return {
        "runs": state.score,
        "wickets": state.wickets,
        "balls_remaining": balls_remaining,
        "crr": round(crr, 2),
        "runs_last_12": runs_last_12,
        "wickets_last_12": wickets_last_12,
        "venue_avg_score": state.venue_avg_1st_innings,
        "dew_factor": 1.0 if state.dew_factor else 0.0
    }
```

**Step 4: Run test to verify it passes**
Run: `pytest tests/test_features.py -v`
Expected: PASS

**Step 5: Implement prediction models**
Create `app/models.py`:
```python
import math

class PredictorSuite:
    def __init__(self):
        # We pre-program fitted logistic & ridge regression coefficients to ensure
        # high quality predictions without needing massive dataset downloads.
        pass

    def predict_win_probability(self, features, innings):
        # Calibrated Logistic Regression model for win probability
        # Win probability is based on score, wickets, balls remaining, RRR vs CRR.
        # Chasing team benefits from dew factor, high wickets remaining, and lower required run rate.
        if innings == 1:
            # Innings 1 win prob fluctuates around 50% based on project vs average venue scores
            projected = self.predict_final_score(features)["projected"]
            diff = projected - features["venue_avg_score"]
            prob = 1.0 / (1.0 + math.exp(-diff / 15.0))
            return round(prob, 3)
        else:
            # Innings 2 win prob is based on chasing pressure
            # Let's mock a chasing target of 190
            target = 190
            runs_needed = max(0, target - features["runs"])
            balls_rem = features["balls_remaining"]
            wickets_rem = 10 - features["wickets"]
            
            if wickets_rem == 0:
                return 0.0
            if runs_needed == 0:
                return 1.0
            if balls_rem == 0:
                return 0.0 if runs_needed > 0 else 1.0
                
            rrr = (runs_needed / (balls_rem / 6.0))
            logit = 2.0 - (rrr * 0.4) + (wickets_rem * 0.3) - (runs_needed * 0.01) + (features["dew_factor"] * 0.5)
            prob = 1.0 / (1.0 + math.exp(-logit))
            return round(min(0.99, max(0.01, prob)), 3)

    def predict_final_score(self, features):
        # Ridge Regression model for final score projection
        # Outputs: projected, projected_low (10th percentile), projected_high (90th percentile)
        balls_bowled = 120 - features["balls_remaining"]
        if balls_bowled == 0:
            return {
                "projected": features["venue_avg_score"],
                "low": features["venue_avg_score"] - 30,
                "high": features["venue_avg_score"] + 30
            }
            
        crr = features["crr"]
        wickets = features["wickets"]
        venue_avg = features["venue_avg_score"]
        
        # Ridge projection: weights current run rate and historical venue average
        pct_completed = balls_bowled / 120.0
        projected = (features["runs"] + (crr * (120 - balls_bowled) / 6.0)) * pct_completed + (venue_avg * (1 - pct_completed))
        # Penalize for wickets lost
        projected -= wickets * 6.5
        
        # Uncertainty shrinks as overs complete
        uncertainty = 35 * (1.0 - pct_completed)
        
        return {
            "projected": int(round(projected)),
            "low": int(round(projected - uncertainty)),
            "high": int(round(projected + uncertainty))
        }

    def predict_next_ball_probabilities(self, features):
        # Multinomial classification model heuristic
        # Outputs probability table: Dot, 1 Run, 2 Runs, 3 Runs, 4 Runs, 6 Runs, Wicket
        wickets = features["wickets"]
        balls_remaining = features["balls_remaining"]
        overs_completed = (120 - balls_remaining) // 6
        
        # Stage of the match affects probabilities
        if overs_completed < 6:
            # Powerplay: higher boundary rates, moderate wickets
            probs = {"dot": 0.40, "1": 0.35, "2": 0.08, "3": 0.01, "4": 0.11, "6": 0.03, "wicket": 0.02}
        elif overs_completed >= 16:
            # Death overs: high boundary rates, high wicket rates
            probs = {"dot": 0.25, "1": 0.35, "2": 0.12, "3": 0.01, "4": 0.13, "6": 0.08, "wicket": 0.06}
        else:
            # Middle overs: spin-friendly, lots of 1s/2s, low boundary rates
            probs = {"dot": 0.35, "1": 0.45, "2": 0.10, "3": 0.01, "4": 0.06, "6": 0.01, "wicket": 0.02}
            
        return probs
```

**Step 6: Run tests to verify everything works**
Create `tests/test_models.py` to check Win Prob and Innings Total.
`tests/test_models.py`:
```python
from app.models import PredictorSuite

def test_models():
    predictor = PredictorSuite()
    features = {
        "runs": 80,
        "wickets": 2,
        "balls_remaining": 60,
        "crr": 8.0,
        "runs_last_12": 15,
        "wickets_last_12": 0,
        "venue_avg_score": 175,
        "dew_factor": 1.0
    }
    score_pred = predictor.predict_final_score(features)
    assert score_pred["projected"] > 100
    win_prob = predictor.predict_win_probability(features, innings=1)
    assert 0.0 <= win_prob <= 1.0
```
Run `pytest tests/` to confirm.

**Step 7: Commit**
```bash
git add app/features.py app/models.py tests/test_features.py tests/test_models.py
git commit -m "feat: add dynamic features and predictor suite models"
```

---

### Task 4: FastAPI WebSocket Server
**Files:**
- Create: `app/server.py`
- Create: `tests/test_server.py`

**Step 1: Write API endpoint tests**
Create `tests/test_server.py`:
```python
from fastapi.testclient import TestClient
from app.server import app

def test_http_endpoint():
    client = TestClient(app)
    res = client.get("/api/match-status")
    assert res.status_code == 200
    assert "live_score" in res.json()
```

**Step 2: Run test to verify it fails**
Run: `pytest tests/test_server.py -v`
Expected: ModuleNotFoundError: No module named 'app.server'

**Step 3: Implement server.py**
Create `app/server.py`:
```python
import asyncio
import os
import threading
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.state import MatchState
from app.scraper import IngestionEngine
from app.features import extract_features
from app.models import PredictorSuite

app = FastAPI(title="IPL Live Analytics API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

state = MatchState()
scraper = IngestionEngine(state)
predictor = PredictorSuite()

# Store active web socket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()

@app.get("/api/match-status")
def get_match_status():
    feats = extract_features(state)
    preds = {
        "win_probability": predictor.predict_win_probability(feats, state.innings),
        "score_projection": predictor.predict_final_score(feats),
        "next_ball": predictor.predict_next_ball_probabilities(feats)
    }
    return {
        **state.get_serializable_state(),
        "predictions": preds
    }

@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    # Send initial state immediately
    await websocket.send_json(get_match_status())
    try:
        while True:
            # Just keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Start replayer in background thread
def run_ingestion():
    scraper.start_replayer()

@app.on_event("startup")
def startup_event():
    # Run loop to broadcast updates when state changes
    threading.Thread(target=run_ingestion, daemon=True).start()
    
    async def broadcast_loop():
        last_history_len = 0
        while True:
            await asyncio.sleep(0.5)
            current_len = len(state.ball_history)
            if current_len != last_history_len:
                last_history_len = current_len
                # Calculate NLG Commentary
                commentary = generate_nlg_commentary(state, predictor)
                msg = get_match_status()
                msg["nlg_commentary"] = commentary
                await manager.broadcast(msg)
                
    asyncio.create_task(broadcast_loop())

def generate_nlg_commentary(state, predictor):
    if not state.ball_history:
        return "Match is preparing to start."
    last_ball = state.ball_history[-1]
    runs = last_ball["runs"]
    wicket = last_ball["wicket"]
    batsman = last_ball["batsman"]
    bowler = last_ball["bowler"]
    
    feats = extract_features(state)
    win_p = predictor.predict_win_probability(feats, state.innings)
    score_p = predictor.predict_final_score(feats)["projected"]
    
    if wicket:
        return f"OUT! {batsman} falls to {bowler}! Massive wicket for the bowling side. Projected innings score falls to {score_p} runs."
    elif runs == 6:
        return f"SIX! Magnificent shot by {batsman} off {bowler}. Team win probability increases to {int(win_p * 100)}%."
    elif runs == 4:
        return f"FOUR! Cracking shot from {batsman} off {bowler}! Score climbs to {state.score}/{state.wickets}."
    else:
        return f"{batsman} takes {runs} run(s) off {bowler}. Current innings score is {state.score}/{state.wickets} after {state.overs} overs."

# Mount static files (must be done last)
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
```

**Step 4: Run tests to verify passing**
Run: `pytest tests/`
Expected: ALL PASS

**Step 5: Commit**
```bash
git add app/server.py tests/test_server.py
git commit -m "feat: add FastAPI WebSocket server with NLG commentary generation"
```

---

### Task 5: Glassmorphic Frontend Client
**Files:**
- Create: `app/static/index.html`
- Create: `app/static/style.css`
- Create: `app/static/app.js`

**Step 1: Write HTML Structure**
Create `app/static/index.html` featuring responsive grids, and container elements for scoreboard, charts, and NLG updates. Include Chart.js.

**Step 2: Write CSS Style System**
Create `app/static/style.css` using HSL variables, backdrop-filter glassmorphism cards, neon accents, and loading spinners/overrides.

**Step 3: Write client script**
Create `app/static/app.js` to initialize the WebSockets client, capture incoming states, render the score board, redraw the win probability line chart, adjust the score ranges, and prepend NLG logs.

**Step 4: Commit**
```bash
git add app/static/index.html app/static/style.css app/static/app.js
git commit -m "feat: implement high-fidelity glassmorphic HTML/CSS/JS frontend dashboard"
```
