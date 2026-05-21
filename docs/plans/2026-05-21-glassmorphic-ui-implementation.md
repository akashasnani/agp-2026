# Glassmorphic UI & Dynamic Team Themes Implementation Plan

> **For Antigravity:** REQUIRED SUB-SKILL: Load executing-plans to implement this plan task-by-task.

**Goal:** Build a highly premium, team-customized glassmorphic dashboard that dynamically shifts themes and highlights cricket events.

**Architecture:** 
Implement a CSS-variables based color system on the document root that transitions smoothly. App.js will match team names from WebSocket updates against an HSL color catalog, dynamically rewriting the CSS variables to apply team themes. Chart.js datasets will be updated on-the-fly with matching linear gradient fills.

**Tech Stack:** HTML5, CSS3, Javascript, Chart.js

---

### Task 1: CSS Variables & Frosted-Glass Core System

**Files:**
- Modify: `app/static/style.css:1-132`

**Step 1: Write the visual changes and validation criteria**
The stylesheet must define team-independent root HSL variables (`--theme-primary-hsl`, `--theme-accent-hsl`) and replace fixed gradient assets with dynamic variable hooks.

**Step 2: Verify existing server can compile/serve files**
Ensure the FastAPI app is serving styles correctly.
Run command to check styling endpoint:
`curl -sI http://localhost:8000/style.css | grep -i "content-type"`
Expected output: `content-type: text/css`

**Step 3: Modify app/static/style.css**
Add the new dynamic root HSL variable structure:
```css
:root {
    --theme-primary-hsl: 45, 100%, 55%; /* Default IPL Gold */
    --theme-accent-hsl: 220, 25%, 25%;
    
    --bg-dark: hsl(220, 25%, 8%);
    --card-bg: hsla(var(--theme-primary-hsl), 0.05);
    --border-color: hsla(var(--theme-primary-hsl), 0.15);
    --text-main: hsl(0, 0%, 95%);
    --text-muted: hsl(220, 15%, 70%);
    --accent-primary: hsl(var(--theme-primary-hsl));
    --accent-glow: hsla(var(--theme-primary-hsl), 0.3);
    --accent-secondary: hsl(var(--theme-accent-hsl));
    
    --color-green: hsl(142, 70%, 45%);
    --color-red: hsl(0, 84%, 60%);
    --color-blue: hsl(210, 100%, 50%);
    --font-stack: 'Outfit', 'Inter', system-ui, -apple-system, sans-serif;
}
```
Update background radial gradient in `.glass-bg` to utilize `hsla(var(--theme-primary-hsl), 0.08)`.
Update `.glass-card` layout with `backdrop-filter: blur(20px) saturate(160%)` and add transition/hover properties.

**Step 4: Verify CSS modifications compile without syntax error**
Verify there are no broken braces in the CSS file.
Run: `grep -o "{" app/static/style.css | wc -l` and compare it with the count of closing braces `grep -o "}" app/static/style.css | wc -l`.
Expected: The two counts are equal.

**Step 5: Commit**
```bash
git add app/static/style.css
git commit -m "style: define dynamic HSL variables and frosted glass card classes"
```

---

### Task 2: Dynamic JavaScript Team Theme Controller

**Files:**
- Modify: `app/static/app.js:100-203`

**Step 1: Write mock check for team update in JS code**
In `app/static/app.js`, we need to define the IPL team HSL color mapping catalog and update `--theme-primary-hsl` and `--theme-accent-hsl` in `document.documentElement.style` whenever the current batting team changes.

**Step 2: Verify app.js serves without issues**
Run command:
`curl -sI http://localhost:8000/app.js | grep -i "content-type"`
Expected output: `content-type: application/javascript`

**Step 3: Modify app/static/app.js**
Add the HSL team dictionary mapping and `applyTeamTheme(teamName)` helper:
```javascript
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
        // Try substring search
        const matchedKey = Object.keys(TEAM_THEMES).find(key => nameLower.includes(key) || key.includes(nameLower));
        if (matchedKey) theme = TEAM_THEMES[matchedKey];
    }
    
    if (theme) {
        document.documentElement.style.setProperty('--theme-primary-hsl', theme.primary);
        document.documentElement.style.setProperty('--theme-accent-hsl', theme.accent);
    } else {
        // Fallback default IPL theme
        document.documentElement.style.setProperty('--theme-primary-hsl', "45, 100%, 55%");
        document.documentElement.style.setProperty('--theme-accent-hsl', "220, 25%, 25%");
    }
}
```
Update `updateDashboard()` to extract active batting team and call `applyTeamTheme(activeBattingTeam)`.
*Note:* The active batting team can be determined via `data.live_score.innings`. If innings is 1, Team A batting. If innings is 2, Team B batting (or extract team names from match info / score). Let's use the active batting team dynamically from the state.

**Step 4: Check file syntax**
Ensure code parsed correctly.
Run: `node -c app/static/app.js`
Expected: No output (syntax check passes).

**Step 5: Commit**
```bash
git add app/static/app.js
git commit -m "feat: add dynamic applyTeamTheme controller on websocket match data"
```

---

### Task 3: Chart.js Win Probability Gradients Update

**Files:**
- Modify: `app/static/app.js:11-71`, `app/static/app.js:150-180`

**Step 1: Design Chart.js custom canvas gradients**
Initialize dynamic line gradients for dataset fills. When the theme is updated, we will recreate the background gradient using the new primary theme color, and then trigger chart updates.

**Step 2: Verify Chart options in code**
Check that chart config references variables dynamically.

**Step 3: Modify app/static/app.js**
Update `initChart()` to configure nice styling:
- Remove static background/border colors.
- Use primary theme HSL for the lines dynamically if possible, or set gradients based on team colors.
- Set up a function `updateChartGradients(teamA, teamB)` to generate gradients dynamically based on the color scheme of team A and team B, and apply it to dataset border/backgrounds.

**Step 4: Verify syntax**
Run: `node -c app/static/app.js`
Expected: Pass.

**Step 5: Commit**
```bash
git add app/static/app.js
git commit -m "feat: implement dynamic linear canvas gradients for Chart.js win probability"
```

---

### Task 4: Interactive Micro-Animations & Event Highlights

**Files:**
- Modify: `app/static/style.css:258-306`, `app/static/style.css:405-489`

**Step 1: Formulate keyframe animations for wickets, boundaries, and commentary highlights**
Define `@keyframes pop-in`, `@keyframes wicket-pulse`, and border outline transitions.

**Step 2: Verify animations compilation**
Ensure CSS contains the keyframe instructions.

**Step 3: Modify app/static/style.css**
- Update `.ball-node.boundary` with scale pop-in animation.
- Update `.ball-node.wicket` with custom pulse scale.
- Update `.nlg-commentary-box` with transition on left border glow when content changes.

**Step 4: Verify CSS brace structure**
Run: `grep -o "{" app/static/style.css | wc -l`
Ensure matching braces.

**Step 5: Commit**
```bash
git add app/static/style.css
git commit -m "style: add custom keyframe micro-animations for wickets and boundary events"
```

---

### Task 5: End-to-End Verification

**Files:**
- Modify: None (Test task)

**Step 1: Check live webpage**
Use the browser-agent skill to visit the app page, verify it loads without JS exceptions, check that WebSocket updates apply HSL variables correctly, and take a screenshot to confirm glassmorphism visual excellence.

**Step 2: Complete and output visual proof**
Take a screenshot of the dashboard and output it in the walkthrough.
