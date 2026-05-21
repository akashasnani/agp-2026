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
        if websocket in self.active_connections:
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
    win_p = predictor.predict_win_probability(feats, state.innings)
    preds = {
        "win_probability": win_p,
        "score_projection": predictor.predict_final_score(feats),
        "next_ball": predictor.predict_next_ball_probabilities(feats)
    }
    
    over_val = state.overs
    with state.lock:
        if not state.prediction_logs or state.prediction_logs[-1]["overs"] != over_val:
            state.prediction_logs.append({
                "overs": over_val,
                "team_a_prob": int(round(win_p * 100)),
                "team_b_prob": 100 - int(round(win_p * 100))
            })
            
    return {
        **state.get_serializable_state(),
        "predictions": preds,
        "prediction_history": state.prediction_logs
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
    scraper.start_ingestion()


@app.on_event("startup")
def startup_event():
    # Start the ingestion/replay thread
    threading.Thread(target=run_ingestion, daemon=True).start()
    
    # Run async broadcast loop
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
    uvicorn.run("app.server:app", host="0.0.0.0", port=8000, reload=False)
