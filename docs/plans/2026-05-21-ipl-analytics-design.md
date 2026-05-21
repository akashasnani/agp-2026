# Design Document: Real-Time IPL Analytics & Prediction System

## 1. Executive Summary
We propose a self-contained local prototype of a real-time IPL (Indian Premier League) match analytics and prediction system. The application consists of a Python FastAPI backend that scrapes live match commentary and scorecards from Cricbuzz (falling back to a historical match replayer if no match is live), processes this stream into tabular features, runs machine learning models to predict win probabilities and final scores, and pushes updates via WebSockets to a dark-mode glassmorphic HTML/CSS/JS frontend.

---

## 2. System Architecture

```mermaid
graph TD
    subgraph Data Sources
        LS[Cricbuzz BeautifulSoup Scraper]
        MR[Cricsheet JSON Replayer]
    end

    subgraph FastAPI Backend
        IC[Ingestion Coordinator]
        SM[State Manager]
        FE[Feature Engineering Engine]
        ML[Model Inference Service]
        LOG[Prediction & Actuals Logger]
        WS[WebSocket Manager]
    end

    subgraph Frontend Client
        UI[Single-Page Web UI]
        JS[ES6 Client App]
        CH[Chart.js Engine]
    end

    LS -->|HTML Stream| IC
    MR -->|JSON Ball Stream| IC
    IC -->|Raw Balls| SM
    SM -->|State Vector| FE
    FE -->|Feature Dictionary| ML
    ML -->|Win Prob, Projected Runs, Next-Ball %| LOG
    LOG -->|Enriched State| WS
    WS -->|WebSocket Push| JS
    JS -->|Render| UI
    JS -->|Update Plots| CH
```

---

## 3. Data Ingestion & Live Scraper/Replayer
*   **Live Web Scraper:** 
    *   Target: `https://www.cricbuzz.com/cricket-match/live-scores` to select active matches.
    *   Target: `https://www.cricbuzz.com/live-cricket-scores/<match_id>/<slug>` to retrieve live ball-by-ball events.
    *   Tool: Python `requests` + `BeautifulSoup` to scrape scores, wickets, overs, striker, non-striker, and bowler.
*   **Historical Replayer (Fallback):**
    *   If no match is currently live (e.g. during off-hours), the backend loads a pre-packaged Cricsheet ball-by-ball JSON match log.
    *   It replays the match ball-by-ball on a configurable timer (e.g. every 5 seconds) to simulate live ingestion.
*   **Match State Manager:**
    *   An in-memory store tracking current scoreboard, match context, and prediction logs.

---

## 4. Feature Engineering
Both pre-match static context and dynamic in-match features are synthesized:
*   **Static Context:**
    *   `venue_avg_1st_innings_score`: Historical average total at the stadium (e.g. 165 for Chepauk, 190 for Wankhede).
    *   `pitch_type`: Categorized flat, spin-friendly, or pace-friendly.
    *   `dew_factor`: Indicator flag based on evening match time.
    *   `toss_decision`: Batting or fielding first.
*   **Dynamic Ball-Level Features:**
    *   `current_runs`, `wickets_lost`, `balls_bowled`.
    *   `crr` (Current Run Rate), `rrr` (Required Run Rate).
    *   `runs_last_12_balls`, `wickets_last_12_balls`.
    *   `batsman_strike_rate` (current match rolling), `bowler_economy_rate` (current match rolling).

---

## 5. Machine Learning Models
*   **Win Probability Model (WP):**
    *   *Type:* Calibrated Logistic Regression.
    *   *Inputs:* `runs_needed`, `balls_remaining`, `wickets_remaining`, `rrr_vs_crr`, `venue_bias`, `dew_factor`.
    *   *Behavior:* Computes dynamic win probability updating per ball.
*   **Final Innings Score Model (IT):**
    *   *Type:* Ridge Regression with Quantile projections.
    *   *Inputs:* `runs_scored_so_far`, `wickets_lost_so_far`, `overs_completed`, `venue_avg_1st_innings_score`, `pitch_type`.
    *   *Behavior:* Returns a projected score range (e.g., 10th percentile to 90th percentile) representing variance.
*   **Next-Ball Heuristics:**
    *   *Type:* Multinomial conditional probability table.
    *   *Inputs:* Game phase (Powerplay, Middle, Death), batsman style, bowler type, and dot-ball pressure index.
    *   *Behavior:* Predicts probability of outcomes (0, 1, 2, 4, 6, W, Extra) for the upcoming ball.

---

## 6. UI/UX layout & Visualization
*   **Visual Style:** Dark glassmorphism (`backdrop-filter: blur()`), custom HSL color palette, smooth transitions, and Outfit typography.
*   **Key Widgets:**
    *   *Live Score Banner:* Match state and current over tracker (colored circles).
    *   *Win Probability Timeline:* Real-time updating line chart showing both teams' chances.
    *   *Innings Total Range:* Progress bar illustrating the projected score interval.
    *   *Next-Ball Bar Chart:* Vertical/horizontal bar chart of event probabilities.
    *   *NLG Summary Feed:* Natural language updates explaining why predictions changed (e.g. "RCB's win probability dropped by 10% after Virat Kohli's dismissal").
    *   *Accuracy & Calibration Tracker:* Shows RMSE and Brier score logs for models.

---

## 7. Operational Flow & MLOps
*   **Prediction Logging:** Every ball's predictions are cached.
*   **Outcome Verification:** When the actual ball outcome is ingested, it is logged alongside the prediction to calculate real-time evaluation metrics.
*   **Model Calibrations:** Display live error rates on the dashboard.
