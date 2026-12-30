# Advanced Space Visualization Guide

## 📊 Overview

The Advanced Space Visualization system provides **real-time zoom capabilities, live coordinates, precise speed calculations, and acceleration predictions** for celestial bodies in our solar system.

## 🚀 Key Features

### 1. **Interactive Zoom Controls** (0.1x - 10x)
- Slider-based zoom adjustment
- Real-time responsiveness
- Grid overlay scales with zoom level
- Perfect for detailed inspection or wide system view

### 2. **Live Coordinates Display**
- **Pixel Coordinates**: Current X, Y position on screen
- **Cartesian Position**: Actual X, Y, Z coordinates in kilometers
- **Distance from Center**: Precise distance in kilometers
- Updates in real-time as animation plays

### 3. **Speed Calculations & Predictions**
- **Current Speed**: Real orbital velocity in km/s
- **Speed Change**: Predicts if speed will increase/decrease
- **Acceleration**: Gravitational acceleration magnitude
- **Trend Analysis**: Shows if body is accelerating or decelerating
- **Position Type**: Indicates perihelion (closest) or aphelion (farthest)

### 4. **Acceleration Predictions**
- Calculate acceleration at current position
- Predict acceleration change over time period
- Based on gravitational physics (GM/r²)
- Helps identify orbital dynamics

## 🎮 How to Use

### Basic Controls

```bash
# Generate the visualization
python src/advanced_cli.py generate

# Open in browser
open advanced_visualization.html
```

### Browser Interface

**Left Sidebar:**
- **Zoom Slider**: Adjust view magnification (0.1x - 10x)
- **Time Speed Slider**: Control animation speed (0.1x - 5x)
- **Play/Pause Button**: Start/stop animation
- **Reset Button**: Return to default view
- **Coordinates Toggle**: Show/hide coordinate overlays
- **Body List**: Quick reference for all bodies

**Canvas:**
- **Grid Lines**: Reference grid (green lines)
- **Sun**: Yellow dot at center
- **Orbits**: Faint colored paths showing orbital paths
- **Bodies**: Colored dots representing planets
- **Labels**: Name and speed display
- **Coordinates**: X,Y position and speed in km/s

**Status Bar (Bottom):**
- Current simulation time (days)
- Zoom level applied
- Mouse cursor coordinates
- FPS (frames per second)

## 📐 CLI Commands

### 1. Generate Visualization
```bash
python src/advanced_cli.py generate --output advanced_visualization.html --bodies Mercury Venus Earth Mars Jupiter Saturn
```

### 2. Speed Analysis
Predict speed changes over a time period:
```bash
python src/advanced_cli.py speed-analysis --name Earth --hours 24 --output earth_speed_24h.json
```

**Output Includes:**
- Current and future speed
- Speed change in km/s and percentage
- Acceleration change
- Position type (perihelion/aphelion)
- Trend (ACCELERATING/DECELERATING)

### 3. Get Coordinates
Get real-time position and velocity data:
```bash
python src/advanced_cli.py coordinates --name Mercury --time 0 --output mercury_coords.json
```

**Returns:**
- X, Y, Z Cartesian coordinates (km)
- Distance from center (km)
- Velocity components (km/s)
- Speed (km/s)
- Acceleration components (m/s²)
- Acceleration magnitude (m/s²)

### 4. Acceleration Analysis
Analyze how acceleration changes:
```bash
python src/advanced_cli.py acceleration --name Jupiter --time 0 --hours 1 --output jupiter_accel.json
```

**Shows:**
- Current acceleration magnitude
- Future acceleration magnitude
- Change in acceleration
- Percentage change

### 5. Export Speed Data
Export complete speed profile over time:
```bash
python src/advanced_cli.py export-speed --name Earth --days 365 --samples 100 --output earth_speed_profile.json
```

### 6. Compare Multiple Bodies
Compare speeds of multiple planets:
```bash
python src/advanced_cli.py compare-speeds --bodies Mercury Venus Earth Mars Jupiter --time 0 --output comparison.json
```

