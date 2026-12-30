# Universal Analyzer and Orbital Mechanics Demo

This repository contains two related learning projects:

1. A Python source-code analyzer for inspecting files and directories.
2. An experimental orbital mechanics model, with a Python 3D N-body engine and a separate interactive 2D browser simulation.

The orbital work is intended for education and experimentation. It is not a precision ephemeris, collision warning, or mission-planning system.

## Contents

- `src/analyzer.py`, `src/metrics.py`, and `src/cli.py`: Python code analysis and report generation.
- `src/space_predictor.py`: `SpaceObject` data model, scalar prediction helpers, and NumPy-based 3D mutual-gravity simulation.
- `src/space_cli.py`: command-line examples for the scalar space-analysis helpers.
- `live_lagrange_sim.html`: standalone browser-based 2D solar-system demonstration. It does not call the Python engine.
- `tests/`: automated tests.
- `examples/`: runnable examples.

## Requirements and Installation

Python 3.7 or newer is declared in the package metadata. NumPy is required by the orbital module; the package installation declares it automatically.

```bash
git clone <repository-url>
cd <repository-directory>
python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the project in editable mode:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

Install the test and development tools listed in `requirements.txt` when needed:

```bash
python -m pip install -r requirements.txt
```

## Run the Orbital Demo

Open `live_lagrange_sim.html` directly in a modern browser. It is a static HTML file and does not require a web server or Python backend.

The Python-generated orbital pages use the shared `SpacePredictor` mutual-gravity engine. Regenerate them with:

```bash
python src/animation_cli.py solar-system
python src/advanced_cli.py generate --output advanced_visualization.html
python starter-project/orbital_viz.py --no-open
```

These commands produce `solar_system_visualization.html`, `advanced_visualization.html`, and `starter-project/orbital_visualization.html`. Their layouts differ, but their animation coordinates, velocities, and trajectories come from the same N-body integrator and shared `CelestialDatabase`.

The browser demo includes Solar System, Inner Planets, Outer Planets, and Lagrange Demo presets. Its controls include pause/resume, reset, speed, zoom, trails, future-path length, labels, canvas panning, and Earth view. Earth view draws positions relative to Earth to illustrate apparent motion, including retrograde loops; it does not change the simulated forces.

The displayed body sizes and some moon separations are visually adjusted for readability. The canvas is not to scale.

The Python-generated visualizers build synthetic initial states from the database's orbital elements, place bodies at deterministic points along their orbits, and integrate forward. These are not current JPL ephemeris state vectors; they are useful for comparing model behavior and visualizing mutual perturbations, not for precise dated forecasts.

## Orbital Model

### State and Units

`SpaceObject` stores a body's name, mass, optional scalar orbital metadata, an optional 3D position, and an optional 3D velocity. For the mutual-gravity simulator, use:

- Mass in kilograms (kg).
- Position vectors in meters (m).
- Velocity vectors in meters per second (m/s).
- Time step in seconds (s).
- Gravitational constant in m^3 kg^-1 s^-2; the default is `6.674e-11`.

Supply `position` and `velocity_vector` explicitly for simulations. If they are omitted, `add_object()` converts the scalar `distance` and `velocity` using magnitude-based unit guesses (small distances and speeds are assumed to be km and km/s). Explicit vectors avoid that ambiguity.

### Mutual Gravity

Every object attracts every other object. For body `i`, the acceleration is computed as:

```text
a_i = G * sum over j != i of [m_j * (r_j - r_i) / (|r_j - r_i|^2 + epsilon^2)^(3/2)]
```

Here `r` is position, `m` is mass, `G` is the gravitational constant, and `epsilon` is the softening length. Softening prevents singular accelerations at zero separation; it is a numerical parameter, not a physical radius or collision model.

The NumPy implementation processes destination bodies in blocks. This limits temporary-array memory, but every body pair is still evaluated: runtime is O(N^2), while temporary memory is approximately O(block_size * N). Blocking does not make the calculation linear-time.

### Velocity Verlet Integration

The integrator advances positions and velocities in two acceleration evaluations per time step:

```text
r_next = r + v * dt + 0.5 * a * dt^2
a_next = acceleration(r_next)
v_next = v + 0.5 * (a + a_next) * dt
```

This is a time-reversible, second-order method that is generally useful for gravitational systems. Its accuracy still depends on appropriate initial conditions and a sufficiently small time step. A large time step can miss close encounters or distort an orbit.

`simulate_mutual_gravity()` returns the body names, the initial and subsequent position states, the final velocities, the time-step size, and the total simulated time (for systems with two or more bodies).

Position and velocity histories both include the initial state and every integration step. A single-body simulation preserves its supplied position and velocity.

### Minimal Python Example

This example uses explicit SI state vectors and a two-body Sun-Earth system:

```python
from src.space_predictor import SpaceObject, SpacePredictor

