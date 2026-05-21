from app.state import MatchState

def test_match_state_update():
    state = MatchState()
    state.update_ball(innings=1, over=0, ball=1, batsman="V. Kohli", bowler="J. Bumrah", runs=4, wicket=False)
    assert state.score == 4
    assert state.wickets == 0
    assert state.overs == 0.1

def test_state_defaults():
    state = MatchState()
    assert state.current_striker_sr == 130.0
    assert state.current_bowler_economy == 8.0

