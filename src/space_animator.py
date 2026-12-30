"""
Space Animation Module - Visualize celestial bodies orbiting in 2D and 3D
"""

import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import json
import numpy as np

try:
    from .space_predictor import SpaceObject, SpacePredictor
except ImportError:
    from space_predictor import SpaceObject, SpacePredictor


SUN_MASS_KG = 1.98847e30
DAY_SECONDS = 86400.0
BASE_TIME_STEP_SECONDS = 3600.0


@dataclass
class CelestialBody:
    """Represents a celestial body with orbital parameters"""
    name: str
    parent: str  # What it orbits around (e.g., "Sun", "Earth")
    mass: float  # kg
    radius: float  # km (physical size)
    orbital_distance: float  # km from parent
    orbital_velocity: float  # km/s
    orbital_period: float  # days
    eccentricity: float  # 0-1
    inclination: float  # degrees
    rotation_period: float  # hours
    color: str  # Hex color for visualization


class SpaceAnimator:
    """Generates animation frames for space visualization"""
    
    def __init__(self):
        """Initialize animator"""
        self.bodies: Dict[str, CelestialBody] = {}
        self.frames: List[Dict] = []
        self.current_time = 0.0  # days
        self._predictor: SpacePredictor | None = None
        self._simulation: Dict | None = None
        self._simulation_dt = BASE_TIME_STEP_SECONDS
        self.simulation_metadata = {
            'source': 'synthetic orbital-element initialization',
            'epoch': None,
            'time_scale': 'simulation-relative days',
            'reference_frame': 'synthetic barycentric frame',
        }
    
    def add_body(self, body: CelestialBody) -> None:
        """
        Add a celestial body to track
        
        Args:
            body: CelestialBody instance
        """
        self.bodies[body.name] = body
        self._predictor = None
        self._simulation = None
        self.simulation_metadata = {
            'source': 'synthetic orbital-element initialization',
            'epoch': None,
            'time_scale': 'simulation-relative days',
            'reference_frame': 'synthetic barycentric frame',
        }

    def set_predictor(self, predictor: SpacePredictor, metadata: Optional[Dict] = None) -> None:
        """Use an externally initialized predictor, such as a Horizons snapshot."""
        if not predictor.objects:
            raise ValueError("predictor must contain at least one body")
        self._predictor = predictor
        self._simulation = None
        minimum_period_seconds = min(
            (body.orbital_period * DAY_SECONDS for body in self.bodies.values()),
            default=BASE_TIME_STEP_SECONDS * 20,
        )
        self._simulation_dt = min(BASE_TIME_STEP_SECONDS, minimum_period_seconds / 20.0)
        self.simulation_metadata = dict(metadata or {})

    def _build_predictor(self) -> SpacePredictor:
        """Create a deterministic, parent-relative initial state for all bodies."""
        states = {
            'Sun': {
                'mass': SUN_MASS_KG,
                'position': np.zeros(3, dtype=np.float64),
                'velocity': np.zeros(3, dtype=np.float64),
            }
        }
        pending = set(self.bodies)

        while pending:
            progressed = False
            for name in list(pending):
                body = self.bodies[name]
                parent_name = body.parent if body.parent in states else None
                if parent_name is None:
                    if body.parent != 'Sun' and body.parent not in self.bodies:
                        raise ValueError(f"Unknown parent '{body.parent}' for body '{name}'")
                    continue

                if body.orbital_distance <= 0 or body.orbital_period <= 0:
                    raise ValueError(f"Body '{name}' must have positive orbital distance and period")
                if not 0 <= body.eccentricity < 1:
                    raise ValueError(f"Body '{name}' must have eccentricity in [0, 1)")

                parent = states[parent_name]
                semi_major_m = body.orbital_distance * 1000.0
                eccentricity = body.eccentricity
                siblings = [
                    candidate for candidate in self.bodies
                    if self.bodies[candidate].parent == body.parent
                ]
                true_anomaly = 2.0 * math.pi * siblings.index(name) / len(siblings)
                gravitational_parameter = 6.674e-11 * (parent['mass'] + body.mass)
                angular_momentum = math.sqrt(
                    gravitational_parameter * semi_major_m * (1.0 - eccentricity**2)
                )
                radius_m = (
                    semi_major_m * (1.0 - eccentricity**2)
                    / (1.0 + eccentricity * math.cos(true_anomaly))
                )
                radial_speed = (
                    gravitational_parameter / angular_momentum
                    * eccentricity * math.sin(true_anomaly)
                )
                tangential_speed = (
                    gravitational_parameter / angular_momentum
                    * (1.0 + eccentricity * math.cos(true_anomaly))
                )
                inclination = math.radians(body.inclination)
                cos_anomaly = math.cos(true_anomaly)
                sin_anomaly = math.sin(true_anomaly)
                relative_position = np.array([
                    radius_m * cos_anomaly,
                    radius_m * sin_anomaly * math.cos(inclination),
                    radius_m * sin_anomaly * math.sin(inclination),
                ], dtype=np.float64)
                relative_velocity = np.array([
                    radial_speed * cos_anomaly - tangential_speed * sin_anomaly,
                    (radial_speed * sin_anomaly + tangential_speed * cos_anomaly)
                    * math.cos(inclination),
                    (radial_speed * sin_anomaly + tangential_speed * cos_anomaly)
                    * math.sin(inclination),
                ], dtype=np.float64)
                states[name] = {
                    'mass': body.mass,
                    'position': parent['position'] + relative_position,
                    'velocity': parent['velocity'] + relative_velocity,
                }
                pending.remove(name)
                progressed = True

            if not progressed:
                unresolved = ', '.join(sorted(pending))
                raise ValueError(f"Could not resolve parent order for bodies: {unresolved}")

        total_mass = sum(state['mass'] for state in states.values())
        center_position = sum(
            (state['mass'] * state['position'] for state in states.values()),
            np.zeros(3, dtype=np.float64),
        ) / total_mass
        center_velocity = sum(
            (state['mass'] * state['velocity'] for state in states.values()),
            np.zeros(3, dtype=np.float64),
        ) / total_mass

        predictor = SpacePredictor()
        predictor.add_object(SpaceObject(
            name='Sun',
            mass=SUN_MASS_KG,
            position=tuple(states['Sun']['position'] - center_position),
            velocity_vector=tuple(states['Sun']['velocity'] - center_velocity),
        ))
        for name, body in self.bodies.items():
            state = states[name]
            predictor.add_object(SpaceObject(
                name=name,
                mass=body.mass,
                parent=body.parent,
                position=tuple(state['position'] - center_position),
                velocity_vector=tuple(state['velocity'] - center_velocity),
            ))

        minimum_period_seconds = min(
            (body.orbital_period * DAY_SECONDS for body in self.bodies.values()),
            default=BASE_TIME_STEP_SECONDS * 20,
        )
        self._simulation_dt = min(BASE_TIME_STEP_SECONDS, minimum_period_seconds / 20.0)
        return predictor

    def _ensure_simulation(self, time_days: float) -> None:
        if not math.isfinite(time_days) or time_days < 0:
            raise ValueError("time_days must be a non-negative finite number")
        if self._predictor is None:
            self._predictor = self._build_predictor()

        steps = math.ceil(time_days * DAY_SECONDS / self._simulation_dt)
        cached_steps = self._simulation['steps'] if self._simulation else -1
        if steps > cached_steps:
            self._simulation = self._predictor.simulate_mutual_gravity(
                dt=self._simulation_dt,
                steps=steps,
            )
    
    def calculate_position(
        self,
        body_name: str,
        time_days: float
    ) -> Tuple[float, float, float]:
        """
        Calculate 3D position of body at given time
        
        Args:
            body_name: Name of the body
            time_days: Time in days
            
        Returns:
            (x, y, z) coordinates in km
        """
        if body_name not in self.bodies:
            return (0, 0, 0)

        state = self._state_at_time(time_days)
        return state[body_name]['position_km']

    def calculate_state(self, body_name: str, time_days: float) -> Dict[str, Tuple[float, float, float]]:
        """Return the integrated position and velocity for one body."""
        state = self._state_at_time(time_days)
        if body_name not in state:
            raise KeyError(f"Unknown body: {body_name}")
        return state[body_name]

    def calculate_accelerations(self, time_days: float) -> Dict[str, Tuple[float, float, float]]:
        """Return mutual-gravity accelerations in meters per second squared."""
        state = self._state_at_time(time_days)
        names = self._simulation['body_names']
        positions_m = np.asarray([
            np.asarray(state[name]['position_km']) * 1000.0 for name in names
        ], dtype=np.float64)
        masses = np.asarray([
            self._predictor.objects[name].mass for name in names
        ], dtype=np.float64)
        accelerations = self._predictor._compute_accelerations(positions_m, masses)
        return {name: tuple(accelerations[index].tolist()) for index, name in enumerate(names)}

    def _state_at_time(self, time_days: float) -> Dict[str, Dict[str, Tuple[float, float, float]]]:
        """Interpolate one state from the cached N-body trajectory."""
        self._ensure_simulation(time_days)
        body_indices = {
            name: index for index, name in enumerate(self._simulation['body_names'])
        }
        frame_position = time_days * DAY_SECONDS / self._simulation_dt
        lower = min(int(frame_position), self._simulation['steps'])
        upper = min(lower + 1, self._simulation['steps'])
        fraction = frame_position - lower
        state = {}
        for name, body_index in body_indices.items():
            position_m = np.asarray(self._simulation['positions'][lower][body_index])
            velocity_m_s = np.asarray(self._simulation['velocities'][lower][body_index])
            if upper != lower:
                next_position = np.asarray(self._simulation['positions'][upper][body_index])
                next_velocity = np.asarray(self._simulation['velocities'][upper][body_index])
                position_m = position_m + fraction * (next_position - position_m)
                velocity_m_s = velocity_m_s + fraction * (next_velocity - velocity_m_s)
            state[name] = {
                'position_km': tuple((position_m / 1000.0).tolist()),
                'velocity_km_s': tuple((velocity_m_s / 1000.0).tolist()),
            }
        return state
    
    def generate_frame(self, time_days: float) -> Dict:
        """
        Generate a single animation frame
        
        Args:
            time_days: Time in days
            
        Returns:
            Frame data with all bodies' positions
        """
        self._ensure_simulation(time_days)
        state = self._state_at_time(time_days)
        frame = {
            'timestamp': time_days,
            'time_days': time_days,
            'simulation_metadata': self.simulation_metadata,
            'bodies': []
        }

        for body_name, current_state in state.items():
            body = self.bodies.get(body_name)
            x, y, z = current_state['position_km']
            vx, vy, vz = current_state['velocity_km_s']
            rotation = (
                (time_days * 24 / body.rotation_period * 360) % 360
                if body is not None and body.rotation_period
                else 0.0
            )
            frame['bodies'].append({
                'name': body_name,
                'parent': body.parent if body is not None else None,
                'x_km': round(x, 3),
                'y_km': round(y, 3),
                'z_km': round(z, 3),
                'vx_km_s': round(vx, 6),
                'vy_km_s': round(vy, 6),
                'vz_km_s': round(vz, 6),
                'speed_km_s': round(math.sqrt(vx * vx + vy * vy + vz * vz), 6),
                'radius_km': body.radius if body is not None else 696000.0,
                'rotation_degrees': round(rotation, 2),
                'color': body.color if body is not None else '#ffd166',
            })
        
        return frame
    
    def generate_animation(
        self,
        duration_days: float,
        frames_count: int = 60
    ) -> List[Dict]:
        """
        Generate animation sequence
        
        Args:
            duration_days: Total duration to animate in days
            frames_count: Number of frames to generate
            
        Returns:
            List of animation frames
        """
        if frames_count < 1:
            raise ValueError("frames_count must be at least 1")
        self._ensure_simulation(duration_days)
        frames = []

        for frame_num in range(frames_count):
            fraction = frame_num / max(frames_count - 1, 1)
            time = fraction * duration_days
            frame = self.generate_frame(time)
            frames.append(frame)
        
        return frames
    
    def generate_2d_ascii_frame(
        self,
        time_days: float,
        width: int = 80,
        height: int = 24,
        scale: float = 1e7  # km per character
    ) -> str:
        """
        Generate ASCII visualization for terminal display
        
        Args:
            time_days: Time in days
            width: Terminal width in characters
            height: Terminal height in characters
            scale: Scaling factor (km per character)
            
        Returns:
            ASCII art representation
        """
        # Create grid
        grid = [['.' for _ in range(width)] for _ in range(height)]
        
        # Center point
        center_x = width // 2
        center_y = height // 2
        
        # Plot bodies
        for body_name, body in self.bodies.items():
            x, y, z = self.calculate_position(body_name, time_days)
            
            # Convert to grid coordinates
            grid_x = int(center_x + x / scale)
            grid_y = int(center_y - y / scale)
            
            # Check bounds
            if 0 <= grid_x < width and 0 <= grid_y < height:
                # Use different characters for different bodies
                char = body_name[0].upper()
                grid[grid_y][grid_x] = char
        
        # Convert grid to string
        result = "\n".join("".join(row) for row in grid)
        result = f"Time: {time_days:.2f} days\n" + result
        
        return result
    
    def generate_orbit_paths(
        self,
        time_days: float,
        steps: int = 360
    ) -> Dict[str, List[Tuple[float, float]]]:
        """
        Generate complete orbital paths
        
        Args:
            time_days: Current time reference
            steps: Number of points per orbit
            
        Returns:
            Dictionary with orbital paths for each body
        """
        paths = {}
        
        for body_name, body in self.bodies.items():
            path = []
            
            for step in range(steps):
                t = (step / steps) * body.orbital_period
                x, y, z = self.calculate_position(body_name, t)
                path.append((x, y))
            
            paths[body_name] = path
        
        return paths
    
    def calculate_relative_distances(self, time_days: float) -> Dict[str, Dict[str, float]]:
        """
        Calculate distances between all bodies
        
        Args:
            time_days: Time in days
            
        Returns:
            Dictionary of distances between bodies
        """
        positions = {}
        
        for body_name in self.bodies:
            x, y, z = self.calculate_position(body_name, time_days)
            positions[body_name] = (x, y, z)
        
        distances = {}
        
        for body1 in self.bodies:
            distances[body1] = {}
            x1, y1, z1 = positions[body1]
            
            for body2 in self.bodies:
                if body1 != body2:
                    x2, y2, z2 = positions[body2]
                    dist = math.sqrt((x2-x1)**2 + (y2-y1)**2 + (z2-z1)**2)
                    distances[body1][body2] = round(dist, 2)
        
        return distances
    
    def export_animation(
        self,
        filename: str,
        duration_days: float,
        frames_count: int = 60
    ) -> None:
        """
        Export animation as JSON
        
        Args:
            filename: Output filename
            duration_days: Duration to animate
            frames_count: Number of frames
        """
        frames = self.generate_animation(duration_days, frames_count)
        
        with open(filename, 'w') as f:
            json.dump(frames, f, indent=2)
    
    def create_orbit_visualization_html(
        self,
        output_file: str = 'orbit_visualization.html'
    ) -> None:
        """
        Create interactive HTML visualization
        
        Args:
            output_file: Output HTML filename
        """
        html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Space Animation - Celestial Bodies Visualization</title>
    <style>
        body {
            margin: 0;
            padding: 20px;
            background: #000;
            color: #fff;
            font-family: 'Courier New', monospace;
            text-align: center;
        }
        
        h1 {
            color: #00ff00;
            text-shadow: 0 0 10px #00ff00;
        }
        
        canvas {
            display: block;
            margin: 20px auto;
            max-width: calc(100vw - 40px);
            height: auto;
            aspect-ratio: 10 / 7;
            background: #111;
            border: 2px solid #00ff00;
            box-shadow: 0 0 20px #00ff00;
        }
        
        .controls {
            margin: 20px 0;
            padding: 10px;
            background: #222;
            border: 1px solid #00ff00;
        }
        
        button {
            padding: 8px 16px;
            margin: 5px;
            background: #00ff00;
            color: #000;
            border: none;
            cursor: pointer;
            font-weight: bold;
            border-radius: 4px;
        }
        
        button:hover {
            background: #00cc00;
        }
        
        .info {
            margin-top: 20px;
            padding: 10px;
            background: #1a1a1a;
            border-left: 4px solid #00ff00;
            text-align: left;
        }
    </style>
