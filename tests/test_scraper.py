import pytest
from app.scraper import parse_cricbuzz_match_page

def test_parse_cricbuzz_match_page_decimal_overs():
    html = """
    <html>
      <head>
        <title>Cricket commentary | GT vs CSK, 66th Match, IPL 2026</title>
      </head>
      <body>
        <div class="flex flex-row font-bold text-xl">
          <div class="mr-2">GT</div>
          <div>
            <span class="mr-2">
              <span>159</span>
              <span><span class="mx-[3px]">-</span>1</span>
            </span>
            <span class="mr-2">(15.5)</span>
          </div>
        </div>
        <div class="text-cbTxtLive">Chennai Super Kings opt to bowl</div>
        
        <!-- Batting Grid Header -->
        <div class="scorecard-bat-grid">
          <div>Batter</div>
          <div>R</div>
          <div>B</div>
          <div>4s</div>
          <div>6s</div>
          <div>SR</div>
        </div>
        <!-- Batting Grid Row -->
        <div class="scorecard-bat-grid">
          <div>Sai Sudharsan*</div>
          <div>57</div>
          <div>42</div>
          <div>6</div>
          <div>1</div>
          <div>135.71</div>
        </div>
        
        <!-- Bowling Grid Header -->
        <div class="scorecard-bat-grid">
          <div>Bowler</div>
          <div>O</div>
          <div>M</div>
          <div>R</div>
          <div>W</div>
          <div>ECO</div>
        </div>
        <!-- Bowling Grid Row -->
        <div class="scorecard-bat-grid">
          <div>Noor Ahmad*</div>
          <div>3.0</div>
          <div>0</div>
          <div>41</div>
          <div>0</div>
          <div>13.67</div>
        </div>
        
        <p class="cb-col-comm">Anshul Kamboj to Sai Sudharsan, SIX!</p>
      </body>
    </html>
    """
    data = parse_cricbuzz_match_page(html)
    assert data["batting_team"] == "GT"
    assert data["runs"] == 159
    assert data["wickets"] == 1
    assert data["overs"] == 15.5
    assert data["status"] == "Chennai Super Kings opt to bowl"
    assert len(data["batters"]) == 1
    assert data["batters"][0]["name"] == "Sai Sudharsan"
    assert data["batters"][0]["is_striker"] is True
    assert len(data["bowlers"]) == 1
    assert data["bowlers"][0]["name"] == "Noor Ahmad"
    assert data["bowlers"][0]["is_active"] is True

def test_parse_cricbuzz_match_page_integer_overs():
    html = """
    <html>
      <head>
        <title>Cricket commentary | GT vs CSK, 66th Match, IPL 2026</title>
      </head>
      <body>
        <div class="flex flex-row font-bold text-xl">
          <div class="mr-2">GT</div>
          <div>
            <span class="mr-2">
              <span>159</span>
              <span><span class="mx-[3px]">-</span>1</span>
            </span>
            <span class="mr-2">(15)</span>
          </div>
        </div>
        <div class="text-cbTxtLive">Chennai Super Kings opt to bowl</div>
      </body>
    </html>
    """
    data = parse_cricbuzz_match_page(html)
    assert data["batting_team"] == "GT"
    assert data["runs"] == 159
    assert data["wickets"] == 1
    assert data["overs"] == 15.0

def test_scraper_ingests_player_stats():
    from unittest.mock import MagicMock, patch
    from app.scraper import IngestionEngine
    from app.state import MatchState
    
    state = MatchState()
    engine = IngestionEngine(state)
    
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = """
    <html>
      <head>
        <title>Cricket commentary | GT vs CSK, 66th Match, IPL 2026</title>
      </head>
      <body>
        <div class="flex flex-row font-bold text-xl">
          <div class="mr-2">GT</div>
          <div>
            <span class="mr-2">
              <span>159</span>
              <span>-1</span>
            </span>
            <span class="mr-2">(15.5)</span>
          </div>
        </div>
        <div class="text-cbTxtLive">Chennai Super Kings opt to bowl</div>
        
        <!-- Batting Grid Header -->
        <div class="scorecard-bat-grid">
          <div>Batter</div>
          <div>R</div>
          <div>B</div>
          <div>4s</div>
          <div>6s</div>
          <div>SR</div>
        </div>
        <!-- Batting Grid Row -->
        <div class="scorecard-bat-grid">
          <div>Sai Sudharsan*</div>
          <div>57</div>
          <div>42</div>
          <div>6</div>
          <div>1</div>
          <div>135.71</div>
        </div>
        
        <!-- Bowling Grid Header -->
        <div class="scorecard-bat-grid">
          <div>Bowler</div>
          <div>O</div>
          <div>M</div>
          <div>R</div>
          <div>W</div>
          <div>ECO</div>
        </div>
        <!-- Bowling Grid Row -->
        <div class="scorecard-bat-grid">
          <div>Noor Ahmad*</div>
          <div>3.0</div>
          <div>0</div>
          <div>41</div>
          <div>0</div>
          <div>13.67</div>
        </div>
      </body>
    </html>
    """
    
    with patch('requests.get', return_value=mock_response):
        engine.running = False
        engine.run_live_scraper("http://mock_url")
        
        assert state.current_striker == "Sai Sudharsan"
        assert state.current_striker_sr == 135.71
        assert state.current_bowler == "Noor Ahmad"
        assert state.current_bowler_economy == 13.67

