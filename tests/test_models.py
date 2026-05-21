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

def test_calibrated_models():
    predictor = PredictorSuite()
    
    base_features = {
        "runs": 100,
        "wickets": 3,
        "balls_remaining": 60,
        "crr": 10.0,
        "runs_last_12": 15,
        "wickets_last_12": 0,
        "venue_avg_score": 170,
        "dew_factor": 0.0,
        "target": 0,
        "pitch_type": "Balanced",
        "striker_sr": 130.0,
        "bowler_economy": 8.0
    }
    
    # 1. Test pitch type adjustments on final score projection
    flat_features = base_features.copy()
    flat_features["pitch_type"] = "Flat"
    green_features = base_features.copy()
    green_features["pitch_type"] = "Green"
    
    flat_pred = predictor.predict_final_score(flat_features)["projected"]
    green_pred = predictor.predict_final_score(green_features)["projected"]
    
    assert flat_pred > green_pred
    
    # 2. Test that at the end of the innings (balls_remaining = 0), the projection equals actual runs
    end_features = base_features.copy()
    end_features["balls_remaining"] = 0
    end_features["runs"] = 185
    end_features["wickets"] = 7
    end_pred = predictor.predict_final_score(end_features)
    assert end_pred["projected"] == 185
    assert end_pred["low"] == 185
    assert end_pred["high"] == 185
    
    # 3. Test win probability adjustments in innings 2
    chase_base = base_features.copy()
    chase_base["target"] = 180
    chase_base["runs"] = 100
    chase_base["balls_remaining"] = 60
    
    # Test batter strike rate effect
    high_sr_features = chase_base.copy()
    high_sr_features["striker_sr"] = 180.0
    low_sr_features = chase_base.copy()
    low_sr_features["striker_sr"] = 90.0
    
    high_sr_win_prob = predictor.predict_win_probability(high_sr_features, innings=2)
    low_sr_win_prob = predictor.predict_win_probability(low_sr_features, innings=2)
    assert high_sr_win_prob > low_sr_win_prob
    
    # Test bowler economy effect
    good_bowler_features = chase_base.copy()
    good_bowler_features["bowler_economy"] = 6.0
    bad_bowler_features = chase_base.copy()
    bad_bowler_features["bowler_economy"] = 11.0
    
    good_bowler_win_prob = predictor.predict_win_probability(good_bowler_features, innings=2)
    bad_bowler_win_prob = predictor.predict_win_probability(bad_bowler_features, innings=2)
    assert bad_bowler_win_prob > good_bowler_win_prob

