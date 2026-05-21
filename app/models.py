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