simulation = SpacePredictor()
simulation.add_object(SpaceObject(
    name="Sun",
    mass=1.98847e30,
    position=(0.0, 0.0, 0.0),
    velocity_vector=(0.0, 0.0, 0.0),
))
simulation.add_object(SpaceObject(
    name="Earth",
    mass=5.972e24,
    position=(1.496e11, 0.0, 0.0),
    velocity_vector=(0.0, 29_780.0, 0.0),
))

result = simulation.simulate_mutual_gravity(
    dt=3600.0,
    steps=24,
    softening=1e-6,
    block_size=256,
)

earth_positions = [state[1] for state in result["positions"]]
print("Simulated seconds:", result["time_seconds"])
print("Earth final position (m):", earth_positions[-1])
```

`positions[0]` is the initial state; each later entry is one integration step. The example uses a fixed initial Sun velocity of zero, so the system's center of mass is not initially at rest. For long-term scientific comparisons, initialize the system barycentrically and validate energy and momentum behavior.

### Lagrange Demonstration

`SpacePredictor.build_lagrange_demo()` constructs a simplified Sun-Earth-Trojan configuration. The Trojan starts 60 degrees ahead of Earth at the same orbital radius and approximate circular speed, near the Sun-Earth L4 geometry. It is a demonstration setup, not an ephemeris fit or proof of long-term stability.

## Visualization Models and Data Limitations

The generated Python viewers consume N-body frames from `SpaceAnimator` and `AdvancedSpaceVisualizer`. `live_lagrange_sim.html` is a standalone 2D JavaScript implementation of the same pairwise-gravity/Velocity-Verlet approach; it does not call the Python engine:

- It initializes 2D positions and circular-orbit velocities from hard-coded body masses, orbital radii, periods, and phase offsets.
- It then applies pairwise Newtonian gravity and a Velocity Verlet-style step in the browser.
- Predictive paths are generated by integrating a copy of the current browser state forward.
- Moon orbit rings, moon separation, body radii, and axis markers are display aids; they are not all drawn to physical scale.
- Earth view subtracts Earth's position at render time. It does not put Earth at the center of the physical integration.
- The live epoch is the browser's start timestamp. The "Live current state" control reinitializes the preset using the local clock; it does not download current planetary positions from NASA, JPL, or another ephemeris service.

For real current positions, a future version should import timestamped state vectors from a reliable ephemeris source, record the reference frame and time scale, and initialize the integration from those vectors. The current preset data is illustrative and should not be treated as an accurate forecast of the real Solar System.

## Other Space Helpers

`SpacePredictor` also exposes `predict_orbital_position`, `predict_trajectory`, `predict_collision_risk`, `analyze_orbital_stability`, and `predict_escape_velocity`. These are separate scalar/demo helpers; they do not call `simulate_mutual_gravity()`.

The scalar position and trajectory helpers are legacy/demo utilities, not the N-body integrator. In the current implementation, `predict_orbital_position()` does not advance an object with a nonzero position by `days_ahead`; `predict_trajectory()` relies on that helper and therefore is not a propagated trajectory. The collision-risk and stability outputs are heuristic scores, not probabilities or physical stability proofs. Do not use these helpers for spacecraft operations, conjunction assessment, or safety decisions. The mutual-gravity integrator is the more physical component, but it still requires trustworthy initial state vectors and independent validation.

The command-line helper can be explored with:

```bash
python src/space_cli.py --help
python src/space_cli.py sample
python src/space_cli.py predict --object Moon --days 30
```

## Python Code Analyzer

The original analyzer can inspect Python files and directories and write text or JSON reports:

```bash
python -m src.cli analyze --file examples/example_analysis.py --format text --output analysis_report.txt
python -m src.cli analyze --directory src/ --format json --output analysis_results.json
```

The installed `analyzer` command is also available after `pip install -e .`.

### Optional AI Explanation

AI explanations are optional and work with an OpenAI-compatible chat-completions endpoint. Normal analysis does not make network requests. Configure the endpoint and model explicitly:

```bash
export ANALYZER_AI_BASE_URL="https://your-provider.example/v1"
export ANALYZER_AI_MODEL="your-model-name"
export ANALYZER_AI_API_KEY="your-key"
```

For a local OpenAI-compatible server, use its local URL (for example, `http://localhost:11434/v1`) and omit the API key if the server does not require one. Remote endpoints must use HTTPS. Never commit API keys; enter them into your shell environment or a local ignored environment file.

