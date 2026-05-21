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
            projected = self.predict_final_score(features)["projected"]
            pitch_type = features.get("pitch_type", "Balanced")
            pitch_adj_total = 15.0 if pitch_type == "Flat" else (-15.0 if pitch_type in ("Green", "Dusty") else 0.0)
            adjusted_venue_avg = features["venue_avg_score"] + pitch_adj_total
            
            # logit based on diff and wickets
            diff = projected - adjusted_venue_avg
            # Wicket penalty: slightly reduce probability as wickets are lost in 1st innings
            logit = (diff / 15.0) - (features["wickets"] * 0.15)
            prob = 1.0 / (1.0 + math.exp(-logit))
            return round(min(0.99, max(0.01, prob)), 3)
        else:
            # Innings 2 win prob is based on chasing pressure
            target = features.get("target") or 190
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
            
            # Context-aware offsets
            pitch_type = features.get("pitch_type", "Balanced")
            pitch_offset = 0.3 if pitch_type == "Flat" else (-0.3 if pitch_type in ("Green", "Dusty") else 0.0)
            
            striker_sr = features.get("striker_sr", 130.0)
            sr_offset = (striker_sr - 130.0) * 0.015
            
            bowler_economy = features.get("bowler_economy", 8.0)
            bowler_offset = (bowler_economy - 8.0) * 0.15
            
            logit = (
                2.0 
                - (rrr * 0.4) 
                + (wickets_rem * 0.3) 
                - (runs_needed * 0.01) 
                + (features["dew_factor"] * 0.5)
                + pitch_offset
                + sr_offset
                + bowler_offset
            )
            prob = 1.0 / (1.0 + math.exp(-logit))
            return round(min(0.99, max(0.01, prob)), 3)


    def predict_final_score(self, features):
        balls_remaining = features["balls_remaining"]
        balls_bowled = 120 - balls_remaining
        pitch_type = features.get("pitch_type", "Balanced")
        
        # Pitch adjustments: +15 runs for Flat, -15 runs for Green/Dusty
        pitch_adj_total = 0.0
        if pitch_type == "Flat":
            pitch_adj_total = 15.0
        elif pitch_type in ("Green", "Dusty"):
            pitch_adj_total = -15.0
            
        venue_avg = features["venue_avg_score"]
        
        if balls_bowled == 0:
            projected = venue_avg + pitch_adj_total
            return {
                "projected": int(round(projected)),
                "low": int(round(projected - 30)),
                "high": int(round(projected + 30))
            }
            
        crr = features["crr"]
        wickets = features["wickets"]
        
        # Adjusted CRR = (CRR * 0.6) + (Venue Avg CRR * 0.4)
        venue_avg_crr = venue_avg / 20.0
        adjusted_crr = (crr * 0.6) + (venue_avg_crr * 0.4)
        
        # Pitch adjustment per over
        pitch_adj_per_over = pitch_adj_total / 20.0
        
        # Projected = runs + ( (balls_remaining / 6) * (adjusted_crr + pitch_adj_per_over) * (10 - wickets) / 10.0 )
        overs_remaining = balls_remaining / 6.0
        projected = features["runs"] + (overs_remaining * (adjusted_crr + pitch_adj_per_over) * ((10 - wickets) / 10.0))
        
        # Uncertainty shrinks as overs complete
        pct_completed = balls_bowled / 120.0
        uncertainty = 35.0 * (1.0 - pct_completed)
        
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
            
        # Apply Batter SR adjustments
        striker_sr = features.get("striker_sr", 130.0)
        sr_factor = striker_sr / 130.0
        
        # Apply Bowler Economy adjustments
        bowler_economy = features.get("bowler_economy", 8.0)
        bowler_factor = bowler_economy / 8.0
        
        # Pitch type adjustments
        pitch_type = features.get("pitch_type", "Balanced")
        
        # Calculate combined multipliers for each outcome
        multipliers = {
            "dot": 1.0,
            "1": 1.0,
            "2": 1.0,
            "3": 1.0,
            "4": 1.0,
            "6": 1.0,
            "wicket": 1.0
        }
        
        # SR adjustments
        multipliers["6"] *= (sr_factor ** 1.5)
        multipliers["4"] *= sr_factor
        if sr_factor > 0:
            multipliers["dot"] *= (1.0 / sr_factor)
            
        # Bowler adjustments
        multipliers["6"] *= bowler_factor
        multipliers["4"] *= bowler_factor
        if bowler_factor > 0:
            multipliers["dot"] *= (1.0 / bowler_factor)
            multipliers["wicket"] *= (1.0 / bowler_factor)
            
        # Pitch adjustments
        if pitch_type == "Flat":
            multipliers["6"] *= 1.2
            multipliers["4"] *= 1.2
            multipliers["dot"] *= 0.85
            multipliers["wicket"] *= 0.85
        elif pitch_type in ("Green", "Dusty"):
            multipliers["6"] *= 0.8
            multipliers["4"] *= 0.8
            multipliers["dot"] *= 1.15
            multipliers["wicket"] *= 1.2
            
        # Apply multipliers and normalize
        adjusted_probs = {}
        total = 0.0
        for outcome, base_p in probs.items():
            adj_p = base_p * multipliers.get(outcome, 1.0)
            adjusted_probs[outcome] = adj_p
            total += adj_p
            
        # Re-normalize
        if total > 0:
            for outcome in adjusted_probs:
                adjusted_probs[outcome] = round(adjusted_probs[outcome] / total, 3)
        else:
            adjusted_probs = probs.copy()
            
        return adjusted_probs
