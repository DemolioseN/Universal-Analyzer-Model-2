"""
Example usage of the Space Predictor
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.space_predictor import SpacePredictor, SpaceObject


def example_orbital_prediction():
    """Example: Predict orbital positions"""
    print("="*80)
    print("EXAMPLE 1: ORBITAL POSITION PREDICTION")
    print("="*80 + "\n")
    
    predictor = SpacePredictor()
    
    # Add ISS
    iss = SpaceObject(
        name='ISS',
        mass=4.2e5,
        distance=408,  # km from Earth
        velocity=7.66,  # km/s
        orbital_period=0.067,  # 90 minutes
        eccentricity=0.0005,
        inclination=51.6
    )
    predictor.add_object(iss)
    
    # Predict position in 10 days
    result = predictor.predict_orbital_position('ISS', days_ahead=10)
    
    print(f"Object: {result['object']}")
    print(f"Days Ahead: {result['days_ahead']}")
    print(f"Predicted Angle: {result['predicted_angle']:.2f}°")
    print(f"X Position: {result['x_position_km']:.2f} km")
    print(f"Y Position: {result['y_position_km']:.2f} km")
    print(f"Distance: {result['distance_km']:.2f} km")


def example_collision_risk():
    """Example: Check collision risk between objects"""
    print("\n" + "="*80)
    print("EXAMPLE 2: COLLISION RISK ANALYSIS")
    print("="*80 + "\n")
    
    predictor = SpacePredictor()
    
    # Add two satellites
    iss = SpaceObject(
        name='ISS',
        mass=4.2e5,
        distance=408,
        velocity=7.66,
        orbital_period=0.067,
        eccentricity=0.0005,
        inclination=51.6
    )
    
    hubble = SpaceObject(
        name='Hubble',
        mass=1.1e4,
        distance=569,
        velocity=7.57,
        orbital_period=0.0639,
        eccentricity=0.0008,
        inclination=28.5
    )
    
    predictor.add_object(iss)
    predictor.add_object(hubble)
    
    # Check collision risk
    result = predictor.predict_collision_risk('ISS', 'Hubble', days_ahead=365)
    
    print(f"Objects: {result['object1']} vs {result['object2']}")
    print(f"Relative Velocity: {result['relative_velocity_km_s']:.3f} km/s")
    print(f"Distance Difference: {result['distance_difference_km']:.2f} km")
    print(f"Collision Risk Score: {result['collision_risk_score']:.2f}/100")
    print(f"Risk Level: {result['risk_level']}")


def example_trajectory():
    """Example: Calculate orbital trajectory"""
    print("\n" + "="*80)
    print("EXAMPLE 3: ORBITAL TRAJECTORY")
    print("="*80 + "\n")
    
    predictor = SpacePredictor()
    
    # Add Moon
    moon = SpaceObject(
        name='Moon',
        mass=7.342e22,
        distance=384400,
        velocity=1.022,
        orbital_period=27.32,
        eccentricity=0.0549,
        inclination=5.145
    )
    predictor.add_object(moon)
    
    # Get trajectory
    result = predictor.predict_trajectory('Moon', time_steps=5)
    
    print(f"Object: {result['object']}")
    print(f"Orbital Period: {result['orbital_period_days']:.2f} days\n")
    print("Trajectory points:")
    print(f"{'Step':<6} {'Days':<12} {'X (km)':<15} {'Y (km)':<15}")
    print("-" * 50)
    
    for point in result['trajectory']:
        print(f"{point['step']:<6} {point['days']:<12} {point['x_km']:<15} {point['y_km']:<15}")


def example_stability():
    """Example: Analyze orbital stability"""
    print("\n" + "="*80)
    print("EXAMPLE 4: ORBITAL STABILITY ANALYSIS")
    print("="*80 + "\n")
    
    predictor = SpacePredictor()
    
    # Add GeoSat (Geostationary)
    geo_sat = SpaceObject(
        name='GeoSat',
        mass=2e3,
        distance=35786,
        velocity=3.075,
        orbital_period=1.0,
        eccentricity=0.0002,
        inclination=0.1
    )
    predictor.add_object(geo_sat)
    
    # Analyze stability
    result = predictor.analyze_orbital_stability('GeoSat')
    
    print(f"Object: {result['object']}")
    print(f"Eccentricity: {result['eccentricity']:.6f}")
    print(f"Eccentricity Stability: {result['eccentricity_stability_score']:.2f}/100")
    print(f"Inclination: {result['inclination_degrees']:.2f}°")
    print(f"Inclination Stability: {result['inclination_stability_score']:.2f}/100")
    print(f"Overall Stability Score: {result['overall_stability_score']:.2f}/100")
    print(f"Status: {result['stability_status']}")


if __name__ == '__main__':
    example_orbital_prediction()
    example_collision_risk()
    example_trajectory()
    example_stability()
    
    print("\n" + "="*80)
    print("Examples completed!")
    print("="*80)
