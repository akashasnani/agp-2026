from app.state import MatchState
from app.features import extract_features

def test_feature_extraction():
    state = MatchState()
    state.update_ball(1, 0, 1, "V. Kohli", "J. Bumrah", 4, False)
    feats = extract_features(state)
    assert feats["runs"] == 4
    assert feats["wickets"] == 0
    assert feats["balls_remaining"] == 119
