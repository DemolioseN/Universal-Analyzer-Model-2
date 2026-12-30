# Extended Celestial Database Guide

Your space prediction software now includes a **comprehensive catalog of 26 celestial bodies** with real NASA/JPL data!

## 📚 Database Contents

### ✨ Complete Catalog

**26 Celestial Bodies:**
- 🪨 **8 Planets** (Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune)
- 🌙 **10 Moons** (Moon, Phobos, Deimos, Io, Europa, Ganymede, Callisto, Titan, Enceladus, Triton)
- ⭐ **4 Asteroids** (Ceres, Vesta, Pallas, Bennu)
- ☄️ **2 Comets** (Halley, Hale-Bopp)
- 🛰️ **2 Space Stations** (ISS, Hubble)

---

## 🚀 Quick Start Commands

### List All Bodies
```bash
cd /Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py list
```

**Output:**
```
NAME                 TYPE            PARENT          DISTANCE (km)        PERIOD (days)
================================================================================
Bennu                asteroid        Sun             168400000            436.65
Callisto             moon            Jupiter         1882600              16.69
Ceres                asteroid        Sun             413900000            1686.00
... (26 total)
```

### Show Statistics
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py stats
```

**Shows:**
- Count by type (Planets, Moons, Asteroids, Comets, Space Stations)
- Count by parent body
- Largest bodies by radius
- Fastest orbiters by velocity
- Most elliptical orbits

### Search for a Body
```bash
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py search --name Titan
```

**Displays complete information:**
- Type, Parent, Mass, Radius
- Orbital Distance, Velocity, Period
- Eccentricity, Inclination, Rotation
- Discovery Year, Description

### Get All Bodies of a Type
```bash
# All moons
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py bodies --type moon

# All asteroids
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py bodies --type asteroid

# All comets
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py bodies --type comet

# All space stations
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py bodies --type planet
```

### Show Orbital System
```bash
# Jupiter's moons
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py orbiting --parent Jupiter

# Earth's satellites
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py orbiting --parent Earth

# Mars' moons
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py orbiting --parent Mars
```

### Predict Orbital Position
```bash
# Predict Titan's position 30 days ahead
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py predict --name Titan --days 30

# Save to file
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py predict --name Io --days 100 --output io_prediction.json
```

### Compare Two Bodies
```bash
# Compare Earth and Mars orbits over 1 year
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py compare --body1 Earth --body2 Mars --days 365

# Compare Moon and Titan
/Users/demoliosenash/Documents/DemolioseNash:Universal-AnalyzerV1/.venv/bin/python src/extended_cli.py compare --body1 Moon --body2 Titan
```

---

## 📊 Real Data Examples

### Solar System Planets
| Planet | Distance (M km) | Period (days) | Velocity (km/s) | Diameter (km) |
|--------|-----------------|---------------|-----------------|---------------|
| Mercury | 57.9 | 87.97 | 47.36 | 4,879 |
| Venus | 108.2 | 224.7 | 35.02 | 12,104 |
| Earth | 149.6 | 365.25 | 29.78 | 12,742 |
| Mars | 227.9 | 686.97 | 24.07 | 6,779 |
| Jupiter | 778.5 | 4,333 | 13.07 | 139,822 |
| Saturn | 1,434 | 10,759 | 9.68 | 116,464 |
| Uranus | 2,871 | 30,689 | 6.81 | 50,724 |
| Neptune | 4,495 | 60,182 | 5.43 | 49,244 |

### Jupiter's Moons
| Moon | Distance (km) | Period (days) | Diameter (km) | Type |
|------|---------------|---------------|---------------|------|
| Io | 421,700 | 1.769 | 3,643 | Volcanically active |
| Europa | 671,100 | 3.551 | 3,122 | Icy with ocean |
| Ganymede | 1,070,400 | 7.154 | 5,268 | Largest moon |
| Callisto | 1,882,600 | 16.689 | 4,821 | Heavily cratered |

### Saturn's Major Moons
| Moon | Distance (km) | Period (days) | Diameter (km) | Notable |
|------|---------------|---------------|---------------|---------|
| Enceladus | 237,948 | 1.370 | 504 | Water geysers |
| Titan | 1,222,870 | 15.945 | 5,150 | Thick atmosphere |

### Asteroids
| Asteroid | Distance (M km) | Period (days) | Discovery | Type |
|----------|-----------------|---------------|-----------|------|
| Bennu | 168.4 | 436.65 | 1999 | Near-Earth |
| Vesta | 383.1 | 1,325 | 1807 | Brightest |
| Ceres | 413.9 | 1,686 | 1801 | Dwarf planet |
| Pallas | 414.8 | 1,688 | 1802 | 2nd largest |

### Famous Comets
| Comet | Period (years) | Eccentricity | Inclination | Last Seen |
|-------|----------------|--------------|-------------|-----------|
| Halley | 75.3 | 0.9671 | 162.26° | 1986 |
| Hale-Bopp | 2,533 | 0.9951 | 89.43° | 1997 |

---

## 💻 Python API Usage

### Get All Bodies
```python
from src.celestial_database import CelestialDatabase

