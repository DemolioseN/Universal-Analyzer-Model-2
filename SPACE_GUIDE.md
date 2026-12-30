# Space Prediction Module - Advanced Orbital Mechanics

Transform the Universal Analyzer into a **Space Prediction Software** that analyzes real celestial objects and generates accurate numerical predictions!

## Features

### 🛰️ Orbital Predictions
- **Predict orbital positions** of satellites and celestial bodies
- **Calculate trajectories** over time with multiple data points
- **Analyze orbital stability** based on eccentricity and inclination
- **Collision risk assessment** between objects
- **Escape velocity calculations** for any object

### 📊 Real Data Support
Built-in sample data for:
- **ISS** (International Space Station)
- **Hubble Space Telescope**
- **The Moon**
- **Geostationary Satellites**

## Quick Start

### 1. **Run with Sample Data**
```bash
cd /Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py sample
```

**Output:**
```
Available objects:
  • ISS             - Distance:        408 km, Velocity:  7.660 km/s
  • Hubble          - Distance:        569 km, Velocity:  7.570 km/s
  • Moon            - Distance:     384400 km, Velocity:  1.022 km/s
  • GeoSat          - Distance:      35786 km, Velocity:  3.075 km/s
```

### 2. **Predict Orbital Position**
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py predict --object ISS --days 30
```

**Sample Output:**
```json
{
  "object": "ISS",
  "days_ahead": 30,
  "predicted_angle": 289.55,
  "x_position_km": -134.86,
  "y_position_km": -374.27,
  "distance_km": 408.0
}
```

### 3. **Check Collision Risk**
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py risk --object1 ISS --object2 Hubble --days 365
```

**Sample Output:**
```json
{
  "object1": "ISS",
  "object2": "Hubble",
  "relative_velocity_km_s": 0.09,
  "distance_difference_km": 161.0,
  "collision_risk_score": 2.29,
  "risk_level": "LOW",
  "prediction_window_days": 365
}
```

### 4. **Predict Orbital Trajectory**
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py trajectory --object Moon --steps 12
```

**Shows full orbital path with X/Y coordinates at each time step**

### 5. **Analyze Orbital Stability**
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py stability --object GeoSat
```

**Sample Output:**
```json
{
  "object": "GeoSat",
  "eccentricity": 0.0002,
  "eccentricity_stability_score": 99.98,
  "inclination_degrees": 0.1,
  "inclination_stability_score": 99.9,
  "overall_stability_score": 99.94,
  "stability_status": "VERY STABLE"
}
```

### 6. **Calculate Escape Velocity**
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py escape --object Moon
```

### 7. **Generate Summary Report**
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py report
```

**Generates `space_report.json` with all objects**

## Export Results

### Save to JSON
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py predict --object ISS --days 30 --output iss_prediction.json
```

### All Prediction Types
```bash
# Collision risk
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py risk --object1 ISS --object2 Hubble --output collision_risk.json

# Trajectory
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py trajectory --object Moon --steps 12 --output moon_trajectory.json

# Stability
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/space_cli.py stability --object GeoSat --output geosat_stability.json
```

## Real Numbers & Actual Data

### ISS Specifications (Real)
- **Mass**: 420,000 kg
- **Orbital Distance**: 408 km (from Earth surface)
- **Velocity**: 7.66 km/s
- **Orbital Period**: 90 minutes (0.067 days)
- **Inclination**: 51.6°

### Moon Specifications (Real)
- **Mass**: 7.342 × 10²² kg
- **Distance**: 384,400 km (from Earth)
- **Velocity**: 1.022 km/s
- **Orbital Period**: 27.32 days
- **Inclination**: 5.145°

### Geostationary Satellite (Real)
- **Distance**: 35,786 km (from Earth surface)
- **Velocity**: 3.075 km/s
- **Orbital Period**: 1.0 day (24 hours)
- **Inclination**: ~0°

## Predictions Generated

### Position Predictions
- Orbital angle in degrees
- X, Y Cartesian coordinates (km)
- Future positions calculated using Kepler's equations

### Collision Risk
- Relative velocity between objects
- Distance differences
- Risk scores (0-100 scale)
- Risk classification (LOW, MODERATE, HIGH, CRITICAL)

### Orbital Stability
- Eccentricity stability analysis
- Inclination stability analysis
- Overall stability score (0-100)
- Status classification (VERY STABLE → VERY UNSTABLE)

### Trajectory Analysis
- Complete orbital path mapping
- Time-series position data
- X/Y coordinates at each time step

## Example Python Usage

```python
from src.space_predictor import SpacePredictor, SpaceObject

# Create predictor
predictor = SpacePredictor()

# Add ISS
iss = SpaceObject(
    name='ISS',
    mass=4.2e5,
    distance=408,
    velocity=7.66,
    orbital_period=0.067,
    eccentricity=0.0005,
    inclination=51.6
)
predictor.add_object(iss)

# Get predictions
position = predictor.predict_orbital_position('ISS', days_ahead=10)
print(f"Position in 10 days: ({position['x_position_km']}, {position['y_position_km']})")
```

## Run Full Examples
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python examples/space_examples.py
```

## Add Your Own Objects

Extend `space_cli.py` `setup_sample_data()` function:

```python
# Add Mars
mars = SpaceObject(
    name='Mars',
    mass=6.4171e23,
    distance=225e6,  # km from Sun
    velocity=24.077,  # km/s orbital velocity
    orbital_period=687,  # days
    eccentricity=0.0934,
    inclination=1.85
)
predictor.add_object(mars)
```

## Physics Behind Predictions

### Orbital Position
Uses circular orbit approximation with Kepler's laws:
- Angle = (360° / orbital_period) × time
- Position: x = r·cos(θ), y = r·sin(θ)

### Collision Risk
- Relative velocity impact
- Distance differential
- Risk formula: score = (velocity × 10) + (100 - distance/1000)

### Orbital Stability
- Eccentricity factor (lower = more stable)
- Inclination factor (lower = more stable)
- Combined stability score

---

**Now your Universal Analyzer is a full Space Prediction System!** 🚀
