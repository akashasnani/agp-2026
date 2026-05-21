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