all_bodies = CelestialDatabase.get_all_bodies()
print(f"Total: {len(all_bodies)} bodies")
```

### Get Bodies by Type
```python
planets = CelestialDatabase.get_bodies_by_type('planet')
moons = CelestialDatabase.get_bodies_by_type('moon')
asteroids = CelestialDatabase.get_bodies_by_type('asteroid')
```

### Get Bodies Orbiting a Parent
```python
jupiter_moons = CelestialDatabase.get_bodies_orbiting('Jupiter')
earth_orbit = CelestialDatabase.get_bodies_orbiting('Earth')
sun_orbit = CelestialDatabase.get_bodies_orbiting('Sun')
```

### Search for a Body
```python
titan = CelestialDatabase.search_body('Titan')
print(titan.description)  # "Thick atmosphere, methane lakes"
```

### Make Predictions
```python
from src.space_predictor import SpacePredictor, SpaceObject

# Get body data
body_data = CelestialDatabase.get_all_bodies()['Mars']

# Create SpaceObject
mars_obj = SpaceObject(
    name='Mars',
    mass=body_data.mass_kg,
    distance=body_data.orbital_distance_km,
    velocity=body_data.orbital_velocity_kmps,
    orbital_period=body_data.orbital_period_days,
    eccentricity=body_data.eccentricity,
    inclination=body_data.inclination_degrees
)

# Predict position
predictor = SpacePredictor()
predictor.add_object(mars_obj)
result = predictor.predict_orbital_position('Mars', days_ahead=100)
```

---

## 🎯 Example Workflows

### Workflow 1: Study Jupiter System
```bash
# 1. View Jupiter's moons
python src/extended_cli.py orbiting --parent Jupiter

# 2. Get details on Io
python src/extended_cli.py search --name Io

# 3. Predict Io's position in 50 days
python src/extended_cli.py predict --name Io --days 50
```

### Workflow 2: Asteroid Tracking
```bash
# 1. List all asteroids
python src/extended_cli.py bodies --type asteroid

# 2. Search for Bennu details
python src/extended_cli.py search --name Bennu

# 3. Predict Bennu's position 200 days ahead
python src/extended_cli.py predict --name Bennu --days 200 --output bennu_track.json
```

### Workflow 3: Comet Analysis
```bash
# 1. See all comets
python src/extended_cli.py bodies --type comet

# 2. Study Halley comet
python src/extended_cli.py search --name Halley

# 3. Compare Halley and Hale-Bopp
python src/extended_cli.py compare --body1 Halley --body2 Hale-Bopp
```

### Workflow 4: Planetary Comparison
```bash
# 1. View all planets
python src/extended_cli.py bodies --type planet

# 2. Compare inner planets
python src/extended_cli.py compare --body1 Mercury --body2 Venus --days 365

# 3. Compare outer planets
python src/extended_cli.py compare --body1 Jupiter --body2 Saturn --days 11859
```

---

## 📈 Advanced Features

### Generate Predictions for All Bodies
```bash
# Create a loop script
for body in Earth Mars Jupiter Saturn Moon Io Titan; do
    python src/extended_cli.py predict --name $body --days 30 --output ${body}_30days.json
done
```

### Export System Data
```bash
# Save Jupiter system to JSON
python src/extended_cli.py orbiting --parent Jupiter > jupiter_system.txt

# Multiple saves
for parent in Earth Mars Jupiter Saturn; do
    python src/extended_cli.py orbiting --parent $parent --output ${parent}_system.json
done
```

---

## 📋 Available Bodies Reference

### All 26 Bodies in Database:

**Planets (8):**
Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune

**Moons (10):**
Moon, Phobos, Deimos, Io, Europa, Ganymede, Callisto, Titan, Enceladus, Triton

**Asteroids (4):**
Ceres, Vesta, Pallas, Bennu

**Comets (2):**
Halley, Hale-Bopp

**Space Stations (2):**
ISS, Hubble

---

## 🔍 Quick Reference

| Command | Purpose |
|---------|---------|
| `list` | Show all 26 bodies |
| `search --name X` | Get details on body X |
| `bodies --type moon` | Show all moons |
| `orbiting --parent X` | Show all bodies orbiting X |
| `predict --name X --days N` | Predict position N days ahead |
| `compare --body1 X --body2 Y` | Compare two bodies |
| `stats` | Show database statistics |

---

## 📚 Run Examples
```bash
python examples/extended_examples.py
```

Shows 7 comprehensive examples of database usage!

---

**Your space prediction software now tracks 26 real celestial bodies with actual NASA/JPL data!** 🚀🌍🌙✨