</head>
<body>
    <h1>🚀 Space Animation - Celestial Bodies Orbiting</h1>
    
    <div class="controls">
        <button onclick="toggleAnimation()">▶ Start Animation</button>
        <button onclick="resetAnimation()">⟲ Reset</button>
        <button onclick="changeSpeed(1)">Speed ×1</button>
        <button onclick="changeSpeed(2)">Speed ×2</button>
        <button onclick="changeSpeed(4)">Speed ×4</button>
    </div>
    
    <canvas id="canvas"></canvas>
    
    <div class="info">
        <p><strong>Time:</strong> <span id="time">0.00</span> days</p>
        <p><strong>FPS:</strong> <span id="fps">60</span></p>
        <p><strong>Bodies:</strong> <span id="bodyCount">0</span></p>
        <p><strong>Initial state:</strong> <span id="stateSource"></span></p>
    </div>
    
    <script>
        const canvas = document.getElementById('canvas');
        const ctx = canvas.getContext('2d');
        canvas.width = 1000;
        canvas.height = 700;
        
        let animationRunning = false;
        let time = 0;
        let speed = 1;
        let lastFrameTime = Date.now();
        let frameCount = 0;
        let fps = 60;
        const epochLabel = simulationMetadata.epoch_returned || simulationMetadata.epoch || 'synthetic seed';
        document.getElementById('stateSource').textContent = `${simulationMetadata.source} | ${epochLabel}`;
        
        const frames = ANIMATION_FRAMES_PLACEHOLDER;
        const simulationMetadata = SIMULATION_METADATA_PLACEHOLDER;
        const durationDays = frames[frames.length - 1].time_days;
        const maxDistanceKm = MAX_DISTANCE_PLACEHOLDER;
        const worldScale = Math.min(canvas.width, canvas.height) * 0.44 / maxDistanceKm;
        
        function toggleAnimation() {
            animationRunning = !animationRunning;
            document.querySelector('button').textContent = animationRunning ? '⏸ Pause' : '▶ Start Animation';
        }
        
        function resetAnimation() {
            time = 0;
            animationRunning = false;
            document.querySelector('button').textContent = '▶ Start Animation';
            draw();
        }
        
        function changeSpeed(newSpeed) {
            speed = newSpeed;
        }
        
        function draw() {
            const now = performance.now();
            const deltaSeconds = Math.min((now - lastFrameTime) / 1000, 0.1);
            lastFrameTime = now;

            // Clear canvas
            ctx.fillStyle = '#000';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            // Draw grid
            ctx.strokeStyle = '#222';
            ctx.lineWidth = 0.5;
            for (let i = 0; i < canvas.width; i += 50) {
                ctx.beginPath();
                ctx.moveTo(i, 0);
                ctx.lineTo(i, canvas.height);
                ctx.stroke();
            }
            for (let i = 0; i < canvas.height; i += 50) {
                ctx.beginPath();
                ctx.moveTo(0, i);
                ctx.lineTo(canvas.width, i);
                ctx.stroke();
            }
            
            const centerX = canvas.width / 2;
            const centerY = canvas.height / 2;
            const framePosition = Math.min(time / durationDays * (frames.length - 1), frames.length - 1);
            const lowerIndex = Math.floor(framePosition);
            const upperIndex = Math.min(lowerIndex + 1, frames.length - 1);
            const fraction = framePosition - lowerIndex;
            const firstFrame = frames[lowerIndex].bodies;
            const secondFrame = frames[upperIndex].bodies;
            const bodies = firstFrame.map((body, index) => ({
                ...body,
                x_km: body.x_km + (secondFrame[index].x_km - body.x_km) * fraction,
                y_km: body.y_km + (secondFrame[index].y_km - body.y_km) * fraction,
                z_km: body.z_km + (secondFrame[index].z_km - body.z_km) * fraction
            }));

            document.getElementById('time').textContent = time.toFixed(2);
            document.getElementById('bodyCount').textContent = bodies.length;

            for (let bodyIndex = 0; bodyIndex < bodies.length; bodyIndex++) {
                const body = bodies[bodyIndex];
                if (body.name === 'Sun') continue;
                ctx.strokeStyle = body.color + '44';
                ctx.lineWidth = 1;
                ctx.beginPath();
                for (let frameIndex = 0; frameIndex < frames.length; frameIndex++) {
                    const point = frames[frameIndex].bodies[bodyIndex];
                    const x = centerX + point.x_km * worldScale;
                    const y = centerY - point.y_km * worldScale;
                    if (frameIndex === 0) ctx.moveTo(x, y);
                    else ctx.lineTo(x, y);
                }
                ctx.stroke();

                const x = centerX + body.x_km * worldScale;
                const y = centerY - body.y_km * worldScale;
                ctx.fillStyle = body.color;
                ctx.beginPath();
                ctx.arc(x, y, Math.max(2, Math.log10(body.radius_km) * 1.5), 0, Math.PI * 2);
                ctx.fill();
                ctx.fillStyle = '#fff';
                ctx.font = '11px monospace';
                ctx.fillText(body.name, x + 8, y + 4);

                if (body.speed_km_s > 0) {
                    const arrowScale = 0.4 * worldScale;
                    ctx.strokeStyle = body.color + 'aa';
                    ctx.beginPath();
                    ctx.moveTo(x, y);
                    ctx.lineTo(x + body.vx_km_s * arrowScale, y - body.vy_km_s * arrowScale);
                    ctx.stroke();
                }
            }

            const sun = bodies.find(body => body.name === 'Sun');
            if (sun) {
                const sunX = centerX + sun.x_km * worldScale;
                const sunY = centerY - sun.y_km * worldScale;
                ctx.fillStyle = sun.color;
                ctx.beginPath();
                ctx.arc(sunX, sunY, 8, 0, Math.PI * 2);
                ctx.fill();
                ctx.fillStyle = '#fff';
                ctx.fillText('Sun', sunX + 12, sunY + 4);
            }

            if (animationRunning) {
                time = Math.min(durationDays, time + deltaSeconds * speed * 2);
                if (time >= durationDays) animationRunning = false;
            }

            frameCount++;
            if (now - lastFpsTime >= 1000) {
                fps = frameCount;
                document.getElementById('fps').textContent = fps;
                frameCount = 0;
                lastFpsTime = now;
            }

            requestAnimationFrame(draw);
        }

        let lastFpsTime = performance.now();
        
        draw();
    </script>
</body>
</html>
        """
        
        animation_frames = self.generate_animation(duration_days=365.0, frames_count=366)
        max_distance_km = max(
            math.hypot(body['x_km'], body['y_km'])
            for frame in animation_frames
            for body in frame['bodies']
        )
        html = html.replace(
            'ANIMATION_FRAMES_PLACEHOLDER',
            json.dumps(animation_frames, separators=(',', ':'))
        ).replace(
            'SIMULATION_METADATA_PLACEHOLDER',
            json.dumps(self.simulation_metadata, separators=(',', ':'))
        ).replace(
            'MAX_DISTANCE_PLACEHOLDER',
            str(max(max_distance_km, 1.0))
        )
        
        with open(output_file, 'w') as f:
            f.write(html)

