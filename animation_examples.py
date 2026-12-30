"""
Example animations demonstrating space visualization
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.space_animator import SpaceAnimator, CelestialBody


def example_earth_moon_animation():
    """Example: Animate Earth-Moon system"""
    print("="*80)
    print("EXAMPLE 1: EARTH-MOON ANIMATION")
    print("="*80 + "\n")
    
    animator = SpaceAnimator()
    
    # Add Earth
    earth = CelestialBody(
        name='Earth',
        parent='Sun',
        mass=5.972e24,
        radius=6371,
        orbital_distance=149.6e6,
        orbital_velocity=29.78,
        orbital_period=365.25,
        eccentricity=0.0167,
        inclination=0.0,
        rotation_period=24,
        color='#4a90e2'
    )
    
    # Add Moon
    moon = CelestialBody(
        name='Moon',
        parent='Earth',
        mass=7.342e22,
        radius=1737.4,
        orbital_distance=384400,
        orbital_velocity=1.022,
        orbital_period=27.32,
        eccentricity=0.0549,
        inclination=5.145,
        rotation_period=655.7,
        color='#cccccc'
    )
    
    animator.add_body(earth)
    animator.add_body(moon)
    
    print("Lunar orbital positions during 27.32 day cycle:\n")
    print(f"{'Day':<8} {'Moon X (km)':<15} {'Moon Y (km)':<15} {'Distance (km)':<15}")
    print("-" * 55)
    
    for day in [0, 6.83, 13.66, 20.49, 27.32]:
        x, y, z = animator.calculate_position('Moon', day)
        dist = (x**2 + y**2)**0.5
        print(f"{day:<8.2f} {x:<15.0f} {y:<15.0f} {dist:<15.0f}")


def example_solar_system_animation():
    """Example: Animate solar system"""
    print("\n" + "="*80)
    print("EXAMPLE 2: SOLAR SYSTEM ANIMATION")
    print("="*80 + "\n")
    
    animator = SpaceAnimator()
    
    # Add inner planets
    planets = [
        CelestialBody('Mercury', 'Sun', 3.3011e23, 2439.7, 57.9e6, 47.36, 87.97, 0.2056, 7.005, 1407.6, '#8c7853'),
        CelestialBody('Venus', 'Sun', 4.8675e24, 6051.8, 108.2e6, 35.02, 224.7, 0.0067, 3.395, -5832.5, '#ffc649'),
        CelestialBody('Earth', 'Sun', 5.972e24, 6371, 149.6e6, 29.78, 365.25, 0.0167, 0.0, 24, '#4a90e2'),
        CelestialBody('Mars', 'Sun', 6.4171e23, 3389.5, 227.9e6, 24.07, 686.97, 0.0935, 1.851, 24.6, '#e27b58'),
    ]
    
    for planet in planets:
        animator.add_body(planet)
    
    print("Solar System Animation Data (Day 0):\n")
    print(f"{'Planet':<10} {'Distance (km)':<20} {'X Position (km)':<20} {'Y Position (km)':<20}")
    print("-" * 70)
    
    for planet_name in animator.bodies:
        x, y, z = animator.calculate_position(planet_name, 0)
        body = animator.bodies[planet_name]
        print(f"{planet_name:<10} {body.orbital_distance:<20.0f} {x:<20.0f} {y:<20.0f}")
    
    # Show orbital paths
    print("\n\nGenerating animation frames...")
    frames = animator.generate_animation(duration_days=365, frames_count=12)
    print(f"✓ Generated {len(frames)} frames")
    
    # Export
    animator.export_animation('solar_system_animation.json', duration_days=365, frames_count=60)
    print("✓ Exported to solar_system_animation.json")


def example_ascii_visualization():
    """Example: ASCII terminal visualization"""
    print("\n" + "="*80)
    print("EXAMPLE 3: ASCII TERMINAL VISUALIZATION")
    print("="*80 + "\n")
    
    animator = SpaceAnimator()
    
    # Simple Earth-Moon
    earth = CelestialBody('Earth', 'Sun', 5.972e24, 6371, 149.6e6, 29.78, 365.25, 0.0167, 0.0, 24, '#4a90e2')
    moon = CelestialBody('Moon', 'Earth', 7.342e22, 1737.4, 384400, 1.022, 27.32, 0.0549, 5.145, 655.7, '#cccccc')
    
    animator.add_body(earth)
    animator.add_body(moon)
    
    print("ASCII Visualization at Day 13 (Half lunar cycle):\n")
    ascii_art = animator.generate_2d_ascii_frame(13.66, width=100, height=30, scale=1e7)
    print(ascii_art)


def example_relative_distances():
    """Example: Calculate relative distances"""
    print("\n" + "="*80)
    print("EXAMPLE 4: RELATIVE DISTANCES BETWEEN PLANETS")
    print("="*80 + "\n")
    
    animator = SpaceAnimator()
    
    planets = [
        CelestialBody('Mercury', 'Sun', 3.3011e23, 2439.7, 57.9e6, 47.36, 87.97, 0.2056, 7.005, 1407.6, '#8c7853'),
        CelestialBody('Venus', 'Sun', 4.8675e24, 6051.8, 108.2e6, 35.02, 224.7, 0.0067, 3.395, -5832.5, '#ffc649'),
        CelestialBody('Earth', 'Sun', 5.972e24, 6371, 149.6e6, 29.78, 365.25, 0.0167, 0.0, 24, '#4a90e2'),
    ]
    
    for planet in planets:
        animator.add_body(planet)
    
    distances = animator.calculate_relative_distances(0)
    
    print(f"{'From':<12} {'To':<12} {'Distance (km)':<20}")
    print("-" * 45)
    
    for body1, dists in sorted(distances.items()):
        for body2, dist in sorted(dists.items(), key=lambda x: x[1]):
            print(f"{body1:<12} {body2:<12} {dist:<20,.0f}")


if __name__ == '__main__':
    example_earth_moon_animation()
    example_solar_system_animation()
    example_ascii_visualization()
    example_relative_distances()
    
    print("\n" + "="*80)
    print("Animation examples completed!")
    print("="*80)
