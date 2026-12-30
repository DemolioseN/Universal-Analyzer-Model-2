"""Generate the starter orbital page using the shared N-body visualizer."""

import argparse
import sys
import tempfile
import webbrowser
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.advanced_cli import generate_visualization


DEFAULT_BODIES = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
_SHARED_VISUALIZER = None


def _get_shared_visualizer():
    global _SHARED_VISUALIZER
    if _SHARED_VISUALIZER is None:
        _SHARED_VISUALIZER = generate_visualization(DEFAULT_BODIES)
    return _SHARED_VISUALIZER


def generate_html(body_names=None):
    """Build the same sampled N-body visualization as the main advanced CLI."""
    visualizer = generate_visualization(body_names or DEFAULT_BODIES)
    with tempfile.TemporaryDirectory() as temp_dir:
        output_path = Path(temp_dir) / "orbital_visualization.html"
        visualizer.create_advanced_html_visualization(str(output_path))
        return output_path.read_text(encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(__file__).with_name("orbital_visualization.html")),
        help="HTML output path",
    )
    parser.add_argument("--bodies", nargs="+", default=DEFAULT_BODIES)
    parser.add_argument("--no-open", action="store_true", help="Generate HTML without opening a browser")
    args = parser.parse_args()

    output_path = Path(args.output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(generate_html(args.bodies), encoding="utf-8")
    print(f"N-body orbital visualization created: {output_path}")
    if not args.no_open:
        webbrowser.open(output_path.as_uri())


if __name__ == "__main__":
    main()
"""
Advanced space orbital visualization with zoom, coordinates, and speed calculations
Opens as interactive HTML in browser
"""
import math
import json
import webbrowser
import os

class Vector3D:
    """3D vector operations"""
    def __init__(self, x, y, z=0):
        self.x = x
        self.y = y
        self.z = z
    
    def distance_to(self, other):
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2 + (self.z - other.z)**2)
    
    def magnitude(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)

# Celestial bodies data (real NASA/JPL orbital parameters)
BODIES = {
    'Sun': {
        'radius': 696000,
        'color': '#FDB813',
        'x': 0, 'y': 0,
        'vx': 0, 'vy': 0,
        'mass': 1.989e30
    },
    'Mercury': {
        'radius': 3839,
        'color': '#8C7853',
        'a': 57.909e6,  # semi-major axis (km)
        'e': 0.2056,    # eccentricity
        'mass': 3.285e23
    },
    'Venus': {
        'radius': 6052,
        'color': '#FFC649',
        'a': 108.209e6,
        'e': 0.0067,
        'mass': 4.867e24
    },
    'Earth': {
        'radius': 6371,
        'color': '#4A90E2',
        'a': 149.596e6,
        'e': 0.0167,
        'mass': 5.972e24
    },
    'Mars': {
        'radius': 3389,
        'color': '#E27B58',
        'a': 227.923e6,
        'e': 0.0934,
        'mass': 6.417e23
    },
    'Jupiter': {
        'radius': 69911,
        'color': '#C88B3A',
        'a': 778.57e6,
        'e': 0.0489,
        'mass': 1.898e27
    },
    'Saturn': {
        'radius': 58232,
        'color': '#FAD5A5',
        'a': 1.434e9,
        'e': 0.0565,
        'mass': 5.683e26
    },
}

def calculate_orbital_position(body_name, time_seconds, start_angle=0):
    """Return the position from the shared N-body simulation in kilometers."""
    body = BODIES[body_name]
    if body_name == 'Sun':
        return Vector3D(0, 0, 0)
    position = _get_shared_visualizer().calculate_orbital_position(body_name, time_seconds / 86400.0)
    return Vector3D(position.x, position.y, position.z)

def calculate_orbital_velocity(body_name, position):
    """Return the initial N-body speed in kilometers per second."""
    if body_name == 'Sun':
        return Vector3D(0, 0, 0)

    velocity, _ = _get_shared_visualizer().calculate_orbital_velocity_vector(body_name, 0.0)
    return velocity.magnitude()

