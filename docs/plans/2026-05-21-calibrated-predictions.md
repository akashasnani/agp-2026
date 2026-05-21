# Calibrated Predictions Implementation Plan

> **For Antigravity:** REQUIRED SUB-SKILL: Load executing-plans to implement this plan task-by-task.

**Goal:** Improve prediction accuracy and context-awareness (pitch type, dew factor, batter strike rate, bowler economy) and fix the score projection wicket penalty.

**Architecture:** Extend MatchState to store active batter/bowler statistics, update Cricbuzz scraper to extract them, and rebuild the predictive algorithms in PredictorSuite with dynamic multipliers.

**Tech Stack:** Python, FastAPI, BeautifulSoup4, pytest.

---

### Task 1: Extend Match State with Striker SR and Bowler Economy

**Files:**
- Modify: `app/state.py`
- Test: `tests/test_state.py`

**Step 1: Write the failing test**
Create a test in `tests/test_state.py` verifying that new state fields `current_striker_sr` and `current_bowler_economy` are initialized with defaults (`130.0` and `8.0` respectively).
```python
def test_state_defaults():
    state = MatchState()
    assert state.current_striker_sr == 130.0
    assert state.current_bowler_economy == 8.0
```

**Step 2: Run test to verify it fails**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_state.py -k test_state_defaults`
Expected: FAIL with AttributeError (or similar) since fields are not defined.

**Step 3: Write minimal implementation**
Modify `app/state.py` to add these fields in `MatchState.reset()`:
```python
        self.current_striker_sr = 130.0
        self.current_bowler_economy = 8.0
```

**Step 4: Run test to verify it passes**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_state.py -k test_state_defaults`
Expected: PASS

**Step 5: Commit**
```bash
git add app/state.py tests/test_state.py
git commit -m "feat: extend MatchState with striker_sr and bowler_economy"
```

---

### Task 2: Update Cricbuzz Scraper to Ingest Striker SR and Bowler Economy

**Files:**
- Modify: `app/scraper.py`
- Test: `tests/test_scraper.py`

**Step 1: Write the failing test**
Modify `tests/test_scraper.py` to assert that the parsed state contains striker's strike rate and bowler's economy from mock HTML.
```python
def test_scraper_ingests_player_stats():
    # Verify that run_live_scraper correctly sets striker_sr and bowler_economy
    # We can mock state and call parse_cricbuzz_match_page
    pass
```

**Step 2: Run test to verify it fails**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_scraper.py -k test_scraper_ingests_player_stats`
Expected: FAIL

**Step 3: Write minimal implementation**
Modify `app/scraper.py` (in `run_live_scraper` under initial loading and polling blocks) to identify the striker and bowler items where `is_striker == True` and `is_active == True` respectively. Set `self.state.current_striker_sr` and `self.state.current_bowler_economy` based on these items.
```python
                    # Find active striker
                    striker_item = next((b for b in parsed["batters"] if b["is_striker"]), None)
                    if not striker_item and parsed["batters"]:
                        striker_item = parsed["batters"][0]
                    self.state.current_striker = striker_item["name"] if striker_item else ""
                    self.state.current_striker_sr = striker_item["sr"] if striker_item else 130.0

                    # Find active bowler
                    bowler_item = next((b for b in parsed["bowlers"] if b["is_active"]), None)
                    if not bowler_item and parsed["bowlers"]:
                        bowler_item = parsed["bowlers"][0]
                    self.state.current_bowler = bowler_item["name"] if bowler_item else ""
                    self.state.current_bowler_economy = bowler_item["economy"] if bowler_item else 8.0
```

**Step 4: Run test to verify it passes**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_scraper.py`
Expected: PASS

**Step 5: Commit**
```bash
git add app/scraper.py tests/test_scraper.py
git commit -m "feat: parse and ingest striker SR and bowler economy from Cricbuzz"
```

---

### Task 3: Extract Pitch, SR, and Economy in Feature Engineering

**Files:**
- Modify: `app/features.py`
- Test: `tests/test_features.py`

**Step 1: Write the failing test**
Modify `tests/test_features.py` to verify that `extract_features` returns `pitch_type`, `striker_sr`, and `bowler_economy`.
```python
def test_feature_extraction_player_context():
    state = MatchState()
    state.pitch_type = "Green"
    state.current_striker_sr = 145.0
    state.current_bowler_economy = 7.5
    feats = extract_features(state)
    assert feats["pitch_type"] == "Green"
    assert feats["striker_sr"] == 145.0
    assert feats["bowler_economy"] == 7.5
```

**Step 2: Run test to verify it fails**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_features.py -k test_feature_extraction_player_context`
Expected: FAIL

**Step 3: Write minimal implementation**
Modify `app/features.py` to extract and return these new features:
```python
        "pitch_type": state.pitch_type,
        "striker_sr": state.current_striker_sr,
        "bowler_economy": state.current_bowler_economy,
```

**Step 4: Run test to verify it passes**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_features.py`
Expected: PASS

**Step 5: Commit**
```bash
git add app/features.py tests/test_features.py
git commit -m "feat: include pitch, striker_sr, and bowler_economy in features"
```

---

### Task 4: Rebuild Prediction Algorithms in PredictorSuite

**Files:**
- Modify: `app/models.py`
- Test: `tests/test_models.py`

**Step 1: Write the failing test**
Modify `tests/test_models.py` to verify score projections and win probabilities scale dynamically under different pitch conditions (e.g. `Flat` pitch yields higher projected score than `Green` pitch) and that wicket penalty does not reduce score below actual runs scored at the end of the match.
```python
def test_calibrated_models():
    # Verify score projections and win probabilities
    pass
```

**Step 2: Run test to verify it fails**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_models.py`
Expected: FAIL

**Step 3: Write minimal implementation**
Modify `app/models.py` to:
- Use scaled remaining-ball wicket penalties and pitch score adjustments in `predict_final_score`.
- Factor pitch type, dew factor, active batter's SR, and bowler's economy into `predict_win_probability`.
- Dynamically scale stage-based next-ball probabilities using pitch type, striker strike rate, and bowler economy multipliers.

**Step 4: Run test to verify it passes**
Run: `PYTHONPATH=. .venv/bin/pytest tests/test_models.py`
Expected: PASS

**Step 5: Commit**
```bash
git add app/models.py tests/test_models.py
git commit -m "feat: implement pitch, dew, and player-calibrated predictions"
```
