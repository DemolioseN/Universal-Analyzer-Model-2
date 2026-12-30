"""Import dated state vectors from the JPL Horizons API."""

from __future__ import annotations

import csv
import json
import math
from datetime import date, datetime, timezone
from io import StringIO
from pathlib import Path
from typing import Dict, Mapping, Optional, Union
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


HORIZONS_API_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"
SOLAR_SYSTEM_BARYCENTER = "500@0"
DEFAULT_TIMEOUT_SECONDS = 20
DEFAULT_TARGET_IDS = {
    "Sun": "10",
    "Mercury": "199",
    "Venus": "299",
    "Earth": "399",
    "Moon": "301",
    "Mars": "499",
    "Jupiter": "599",
    "Saturn": "699",
    "Uranus": "799",
    "Neptune": "899",
}


class EphemerisError(RuntimeError):
    """Raised when JPL Horizons cannot provide a usable state vector."""


def load_horizons_snapshot(path: Union[str, Path]) -> Dict:
    """Load and validate a previously exported Horizons snapshot JSON file."""
    try:
        snapshot = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise EphemerisError(f"Could not read a valid Horizons snapshot from {path}.") from error

    metadata = snapshot.get("metadata") if isinstance(snapshot, dict) else None
    states = snapshot.get("states") if isinstance(snapshot, dict) else None
    if not isinstance(metadata, dict) or metadata.get("source") != "NASA/JPL Horizons API":
        raise EphemerisError("Snapshot metadata does not identify a JPL Horizons source.")
    if not isinstance(states, dict) or not states:
        raise EphemerisError("Snapshot contains no state vectors.")
    for name, state in states.items():
        if not isinstance(state, dict):
            raise EphemerisError(f"Snapshot state for {name} is invalid.")
        for field in ("position_m", "velocity_m_s"):
            vector = state.get(field)
            if not isinstance(vector, list) or len(vector) != 3:
                raise EphemerisError(f"Snapshot state for {name} has no valid {field} vector.")
            try:
                valid = all(math.isfinite(float(value)) for value in vector)
            except (TypeError, ValueError):
                valid = False
            if not valid:
                raise EphemerisError(f"Snapshot state for {name} has non-finite {field} values.")
    return snapshot


def _format_epoch(epoch: Union[str, date, datetime]) -> str:
    if isinstance(epoch, datetime):
        if epoch.tzinfo is None:
            epoch = epoch.replace(tzinfo=timezone.utc)
        return epoch.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(epoch, date):
        return epoch.isoformat()
    if not isinstance(epoch, str) or not epoch.strip():
        raise ValueError("epoch must be a date, datetime, or non-empty ISO date string")
    return epoch.strip().replace("T", " ")


def _parse_vector_payload(payload: Dict, name: str, target_id: str) -> Dict:
    if payload.get("error"):
        raise EphemerisError(f"Horizons rejected target {name}: {payload['error']}")

    result = payload.get("result")
    if not isinstance(result, str):
        raise EphemerisError(f"Horizons returned no vector table for {name}.")

    lines = result.splitlines()
    try:
        start = next(index for index, line in enumerate(lines) if "$$SOE" in line)
        end = next(index for index, line in enumerate(lines) if "$$EOE" in line)
    except StopIteration as error:
        raise EphemerisError(f"Horizons response for {name} has no data table markers.") from error

    records = csv.reader(StringIO("\n".join(lines[start + 1:end])), skipinitialspace=True)
    row = None
    for candidate in records:
        if len(candidate) >= 8:
            try:
                float(candidate[0])
                vector = [float(value) for value in candidate[2:8]]
            except (TypeError, ValueError):
                continue
            row = (candidate, vector)
            break

    if row is None:
        raise EphemerisError(f"Horizons response for {name} contains no parseable state vector.")

    record, vector_km = row
    return {
        "target_id": target_id,
        "julian_date": float(record[0]),
        "epoch_returned": record[1].strip(),
        "position_km": vector_km[:3],
        "velocity_km_s": vector_km[3:],
        "position_m": [value * 1000.0 for value in vector_km[:3]],
        "velocity_m_s": [value * 1000.0 for value in vector_km[3:]],
    }


