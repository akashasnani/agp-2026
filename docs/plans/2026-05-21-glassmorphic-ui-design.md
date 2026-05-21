# Glassmorphic UI Design Document: Dynamic Team Themes & Interactions

This document outlines the design architecture, tokens, and color system for the new premium glassmorphic user interface of the IPL Live Analytics & Predictions dashboard.

## 1. Dynamic Team Color Mappings (HSL Design System)

To support seamless real-time theme swapping based on the batting team, we define HSL variables that will be injected dynamically into the document root.

### HSL Root Variable Definitions
- `--theme-primary-hsl`: Base primary hue, saturation, lightness.
- `--theme-accent-hsl`: Complementary secondary hue.
- `--accent-primary`: `hsl(var(--theme-primary-hsl))`
- `--accent-glow`: `hsla(var(--theme-primary-hsl), 0.3)`
- `--accent-secondary`: `hsl(var(--theme-accent-hsl))`

### Team Mapping Catalog

| Team Code | Full Name | Primary HSL | Secondary HSL | Primary Color Hex |
|-----------|-----------|-------------|---------------|-------------------|
| **CSK** | Chennai Super Kings | `48, 100%, 53%` (Gold) | `210, 100%, 45%` (Blue) | `#FDB913` |
| **MI** | Mumbai Indians | `207, 100%, 43%` (Blue) | `45, 100%, 50%` (Gold) | `#004BA0` |
| **RCB** | Royal Challengers Bengaluru | `354, 84%, 55%` (Red) | `45, 100%, 50%` (Gold) | `#EC1C24` |
| **KKR** | Kolkata Knight Riders | `283, 63%, 34%` (Purple) | `45, 100%, 50%` (Gold) | `#3A225D` |
| **RR** | Rajasthan Royals | `330, 100%, 55%` (Pink) | `210, 100%, 45%` (Blue) | `#EA1B85` |
| **SRH** | Sunrisers Hyderabad | `20, 100%, 55%` (Orange) | `0, 0%, 10%` (Black) | `#FF822E` |
| **DC** | Delhi Capitals | `212, 100%, 45%` (Blue) | `354, 84%, 55%` (Red) | `#005CA5` |
| **PBKS** | Punjab Kings | `352, 85%, 48%` (Red) | `0, 0%, 80%` (Silver) | `#D71920` |
| **GT** | Gujarat Titans | `206, 68%, 23%` (Tealish Navy) | `45, 85%, 65%` (Gold) | `#1B254B` |
| **LSG** | Lucknow Super Giants | `185, 90%, 40%` (Cyan) | `350, 80%, 50%` (Red) | `#0C8D9C` |
| **DEFAULT** | Generic IPL | `45, 100%, 55%` (Gold) | `220, 25%, 25%` (Muted) | `#FFC107` |

---

## 2. Glassmorphic Layout & Premium Aesthetics

We replace standard dark elements with a deep glassmorphism design system to give the UI a premium, modern feel.

### Card Tokens
```css
.glass-card {
    background: hsla(var(--theme-primary-hsl), 0.05); /* Tint card background slightly with team primary */
    backdrop-filter: blur(20px) saturate(160%);
    -webkit-backdrop-filter: blur(20px) saturate(160%);
    border: 1px solid hsla(var(--theme-primary-hsl), 0.15);
    border-radius: 20px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4);
    transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}
```

### Interactive Hover Lift
When a user hovers over any analytics container:
- Translate -6px along the Y-axis.
- Scale up the border highlight color to 0.3 opacity.
- Cast a soft glow matching the team's primary accent color.

```css
.glass-card:hover {
    transform: translateY(-6px);
    border-color: hsla(var(--theme-primary-hsl), 0.4);
    box-shadow: 0 16px 40px 0 hsla(var(--theme-primary-hsl), 0.12),
                0 0 15px 0 hsla(var(--theme-primary-hsl), 0.2);
}
```

### Dynamic Background Gradient
The background features two primary glowing ambient spheres that slowly drift. The dominant color of the gradients will adapt to the active team theme HSL, keeping the app alive and cohesive.

---

## 3. Dynamic Chart.js Win Probability Gradients

We enhance the default line chart with smooth gradients representing each team:
- The fill color beneath each line uses a semi-transparent linear gradient fading to `transparent` at the bottom.
- When the batting team transitions, the line colors and gradient fills update dynamically in the Chart instance.

---

## 4. Live Events Micro-Animations

- **Boundary Ball (4/6):** Triggers a scale-up pop keyframe animation (`scale(1.2)`) and adds a high-intensity glow pulse.
- **Wicket Ball (W):** Triggers a red pulse animation with double expansion rings.
- **NLG Commentary Bubble:** Automatically flashes a soft primary-color left border outline whenever a new event triggers.
