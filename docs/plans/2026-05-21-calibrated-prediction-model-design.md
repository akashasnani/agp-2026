# Calibrated Prediction Model Design (2026-05-21)

This design document outlines the enhancements made to the IPL Live Analytics & Prediction dashboard to improve the prediction quality using context-aware features (pitch type, dew factor, match stage, batter strike rate, bowler economy) and fixing the score projection wicket penalty.

## Proposed Components

### 1. State Ingestion Extensions (`app/state.py` & `app/scraper.py`)
*   **State Store (`app/state.py`)**: Added `current_striker_sr` and `current_bowler_economy` to `MatchState.reset()`.
*   **Scraper Engine (`app/scraper.py`)**:
    *   Find the active striker from `parsed["batters"]` where `is_striker == True`. Update `self.state.current_striker` and `self.state.current_striker_sr`.
    *   Find the active bowler from `parsed["bowlers"]` where `is_active == True`. Update `self.state.current_bowler` and `self.state.current_bowler_economy`.

### 2. Feature Extraction (`app/features.py`)
*   Extract `"pitch_type"`, `"striker_sr"`, and `"bowler_economy"` into the feature dictionary.

### 3. Machine Learning Models Updates (`app/models.py`)
*   **Final Score Projection**:
    *   Scale the wicket penalty dynamically based on the remaining balls.
    *   Apply pitch type adjustments (+15 runs for Flat, -15 runs for Dusty/Green).
    *   Formula:
        $$\text{Adjusted CRR} = (\text{CRR} \times 0.6) + (\text{Venue Avg CRR} \times 0.4)$$
        $$\text{Projected} = \text{runs} + \left( \frac{\text{balls\_remaining}}{6} \times (\text{Adjusted CRR} + \text{Pitch Adjustment}) \times \frac{10 - \text{wickets}}{10.0} \right)$$
*   **Win Probability**:
    *   Innings 1: Compute using the pitch-adjusted Projected Score compared to the pitch-adjusted Venue Average, penalizing wickets down.
    *   Innings 2: Scale chasing probability using RRR, wickets remaining, dew factor, pitch type, batter strike rate, and bowler economy offsets.
*   **Next-Ball Probabilities**:
    *   Start with stage-based baselines (Powerplay, Middle, Death).
    *   Apply multipliers based on Batter Strike Rate, Bowler Economy, and Pitch Type.
    *   Re-normalize to sum to 1.0.
