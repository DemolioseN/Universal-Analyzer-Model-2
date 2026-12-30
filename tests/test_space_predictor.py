import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.space_predictor import SpaceObject, SpacePredictor


def test_simulate_mutual_gravity_two_bodies():
    predictor = SpacePredictor()

    earth = SpaceObject(
        name="Earth",
        mass=5.972e24,
        distance=149_600_000.0,
        velocity=29_780.0,
        orbital_period=365.25,
        eccentricity=0.0167,
        inclination=0.0,
    )
    moon = SpaceObject(
        name="Moon",
        mass=7.342e22,
        distance=384_400_000.0,
        velocity=1_022.0,
        orbital_period=27.32,
        eccentricity=0.0549,
        inclination=5.145,
    )

    predictor.add_object(earth)
    predictor.add_object(moon)

    result = predictor.simulate_mutual_gravity(dt=86400.0, steps=3, block_size=2)

    assert "positions" in result
    assert len(result["positions"]) == 3 + 1
    assert result["body_names"] == ["Earth", "Moon"]
    assert all(len(position) == 3 for position in result["positions"][0])
    assert result["dt_seconds"] == 86400.0


def test_simulate_mutual_gravity_single_body_preserves_initial_state():
    predictor = SpacePredictor()
    body = SpaceObject(
        name="Solo",
        mass=1.0,
        distance=1.0,
        velocity=0.0,
        position=(10.0, 20.0, 30.0),
        velocity_vector=(1.0, 2.0, 3.0),
        orbital_period=1.0,
        eccentricity=0.0,
        inclination=0.0,
    )
    predictor.add_object(body)

    result = predictor.simulate_mutual_gravity(dt=1.0, steps=2)

    assert result["body_names"] == ["Solo"]
    assert len(result["positions"]) == 3
    assert len(result["velocities"]) == 3
    assert result["positions"][0][0] == [10.0, 20.0, 30.0]
    assert result["positions"][-1][0] == [10.0, 20.0, 30.0]
    assert result["velocities"][0][0] == [1.0, 2.0, 3.0]


def test_simulate_mutual_gravity_returns_velocity_history():
    predictor = SpacePredictor()
    predictor.add_object(SpaceObject(
        name="A",
        mass=1.0,
        position=(-1.0, 0.0, 0.0),
        velocity_vector=(0.0, -0.5, 0.0),
    ))
    predictor.add_object(SpaceObject(
        name="B",
        mass=1.0,
        position=(1.0, 0.0, 0.0),
        velocity_vector=(0.0, 0.5, 0.0),
    ))

    result = predictor.simulate_mutual_gravity(dt=0.1, steps=3)

    assert len(result["velocities"]) == 4
    assert all(len(state) == 2 for state in result["velocities"])


def test_simulate_mutual_gravity_rejects_invalid_time_step():
    predictor = SpacePredictor()

    try:
        predictor.simulate_mutual_gravity(dt=0.0)
    except ValueError as error:
        assert "positive finite" in str(error)
    else:
        raise AssertionError("Expected invalid time step to be rejected")


def test_build_lagrange_demo_creates_stable_three_body_system():
    predictor = SpacePredictor()
    demo = predictor.build_lagrange_demo()

    assert demo.objects["Sun"].mass > 0.0
    assert demo.objects["Earth"].name == "Earth"
    assert demo.objects["EarthTrojan"].position is not None
    assert len(demo.objects) == 3

    result = demo.simulate_mutual_gravity(dt=3600.0, steps=2, block_size=8)

    assert result["body_names"] == ["Sun", "Earth", "EarthTrojan"]
    assert len(result["positions"]) == 3