Request an explanation for one file:

```bash
python -m src.cli analyze --file src/analyzer.py --ai-explain --format text --output analysis_report.txt
```

By default, the request contains structured analyzer findings and metadata such as the file name, function names, line ranges, and complexity scores, but not source code or absolute directory paths. To explicitly send bounded excerpts for complex functions, add `--include-source`. This option requires `--ai-explain`; the current AI mode supports one file at a time. If the endpoint is unavailable or returns invalid data, the analyzer still writes its deterministic report and prints a warning. AI requests time out after 90 seconds by default; set `ANALYZER_AI_TIMEOUT_SECONDS` to an integer from 5 to 180 for slower or faster local models.

AI output is constrained to cite finding IDs supplied by the analyzer. Citation validation rejects unknown IDs, cross-finding claims, and unsupported quality/refactoring claims when source was not supplied. It cannot verify every claim against source code; even source-aware explanations may misdescribe syntax, so review suggestions before acting on them.

### Evaluating AI Explanations

The checked-in fixtures cover a branch-heavy function, nested functions, and a simple function. First run the deterministic fixture tests without network access:

```bash
python -m pytest tests/test_ai_evaluation.py tests/test_ai_explainer.py -q
```

Then, with the endpoint environment variables configured, run:

```bash
python examples/evaluate_ai_explainer.py --output ai_eval_results.json
```

Add `--include-source` only when you want to test the source-sharing path. The report records citation coverage, elapsed time, and provider token usage when available. To estimate cost, optionally set `ANALYZER_AI_INPUT_USD_PER_1M` and `ANALYZER_AI_OUTPUT_USD_PER_1M` to that provider's current rates. The `human_review` fields are intentionally blank: review whether each explanation is grounded, useful, actionable, and free of unsupported claims before expanding the feature.

## Tests

Install the development dependencies, then run:

```bash
python -m pytest -q
```

The current tests cover selected analysis behavior, basic mutual-gravity integration, and construction of the Lagrange demonstration. They do not establish precision against astronomical ephemerides or validate long-duration energy conservation.

## Recommended Development Roadmap

1. **Make the physics testable:** validate input units and masses, fix edge cases, and add tests for momentum, energy drift, time-step convergence, and known two-body orbits.
2. **Use real initial conditions:** add an ephemeris import with explicit UTC/TT time, coordinate frame, and units; keep synthetic presets as teaching examples.
3. **Connect the browser and Python engines:** expose a small local API or shared data format so both views use the same initial conditions and integrator.
4. **Improve scientific features:** add 3D visualization, eccentric/inclined orbits, collision/radius handling, and comparison against trusted reference trajectories.
5. **Optimize only after benchmarking:** profile realistic system sizes, then consider Barnes-Hut or another approximation if all-pairs O(N^2) computation becomes the bottleneck.

## Publishing Notes

Before publishing, choose and add a `LICENSE` file. The current setup metadata advertises MIT, but this repository does not yet include a license text. Add the repository URL and author contact to `setup.py`; setuptools currently warns that both metadata fields are missing. Also review `.gitignore`: its broad `*.json` and `*.txt` patterns can hide data or documentation files that you may intend to commit.
