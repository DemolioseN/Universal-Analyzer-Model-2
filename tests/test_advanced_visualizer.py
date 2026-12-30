import math
import tempfile
from pathlib import Path

from src.advanced_cli import generate_visualization
from src.celestial_database import CelestialDatabase
from src.advanced_visualizer import AdvancedSpaceVisualizer
from src.animation_cli import setup_solar_system


def make_visualizer():
    visualizer = AdvancedSpaceVisualizer()
    visualizer.add_body(
        name="Earth",
        mass=5.972e24,
        initial_distance=149.6e6,
        orbital_velocity=29.78,
        orbital_period=365.25,
        eccentricity=0.0167,
        inclination=0.0,
        color="#4a90e2",
    )
    visualizer.add_body(
        name="Mars",
        mass=6.417e23,
        initial_distance=227.9e6,
        orbital_velocity=24.07,
        orbital_period=686.97,
        eccentricity=0.0934,
        inclination=1.85,
        color="#e27b58",
    )
    return visualizer


def test_advanced_visualizer_uses_mutual_gravity_states():
    visualizer = make_visualizer()

    initial = visualizer.calculate_orbital_position("Earth", 0.0)
    later = visualizer.calculate_orbital_position("Earth", 0.1)
    velocity, speed = visualizer.calculate_orbital_velocity_vector("Earth", 0.1)
    acceleration, acceleration_magnitude = visualizer.calculate_acceleration("Earth", 0.1)

    assert initial != later
    assert speed == math.sqrt(velocity.x**2 + velocity.y**2 + velocity.z**2)
    assert acceleration_magnitude == math.sqrt(
        acceleration.x**2 + acceleration.y**2 + acceleration.z**2
    )
    assert acceleration_magnitude > 0


def test_advanced_frame_uses_the_same_integrated_state():
    visualizer = make_visualizer()

    frame = visualizer.generate_frame_with_details(0.1)
    earth = next(body for body in frame["bodies"] if body["name"] == "Earth")
    position = visualizer.calculate_orbital_position("Earth", 0.1)

    assert math.isclose(earth["position"]["x_km"], position.x, abs_tol=0.01)


def test_advanced_html_embeds_shared_simulation_frames():
    visualizer = make_visualizer()
    with tempfile.TemporaryDirectory() as temp_dir:
        output_path = Path(temp_dir) / "advanced.html"
        visualizer.create_advanced_html_visualization(str(output_path))
        html = output_path.read_text(encoding="utf-8")

    assert "const simulationFrames = [{" in html
    assert "N_BODY_FRAMES_PLACEHOLDER" not in html
    assert "time / body.period" not in html


def test_advanced_cli_uses_database_and_parent_for_moons():
    visualizer = generate_visualization(["Earth", "Moon"])
    earth = visualizer.calculate_orbital_position("Earth", 0.0)
    moon = visualizer.calculate_orbital_position("Moon", 0.0)
    moon_data = CelestialDatabase.MOONS["Moon"]
    periapsis_km = moon_data.orbital_distance_km * (1 - moon_data.eccentricity)

    assert visualizer.bodies["Moon"]["mass"] == moon_data.mass_kg
    assert abs(earth.distance_to(moon) - periapsis_km) < 1.0


def test_python_visualizers_seed_identical_shared_catalog_states():
    planet_names = list(CelestialDatabase.PLANETS)
    animation = setup_solar_system()
    advanced = generate_visualization(planet_names)

    for name in planet_names:
        animation_position = animation.calculate_position(name, 0.0)
        advanced_position = advanced.calculate_orbital_position(name, 0.0)
        animation_state = animation.calculate_state(name, 0.0)
        advanced_velocity, _ = advanced.calculate_orbital_velocity_vector(name, 0.0)

        assert math.dist(animation_position, (advanced_position.x, advanced_position.y, advanced_position.z)) < 1e-6
        assert math.dist(animation_state["velocity_km_s"], (advanced_velocity.x, advanced_velocity.y, advanced_velocity.z)) < 1e-6
