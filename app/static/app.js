let winProbChart = null;
let chartLabels = [];
let teamAPredData = [];
let teamBPredData = [];

const TEAM_THEMES = {
    "chennai super kings": { primary: "48, 100%, 53%", accent: "210, 100%, 45%" },
    "csk": { primary: "48, 100%, 53%", accent: "210, 100%, 45%" },
    "mumbai indians": { primary: "207, 100%, 43%", accent: "45, 100%, 50%" },
    "mi": { primary: "207, 100%, 43%", accent: "45, 100%, 50%" },
    "royal challengers bengaluru": { primary: "354, 84%, 55%", accent: "45, 100%, 50%" },
    "rcb": { primary: "354, 84%, 55%", accent: "45, 100%, 50%" },
    "kolkata knight riders": { primary: "283, 63%, 34%", accent: "45, 100%, 50%" },
    "kkr": { primary: "283, 63%, 34%", accent: "45, 100%, 50%" },
    "rajasthan royals": { primary: "330, 100%, 55%", accent: "210, 100%, 45%" },
    "rr": { primary: "330, 100%, 55%", accent: "210, 100%, 45%" },
    "sunrisers hyderabad": { primary: "20, 100%, 55%", accent: "0, 0%, 10%" },
    "srh": { primary: "20, 100%, 55%", accent: "0, 0%, 10%" },
    "delhi capitals": { primary: "212, 100%, 45%", accent: "354, 84%, 55%" },
    "dc": { primary: "212, 100%, 45%", accent: "354, 84%, 55%" },
    "punjab kings": { primary: "352, 85%, 48%", accent: "0, 0%, 80%" },
    "pbks": { primary: "352, 85%, 48%", accent: "0, 0%, 80%" },
    "gujarat titans": { primary: "206, 68%, 23%", accent: "45, 85%, 65%" },
    "gt": { primary: "206, 68%, 23%", accent: "45, 85%, 65%" },
    "lucknow super giants": { primary: "185, 90%, 40%", accent: "350, 80%, 50%" },
    "lsg": { primary: "185, 90%, 40%", accent: "350, 80%, 50%" }
};

function applyTeamTheme(teamName) {
    if (!teamName) return;
    const nameLower = teamName.toLowerCase().trim();
    let theme = TEAM_THEMES[nameLower];
    if (!theme) {
        const matchedKey = Object.keys(TEAM_THEMES).find(key => nameLower.includes(key) || key.includes(nameLower));
        if (matchedKey) theme = TEAM_THEMES[matchedKey];
    }
    
    if (theme) {
        document.documentElement.style.setProperty('--theme-primary-hsl', theme.primary);
        document.documentElement.style.setProperty('--theme-accent-hsl', theme.accent);
    } else {
        document.documentElement.style.setProperty('--theme-primary-hsl', "45, 100%, 55%");
        document.documentElement.style.setProperty('--theme-accent-hsl', "220, 25%, 25%");
    }
}

document.addEventListener("DOMContentLoaded", () => {
    initWebSocket();
    initChart();
});

function initChart() {
    const ctx = document.getElementById("winProbChart").getContext("2d");
    winProbChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartLabels,
            datasets: [
                {
                    label: 'Team A Win %',
                    data: teamAPredData,
                    borderColor: 'rgb(59, 130, 246)',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.3,
                    pointRadius: 2,
                },
                {
                    label: 'Team B Win %',
                    data: teamBPredData,
                    borderColor: 'rgb(245, 158, 11)',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.3,
                    pointRadius: 2,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        color: '#f3f4f6',
                        font: { family: 'Outfit', size: 12, weight: 'bold' }
                    }
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#9ca3af', font: { family: 'Outfit' } },
                    title: { display: true, text: 'Overs Completed', color: '#9ca3af' }
                },
                y: {
                    min: 0,
                    max: 100,
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#9ca3af', font: { family: 'Outfit' } },
                    title: { display: true, text: 'Win Probability (%)', color: '#9ca3af' }
                }
            }
        }
    });
}

function updateChartGradients(teamA, teamB) {
    if (!winProbChart) return;
    const canvas = document.getElementById("winProbChart");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const chartHeight = canvas.clientHeight || 240;

    const nameALower = (teamA || "").toLowerCase().trim();
    let themeA = TEAM_THEMES[nameALower];
    if (!themeA) {
        const matchedKey = Object.keys(TEAM_THEMES).find(key => nameALower.includes(key) || key.includes(nameALower));
        if (matchedKey) themeA = TEAM_THEMES[matchedKey];
    }
    const colorA_HSL = themeA ? themeA.primary : "207, 100%, 43%";

    const nameBLower = (teamB || "").toLowerCase().trim();
    let themeB = TEAM_THEMES[nameBLower];
    if (!themeB) {
        const matchedKey = Object.keys(TEAM_THEMES).find(key => nameBLower.includes(key) || key.includes(nameBLower));
        if (matchedKey) themeB = TEAM_THEMES[matchedKey];
    }
    const colorB_HSL = themeB ? themeB.primary : "354, 84%, 55%";

    const gradA = ctx.createLinearGradient(0, 0, 0, chartHeight);
    gradA.addColorStop(0, `hsla(${colorA_HSL}, 0.25)`);
    gradA.addColorStop(1, `hsla(${colorA_HSL}, 0.0)`);

    const gradB = ctx.createLinearGradient(0, 0, 0, chartHeight);
    gradB.addColorStop(0, `hsla(${colorB_HSL}, 0.25)`);
    gradB.addColorStop(1, `hsla(${colorB_HSL}, 0.0)`);

    winProbChart.data.datasets[0].borderColor = `hsl(${colorA_HSL})`;
    winProbChart.data.datasets[0].backgroundColor = gradA;

    winProbChart.data.datasets[1].borderColor = `hsl(${colorB_HSL})`;
    winProbChart.data.datasets[1].backgroundColor = gradB;
}