### 7. Get Complete Frame Data
Export all calculations for a specific time:
```bash
python src/advanced_cli.py frame-data --time 100 --output frame_100_days.json
```

## 📊 Example Outputs

### Speed Analysis (Earth, 24 hours ahead)
```
Current Speed: 30.2847 km/s
Future Speed: 30.2840 km/s
Δ Speed: -0.0007 km/s
Trend: DECELERATING 🌙
Position: Perihelion (closest)
Distance: 147,101,680 km

Current Acceleration: 6134.59 m/s²
Future Acceleration: 6134.59 m/s²
Δ Acceleration: -0.0019 m/s²
```

### Coordinate Display (Mercury at Day 0)
```
POSITION:
  X: 45,995,760.00 km
  Y: 0.00 km
  Z: 0.00 km
  Distance: 45,995,760.00 km

VELOCITY:
  Vx: 0.0000 km/s
  Vy: 58.9764 km/s
  Vz: 0.0000 km/s
  Speed: 58.9764 km/s

ACCELERATION:
  Ax: -62,745.90 m/s²
  Magnitude: 62,745.90 m/s²
```

## 🔬 Physics Formulas Used

### 1. **Kepler's Laws**
- Mean Motion: `n = 2π / Period`
- Kepler's Equation: `M = E - e*sin(E)` (solved iteratively)
- True Anomaly: `ν = 2*atan2(√(1+e)*sin(E/2), √(1-e)*cos(E/2))`

### 2. **Orbital Position**
- Radius: `r = a(1 - e²) / (1 + e*cos(ν))`
- Cartesian:
  - `x = r*cos(ν)`
  - `y = r*sin(ν)*cos(i)`
  - `z = r*sin(ν)*sin(i)`

