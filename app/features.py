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
        "dew_factor": 1.0 if state.dew_factor else 0.0,
        "target": state.target,
        "pitch_type": state.pitch_type,
        "striker_sr": state.current_striker_sr,
        "bowler_economy": state.current_bowler_economy
    }