function initWebSocket() {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws/live`;
    const socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        console.log("WebSocket connected to " + wsUrl);
        updateLog("System: Connected to live analytics stream.", "system-log");
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        updateDashboard(data);
    };

    socket.onerror = (error) => {
        console.error("WebSocket error:", error);
        updateLog("System: Connection error. Reconnecting...", "system-log");
    };

    socket.onclose = () => {
        console.log("WebSocket connection closed. Retrying in 3s...");
        updateLog("System: Offline. Reconnection scheduled.", "system-log");
        setTimeout(initWebSocket, 3000);
    };
}

function updateDashboard(data) {
    // 1. Header Information
    const mInfo = data.match_info;
    const score = data.live_score;

    // Determine active batting team dynamically
    let activeBattingTeam = mInfo.team_a;
    if (score.innings === 1) {
        if (mInfo.toss_decision === "bat") {
            activeBattingTeam = mInfo.toss_winner;
        } else {
            activeBattingTeam = (mInfo.toss_winner === mInfo.team_a) ? mInfo.team_b : mInfo.team_a;
        }
    } else {
        if (mInfo.toss_decision === "field" || mInfo.toss_decision === "bowl") {
            activeBattingTeam = mInfo.toss_winner;
        } else {
            activeBattingTeam = (mInfo.toss_winner === mInfo.team_a) ? mInfo.team_b : mInfo.team_a;
        }
    }
    applyTeamTheme(activeBattingTeam);

    document.getElementById("match-teams").textContent = `${mInfo.team_a} vs ${mInfo.team_b}`;
    document.getElementById("match-venue").textContent = mInfo.venue;
    document.getElementById("pitch-type").textContent = mInfo.pitch_type;
    document.getElementById("toss-details").textContent = `Toss: ${mInfo.toss_winner} elected to ${mInfo.toss_decision} first`;
    
    const dewEl = document.getElementById("dew-factor");
    if (mInfo.dew_factor) {
        dewEl.textContent = "Active";
        dewEl.classList.add("active");
    } else {
        dewEl.textContent = "Inactive";
        dewEl.classList.remove("active");
    }

    // 2. Live Scoreboard Card
    document.getElementById("live-runs-wickets").textContent = `${score.score} / ${score.wickets}`;
    document.getElementById("live-overs").textContent = `(${score.overs} Overs)`;
    document.getElementById("striker-name").textContent = score.striker || "N/A";
    document.getElementById("bowler-name").textContent = score.bowler || "N/A";
    document.getElementById("target-val").textContent = score.target || "N/A";

    
    // CRR calculation
    const currentBalls = Math.floor(score.overs) * 6 + Math.round((score.overs % 1) * 10);
    const crr = currentBalls > 0 ? (score.score / (currentBalls / 6.0)) : 0.0;
    document.getElementById("crr-val").textContent = crr.toFixed(2);

    // 3. Render This Over Balls Timeline
    renderOverTimeline(data.ball_history);

    // 4. NLG Live Commentary
    if (data.nlg_commentary) {
        const commBox = document.getElementById("nlg-latest-commentary");
        if (commBox.textContent !== data.nlg_commentary) {
            commBox.textContent = data.nlg_commentary;
            commBox.classList.remove("flash");
            void commBox.offsetWidth; // Trigger reflow to restart animation
            commBox.classList.add("flash");
        }
        
        // Log latest ball as log entry
        if (data.ball_history.length > 0) {
            const lastBall = data.ball_history[data.ball_history.length - 1];
            let typeClass = "";
            if (lastBall.wicket) typeClass = "wicket-log";
            else if (lastBall.runs >= 4) typeClass = "boundary-log";
            
            updateLog(`Innings ${lastBall.innings} | Over ${lastBall.over}.${lastBall.ball} - ${data.nlg_commentary}`, typeClass);
        }
    }

    // 5. ML Win Probability Chart Data Update
    const pred = data.predictions;
    if (pred && winProbChart) {
        if (data.prediction_history && Array.isArray(data.prediction_history)) {
            // Rebuild the data arrays from prediction history (limit to last 25 entries)
            const historyToUse = data.prediction_history.slice(-25);
            chartLabels.length = 0;
            teamAPredData.length = 0;
            teamBPredData.length = 0;
            
            historyToUse.forEach(item => {
                chartLabels.push(item.overs.toString());
                teamAPredData.push(item.team_a_prob);
                teamBPredData.push(item.team_b_prob);
            });
        } else {
            // Fallback: incremental updates if history is not supplied
            const overLabel = score.overs.toString();
            if (!chartLabels.includes(overLabel)) {
                chartLabels.push(overLabel);
                
                const teamAProb = Math.round(pred.win_probability * 100);
                const teamBProb = 100 - teamAProb;
                
                teamAPredData.push(teamAProb);
                teamBPredData.push(teamBProb);
                
                // Keep chart size clean
                if (chartLabels.length > 25) {
                    chartLabels.shift();
                    teamAPredData.shift();
                    teamBPredData.shift();
                }
            }
        }
        
        // Update labels dynamically in dataset titles
        winProbChart.data.datasets[0].label = `${mInfo.team_a} Win %`;
        winProbChart.data.datasets[1].label = `${mInfo.team_b} Win %`;
        
        updateChartGradients(mInfo.team_a, mInfo.team_b);
        winProbChart.update();
    }

    // 6. ML Score Projections Range Widget
    if (pred && pred.score_projection) {
        const proj = pred.score_projection;
        document.getElementById("proj-low").textContent = proj.low;
        document.getElementById("proj-mid").textContent = proj.projected;
        document.getElementById("proj-high").textContent = proj.high;

        // Visual position range calculations
        const minVal = 100;
        const maxVal = 250;
        const pctLow = ((proj.low - minVal) / (maxVal - minVal)) * 100;
        const pctHigh = ((proj.high - minVal) / (maxVal - minVal)) * 100;
        
        const fillBar = document.getElementById("proj-range-fill");
        fillBar.style.marginLeft = `${Math.max(0, pctLow)}%`;
        fillBar.style.width = `${Math.min(100 - pctLow, pctHigh - pctLow)}%`;
    }

    // 7. ML Next-Ball Probabilities
    if (pred && pred.next_ball) {
        renderNextBallProbabilities(pred.next_ball);
    }
}

function renderOverTimeline(history) {
    const container = document.getElementById("this-over-balls");
    container.innerHTML = "";
    
    // Draw last 6 balls of match history
    const nodesToShow = history.slice(-6);
    
    // Fill with empty placeholders if less than 6 balls have occurred
    const placeholdersCount = 6 - nodesToShow.length;
    for (let i = 0; i < placeholdersCount; i++) {
        const p = document.createElement("div");
        p.className = "ball-node placeholder";
        p.textContent = "-";
        container.appendChild(p);
    }
    
    nodesToShow.forEach(ball => {
        const node = document.createElement("div");
        node.className = "ball-node";
        
        if (ball.wicket) {
            node.className += " wicket";
            node.textContent = "W";
        } else if (ball.runs === 4 || ball.runs === 6) {
            node.className += " boundary";
            node.textContent = ball.runs;
        } else if (ball.runs === 0) {
            node.className += " dot";
            node.textContent = "0";
        } else {
            node.className += " run";
            node.textContent = ball.runs;
        }
        container.appendChild(node);
    });
}

function renderNextBallProbabilities(nextBallProbs) {
    const listContainer = document.getElementById("next-ball-bars");
    listContainer.innerHTML = "";

    // Sort entries to showcase top-probability outcomes
    const labelsMap = {
        "dot": "Dot Ball",
        "1": "1 Run",
        "2": "2 Runs",
        "3": "3 Runs",
        "4": "4 Runs",
        "6": "6 Runs",
        "wicket": "Wicket"
    };

    Object.entries(nextBallProbs).forEach(([key, val]) => {
        const label = labelsMap[key] || key;
        const pct = Math.round(val * 100);
        
        const row = document.createElement("div");
        row.className = "prob-row";
        
        let fillClass = "";
        if (key === "wicket") fillClass = "wicket-bar";
        else if (key === "4" || key === "6") fillClass = "boundary-bar";
        
        row.innerHTML = `
            <div class="prob-meta">
                <span>${label}</span>
                <span>${pct}%</span>
            </div>
            <div class="prob-bar-bg">
                <div class="prob-bar-fill ${fillClass}" style="width: ${pct}%"></div>
            </div>
        `;
        listContainer.appendChild(row);
    });
}

function updateLog(message, typeClass = "") {
    const logsFeed = document.getElementById("commentary-feed-list");
    const entry = document.createElement("div");
    entry.className = `log-entry ${typeClass}`;
    entry.textContent = message;
    
    logsFeed.prepend(entry);
    
    // Maintain maximum log limit in UI view
    if (logsFeed.children.length > 50) {
        logsFeed.lastChild.remove();
    }
}