### 3. **Orbital Velocity (Vis-Viva Equation)**
```
v = √(GM * (2/r - 1/a))
```
Where:
- G = 6.674×10⁻¹¹ m³/(kg·s²)
- M = 1.989×10³⁰ kg (Sun's mass)
- r = Current orbital radius
- a = Semi-major axis

### 4. **Gravitational Acceleration**
```
a = GM / r²
```

### 5. **Speed Prediction**
- Calculate speed at time t
- Calculate speed at time t + Δt
- Δspeed = speed(t + Δt) - speed(t)
- Trend: positive → accelerating, negative → decelerating

## 📈 Real Data

All calculations use real NASA/JPL orbital data:

| Body | Orbital Distance | Orbital Period | Mean Velocity | Eccentricity |
|------|------------------|-----------------|---------------|--------------|
| Mercury | 57.9M km | 87.97 days | 47.36 km/s | 0.2056 |
| Venus | 108.2M km | 224.7 days | 35.02 km/s | 0.0068 |
| Earth | 149.6M km | 365.25 days | 29.78 km/s | 0.0167 |
| Mars | 227.9M km | 686.97 days | 24.07 km/s | 0.0934 |
| Jupiter | 778.5M km | 4333 days | 13.07 km/s | 0.0489 |
| Saturn | 1434M km | 10759 days | 9.68 km/s | 0.0565 |

## 💡 Tips & Tricks

### 1. **Understanding Speed Changes**
- Bodies move **faster** at perihelion (closest to Sun)
- Bodies move **slower** at aphelion (farthest from Sun)
- Speed change percentage shows how orbital position affects velocity

### 2. **Acceleration Insights**
- Acceleration is **always toward the Sun**
- Higher acceleration = closer to Sun
- Mercury has highest acceleration (~62,746 m/s²)
- Jupiter has lowest acceleration (~24.6 m/s²)

### 3. **Zoom for Inspection**
- Start at 1x zoom for full system view
- Zoom in 2-3x to see orbital details
- Zoom in 5x+ to see coordinate grid clearly
- Zoom out 0.5x to see wide view

### 4. **Time Control**
- Set time speed to 0.1x for slow-motion analysis
- Set to 5x for quick seasonal changes
- Pause (0x) to lock on specific moment

### 5. **Comparing Orbital Characteristics**
```bash
# Get data for all inner planets
python src/advanced_cli.py compare-speeds --bodies Mercury Venus Earth Mars

# Export speeds over one year
python src/advanced_cli.py export-speed --name Earth --days 365 --samples 365

# Analyze specific moment
python src/advanced_cli.py frame-data --time 182.625 --output earth_solstice.json
```

## 🔍 Interpreting Results

### Speed Analysis Output
- **Positive Δ Speed**: Body is accelerating (moving toward perihelion)
- **Negative Δ Speed**: Body is decelerating (moving toward aphelion)
- **Near Zero**: Body near circular part of orbit

### Acceleration Output
- **All acceleration points toward Sun**: Gravity only central force
- **Larger magnitude**: Closer to Sun, stronger gravity
- **Smaller magnitude**: Farther from Sun, weaker gravity

### Position Type
- **Perihelion**: At closest approach (highest speed)
- **Aphelion**: At farthest point (lowest speed)
- **Average distance**: Between perihelion and aphelion

## 📝 JSON Output Format

### Frame Data Example
```json
{
  "timestamp": 100.5,
  "bodies": [
    {
      "name": "Earth",
      "position": {
        "x_km": 147101680.0,
        "y_km": 0.0,
        "z_km": 0.0,
        "distance_from_center_km": 147101680.0
      },
      "velocity": {
        "x_kms": 0.0,
        "y_kms": 30.2847,
        "z_kms": 0.0,
        "speed_kms": 30.2847
      },
      "acceleration": {
        "x_ms2": -6134.59,
        "y_ms2": 0.0,
        "z_ms2": 0.0,
        "magnitude_ms2": 6134.59
      },
      "speed_prediction": {
        "current_speed_kms": 30.2847,
        "future_speed_kms": 30.2840,
        "speed_change_kms": -0.0007,
        "speed_change_percent": -0.002,
        "trend": "DECELERATING"
      }
    }
  ]
}
```

## 🚀 Advanced Usage

### Time-Series Analysis
```bash
# Export speeds at multiple time points
for day in 0 91 182 273 364; do
  python src/advanced_cli.py coordinates --name Earth --time $day \
    --output earth_day_$day.json
done
```

### Orbital Comparisons
```bash
# Find speed at Earth's perihelion
python src/advanced_cli.py coordinates --name Earth --time 2 \
  --output earth_perihelion.json

# Find speed at Earth's aphelion
python src/advanced_cli.py coordinates --name Earth --time 185 \
  --output earth_aphelion.json
```

### Extended Analysis
```bash
# Generate complete year of data
python src/advanced_cli.py export-speed --name Mercury --days 365 \
  --samples 1000 --output mercury_complete_year.json

# Analyze acceleration over lunar month
python src/advanced_cli.py export-speed --name Moon --days 27.32 \
  --samples 273 --output moon_month.json
```

## ⚠️ Important Notes

1. **Simplified Model**: Uses Kepler's laws, assumes 2-body system (Sun + planet)
2. **No Perturbations**: Doesn't include gravitational effects of other planets
3. **Circular Projections**: Z-coordinates shown but visualization is 2D
4. **Relative Scale**: Not to exact scale (orbital paths exaggerated for visibility)
5. **NASA Data**: All orbital parameters from official NASA/JPL sources

## 🎯 Summary

This advanced visualization system provides:
- ✅ Real-time interactive zoom (0.1x - 10x)
- ✅ Live coordinate displays on canvas
- ✅ Precise speed calculations in km/s
- ✅ Acceleration predictions and analysis
- ✅ Real NASA/JPL orbital data
- ✅ Physics-based calculations using Kepler's laws
- ✅ Export capabilities for all calculated data
- ✅ CLI interface for batch processing
- ✅ Beautiful interactive HTML interface

**Open `advanced_visualization.html` in your browser to start exploring!**
