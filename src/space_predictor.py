"""
Space Prediction Module - Analyzes space data and generates predictions.

The predictor now supports a true mutual-gravity N-body integrator that uses
NumPy-based pairwise acceleration calculations and Velocity Verlet stepping to
allow emergent orbital behavior and perturbations.
"""

from __future__ import annotations

from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import math

import numpy as np


@dataclass
class SpaceObject:
    """Represents a celestial object with orbital parameters."""

    name: str
    mass: float  # kg
    distance: float = 0.0  # km or m depending on input scale
    velocity: float = 0.0  # km/s or m/s depending on input scale
    orbital_period: float = 1.0  # days
    eccentricity: float = 0.0  # 0-1
    inclination: float = 0.0  # degrees
    position: Optional[Tuple[float, float, float]] = None
    velocity_vector: Optional[Tuple[float, float, float]] = None
    parent: Optional[str] = None


class SpacePredictor:
    """Predicts orbital mechanics and space phenomena."""

    def __init__(self, G: float = 6.674e-11):
        """Initialize the predictor."""
        self.objects: Dict[str, SpaceObject] = {}
        self.predictions: Dict[str, Any] = {}
        self.G = G

    @staticmethod
    def _distance_to_meters(value: float) -> float:
        """Normalize a distance-like value to meters."""
        value = float(value)
        if abs(value) > 1e6:
            return value
        return value * 1000.0

    @staticmethod
    def _velocity_to_meters_per_second(value: float) -> float:
        """Normalize a velocity-like value to m/s."""
        value = float(value)
        if abs(value) > 1e4:
            return value
        return value * 1000.0

    @staticmethod
    def _coerce_vector(values: Optional[Tuple[float, float, float]], fallback: Tuple[float, float, float]) -> np.ndarray:
        """Coerce an object position/velocity to a 3D NumPy vector."""
        if values is None:
            arr = np.asarray(fallback, dtype=float)
        else:
            arr = np.asarray(values, dtype=float).reshape(-1)
            if arr.size == 1:
                arr = np.array([arr[0], 0.0, 0.0], dtype=float)
            elif arr.size == 2:
                arr = np.array([arr[0], arr[1], 0.0], dtype=float)
            elif arr.size == 0:
                arr = np.asarray(fallback, dtype=float)
        return arr[:3].astype(float)

    def add_object(self, obj: SpaceObject) -> None:
        """Add a space object to track."""
        if obj.position is None:
            radius_m = self._distance_to_meters(obj.distance)
            obj.position = (radius_m, 0.0, 0.0)
        if obj.velocity_vector is None:
            speed_m_s = self._velocity_to_meters_per_second(obj.velocity)
            obj.velocity_vector = (0.0, speed_m_s, 0.0)
        self.objects[obj.name] = obj

    def build_lagrange_demo(self) -> "SpacePredictor":
        """Create a small Sun-Earth-trojan system to observe Lagrange-like equilibrium behavior."""
        predictor = SpacePredictor(self.G)

        sun_mass = 1.98847e30
        earth_mass = 5.972e24
        earth_orbit_radius = 1.496e11
        earth_speed = math.sqrt(self.G * sun_mass / earth_orbit_radius)

        sun = SpaceObject(
            name="Sun",
            mass=sun_mass,
            distance=0.0,
            velocity=0.0,
            orbital_period=365.25 * 365.0,
            eccentricity=0.0,
            inclination=0.0,
            position=(0.0, 0.0, 0.0),
            velocity_vector=(0.0, 0.0, 0.0),
        )

        earth = SpaceObject(
            name="Earth",
            mass=earth_mass,
            distance=earth_orbit_radius,
            velocity=earth_speed / 1000.0,
            orbital_period=365.25,
            eccentricity=0.0167,
            inclination=0.0,
            position=(earth_orbit_radius, 0.0, 0.0),
            velocity_vector=(0.0, earth_speed, 0.0),
        )

        l4_x = earth_orbit_radius * math.cos(math.radians(60.0))
        l4_y = earth_orbit_radius * math.sin(math.radians(60.0))
        l4_speed = math.sqrt(self.G * sun_mass / earth_orbit_radius)
        l4_vx = -l4_speed * math.sin(math.radians(60.0))
        l4_vy = l4_speed * math.cos(math.radians(60.0))

        trojan = SpaceObject(
            name="EarthTrojan",
            mass=1.0e10,
            distance=earth_orbit_radius,
            velocity=l4_speed / 1000.0,
            orbital_period=365.25,
            eccentricity=0.0,
            inclination=0.0,
            position=(l4_x, l4_y, 0.0),
            velocity_vector=(l4_vx, l4_vy, 0.0),
        )

        predictor.add_object(sun)
        predictor.add_object(earth)
        predictor.add_object(trojan)
        return predictor

    def predict_orbital_position(
        self,
        obj_name: str,
        days_ahead: float,
    ) -> Dict[str, Any]:
        """Predict the orbital position of an object."""
        if obj_name not in self.objects:
            return {'error': f'Object {obj_name} not found'}

        obj = self.objects[obj_name]
        position = self._coerce_vector(obj.position, (0.0, 0.0, 0.0))

        if np.allclose(position, 0.0):
            angle_per_day = 360 / max(obj.orbital_period, 1e-9)
            predicted_angle = (angle_per_day * days_ahead) % 360
            radius_km = max(obj.distance, 0.0)
            x = radius_km * math.cos(math.radians(predicted_angle))
            y = radius_km * math.sin(math.radians(predicted_angle))
            distance_km = radius_km
        else:
            angle = math.atan2(position[1], position[0])
            radius_km = np.linalg.norm(position) / 1000.0
            x = radius_km * math.cos(angle)
            y = radius_km * math.sin(angle)
            distance_km = radius_km

        return {
            'object': obj_name,
            'days_ahead': days_ahead,
            'predicted_angle': round(math.degrees(math.atan2(y, x)), 4) if x or y else 0.0,
            'x_position_km': round(x, 2),
            'y_position_km': round(y, 2),
            'distance_km': round(distance_km, 2),
        }

    def _compute_accelerations(
        self,
        positions_m: np.ndarray,
        masses: np.ndarray,
        softening: float = 1e-6,
        block_size: int = 256,
    ) -> np.ndarray:
        """Compute pairwise mutual gravitation accelerations for all bodies."""
        if positions_m.size == 0:
            return np.zeros_like(positions_m)

        accelerations = np.zeros_like(positions_m, dtype=np.float64)
        n_bodies = positions_m.shape[0]
        block_size = max(1, int(block_size))

        for start in range(0, n_bodies, block_size):
            stop = min(start + block_size, n_bodies)
            block_positions = positions_m[start:stop]
            delta = positions_m[None, :, :] - block_positions[:, None, :]
            r2 = np.sum(delta * delta, axis=2) + softening ** 2
            inv_r3 = np.power(r2, -1.5)
            pairwise_force = self.G * masses[None, :, None] * delta * inv_r3[:, :, None]
            accelerations[start:stop] = np.sum(pairwise_force, axis=1)

        return accelerations

    def simulate_mutual_gravity(
        self,
        dt: float = 60.0,
        steps: int = 10,
        softening: float = 1e-6,
        block_size: int = 256,
    ) -> Dict[str, Any]:
        """Run a mutual-gravity N-body simulation using Velocity Verlet integration."""
        if not math.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be a positive finite number of seconds")
        if not isinstance(steps, int) or steps < 0:
            raise ValueError("steps must be a non-negative integer")
        if not math.isfinite(softening) or softening < 0:
            raise ValueError("softening must be a non-negative finite number of meters")
        if not self.objects:
            return {
                'body_names': [],
                'dt_seconds': float(dt),
                'steps': steps,
                'positions': [],
                'velocities': [],
                'time_seconds': float(dt * steps),
            }

        names = list(self.objects.keys())
        positions_m = []
        velocities_m_s = []

        for name in names:
            obj = self.objects[name]
            pos = self._coerce_vector(obj.position, (0.0, 0.0, 0.0))
            vel = self._coerce_vector(obj.velocity_vector, (0.0, 0.0, 0.0))
            positions_m.append(pos)
            velocities_m_s.append(vel)

        positions_m = np.asarray(positions_m, dtype=np.float64)
        velocities_m_s = np.asarray(velocities_m_s, dtype=np.float64)
        masses = np.asarray([self.objects[name].mass for name in names], dtype=np.float64)
        if not np.all(np.isfinite(positions_m)) or not np.all(np.isfinite(velocities_m_s)):
            raise ValueError("body positions and velocities must be finite")
        if not np.all(np.isfinite(masses)) or np.any(masses <= 0):
            raise ValueError("body masses must be positive finite values")

        if positions_m.shape[0] == 1:
            history = [positions_m.copy()]
            velocity_history = [velocities_m_s.copy()]
            for _ in range(steps):
                history.append(positions_m.copy())
                velocity_history.append(velocities_m_s.copy())
            return {
                'body_names': names,
                'dt_seconds': float(dt),
                'steps': int(steps),
                'positions': [state.tolist() for state in history],
                'velocities': [state.tolist() for state in velocity_history],
                'final_positions_m': history[-1].tolist(),
                'final_velocities_m_s': velocities_m_s.tolist(),
                'time_seconds': float(dt * steps),
            }

        history = [positions_m.copy()]
        velocity_history = [velocities_m_s.copy()]
        acceleration = self._compute_accelerations(positions_m, masses, softening=softening, block_size=block_size)

        for _ in range(steps):
            new_positions = positions_m + velocities_m_s * dt + 0.5 * acceleration * dt ** 2
            new_acceleration = self._compute_accelerations(new_positions, masses, softening=softening, block_size=block_size)
            new_velocities = velocities_m_s + 0.5 * (acceleration + new_acceleration) * dt
            positions_m = new_positions
            velocities_m_s = new_velocities
            acceleration = new_acceleration
            history.append(positions_m.copy())
            velocity_history.append(velocities_m_s.copy())

        return {
            'body_names': names,
            'dt_seconds': float(dt),
            'steps': int(steps),
            'positions': [state.tolist() for state in history],
            'velocities': [state.tolist() for state in velocity_history],
            'final_positions_m': positions_m.tolist(),
            'final_velocities_m_s': velocities_m_s.tolist(),
            'time_seconds': float(dt * steps),
        }

    # Compatibility aliases for different naming conventions.
    simulate_system = simulate_mutual_gravity
    integrate_system = simulate_mutual_gravity
    run_simulation = simulate_mutual_gravity

    def predict_collision_risk(
        self,
        obj1_name: str,
        obj2_name: str,
        days_ahead: float = 365,
    ) -> Dict[str, Any]:
        """Predict collision risk between two objects."""
        if obj1_name not in self.objects or obj2_name not in self.objects:
            return {'error': 'One or both objects not found'}

        obj1 = self.objects[obj1_name]
        obj2 = self.objects[obj2_name]

        rel_velocity = abs(obj1.velocity - obj2.velocity)
        distance_diff = abs(obj1.distance - obj2.distance)
        risk_score = min(100, (rel_velocity * 10) + (100 - distance_diff / 1000))

        return {
            'object1': obj1_name,
            'object2': obj2_name,
            'relative_velocity_km_s': round(rel_velocity, 3),
            'distance_difference_km': round(distance_diff, 2),
            'collision_risk_score': round(risk_score, 2),
            'risk_level': self._classify_risk(risk_score),
            'prediction_window_days': days_ahead,
        }

    def predict_escape_velocity(self, obj_name: str) -> Dict[str, float]:
        """Calculate escape velocity for an object."""
        if obj_name not in self.objects:
            return {'error': f'Object {obj_name} not found'}

        obj = self.objects[obj_name]
        radius_m = max(self._distance_to_meters(obj.distance), 1.0)
        escape_vel = math.sqrt(2 * self.G * obj.mass / radius_m)
        escape_vel_km_s = escape_vel / 1000.0

        return {
            'object': obj_name,
            'escape_velocity_km_s': round(escape_vel_km_s, 3),
            'current_velocity_km_s': obj.velocity,
            'can_escape': obj.velocity > escape_vel_km_s,
        }

    def predict_trajectory(
        self,
        obj_name: str,
        time_steps: int = 10,
    ) -> Dict[str, Any]:
        """Predict a complete trajectory over time."""
        if obj_name not in self.objects:
            return {'error': f'Object {obj_name} not found'}

        obj = self.objects[obj_name]
        trajectory = []

        for step in range(time_steps):
            days = step * (obj.orbital_period / time_steps)
            pos = self.predict_orbital_position(obj_name, days)
            trajectory.append({
                'step': step,
                'days': round(days, 2),
                'x_km': pos['x_position_km'],
                'y_km': pos['y_position_km'],
            })

        return {
            'object': obj_name,
            'orbital_period_days': obj.orbital_period,
            'time_steps': time_steps,
            'trajectory': trajectory,
        }

    def analyze_orbital_stability(self, obj_name: str) -> Dict[str, Any]:
        """Analyze orbital stability of an object."""
        if obj_name not in self.objects:
            return {'error': f'Object {obj_name} not found'}

        obj = self.objects[obj_name]
        eccentricity_stability = (1 - obj.eccentricity) * 100
        inclination_factor = max(0, 100 - obj.inclination)
        overall_stability = (eccentricity_stability + inclination_factor) / 2

        return {
            'object': obj_name,
            'eccentricity': obj.eccentricity,
            'eccentricity_stability_score': round(eccentricity_stability, 2),
            'inclination_degrees': obj.inclination,
            'inclination_stability_score': round(inclination_factor, 2),
            'overall_stability_score': round(overall_stability, 2),
            'stability_status': self._classify_stability(overall_stability),
        }

    def _classify_risk(self, risk_score: float) -> str:
        """Classify collision risk level."""
        if risk_score < 20:
            return 'LOW'
        elif risk_score < 50:
            return 'MODERATE'
        elif risk_score < 80:
            return 'HIGH'
        else:
            return 'CRITICAL'

    def _classify_stability(self, stability_score: float) -> str:
        """Classify orbital stability."""
        if stability_score > 80:
            return 'VERY STABLE'
        elif stability_score > 60:
            return 'STABLE'
        elif stability_score > 40:
            return 'UNSTABLE'
        else:
            return 'VERY UNSTABLE'

    def generate_summary_report(self) -> Dict[str, Any]:
        """Generate summary report for all tracked objects."""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_objects': len(self.objects),
            'objects': [],
        }

        for obj in self.objects.values():
            stability = self.analyze_orbital_stability(obj.name)
            summary['objects'].append({
                'name': obj.name,
                'mass_kg': obj.mass,
                'distance_km': obj.distance,
                'velocity_km_s': obj.velocity,
                'orbital_period_days': obj.orbital_period,
                'stability_score': stability.get('overall_stability_score', 0),
            })

        return summary