def fetch_horizons_state_vectors(
    epoch: Union[str, date, datetime],
    targets: Optional[Mapping[str, str]] = None,
    center: str = SOLAR_SYSTEM_BARYCENTER,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> Dict:
    """Fetch one ICRF state vector per target at a specified UTC epoch.

    Returned positions and velocities include both Horizons-native km units and
    SI fields suitable for ``SpacePredictor``. Target requests are sequential.
    """
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    epoch_text = _format_epoch(epoch)
    target_ids = dict(targets or DEFAULT_TARGET_IDS)
    if not target_ids:
        raise ValueError("at least one Horizons target is required")

    states = {}
    api_version = None
    for name, target_id in target_ids.items():
        params = {
            "format": "json",
            "COMMAND": f"'{target_id}'",
            "CENTER": f"'{center}'",
            "EPHEM_TYPE": "'VECTORS'",
            "TLIST": f"'{epoch_text}'",
            "TLIST_TYPE": "'CAL'",
            "TIME_TYPE": "'UT'",
            "REF_SYSTEM": "'ICRF'",
            "REF_PLANE": "'FRAME'",
            "OUT_UNITS": "'KM-S'",
            "VEC_CORR": "'NONE'",
            "VEC_TABLE": "'2'",
            "CSV_FORMAT": "'YES'",
            "VEC_LABELS": "'NO'",
            "OBJ_DATA": "'NO'",
            "MAKE_EPHEM": "'YES'",
        }
        request = Request(
            f"{HORIZONS_API_URL}?{urlencode(params)}",
            headers={"Accept": "application/json", "User-Agent": "UniversalAnalyzerOrbitalDemo/1.0"},
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read(2_000_000).decode("utf-8"))
        except HTTPError as error:
            raise EphemerisError(f"Horizons request for {name} returned HTTP {error.code}.") from error
        except (URLError, TimeoutError, OSError) as error:
            raise EphemerisError(f"Horizons request for {name} failed or timed out.") from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise EphemerisError(f"Horizons response for {name} was not valid JSON.") from error

        signature = payload.get("signature", {})
        if signature.get("source") != "NASA/JPL Horizons API":
            raise EphemerisError(f"Horizons response for {name} had an unexpected source.")
        response_version = signature.get("version")
        if api_version is None:
            api_version = response_version
        elif response_version != api_version:
            raise EphemerisError("Horizons API version changed during the multi-target request.")
        states[name] = _parse_vector_payload(payload, name, str(target_id))

    first_state = next(iter(states.values()))
    return {
        "metadata": {
            "source": "NASA/JPL Horizons API",
            "api_version": api_version,
            "epoch_input": epoch_text,
            "epoch_returned": first_state["epoch_returned"],
            "julian_date": first_state["julian_date"],
            "time_scale": "UT",
            "reference_frame": "ICRF",
            "reference_plane": "FRAME",
            "vector_correction": "NONE",
            "center": center,
            "units": {"input_position": "km", "input_velocity": "km/s", "simulator": "m and m/s"},
        },
        "states": states,
    }


def space_predictor_from_snapshot(snapshot: Dict):
    """Build a SpacePredictor from a Horizons snapshot and known body masses."""
    try:
        from .celestial_database import CelestialDatabase
        from .space_predictor import SpaceObject, SpacePredictor
    except ImportError:
        from celestial_database import CelestialDatabase
        from space_predictor import SpaceObject, SpacePredictor

    catalog = {**CelestialDatabase.PLANETS, **CelestialDatabase.MOONS, **CelestialDatabase.ASTEROIDS}
    predictor = SpacePredictor()
    for name, state in snapshot.get("states", {}).items():
        if name == "Sun":
            mass = 1.98847e30
            parent = None
        elif name in catalog:
            mass = catalog[name].mass_kg
            parent = catalog[name].parent
        else:
            raise EphemerisError(f"No mass metadata is available for Horizons target '{name}'.")
        predictor.add_object(SpaceObject(
            name=name,
            mass=mass,
            position=tuple(state["position_m"]),
            velocity_vector=tuple(state["velocity_m_s"]),
            parent=parent,
        ))
    return predictor