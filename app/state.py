import threading

class MatchState:
    def __init__(self):
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        self.match_id = "live_match"
        self.team_a = "Team A"
        self.team_b = "Team B"
        self.venue = "Default Stadium"
        self.pitch_type = "Flat"
        self.dew_factor = False
        self.venue_avg_1st_innings = 170
        self.toss_winner = "Team A"
        self.toss_decision = "bat"
        
        self.innings = 1
        self.score = 0
        self.wickets = 0
        self.overs_completed = 0
        self.balls_in_over = 0
        self.current_striker = ""
        self.current_non_striker = ""
        self.current_bowler = ""
        self.current_striker_sr = 130.0
        self.current_bowler_economy = 8.0
        self.target = 0
        
        self.ball_history = []
        self.prediction_logs = []

    @property
    def overs(self):
        return round(self.overs_completed + self.balls_in_over / 10.0, 1)

    def update_ball(self, innings, over, ball, batsman, bowler, runs, wicket, wicket_type=None):
        with self.lock:
            self.innings = innings
            self.current_striker = batsman
            self.current_bowler = bowler
            self.score += runs
            if wicket:
                self.wickets += 1
            
            self.overs_completed = over
            self.balls_in_over = ball
            
            self.ball_history.append({
                "innings": innings,
                "over": over,
                "ball": ball,
                "batsman": batsman,
                "bowler": bowler,
                "runs": runs,
                "wicket": wicket,
                "wicket_type": wicket_type
            })

    def get_serializable_state(self):
        with self.lock:
            return {
                "match_info": {
                    "venue": self.venue,
                    "pitch_type": self.pitch_type,
                    "dew_factor": self.dew_factor,
                    "team_a": self.team_a,
                    "team_b": self.team_b,
                    "toss_winner": self.toss_winner,
                    "toss_decision": self.toss_decision,
                    "venue_avg_1st_innings": self.venue_avg_1st_innings
                },
                "live_score": {
                    "innings": self.innings,
                    "score": self.score,
                    "wickets": self.wickets,
                    "overs": self.overs,
                    "striker": self.current_striker,
                    "striker_sr": self.current_striker_sr,
                    "bowler": self.current_bowler,
                    "bowler_economy": self.current_bowler_economy,
                    "target": self.target
                },
                "ball_history": self.ball_history[-6:]
            }

