"""
Extended Celestial Database - Comprehensive catalog of space objects
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class CelestialBodyData:
    """Complete celestial body specification"""
    name: str
    body_type: str  # 'planet', 'moon', 'asteroid', 'comet', 'star'
    parent: str  # What it orbits
    mass_kg: float
    radius_km: float
    orbital_distance_km: float
    orbital_velocity_kmps: float
    orbital_period_days: float
    eccentricity: float
    inclination_degrees: float
    rotation_period_hours: float
    color: str
    discovery_year: int
    description: str


class CelestialDatabase:
    """Database of celestial bodies with real NASA/JPL data"""
    
    PLANETS = {
        'Mercury': CelestialBodyData(
            name='Mercury',
            body_type='planet',
            parent='Sun',
            mass_kg=3.3011e23,
            radius_km=2439.7,
            orbital_distance_km=57.9e6,
            orbital_velocity_kmps=47.36,
            orbital_period_days=87.97,
            eccentricity=0.2056,
            inclination_degrees=7.005,
            rotation_period_hours=1407.6,
            color='#8c7853',
            discovery_year=-1000,
            description='Smallest planet, closest to Sun'
        ),
        'Venus': CelestialBodyData(
            name='Venus',
            body_type='planet',
            parent='Sun',
            mass_kg=4.8675e24,
            radius_km=6051.8,
            orbital_distance_km=108.2e6,
            orbital_velocity_kmps=35.02,
            orbital_period_days=224.7,
            eccentricity=0.0067,
            inclination_degrees=3.395,
            rotation_period_hours=-5832.5,
            color='#ffc649',
            discovery_year=-1000,
            description='Hottest planet, retrograde rotation'
        ),
        'Earth': CelestialBodyData(
            name='Earth',
            body_type='planet',
            parent='Sun',
            mass_kg=5.972e24,
            radius_km=6371,
            orbital_distance_km=149.6e6,
            orbital_velocity_kmps=29.78,
            orbital_period_days=365.25,
            eccentricity=0.0167,
            inclination_degrees=0.0,
            rotation_period_hours=24,
            color='#4a90e2',
            discovery_year=-1000,
            description='Our home planet'
        ),
        'Mars': CelestialBodyData(
            name='Mars',
            body_type='planet',
            parent='Sun',
            mass_kg=6.4171e23,
            radius_km=3389.5,
            orbital_distance_km=227.9e6,
            orbital_velocity_kmps=24.07,
            orbital_period_days=686.97,
            eccentricity=0.0935,
            inclination_degrees=1.851,
            rotation_period_hours=24.6,
            color='#e27b58',
            discovery_year=-1000,
            description='Red planet, polar ice caps'
        ),
        'Jupiter': CelestialBodyData(
            name='Jupiter',
            body_type='planet',
            parent='Sun',
            mass_kg=1.8982e27,
            radius_km=69911,
            orbital_distance_km=778.5e6,
            orbital_velocity_kmps=13.07,
            orbital_period_days=4333,
            eccentricity=0.0489,
            inclination_degrees=1.303,
            rotation_period_hours=10,
            color='#c88b3a',
            discovery_year=-1000,
            description='Gas giant, Great Red Spot'
        ),
        'Saturn': CelestialBodyData(
            name='Saturn',
            body_type='planet',
            parent='Sun',
            mass_kg=5.6834e26,
            radius_km=58232,
            orbital_distance_km=1.434e9,
            orbital_velocity_kmps=9.68,
            orbital_period_days=10759,
            eccentricity=0.0565,
            inclination_degrees=2.485,
            rotation_period_hours=10.7,
            color='#e8d5b0',
            discovery_year=-1000,
            description='Ringed planet'
        ),
        'Uranus': CelestialBodyData(
            name='Uranus',
            body_type='planet',
            parent='Sun',
            mass_kg=8.6810e25,
            radius_km=25362,
            orbital_distance_km=2.871e9,
            orbital_velocity_kmps=6.81,
            orbital_period_days=30689,
            eccentricity=0.0472,
            inclination_degrees=0.773,
            rotation_period_hours=-17.24,
            color='#4fd0e7',
            discovery_year=1781,
            description='Ice giant, extreme tilt'
        ),
        'Neptune': CelestialBodyData(
            name='Neptune',
            body_type='planet',
            parent='Sun',
            mass_kg=1.02413e26,
            radius_km=24622,
            orbital_distance_km=4.495e9,
            orbital_velocity_kmps=5.43,
            orbital_period_days=60182,
            eccentricity=0.0086,
            inclination_degrees=1.77,
            rotation_period_hours=16.11,
            color='#4169e1',
            discovery_year=1846,
            description='Windiest planet'
        ),
    }
    
    MOONS = {
        'Moon': CelestialBodyData(
            name='Moon',
            body_type='moon',
            parent='Earth',
            mass_kg=7.342e22,
            radius_km=1737.4,
            orbital_distance_km=384400,
            orbital_velocity_kmps=1.022,
            orbital_period_days=27.32,
            eccentricity=0.0549,
            inclination_degrees=5.145,
            rotation_period_hours=655.7,
            color='#cccccc',
            discovery_year=-1000,
            description='Earth\'s natural satellite'
        ),
        'Phobos': CelestialBodyData(
            name='Phobos',
            body_type='moon',
            parent='Mars',
            mass_kg=1.0659e16,
            radius_km=11.267,
            orbital_distance_km=9376,
            orbital_velocity_kmps=2.138,
            orbital_period_days=0.3189,
            eccentricity=0.0151,
            inclination_degrees=1.093,
            rotation_period_hours=7.66,
            color='#8b7355',
            discovery_year=1877,
            description='Mars moon, rapidly decaying orbit'
        ),
        'Deimos': CelestialBodyData(
            name='Deimos',
            body_type='moon',
            parent='Mars',
            mass_kg=1.4762e15,
            radius_km=6.2,
            orbital_distance_km=23463,
            orbital_velocity_kmps=1.3513,
            orbital_period_days=1.263,
            eccentricity=0.00033,
            inclination_degrees=0.9265,
            rotation_period_hours=30.3,
            color='#a9a9a9',
            discovery_year=1877,
            description='Mars moon, slowly receding'
        ),
        'Io': CelestialBodyData(
            name='Io',
            body_type='moon',
            parent='Jupiter',
            mass_kg=8.9319e22,
            radius_km=1821.6,
            orbital_distance_km=421700,
            orbital_velocity_kmps=17.334,
            orbital_period_days=1.769,
            eccentricity=0.0041,
            inclination_degrees=0.04,
            rotation_period_hours=42.46,
            color='#ffff99',
            discovery_year=1610,
            description='Most volcanically active body'
        ),
        'Europa': CelestialBodyData(
            name='Europa',
            body_type='moon',
            parent='Jupiter',
            mass_kg=4.8e22,
            radius_km=1560.8,
            orbital_distance_km=671100,
            orbital_velocity_kmps=13.740,
            orbital_period_days=3.551,
            eccentricity=0.009,
            inclination_degrees=0.47,
            rotation_period_hours=85.23,
            color='#e8e8e8',
            discovery_year=1610,
            description='Icy moon, subsurface ocean'
        ),
        'Ganymede': CelestialBodyData(
            name='Ganymede',
            body_type='moon',
            parent='Jupiter',
            mass_kg=1.4819e23,
            radius_km=2634.1,
            orbital_distance_km=1070400,
            orbital_velocity_kmps=10.880,
            orbital_period_days=7.154,
            eccentricity=0.0013,
            inclination_degrees=0.2,
            rotation_period_hours=171.86,
            color='#ccccff',
            discovery_year=1610,
            description='Largest moon in solar system'
        ),
        'Callisto': CelestialBodyData(
            name='Callisto',
            body_type='moon',
            parent='Jupiter',
            mass_kg=1.0759e23,
            radius_km=2410.3,
            orbital_distance_km=1882600,
            orbital_velocity_kmps=8.204,
            orbital_period_days=16.689,
            eccentricity=0.0074,
            inclination_degrees=0.192,
            rotation_period_hours=400.53,
            color='#808080',
            discovery_year=1610,
            description='Heavily cratered moon'
        ),
        'Titan': CelestialBodyData(
            name='Titan',
            body_type='moon',
            parent='Saturn',
            mass_kg=1.3452e23,
            radius_km=2574.7,
            orbital_distance_km=1222870,
            orbital_velocity_kmps=5.57,
            orbital_period_days=15.945,
            eccentricity=0.0288,
            inclination_degrees=0.3192,
            rotation_period_hours=382.7,
            color='#d4a574',
            discovery_year=1655,
            description='Thick atmosphere, methane lakes'
        ),
        'Enceladus': CelestialBodyData(
            name='Enceladus',
            body_type='moon',
            parent='Saturn',
            mass_kg=1.0802e20,
            radius_km=252.1,
            orbital_distance_km=237948,
            orbital_velocity_kmps=12.635,
            orbital_period_days=1.370,
            eccentricity=0.0047,
            inclination_degrees=0.019,
            rotation_period_hours=32.88,
            color='#f0f0f0',
            discovery_year=1789,
            description='Icy moon with geysers'
        ),
        'Triton': CelestialBodyData(
            name='Triton',
            body_type='moon',
            parent='Neptune',
            mass_kg=2.14e22,
            radius_km=1353.4,
            orbital_distance_km=354759,
            orbital_velocity_kmps=4.39,
            orbital_period_days=5.877,
            eccentricity=0.000016,
            inclination_degrees=156.834,
            rotation_period_hours=-141.04,
            color='#e6e6fa',
            discovery_year=1846,
            description='Retrograde orbit, nitrogen geysers'
        ),
    }
    
    ASTEROIDS = {
        'Ceres': CelestialBodyData(
            name='Ceres',
            body_type='asteroid',
            parent='Sun',
            mass_kg=9.393e20,
            radius_km=473,
            orbital_distance_km=413.9e6,
            orbital_velocity_kmps=17.88,
            orbital_period_days=1686,
            eccentricity=0.0755,
            inclination_degrees=10.593,
            rotation_period_hours=9.074,
            color='#8b8b83',
            discovery_year=1801,
            description='Dwarf planet, largest asteroid'
        ),
        'Vesta': CelestialBodyData(
            name='Vesta',
            body_type='asteroid',
            parent='Sun',
            mass_kg=2.590e20,
            radius_km=262.7,
            orbital_distance_km=383.1e6,
            orbital_velocity_kmps=19.27,
            orbital_period_days=1325.4,
            eccentricity=0.1423,
            inclination_degrees=7.134,
            rotation_period_hours=5.342,
            color='#a0826d',
            discovery_year=1807,
            description='Brightest asteroid'
        ),
        'Pallas': CelestialBodyData(
            name='Pallas',
            body_type='asteroid',
            parent='Sun',
            mass_kg=2.06e20,
            radius_km=272,
            orbital_distance_km=414.8e6,
            orbital_velocity_kmps=17.64,
            orbital_period_days=1688,
            eccentricity=0.2313,
            inclination_degrees=34.84,
            rotation_period_hours=7.81,
            color='#8b8b7a',
            discovery_year=1802,
            description='Second largest asteroid'
        ),
        'Bennu': CelestialBodyData(
            name='Bennu',
            body_type='asteroid',
            parent='Sun',
            mass_kg=7.329e10,
            radius_km=0.282,
            orbital_distance_km=168.4e6,
            orbital_velocity_kmps=28.64,
            orbital_period_days=436.65,
            eccentricity=0.2037,
            inclination_degrees=6.035,
            rotation_period_hours=4.3,
            color='#4a4a42',
            discovery_year=1999,
            description='Near-Earth asteroid, sample returned'
        ),
    }
    
    COMETS = {
        'Halley': CelestialBodyData(
            name='Halley',
            body_type='comet',
            parent='Sun',
            mass_kg=2.2e14,
            radius_km=5.5,
            orbital_distance_km=17.834e9,
            orbital_velocity_kmps=54.5,
            orbital_period_days=27759,
            eccentricity=0.9671,
            inclination_degrees=162.2619,
            rotation_period_hours=168.0,
            color='#e8d5b7',
            discovery_year=-240,
            description='Famous periodic comet'
        ),
        'Hale-Bopp': CelestialBodyData(
            name='Hale-Bopp',
            body_type='comet',
            parent='Sun',
            mass_kg=1.0e14,
            radius_km=30,
            orbital_distance_km=53.4e9,
            orbital_velocity_kmps=44.0,
            orbital_period_days=2533,
            eccentricity=0.9951,
            inclination_degrees=89.4274,
            rotation_period_hours=120.0,
            color='#f0e8d5',
            discovery_year=1995,
            description='Great Comet of 1997'
        ),
    }
    
    SPACE_STATIONS = {
        'ISS': CelestialBodyData(
            name='ISS',
            body_type='space_station',
            parent='Earth',
            mass_kg=4.2e5,
            radius_km=0.045,
            orbital_distance_km=408,
            orbital_velocity_kmps=7.66,
            orbital_period_days=0.06667,
            eccentricity=0.0005,
            inclination_degrees=51.6,
            rotation_period_hours=0.06667,
            color='#e8e8ff',
            discovery_year=1998,
            description='International Space Station'
        ),
        'Hubble': CelestialBodyData(
            name='Hubble',
            body_type='space_station',
            parent='Earth',
            mass_kg=1.1e4,
            radius_km=0.008,
            orbital_distance_km=569,
            orbital_velocity_kmps=7.57,
            orbital_period_days=0.0639,
            eccentricity=0.0008,
            inclination_degrees=28.5,
            rotation_period_hours=0.0639,
            color='#ffff99',
            discovery_year=1990,
            description='Hubble Space Telescope'
        ),
    }
    
    @classmethod
    def get_all_bodies(cls) -> Dict[str, CelestialBodyData]:
        """Get all celestial bodies"""
        all_bodies = {}
        all_bodies.update(cls.PLANETS)
        all_bodies.update(cls.MOONS)
        all_bodies.update(cls.ASTEROIDS)
        all_bodies.update(cls.COMETS)
        all_bodies.update(cls.SPACE_STATIONS)
        return all_bodies
    
    @classmethod
    def get_bodies_by_type(cls, body_type: str) -> Dict[str, CelestialBodyData]:
        """Get all bodies of a specific type"""
        all_bodies = cls.get_all_bodies()
        return {name: body for name, body in all_bodies.items() if body.body_type == body_type}
    
    @classmethod
    def get_bodies_orbiting(cls, parent: str) -> Dict[str, CelestialBodyData]:
        """Get all bodies orbiting a specific parent"""
        all_bodies = cls.get_all_bodies()
        return {name: body for name, body in all_bodies.items() if body.parent == parent}
    
    @classmethod
    def list_all(cls) -> None:
        """Print all available bodies"""
        all_bodies = cls.get_all_bodies()
        print(f"\n{'='*100}")
        print(f"{'Name':<20} {'Type':<15} {'Parent':<15} {'Distance (km)':<20} {'Period (days)':<20}")
        print(f"{'='*100}")
        
        for name, body in sorted(all_bodies.items()):
            print(f"{name:<20} {body.body_type:<15} {body.parent:<15} {body.orbital_distance_km:<20.0f} {body.orbital_period_days:<20.2f}")
    
    @classmethod
    def search_body(cls, name: str) -> CelestialBodyData:
        """Search for a specific body"""
        all_bodies = cls.get_all_bodies()
        if name in all_bodies:
            body = all_bodies[name]
            print(f"\n{'='*80}")
            print(f"Body: {body.name}")
            print(f"{'='*80}")
            print(f"Type: {body.body_type}")
            print(f"Parent: {body.parent}")
            print(f"Mass: {body.mass_kg:.3e} kg")
            print(f"Radius: {body.radius_km:.2f} km")
            print(f"Orbital Distance: {body.orbital_distance_km:.0f} km")
            print(f"Orbital Velocity: {body.orbital_velocity_kmps:.3f} km/s")
            print(f"Orbital Period: {body.orbital_period_days:.2f} days")
            print(f"Eccentricity: {body.eccentricity:.4f}")
            print(f"Inclination: {body.inclination_degrees:.3f}°")
            print(f"Rotation Period: {body.rotation_period_hours:.2f} hours")
            print(f"Discovery Year: {body.discovery_year}")
            print(f"Description: {body.description}")
            print(f"{'='*80}\n")
            return body
        else:
            print(f"Body '{name}' not found in database")
            return None