def _legacy_generate_kepler_html():
    """Generate interactive HTML with all features"""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Advanced Orbital Mechanics Visualizer</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Courier New', monospace;
            background: #000814;
            color: #fff;
            overflow: hidden;
        }
        
        .container {
            display: flex;
            height: 100vh;
        }
        
        #canvas {
            flex: 1;
            background: #000814;
            border-right: 2px solid #00d9ff;
        }
        
        .sidebar {
            width: 350px;
            background: #001a33;
            border-left: 2px solid #00d9ff;
            display: flex;
            flex-direction: column;
            overflow-y: auto;
        }
        
        .panel {
            padding: 15px;
            border-bottom: 1px solid #00d9ff;
        }
        
        .panel-title {
            font-size: 14px;
            font-weight: bold;
            color: #00d9ff;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        
        .zoom-control {
            display: flex;
            gap: 5px;
            align-items: center;
            margin-bottom: 10px;
        }
        
        button {
            background: #00d9ff;
            color: #000814;
            border: none;
            padding: 8px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-weight: bold;
            font-family: 'Courier New', monospace;
            transition: all 0.2s;
        }
        
        button:hover {
            background: #00ffff;
            transform: scale(1.05);
        }
        
        button:active {
            transform: scale(0.95);
        }
        
        input[type="range"] {
            flex: 1;
            cursor: pointer;
        }
        
        input[type="number"] {
            width: 80px;
            padding: 5px;
            background: #002a4d;
            border: 1px solid #00d9ff;
            color: #00d9ff;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
        }
        
        .info-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            font-size: 12px;
        }
        
        .info-item {
            background: #002a4d;
            padding: 8px;
            border-radius: 4px;
            border-left: 3px solid #00d9ff;
        }
        
        .info-label {
            color: #00d9ff;
            font-size: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .info-value {
            color: #00ff00;
            font-weight: bold;
            font-size: 13px;
            margin-top: 3px;
        }
        
        .body-list {
            max-height: 300px;
            overflow-y: auto;
        }
        
        .body-item {
            padding: 10px;
            background: #002a4d;
            margin-bottom: 5px;
            border-radius: 4px;
            border-left: 3px solid #00d9ff;
            cursor: pointer;
            transition: all 0.2s;
            font-size: 11px;
        }
        
        .body-item:hover {
            background: #003d66;
            border-left-color: #00ff00;
        }
        
        .body-item.selected {
            background: #004d7a;
            border-left-color: #00ff00;
        }
        
        .body-name {
            font-weight: bold;
            color: #00ff00;
        }
        
        .body-data {
            margin-top: 5px;
            font-size: 10px;
            color: #88ccff;
        }
        
        .toggle-button {
            padding: 6px 10px;
            font-size: 12px;
            margin-right: 5px;
        }
        
        .speed-display {
            font-size: 14px;
            color: #ff6b6b;
            font-weight: bold;
            margin: 10px 0;
        }
        
        ::-webkit-scrollbar {
            width: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #001a33;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #00d9ff;
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: #00ffff;
        }
    </style>
</head>
<body>
    <div class="container">
        <canvas id="canvas"></canvas>
        
        <div class="sidebar">
            <!-- Zoom Controls -->
            <div class="panel">
                <div class="panel-title">🔍 Zoom Controls</div>
                <div class="zoom-control">
                    <button onclick="decreaseZoom()">−</button>
                    <input type="range" id="zoomSlider" min="0.1" max="10" step="0.1" value="1" onchange="updateZoom(this.value)">
                    <button onclick="increaseZoom()">+</button>
                </div>
                <input type="number" id="zoomInput" value="1" min="0.1" max="10" step="0.1" onchange="updateZoom(this.value)">
                <div style="font-size: 11px; color: #00d9ff; margin-top: 8px;">
                    Current: <span id="zoomValue">1.0</span>x
                </div>
            </div>
            
            <!-- Units & Display -->
            <div class="panel">
                <div class="panel-title">⚙️ Display Options</div>
                <button onclick="toggleUnits()" class="toggle-button">Units: <span id="unitText">km</span></button>
                <button onclick="toggleVelocity()" class="toggle-button">Vectors: <span id="velText">ON</span></button>
            </div>
            
            <!-- Speed Control -->
            <div class="panel">
                <div class="panel-title">⏱️ Speed Control</div>
                <div class="zoom-control">
                    <button onclick="decreaseSpeed()">−</button>
                    <input type="range" id="speedSlider" min="0.00001" max="1" step="0.00001" value="0.0001" onchange="updateSpeed(this.value)">
                    <button onclick="increaseSpeed()">+</button>
                </div>
                <input type="number" id="speedInput" value="0.0001" min="0.00001" max="1" step="0.00001" onchange="updateSpeed(this.value)">
                <div style="font-size: 11px; color: #00d9ff; margin-top: 8px;">
                    Multiplier: <span id="speedValue">0.0001</span>x<br>
                    <span style="font-size: 10px; color: #88ccff;">1 sec = <span id="dayValue">0.0001</span> days</span>
                </div>
            </div>
            
            <!-- Coordinates -->
            <div class="panel">
                <div class="panel-title">📍 Coordinates</div>
                <div class="info-grid">
                    <div class="info-item">
                        <div class="info-label">X Position</div>
                        <div class="info-value" id="coordX">0 km</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Y Position</div>
                        <div class="info-value" id="coordY">0 km</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Distance (Sun)</div>
                        <div class="info-value" id="coordDist">0 km</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Angle</div>
                        <div class="info-value" id="coordAngle">0°</div>
                    </div>
                </div>
            </div>
            
            <!-- Speed & Acceleration -->
            <div class="panel">
                <div class="panel-title">⚡ Physics</div>
                <div class="speed-display">
                    Velocity: <span id="speedValue">0.00</span> km/s
                </div>
                <div class="info-item">
                    <div class="info-label">Acceleration</div>
                    <div class="info-value" id="accelValue">0.00 m/s²</div>
                </div>
            </div>
            
            <!-- Celestial Bodies -->
            <div class="panel">
                <div class="panel-title">🌍 Celestial Bodies</div>
                <div class="body-list" id="bodyList"></div>
            </div>
        </div>
    </div>
    
    <script>
        const canvas = document.getElementById('canvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = window.innerWidth - 350;
        canvas.height = window.innerHeight;
        
        const bodies = """ + json.dumps(BODIES) + """;
        
        let zoomLevel = 1;
        let showVelocity = true;
        let useAU = false;
        let selectedBody = 'Earth';
        let animationTime = 0;
        let animationSpeed = 1;
        
        const AU_TO_KM = 149.596e6;
        
        function getPixelSize(kmSize) {
            const maxDim = Math.min(canvas.width, canvas.height);
            const scale = maxDim / (2e9 * zoomLevel);
            return Math.max(kmSize * scale, 2);
        }
        
        function getCanvasPosition(kmX, kmY) {
            const maxDim = Math.min(canvas.width, canvas.height);
            const scale = maxDim / (2e9 * zoomLevel);
            return {
                x: canvas.width/2 + kmX * scale,
                y: canvas.height/2 - kmY * scale
            };
        }
        
        function calculateOrbitalPosition(bodyName, time) {
            const body = bodies[bodyName];
            if (bodyName === 'Sun') return { x: 0, y: 0 };
            
            const a = body.a;
            const e = body.e;
            const GM = 1.327e20;
            const period = 2 * Math.PI * Math.sqrt(a**3 / GM);
            
            const meanAnom = 2 * Math.PI * (time % period) / period;
            
            let eccAnom = meanAnom;
            for (let i = 0; i < 5; i++) {
                eccAnom = meanAnom + e * Math.sin(eccAnom);
            }
            
            const trueAnom = 2 * Math.atan2(
                Math.sqrt(1 + e) * Math.sin(eccAnom/2),
                Math.sqrt(1 - e) * Math.cos(eccAnom/2)
            );
            
            const r = a * (1 - e**2) / (1 + e * Math.cos(trueAnom));
            
            return {
                x: r * Math.cos(trueAnom),
                y: r * Math.sin(trueAnom),
                r: r,
                angle: trueAnom * 180 / Math.PI
            };
        }
        
        function calculateOrbitalVelocity(bodyName, pos) {
            const body = bodies[bodyName];
            const a = body.a;
            const r = Math.sqrt(pos.x**2 + pos.y**2);
            const GM = 1.327e20;
            const v = Math.sqrt(GM * (2/r - 1/a));
            return v;
        }
        
        function calculateAcceleration(bodyName, pos) {
            const r = Math.sqrt(pos.x**2 + pos.y**2);
            const GM = 1.327e20;
            const a = GM / (r**2);
            return a * 1000; // convert to m/s²
        }
        
        function drawOrbit(bodyName, color) {
            const body = bodies[bodyName];
            if (bodyName === 'Sun') return;
            
            ctx.strokeStyle = 'rgba(0, 217, 255, 0.2)';
            ctx.lineWidth = 1;
            ctx.beginPath();
            
            for (let i = 0; i <= 360; i++) {
                const a = body.a;
                const e = body.e;
                const angle = i * Math.PI / 180;
                const r = a * (1 - e**2) / (1 + e * Math.cos(angle));
                const x = r * Math.cos(angle);
                const y = r * Math.sin(angle);
                const pos = getCanvasPosition(x, y);
                
                if (i === 0) ctx.moveTo(pos.x, pos.y);
                else ctx.lineTo(pos.x, pos.y);
            }
            ctx.stroke();
        }
        
        function drawVelocityVector(pos, bodyName) {
            if (!showVelocity) return;
            
            const v = calculateOrbitalVelocity(bodyName, pos);
            const r = Math.sqrt(pos.x**2 + pos.y**2);
            
            const angle = Math.atan2(pos.y, pos.x);
            const vx = -v * 1e6 * Math.sin(angle);
            const vy = v * 1e6 * Math.cos(angle);
            
            const canvasPos = getCanvasPosition(pos.x, pos.y);
            const scale = 5e-8 * zoomLevel;
            const endX = canvasPos.x + vx * scale;
            const endY = canvasPos.y + vy * scale;
            
            ctx.strokeStyle = '#ff6b6b';
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(canvasPos.x, canvasPos.y);
            ctx.lineTo(endX, endY);
            ctx.stroke();
            
            const headlen = 10;
            const angle2 = Math.atan2(endY - canvasPos.y, endX - canvasPos.x);
            ctx.fillStyle = '#ff6b6b';
            ctx.beginPath();
            ctx.moveTo(endX, endY);
            ctx.lineTo(endX - headlen * Math.cos(angle2 - Math.PI/6), endY - headlen * Math.sin(angle2 - Math.PI/6));
            ctx.lineTo(endX - headlen * Math.cos(angle2 + Math.PI/6), endY - headlen * Math.sin(angle2 + Math.PI/6));
            ctx.closePath();
            ctx.fill();
        }
        
        function drawCoordinatesOnCanvas(pos, bodyName) {
            const canvasPos = getCanvasPosition(pos.x, pos.y);
            const distDisplay = useAU ? (Math.sqrt(pos.x**2 + pos.y**2) / AU_TO_KM).toFixed(2) + ' AU' : 
                                        (Math.sqrt(pos.x**2 + pos.y**2) / 1e6).toFixed(2) + 'M km';
            
            ctx.fillStyle = '#00d9ff';
            ctx.font = '11px Courier New';
            ctx.fillText(bodyName, canvasPos.x + 15, canvasPos.y - 5);
            ctx.font = '10px Courier New';
            ctx.fillText(distDisplay, canvasPos.x + 15, canvasPos.y + 8);
        }
        
        let lastTime = Date.now();
        
        function animate() {
            ctx.fillStyle = '#000814';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            // Real-time calculation with speed multiplier
            const now = Date.now();
            const deltaTime = (now - lastTime) / 1000; // seconds since last frame
            lastTime = now;
            
            // Add real seconds * speed multiplier (1 second = 1 day of orbital motion * speed)
            animationTime += deltaTime * 86400 * animationSpeed;
            
            // Draw orbits
            for (const bodyName in bodies) {
                if (bodyName !== 'Sun') {
                    drawOrbit(bodyName, bodies[bodyName].color);
                }
            }
            
            // Draw Sun
            const sunPos = getCanvasPosition(0, 0);
            ctx.fillStyle = bodies.Sun.color;
            ctx.beginPath();
            ctx.arc(sunPos.x, sunPos.y, getPixelSize(bodies.Sun.radius), 0, Math.PI*2);
            ctx.fill();
            ctx.fillStyle = '#FDB813';
            ctx.font = 'bold 12px Courier New';
            ctx.fillText('☉ Sun', sunPos.x + 15, sunPos.y + 5);
            
            // Draw planets
            for (const bodyName in bodies) {
                if (bodyName === 'Sun') continue;
                
                const pos = calculateOrbitalPosition(bodyName, animationTime);
                const canvasPos = getCanvasPosition(pos.x, pos.y);
                
                ctx.fillStyle = bodies[bodyName].color;
                ctx.beginPath();
                ctx.arc(canvasPos.x, canvasPos.y, getPixelSize(bodies[bodyName].radius), 0, Math.PI*2);
                ctx.fill();
                
                drawVelocityVector(pos, bodyName);
                drawCoordinatesOnCanvas(pos, bodyName);
                
                // Update selected body info
                if (bodyName === selectedBody) {
                    const v = calculateOrbitalVelocity(bodyName, pos);
                    const a = calculateAcceleration(bodyName, pos);
                    const dist = Math.sqrt(pos.x**2 + pos.y**2);
                    
                    document.getElementById('coordX').textContent = (pos.x/1e6).toFixed(2) + ' M km';
                    document.getElementById('coordY').textContent = (pos.y/1e6).toFixed(2) + ' M km';
                    document.getElementById('coordDist').textContent = (dist/1e6).toFixed(2) + ' M km';
                    document.getElementById('coordAngle').textContent = pos.angle.toFixed(1) + '°';
                    document.getElementById('speedValue').textContent = v.toFixed(2);
                    document.getElementById('accelValue').textContent = a.toFixed(2);
                }
            }
            
            requestAnimationFrame(animate);
        }
        
        function updateZoom(value) {
            zoomLevel = parseFloat(value);
            document.getElementById('zoomSlider').value = zoomLevel;
            document.getElementById('zoomInput').value = zoomLevel;
            document.getElementById('zoomValue').textContent = zoomLevel.toFixed(1);
        }
        
        function increaseZoom() {
            updateZoom(Math.min(zoomLevel + 0.5, 10));
        }
        
        function decreaseZoom() {
            updateZoom(Math.max(zoomLevel - 0.5, 0.1));
        }
        
        function toggleUnits() {
            useAU = !useAU;
            document.getElementById('unitText').textContent = useAU ? 'AU' : 'km';
        }
        
        function toggleVelocity() {
            showVelocity = !showVelocity;
            document.getElementById('velText').textContent = showVelocity ? 'ON' : 'OFF';
        }
        
        function updateSpeed(value) {
            animationSpeed = parseFloat(value);
            document.getElementById('speedSlider').value = animationSpeed;
            document.getElementById('speedInput').value = animationSpeed;
            document.getElementById('speedValue').textContent = animationSpeed.toFixed(6);
            document.getElementById('dayValue').textContent = animationSpeed.toFixed(6);
        }
        
        function increaseSpeed() {
            updateSpeed(Math.min(animationSpeed * 2, 1));
        }
        
        function decreaseSpeed() {
            updateSpeed(Math.max(animationSpeed / 2, 0.00001));
        }
        
        // Build body list
        const bodyList = document.getElementById('bodyList');
        for (const bodyName in bodies) {
            if (bodyName === 'Sun') continue;
            const item = document.createElement('div');
            item.className = 'body-item' + (bodyName === 'Earth' ? ' selected' : '');
            item.onclick = () => {
                document.querySelectorAll('.body-item').forEach(b => b.classList.remove('selected'));
                item.classList.add('selected');
                selectedBody = bodyName;
            };
            const body = bodies[bodyName];
            item.innerHTML = `
                <div class="body-name" style="color: ${body.color}">● ${bodyName}</div>
                <div class="body-data">
                    Radius: ${(body.radius/1000).toFixed(0)}k km<br>
                    Orbit: ${(body.a/1e6).toFixed(1)}M km
                </div>
            `;
            bodyList.appendChild(item);
        }
        
        window.addEventListener('resize', () => {
            canvas.width = window.innerWidth - 350;
            canvas.height = window.innerHeight;
        });
        
        animate();
    </script>
</body>
</html>
"""
    
    return html

def _legacy_main():
    html = generate_html()
    
    with open('orbital_visualization.html', 'w') as f:
        f.write(html)
    
    print("✓ Advanced orbital visualization created: orbital_visualization.html")
    print("Opening in browser...")
    
    file_path = os.path.abspath('orbital_visualization.html')
    webbrowser.open('file://' + file_path)

if __name__ == "__main__":
    main()
