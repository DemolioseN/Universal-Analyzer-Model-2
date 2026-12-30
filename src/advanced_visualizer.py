"""
Advanced Space Visualization - Zoom, Coordinates, Speed, and Acceleration
"""

import math
import json
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass

try:
    from .space_animator import CelestialBody, SpaceAnimator
except ImportError:
    from space_animator import CelestialBody, SpaceAnimator


@dataclass
class Vector3D:
    """3D vector for position and velocity"""
    x: float
    y: float
    z: float
    
    def magnitude(self) -> float:
        """Calculate vector magnitude"""
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def distance_to(self, other: 'Vector3D') -> float:
        """Calculate distance to another vector"""
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return math.sqrt(dx**2 + dy**2 + dz**2)


class AdvancedSpaceVisualizer:
    """Advanced visualizer with zoom, coordinates, speed, and acceleration"""
    
    def __init__(self):
        """Initialize visualizer"""
        self.bodies: Dict[str, Dict[str, Any]] = {}
        self.zoom_level = 1.0
        self.center_x = 0
        self.center_y = 0
        self.time_step = 0.1
        self.animator = SpaceAnimator()

    def set_predictor(self, predictor, metadata=None) -> None:
        """Use an externally initialized orbital state, such as a Horizons snapshot."""
        self.animator.set_predictor(predictor, metadata)
    
    def add_body(
        self,
        name: str,
        mass: float,
        initial_distance: float,
        orbital_velocity: float,
        orbital_period: float,
        eccentricity: float,
        inclination: float,
        color: str,
        radius_km: float = 1.0,
        parent: str = 'Sun',
    ) -> None:
        """Add a celestial body to track"""
        self.bodies[name] = {
            'mass': mass,
            'distance': initial_distance,
            'velocity': orbital_velocity,
            'period': orbital_period,
            'eccentricity': eccentricity,
            'inclination': inclination,
            'color': color,
            'radius': radius_km,
            'position': Vector3D(initial_distance, 0, 0),
            'velocity_vector': Vector3D(0, orbital_velocity, 0),
            'acceleration_vector': Vector3D(0, 0, 0),
        }
        self.animator.add_body(CelestialBody(
            name=name,
            parent=parent,
            mass=mass,
            radius=radius_km,
            orbital_distance=initial_distance,
            orbital_velocity=orbital_velocity,
            orbital_period=orbital_period,
            eccentricity=eccentricity,
            inclination=inclination,
            rotation_period=24.0,
            color=color,
        ))
    
    def calculate_orbital_position(
        self,
        body_name: str,
        time_days: float
    ) -> Vector3D:
        """Return the body's position from the shared mutual-gravity simulation."""
        if body_name not in self.bodies:
            return Vector3D(0, 0, 0)
        position = self.animator.calculate_state(body_name, time_days)['position_km']
        return Vector3D(*position)
    
    def calculate_orbital_velocity_vector(
        self,
        body_name: str,
        time_days: float
    ) -> Tuple[Vector3D, float]:
        """Return the body's integrated velocity vector and speed."""
        if body_name not in self.bodies:
            return Vector3D(0, 0, 0), 0.0
        velocity = self.animator.calculate_state(body_name, time_days)['velocity_km_s']
        vector = Vector3D(*velocity)
        return vector, vector.magnitude()
    
    def calculate_acceleration(
        self,
        body_name: str,
        time_days: float,
        central_mass: float = 1.989e30
    ) -> Tuple[Vector3D, float]:
        """Return the body's mutual-gravity acceleration."""
        if body_name not in self.bodies:
            return Vector3D(0, 0, 0), 0.0

        acceleration = self.animator.calculate_accelerations(time_days)[body_name]
        vector = Vector3D(*acceleration)
        return vector, vector.magnitude()
    
    def predict_speed_change(
        self,
        body_name: str,
        time_days: float,
        hours_ahead: float = 24
    ) -> Dict[str, Any]:
        """Predict if speed will increase or decrease"""
        days_ahead = hours_ahead / 24.0
        
        # Current state
        vel1, speed1 = self.calculate_orbital_velocity_vector(body_name, time_days)
        acc1, acc_mag1 = self.calculate_acceleration(body_name, time_days)
        
        # Future state
        vel2, speed2 = self.calculate_orbital_velocity_vector(body_name, time_days + days_ahead)
        acc2, acc_mag2 = self.calculate_acceleration(body_name, time_days + days_ahead)
        
        # Speed change
        speed_delta = speed2 - speed1
        speed_change_percent = (speed_delta / speed1) * 100 if speed1 > 0 else 0
        
        # Position type
        pos = self.calculate_orbital_position(body_name, time_days)
        distance = pos.magnitude()
        avg_distance = self.bodies[body_name]['distance']
        
        if distance > avg_distance * 1.01:
            position_type = "Aphelion (farthest)"
        elif distance < avg_distance * 0.99:
            position_type = "Perihelion (closest)"
        else:
            position_type = "Average distance"
        
        return {
            'current_speed_kms': round(speed1, 4),
            'future_speed_kms': round(speed2, 4),
            'speed_change_kms': round(speed_delta, 4),
            'speed_change_percent': round(speed_change_percent, 2),
            'current_acceleration_ms2': round(acc_mag1, 10),
            'future_acceleration_ms2': round(acc_mag2, 10),
            'acceleration_change_ms2': round(acc_delta := (acc_mag2 - acc_mag1), 10),
            'position_type': position_type,
            'position_distance_km': round(distance, 0),
            'will_speed_up': speed_delta > 0,
            'trend': "ACCELERATING" if speed_delta > 0 else "DECELERATING",
            'hours_ahead': hours_ahead
        }
    
    def generate_frame_with_details(
        self,
        time_days: float
    ) -> Dict[str, Any]:
        """Generate detailed frame with all calculations"""
        frame = {
            'timestamp': time_days,
            'bodies': [],
        }
        
        for body_name in self.bodies:
            # Calculate all properties
            pos = self.calculate_orbital_position(body_name, time_days)
            vel, speed = self.calculate_orbital_velocity_vector(body_name, time_days)
            acc, acc_mag = self.calculate_acceleration(body_name, time_days)
            speed_pred = self.predict_speed_change(body_name, time_days, hours_ahead=1)
            
            body_data = self.bodies[body_name]
            
            frame['bodies'].append({
                'name': body_name,
                'color': body_data['color'],
                'position': {
                    'x_km': round(pos.x, 2),
                    'y_km': round(pos.y, 2),
                    'z_km': round(pos.z, 2),
                    'distance_from_center_km': round(pos.magnitude(), 2),
                },
                'velocity': {
                    'x_kms': round(vel.x, 4),
                    'y_kms': round(vel.y, 4),
                    'z_kms': round(vel.z, 4),
                    'speed_kms': round(speed, 4),
                },
                'acceleration': {
                    'x_ms2': round(acc.x, 10),
                    'y_ms2': round(acc.y, 10),
                    'z_ms2': round(acc.z, 10),
                    'magnitude_ms2': round(acc_mag, 10),
                },
                'speed_prediction': speed_pred,
            })
        
        return frame
    
    def create_advanced_html_visualization(
        self,
        output_file: str = 'advanced_visualization.html'
    ) -> None:
        """Create advanced HTML with zoom, coordinates, and speed"""
        html = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Advanced Space Visualization</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            background: #000814;
            color: #e0e0e0;
            font-family: 'Courier New', monospace;
            overflow: hidden;
        }
        
        .container {
            display: flex;
            height: 100vh;
        }
        
        #canvas {
            flex: 1;
            background: linear-gradient(135deg, #0a0e27 0%, #000814 100%);
            cursor: crosshair;
        }
        
        .sidebar {
            width: 380px;
            background: #0f1c38;
            border-left: 2px solid #00ff88;
            overflow-y: auto;
            padding: 15px;
        }
        
        .control-panel {
            background: #1a2a4a;
            padding: 12px;
            margin-bottom: 15px;
            border: 1px solid #00ff88;
            border-radius: 4px;
        }
        
        .control-title {
            color: #00ff88;
            font-weight: bold;
            margin-bottom: 10px;
            text-transform: uppercase;
            font-size: 12px;
        }
        
        .control-group {
            margin-bottom: 8px;
        }
        
        .control-label {
            font-size: 11px;
            color: #888;
            margin-bottom: 3px;
        }
        
        input[type="range"] {
            width: 100%;
            height: 4px;
            background: #333;
            border-radius: 2px;
            outline: none;
        }
        
        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 12px;
            height: 12px;
            background: #00ff88;
            cursor: pointer;
            border-radius: 50%;
        }
        
        input[type="range"]::-moz-range-thumb {
            width: 12px;
            height: 12px;
            background: #00ff88;
            cursor: pointer;
            border-radius: 50%;
            border: none;
        }
        
        button {
            padding: 6px 12px;
            margin-right: 5px;
            margin-bottom: 5px;
            background: #00ff88;
            color: #000814;
            border: none;
            border-radius: 3px;
            cursor: pointer;
            font-family: 'Courier New', monospace;
            font-size: 11px;
            font-weight: bold;
            transition: all 0.2s;
        }
        
        button:hover {
            background: #00dd66;
            transform: scale(1.05);
        }
        
        button.active {
            background: #8caadc;
            color: #fff;
        }
        
        .body-info {
            background: #0a1420;
            border: 1px solid #00ff88;
            border-radius: 4px;
            padding: 10px;
            margin-bottom: 10px;
            font-size: 10px;
        }
        
        .body-name {
            color: #00ff88;
            font-weight: bold;
            font-size: 12px;
            margin-bottom: 5px;
        }
        
        .info-row {
            display: flex;
            justify-content: space-between;
            margin-bottom: 3px;
            padding: 2px 0;
            border-bottom: 1px solid #1a2a4a;
        }
        
        .info-label { color: #666; flex: 1; }
        .info-value { color: #00ff88; font-weight: bold; flex: 1; text-align: right; }
        
        .status-bar {
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            background: rgba(0, 8, 20, 0.95);
            border-top: 1px solid #00ff88;
            padding: 8px;
            font-size: 11px;
            display: flex;
            gap: 20px;
            overflow-x: auto;
        }
        
        .status-item { display: flex; gap: 5px; }
        .status-label { color: #666; }
        .status-value { color: #00ff88; font-weight: bold; }
        
        .header {
            background: linear-gradient(90deg, #0f1c38 0%, #1a2a4a 100%);
            padding: 10px;
            border-bottom: 2px solid #00ff88;
            text-align: center;
        }
        
        .header h1 {
            color: #00ff88;
            font-size: 14px;
            text-shadow: 0 0 10px #00ff88;
        }
        
        ::-webkit-scrollbar {
            width: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #0a1420;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #00ff88;
            border-radius: 4px;
        }
    </style>
</head>
<body>
    <div class="container">
        <canvas id="canvas"></canvas>
        
        <div class="sidebar">
            <div class="header">
                <h1>🚀 ADVANCED VISUALIZATION</h1>
                <small id="simulationInfo" style="color: #666;">Zoom • Coordinates • Speed</small>
            </div>
            
            <div class="control-panel">
                <div class="control-title">View Controls</div>
                
                
                
                <div class="control-group">
                    <div class="control-label">Time Speed: <span id="speedValue">1x</span></div>
                    <input type="range" id="speedSlider" min="0.1" max="5" step="0.1" value="1" />
                </div>

                <div class="control-group">
                    <button id="playPause">▶ Play</button>
                    <button onclick="resetView()">⟲ Reset</button>
                    <button id="coordsToggle" class="active">📍 Coords</button>
                </div>

                <div class="control-group">
                    <div class="control-label">Zoom: <span id="zoomValue">1.00x</span></div>
                    <div style="display:flex; gap:8px; align-items:center;">
                        <button id="zoomOut" title="Zoom Out">−</button>
                        <input type="range" id="zoomSlider" min="0.1" max="10" step="0.05" value="1" style="flex:1" />
                        <button id="zoomIn" title="Zoom In">+</button>
                    </div>
                    <div style="display:flex; gap:8px; margin-top:8px; align-items:center;">
                        <input id="zoomInput" type="number" step="0.01" min="0.1" max="10" value="1" style="width:80px;padding:4px;border-radius:3px;border:1px solid #223" />
                        <button id="unitsToggle">Units: km</button>
                    </div>
                    <div style="font-size:11px; color:#999; margin-top:6px;">Tip: use mouse wheel to zoom</div>
                </div>

                <div class="control-group">
                    <div class="control-label">Velocity Arrow Scale</div>
                    <input type="range" id="velocityScale" min="0" max="5" step="0.1" value="1" />
                </div>
            </div>
            
            <div id="bodiesContainer"></div>
        </div>
    </div>
    
    <div class="status-bar">
        <div class="status-item">
            <span class="status-label">Time:</span>
            <span class="status-value" id="timeDisplay">Day 0.0</span>
        </div>
        <div class="status-item">
            <span class="status-label">Zoom:</span>
            <span class="status-value" id="statusZoom">1.0x</span>
        </div>
        <div class="status-item">
            <span class="status-label">Mouse:</span>
            <span class="status-value" id="mouseCoords">0, 0</span>
        </div>
        <div class="status-item">
            <span class="status-label">FPS:</span>
            <span class="status-value" id="fpsDisplay">60</span>
        </div>
    </div>
    
    <script>
        const canvas = document.getElementById('canvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = window.innerWidth - 380;
        canvas.height = window.innerHeight;
        
        let animationRunning = true;
        let time = 0;
        let zoom = 1;
        let timeSpeed = 1;
        let showCoordinates = true;
        let frameCount = 0;
        let lastFrameTime = Date.now();
        let lastAnimationTime = performance.now();

        const bodyMetadata = BODIES_DATA_PLACEHOLDER;
        const simulationFrames = N_BODY_FRAMES_PLACEHOLDER;
        const simulationMetadata = SIMULATION_METADATA_PLACEHOLDER;
        const durationDays = simulationFrames[simulationFrames.length - 1].time_days;
        const maxDistanceKm = MAX_DISTANCE_PLACEHOLDER;
        let currentFrameBodies = bodyMetadata;
        document.getElementById('simulationInfo').textContent =
            `${simulationMetadata.source} | ${simulationMetadata.epoch_returned || simulationMetadata.epoch || 'synthetic epoch'}`;

        // Constants & UI elements
        const AU = 149597870.7; // km
        let units = 'km';

        const zoomSlider = document.getElementById('zoomSlider');
        const zoomInBtn = document.getElementById('zoomIn');
        const zoomOutBtn = document.getElementById('zoomOut');
        const zoomInput = document.getElementById('zoomInput');
        const unitsToggle = document.getElementById('unitsToggle');
        const speedSlider = document.getElementById('speedSlider');
        const velocityScaleEl = document.getElementById('velocityScale');
        const playPauseBtn = document.getElementById('playPause');
        const coordsToggle = document.getElementById('coordsToggle');

        function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

        function updateZoomFromSlider() {
            zoom = parseFloat(zoomSlider.value);
            zoomInput.value = zoom.toFixed(2);
            document.getElementById('zoomValue').textContent = zoom.toFixed(2) + 'x';
            document.getElementById('statusZoom').textContent = zoom.toFixed(2) + 'x';
            updateBodyPanels();
        }

        zoomInBtn.addEventListener('click', () => {
            let v = parseFloat(zoomSlider.value);
            v = Math.min(v * 1.15, parseFloat(zoomSlider.max));
            zoomSlider.value = v.toFixed(2);
            updateZoomFromSlider();
        });

        zoomOutBtn.addEventListener('click', () => {
            let v = parseFloat(zoomSlider.value);
            v = Math.max(v / 1.15, parseFloat(zoomSlider.min));
            zoomSlider.value = v.toFixed(2);
            updateZoomFromSlider();
        });

        zoomSlider.addEventListener('input', updateZoomFromSlider);
        zoomInput.addEventListener('change', () => {
            let v = clamp(parseFloat(zoomInput.value || 1), parseFloat(zoomSlider.min), parseFloat(zoomSlider.max));
            zoomSlider.value = v.toFixed(2);
            updateZoomFromSlider();
        });

        unitsToggle.addEventListener('click', () => {
            units = (units === 'km') ? 'AU' : 'km';
            unitsToggle.textContent = 'Units: ' + units;
            updateBodyPanels();
        });

        playPauseBtn.addEventListener('click', () => {
            animationRunning = !animationRunning;
            playPauseBtn.textContent = animationRunning ? '⏸ Pause' : '▶ Play';
        });

        coordsToggle.addEventListener('click', () => {
            showCoordinates = !showCoordinates;
            coordsToggle.classList.toggle('active');
        });

        canvas.addEventListener('wheel', (e) => {
            e.preventDefault();
            let v = parseFloat(zoomSlider.value);
            v *= (e.deltaY > 0) ? 0.92 : 1.08;
            v = clamp(v, parseFloat(zoomSlider.min), parseFloat(zoomSlider.max));
            zoomSlider.value = v.toFixed(2);
            updateZoomFromSlider();
        });

        // initialize zoom UI
        updateZoomFromSlider();

        function resetView() {
            zoom = 1;
            time = 0;
            zoomSlider.value = 1;
            zoomInput.value = '1.00';
            speedSlider.value = 1;
            updateZoomFromSlider();
        }

        // Helper: update sidebar panels (distances/units)
        function updateBodyPanels(currentBodies = currentFrameBodies) {
            const panels = document.querySelectorAll('#bodiesContainer .body-info');
            panels.forEach((panel, idx) => {
                const body = currentBodies[idx] || bodyMetadata[idx];
                const vals = panel.querySelectorAll('.info-value');
                // velocity
                if (vals[0]) vals[0].textContent = body.speed_km_s.toFixed(2) + ' km/s';
                // distance
                if (vals[1]) {
                    if (units === 'AU') {
                        vals[1].textContent = (body.distance_km / AU).toFixed(3) + ' AU';
                    } else {
                        vals[1].textContent = (body.distance_km / 1e6).toFixed(1) + 'M km';
                    }
                }
                // visual dim when hidden
                const smallThreshold = 4000; // km
                if (zoom < 0.5 && body.radius < smallThreshold) {
                    panel.style.opacity = 0.45;
                } else {
                    panel.style.opacity = 1.0;
                }
            });
        }

        // initialize panels after they are created

        function clamp(v,a,b){return Math.max(a, Math.min(b, v));}

        function draw() {
            const frameNow = performance.now();
            const deltaSeconds = Math.min((frameNow - lastAnimationTime) / 1000, 0.1);
            lastAnimationTime = frameNow;
            const centerX = canvas.width / 2;
            const centerY = canvas.height / 2;
            
            // zoom is handled by slider events
            timeSpeed = parseFloat(document.getElementById('speedSlider').value);
            
            ctx.fillStyle = '#000814';
            ctx.fillRect(0, 0, canvas.width, canvas.height - 30);
            
            // Draw grid
            ctx.strokeStyle = '#1a2a4a';
            ctx.lineWidth = 0.5;
            const gridSize = 50 * zoom;
            for (let x = centerX % gridSize; x < canvas.width; x += gridSize) {
                ctx.beginPath();
                ctx.moveTo(x, 0);
                ctx.lineTo(x, canvas.height - 40);
                ctx.stroke();
            }
            for (let y = centerY % gridSize; y < canvas.height - 40; y += gridSize) {
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(canvas.width, y);
                ctx.stroke();
            }

            const framePosition = Math.min(time / durationDays * (simulationFrames.length - 1), simulationFrames.length - 1);
            const lowerIndex = Math.floor(framePosition);
            const upperIndex = Math.min(lowerIndex + 1, simulationFrames.length - 1);
            const fraction = framePosition - lowerIndex;
            const firstStates = new Map(simulationFrames[lowerIndex].bodies.map(body => [body.name, body]));
            const secondStates = new Map(simulationFrames[upperIndex].bodies.map(body => [body.name, body]));
            const currentBodies = bodyMetadata.map(metadata => {
                const first = firstStates.get(metadata.name);
                const second = secondStates.get(metadata.name) || first;
                const x = first.x_km + (second.x_km - first.x_km) * fraction;
                const y = first.y_km + (second.y_km - first.y_km) * fraction;
                const vx = first.vx_km_s + (second.vx_km_s - first.vx_km_s) * fraction;
                const vy = first.vy_km_s + (second.vy_km_s - first.vy_km_s) * fraction;
                return {
                    ...metadata,
                    x_km: x,
                    y_km: y,
                    vx_km_s: vx,
                    vy_km_s: vy,
                    speed_km_s: Math.hypot(vx, vy),
                    distance_km: Math.hypot(x, y),
                };
            });
            currentFrameBodies = currentBodies;
            const sunFirst = firstStates.get('Sun');
            const sunSecond = secondStates.get('Sun') || sunFirst;
            const sunX = sunFirst.x_km + (sunSecond.x_km - sunFirst.x_km) * fraction;
            const sunY = sunFirst.y_km + (sunSecond.y_km - sunFirst.y_km) * fraction;
            const scale = Math.min(canvas.width, canvas.height) * 0.44 / maxDistanceKm * zoom;

            currentBodies.forEach((body, bodyIndex) => {
                ctx.strokeStyle = body.color + '33';
                ctx.lineWidth = 1;
                ctx.beginPath();
                for (let frameIndex = 0; frameIndex < simulationFrames.length; frameIndex++) {
                    const state = simulationFrames[frameIndex].bodies.find(item => item.name === body.name);
                    const pathX = centerX + state.x_km * scale;
                    const pathY = centerY - state.y_km * scale;
                    if (frameIndex === 0) ctx.moveTo(pathX, pathY);
                    else ctx.lineTo(pathX, pathY);
                }
                ctx.stroke();

                const x = centerX + body.x_km * scale;
                const y = centerY - body.y_km * scale;
                if (zoom < 0.5 && body.radius < 4000) return;

                ctx.fillStyle = body.color;
                const size = Math.max(2.5, Math.log(body.radius) / 2);
                ctx.beginPath();
                ctx.arc(x, y, size, 0, Math.PI * 2);
                ctx.fill();

                const velocityScale = parseFloat(velocityScaleEl.value) || 1.0;
                const arrowScale = velocityScale * zoom * 0.4;
                const arrowX = x + body.vx_km_s * arrowScale;
                const arrowY = y - body.vy_km_s * arrowScale;
                ctx.strokeStyle = 'rgba(140, 170, 220, 0.45)';
                ctx.setLineDash([3, 4]);
                ctx.beginPath();
                ctx.moveTo(x, y);
                ctx.lineTo(arrowX, arrowY);
                ctx.stroke();
                ctx.setLineDash([]);

                ctx.fillStyle = '#ffffff';
                ctx.font = '12px monospace';
                ctx.fillText(body.name, x + 8, y + 3);
                if (showCoordinates) {
                    ctx.fillStyle = '#00ff88';
                    ctx.font = '11px monospace';
                    ctx.fillText(`(${Math.round(x).toLocaleString()}, ${Math.round(y).toLocaleString()})`, x + 8, y + 18);
                    ctx.fillStyle = '#8caadc';
                    ctx.fillText(`${body.speed_km_s.toFixed(2)} km/s`, x + 8, y + 33);
                }
            });

            ctx.fillStyle = '#ffff00';
            ctx.beginPath();
            ctx.arc(centerX + sunX * scale, centerY - sunY * scale, 6, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = '#ffff00';
            ctx.font = '11px monospace';
            ctx.fillText('☀ Sun', centerX + sunX * scale + 10, centerY - sunY * scale - 5);

            updateBodyPanels(currentBodies);
            
            document.getElementById('timeDisplay').textContent = `Day ${time.toFixed(2)}`;
            document.getElementById('statusZoom').textContent = `${zoom.toFixed(1)}x`;
            document.getElementById('zoomValue').textContent = `${zoom.toFixed(1)}x`;
            document.getElementById('speedValue').textContent = `${timeSpeed.toFixed(1)}x`;
            
            if (animationRunning) {
                time = Math.min(durationDays, time + deltaSeconds * timeSpeed);
                if (time >= durationDays) animationRunning = false;
            }
            
            frameCount++;
            const fpsNow = Date.now();
            if (fpsNow - lastFrameTime >= 1000) {
                document.getElementById('fpsDisplay').textContent = frameCount;
                frameCount = 0;
                lastFrameTime = fpsNow;
            }
            
            requestAnimationFrame(draw);
        }
        
        canvas.addEventListener('mousemove', (e) => {
            document.getElementById('mouseCoords').textContent = `${Math.round(e.offsetX).toLocaleString()}, ${Math.round(e.offsetY).toLocaleString()}`;
        });
        
        const container = document.getElementById('bodiesContainer');
        bodyMetadata.forEach(body => {
            const panel = document.createElement('div');
            panel.className = 'body-info';
            panel.id = 'panel-' + body.name.replace(/\s+/g,'_');
            panel.innerHTML = `
                <div class="body-name" style="color: ${body.color}">${body.name}</div>
                <div class="info-row">
                    <span class="info-label">Velocity:</span>
                    <span class="info-value">${body.velocity.toFixed(2)} km/s</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Distance:</span>
                    <span class="info-value">${(body.distance/1e6).toFixed(0)}M km</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Period:</span>
                    <span class="info-value">${body.period.toFixed(1)}d</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Radius:</span>
                    <span class="info-value">${body.radius.toFixed(0)} km</span>
                </div>
            `;
            container.appendChild(panel);
        });
        
        // Update panels to reflect current units and zoom
        updateBodyPanels();

        draw();
    </script>
</body>
</html>
        """
        
        frames = self.animator.generate_animation(duration_days=365.0, frames_count=366)
        body_metadata = []
        for name, body in self.bodies.items():
            body_metadata.append({
                'name': name,
                'distance': body['distance'],
                'distance_km': body['distance'],
                'period': body['period'],
                'velocity': body['velocity'],
                'speed_km_s': body['velocity'],
                'radius': body['radius'],
                'color': body['color'],
            })
        max_distance_km = max(
            math.hypot(body['x_km'], body['y_km'])
            for frame in frames
            for body in frame['bodies']
        )

        html = html.replace('BODIES_DATA_PLACEHOLDER', json.dumps(body_metadata, separators=(',', ':')))
        html = html.replace('N_BODY_FRAMES_PLACEHOLDER', json.dumps(frames, separators=(',', ':')))
        html = html.replace(
            'SIMULATION_METADATA_PLACEHOLDER',
            json.dumps(self.animator.simulation_metadata, separators=(',', ':'))
        )
        html = html.replace('MAX_DISTANCE_PLACEHOLDER', str(max(max_distance_km, 1.0)))
        
        with open(output_file, 'w') as f:
            f.write(html)
