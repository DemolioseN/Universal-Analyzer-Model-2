"""
Examples using the extended celestial database
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.celestial_database import CelestialDatabase
from src.space_predictor import SpacePredictor, SpaceObject


def example_database_overview():
    """Show database overview"""
    print("="*100)
    print("EXAMPLE 1: CELESTIAL DATABASE OVERVIEW")
    print("="*100 + "\n")
    
    all_bodies = CelestialDatabase.get_all_bodies()
    print(f"Total Celestial Bodies: {len(all_bodies)}\n")
    
    print("Breakdown by type:")
    for body_type in ['planet', 'moon', 'asteroid', 'comet', 'space_station']:
        count = len(CelestialDatabase.get_bodies_by_type(body_type))
        print(f"  • {body_type.replace('_', ' ').title():<20}: {count}")


def example_moons_of_jupiter():
    """Show Jupiter's moons"""
    print("\n" + "="*100)
    print("EXAMPLE 2: JUPITER'S MOON SYSTEM")
    print("="*100 + "\n")
    
    moons = CelestialDatabase.get_bodies_orbiting('Jupiter')
    print(f"Jupiter has {len(moons)} major moons:\n")
    
    print(f"{'Moon':<20} {'Diameter (km)':<20} {'Orbital Distance (km)':<25} {'Orbital Period (days)':<25}")
    print("-" * 90)
    
    for name, moon in sorted(moons.items(), key=lambda x: x[1].orbital_distance_km):
        diameter = moon.radius_km * 2
        print(f"{name:<20} {diameter:<20.1f} {moon.orbital_distance_km:<25.0f} {moon.orbital_period_days:<25.3f}")


def example_compare_planets():
    """Compare planetary characteristics"""
    print("\n" + "="*100)
    print("EXAMPLE 3: PLANETARY COMPARISON")
    print("="*100 + "\n")
    
    planets = CelestialDatabase.get_bodies_by_type('planet')
    
    print(f"{'Planet':<12} {'Diameter (km)':<18} {'Mass (kg)':<20} {'Orbital Period':<20} {'Velocity (km/s)':<18}")
    print("-" * 90)
    
    for name, planet in sorted(planets.items(), key=lambda x: x[1].orbital_distance_km):
        diameter = planet.radius_km * 2
        print(f"{name:<12} {diameter:<18.0f} {planet.mass_kg:<20.3e} {planet.orbital_period_days:<20.2f} {planet.orbital_velocity_kmps:<18.3f}")


def example_asteroid_belt():
    """Show asteroid belt objects"""
    print("\n" + "="*100)
    print("EXAMPLE 4: ASTEROID BELT & DWARF PLANETS")
    print("="*100 + "\n")
    
    asteroids = CelestialDatabase.get_bodies_by_type('asteroid')
    
    print(f"Found {len(asteroids)} major asteroids/dwarf planets:\n")
    
    for name, asteroid in sorted(asteroids.items()):
        print(f"{name}")
        print(f"  Distance: {asteroid.orbital_distance_km/1e6:.2f} million km")
        print(f"  Period: {asteroid.orbital_period_days:.1f} days ({asteroid.orbital_period_days/365.25:.2f} years)")
        print(f"  Eccentricity: {asteroid.eccentricity:.4f}")
        print(f"  Discovery: {asteroid.discovery_year}")
        print()


def example_search_body():
    """Search for specific bodies"""
    print("="*100)
    print("EXAMPLE 5: SEARCH SPECIFIC BODIES")
    print("="*100 + "\n")
    
    bodies_to_search = ['Titan', 'Bennu', 'Triton', 'ISS']
    
    for body_name in bodies_to_search:
        body = CelestialDatabase.search_body(body_name)


def example_predict_positions():
    """Predict positions of various bodies"""
    print("="*100)
    print("EXAMPLE 6: PREDICT ORBITAL POSITIONS")
    print("="*100 + "\n")
    
    # Predict Mars position in 100 days
    mars_data = CelestialDatabase.get_all_bodies()['Mars']
    mars_obj = SpaceObject(
        name='Mars',
        mass=mars_data.mass_kg,
        distance=mars_data.orbital_distance_km,
        velocity=mars_data.orbital_velocity_kmps,
        orbital_period=mars_data.orbital_period_days,
        eccentricity=mars_data.eccentricity,
        inclination=mars_data.inclination_degrees
    )
    
    predictor = SpacePredictor()
    predictor.add_object(mars_obj)
    
    print("Mars Position Predictions:\n")
    for days in [0, 50, 100, 150, 200]:
        result = predictor.predict_orbital_position('Mars', days)
        print(f"Day {days:>3}: X={result['x_position_km']:>12,.0f} km, Y={result['y_position_km']:>12,.0f} km")


def example_orbital_systems():
    """Show different orbital systems"""
    print("\n" + "="*100)
    print("EXAMPLE 7: ORBITAL SYSTEMS COMPARISON")
    print("="*100 + "\n")
    
    systems = ['Earth', 'Mars', 'Jupiter', 'Saturn', 'Neptune']
    
    for parent in systems:
        children = CelestialDatabase.get_bodies_orbiting(parent)
        if children:
            print(f"\n{parent} System ({len(children)} bodies):")
            for name, body in sorted(children.items(), key=lambda x: x[1].orbital_distance_km):
                print(f"  • {name:<20} - {body.orbital_distance_km:>12.0f} km away")


if __name__ == '__main__':
    example_database_overview()
    example_moons_of_jupiter()
    example_compare_planets()
    example_asteroid_belt()
    example_search_body()
    example_predict_positions()
    example_orbital_systems()
    
    print("\n" + "="*100)
    print("Extended database examples completed!")
    print("="*100)
