import asyncio
import json
import sys
import websockets

async def test_websocket():
    url = "ws://localhost:8000/ws/live"
    print(f"Connecting to {url}...")
    try:
        async with websockets.connect(url) as websocket:
            print("Connected successfully!")
            # Receive initial state
            message = await websocket.recv()
            data = json.loads(message)
            
            print("\n--- Verified Live Analytics Data Structure ---")
            print(f"Match: {data['match_info']['team_a']} vs {data['match_info']['team_b']}")
            print(f"Venue: {data['match_info']['venue']}")
            print(f"Pitch: {data['match_info']['pitch_type']} | Dew: {data['match_info']['dew_factor']}")
            print(f"Live Score: {data['live_score']['score']}/{data['live_score']['wickets']} ({data['live_score']['overs']} ov)")
            print(f"Striker: {data['live_score']['striker']} | Bowler: {data['live_score']['bowler']}")
            print(f"Predictions: {json.dumps(data['predictions'], indent=2)}")
            if 'nlg_commentary' in data:
                print(f"AI Live Commentary: {data['nlg_commentary']}")
            print("---------------------------------------------\n")
            
            # Check validation criteria
            assert "match_info" in data
            assert "live_score" in data
            assert "predictions" in data
            assert "win_probability" in data["predictions"]
            assert "score_projection" in data["predictions"]
            assert "next_ball" in data["predictions"]
            assert "prediction_history" in data
            assert isinstance(data["prediction_history"], list)
            if data["prediction_history"]:
                first_item = data["prediction_history"][0]
                assert "overs" in first_item
                assert "team_a_prob" in first_item
                assert "team_b_prob" in first_item
            
            print("All verification assertions PASSED!")
            sys.exit(0)
    except Exception as e:
        import traceback
        print("Verification FAILED with exception:")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_websocket())
