import math
import tempfile
from pathlib import Path

from src.animation_cli import setup_solar_system
from src.celestial_database import CelestialDatabase
from src.space_animator import CelestialBody, SpaceAnimator


def make_earth_moon_animator():
    animator = SpaceAnimator()
    animator.add_body(CelestialBody(
        name="Earth",
        parent="Sun",
        mass=5.972e24,
        radius=6371,
        orbital_distance=149.6e6,
        orbital_velocity=29.78,
        orbital_period=365.25,
        eccentricity=0.0167,
        inclination=0.0,
        rotation_period=24.0,
        color="#4a90e2",
    ))
    animator.add_body(CelestialBody(
        name="Moon",
        parent="Earth",
        mass=7.342e22,
        radius=1737.4,
        orbital_distance=384400,
        orbital_velocity=1.022,
        orbital_period=27.32,
        eccentricity=0.0549,
        inclination=5.145,
        rotation_period=655.7,
        color="#cccccc",
    ))
    return animator


def test_animator_uses_nbody_parent_relative_positions():
    animator = make_earth_moon_animator()
    earth = animator.calculate_position("Earth", 0.0)
    moon = animator.calculate_position("Moon", 0.0)
    relative_distance = math.dist(earth, moon)
    expected_periapsis = 384400 * (1 - 0.0549)

    assert abs(relative_distance - expected_periapsis) < 1.0
    assert animator.calculate_position("Earth", 0.1) != earth


def test_animation_frames_sample_the_integrated_timeline():
    animator = make_earth_moon_animator()

    frames = animator.generate_animation(duration_days=0.1, frames_count=3)

    assert [frame["time_days"] for frame in frames] == [0.0, 0.05, 0.1]
    earth_positions = [
        next(body for body in frame["bodies"] if body["name"] == "Earth")["x_km"]
        for frame in frames
    ]
    assert len(set(earth_positions)) == 3


def test_planets_start_at_distinct_true_anomalies():
    animator = make_earth_moon_animator()
    animator.add_body(CelestialBody(
        name="Mars",
        parent="Sun",
        mass=6.417e23,
        radius=3389.5,
        orbital_distance=227.9e6,
        orbital_velocity=24.07,
        orbital_period=686.97,
        eccentricity=0.0934,
        inclination=1.85,
        rotation_period=24.6,
        color="#e27b58",
    ))

    earth = animator.calculate_position("Earth", 0.0)
    mars = animator.calculate_position("Mars", 0.0)
    separation_km = math.dist(earth, mars)

    assert separation_km > 300e6


def test_solar_system_animation_uses_shared_planet_catalog():
    animator = setup_solar_system()

    assert set(animator.bodies) == set(CelestialDatabase.PLANETS)
    for name, body_data in CelestialDatabase.PLANETS.items():
        assert animator.bodies[name].mass == body_data.mass_kg
        assert animator.bodies[name].radius == body_data.radius_km


def test_generated_html_embeds_integrated_frames():
    animator = make_earth_moon_animator()
    with tempfile.TemporaryDirectory() as temp_dir:
        output_path = Path(temp_dir) / "orbit.html"
        animator.create_orbit_visualization_html(str(output_path))
        html = output_path.read_text(encoding="utf-8")

    assert "const frames = [{" in html
    assert "body.period" not in html
    assert "Simple elliptical orbit calculation" not in html
    assert "speed_km_s" in html
