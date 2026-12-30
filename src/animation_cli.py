"""
Animation CLI - Generate and visualize space animations
"""

import argparse
import sys
import json
from typing import Dict

try:
    from .space_animator import SpaceAnimator, CelestialBody
    from .celestial_database import CelestialDatabase, CelestialBodyData
    from .ephemeris import DEFAULT_TARGET_IDS, fetch_horizons_state_vectors, space_predictor_from_snapshot
except ImportError:
    from space_animator import SpaceAnimator, CelestialBody
    from celestial_database import CelestialDatabase, CelestialBodyData
    from ephemeris import DEFAULT_TARGET_IDS, fetch_horizons_state_vectors, space_predictor_from_snapshot


def _to_animator_body(body: CelestialBodyData) -> CelestialBody:
    return CelestialBody(
        name=body.name,
        parent=body.parent,
        mass=body.mass_kg,
        radius=body.radius_km,
        orbital_distance=body.orbital_distance_km,
        orbital_velocity=body.orbital_velocity_kmps,
        orbital_period=body.orbital_period_days,
        eccentricity=body.eccentricity,
        inclination=body.inclination_degrees,
        rotation_period=body.rotation_period_hours,
        color=body.color,
    )


def apply_horizons_state(animator: SpaceAnimator, epoch: str) -> Dict:
    target_names = ['Sun'] + list(animator.bodies)
    targets = {name: DEFAULT_TARGET_IDS[name] for name in target_names}
    snapshot = fetch_horizons_state_vectors(epoch, targets=targets)
    animator.set_predictor(space_predictor_from_snapshot(snapshot), snapshot['metadata'])
    return snapshot


def add_ephemeris_date_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        '--ephemeris-date',
        help='Initialize from JPL Horizons state vectors at this UTC date/time (YYYY-MM-DD or ISO timestamp)',
    )


def create_animation_parser() -> argparse.ArgumentParser:
    """Create argument parser for animations"""
    parser = argparse.ArgumentParser(
        description='Space Animation Generator - Visualize Celestial Bodies',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python animation_cli.py solar-system
  python animation_cli.py earth-moon
  python animation_cli.py generate --output animation.json --days 365
  python animation_cli.py html --output orbit_view.html
  python animation_cli.py ascii --time 30
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Solar system command
    solar_parser = subparsers.add_parser('solar-system', help='Animate entire solar system')
    add_ephemeris_date_argument(solar_parser)
    
    # Earth-Moon system
    earth_moon_parser = subparsers.add_parser('earth-moon', help='Animate Earth-Moon system')
    add_ephemeris_date_argument(earth_moon_parser)
    
    # Custom duration
    gen_parser = subparsers.add_parser('generate', help='Generate animation frames')
    gen_parser.add_argument('--days', type=float, default=365, help='Duration in days')
    gen_parser.add_argument('--frames', type=int, default=60, help='Number of frames')
    gen_parser.add_argument('-o', '--output', required=True, help='Output JSON file')
    add_ephemeris_date_argument(gen_parser)
    
    # HTML visualization
    html_parser = subparsers.add_parser('html', help='Generate HTML visualization')
    html_parser.add_argument('-o', '--output', default='orbit_visualization.html', help='Output HTML file')
    add_ephemeris_date_argument(html_parser)
    
    # ASCII animation
    ascii_parser = subparsers.add_parser('ascii', help='ASCII terminal animation')
    ascii_parser.add_argument('-t', '--time', type=float, default=0, help='Time in days')
    ascii_parser.add_argument('-w', '--width', type=int, default=80, help='Terminal width')
    ascii_parser.add_argument('--height', type=int, default=24, help='Terminal height')
    add_ephemeris_date_argument(ascii_parser)
    
    # Distances command
    dist_parser = subparsers.add_parser('distances', help='Show distances between bodies')
    dist_parser.add_argument('--time', type=float, default=0, help='Time in days')
    add_ephemeris_date_argument(dist_parser)

    ephemeris_parser = subparsers.add_parser('ephemeris', help='Fetch a reusable JPL Horizons snapshot')
    ephemeris_parser.add_argument('--date', required=True, help='UTC date/time, for example 2026-11-14')
    ephemeris_parser.add_argument('--bodies', nargs='+', default=list(DEFAULT_TARGET_IDS), help='Horizons body names')
    ephemeris_parser.add_argument('-o', '--output', default='solar_system_ephemeris.json', help='Output JSON file')
    
    return parser


def setup_solar_system() -> SpaceAnimator:
    """Set up the eight planets from the shared celestial database."""
    animator = SpaceAnimator()
    for body in CelestialDatabase.PLANETS.values():
        animator.add_body(_to_animator_body(body))
    return animator


def setup_earth_moon() -> SpaceAnimator:
    """Set up Earth and its Moon from the shared celestial database."""
    animator = SpaceAnimator()
    animator.add_body(_to_animator_body(CelestialDatabase.PLANETS['Earth']))
    animator.add_body(_to_animator_body(CelestialDatabase.MOONS['Moon']))
    return animator


def main():
    """Main animation CLI entry point"""
    parser = create_animation_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == 'solar-system':
            animator = setup_solar_system()
            if args.ephemeris_date:
                snapshot = apply_horizons_state(animator, args.ephemeris_date)
                print(f"Using JPL Horizons state at {snapshot['metadata']['epoch_returned']} (ICRF / SSB)")
            print("\n" + "="*80)
            print("SOLAR SYSTEM ANIMATION")
            print("="*80 + "\n")
            
            # Generate short animation
            frames = animator.generate_animation(duration_days=365, frames_count=12)
            
            print(f"Generated {len(frames)} animation frames")
            print(f"Bodies: {', '.join(animator.bodies.keys())}\n")
            
            # Show first frame details
            first_frame = frames[0]
            print("First frame positions:")
            for body in first_frame['bodies']:
                print(f"  {body['name']:10} - X: {body['x_km']:12.0f} km, Y: {body['y_km']:12.0f} km")
            
            # Export
            animator.export_animation('solar_system_animation.json', duration_days=365, frames_count=60)
            print("\n✓ Animation exported to solar_system_animation.json")
            
            # Create HTML
            animator.create_orbit_visualization_html('solar_system_visualization.html')
            print("✓ HTML visualization saved to solar_system_visualization.html")
        
        elif args.command == 'earth-moon':
            animator = setup_earth_moon()
            if args.ephemeris_date:
                snapshot = apply_horizons_state(animator, args.ephemeris_date)
                print(f"Using JPL Horizons state at {snapshot['metadata']['epoch_returned']} (ICRF / SSB)")
            print("\n" + "="*80)
            print("EARTH-MOON SYSTEM ANIMATION")
            print("="*80 + "\n")
            
            frames = animator.generate_animation(duration_days=27.32, frames_count=30)
            
            print(f"Generated {len(frames)} animation frames")
            print(f"Lunar cycle: 27.32 days\n")
            
            # Show positions at different times
            print("Moon positions during lunar cycle:")
            for day in [0, 6.83, 13.66, 20.49, 27.32]:
                x, y, z = animator.calculate_position('Moon', day)
                dist = (x**2 + y**2)**0.5
                print(f"  Day {day:5.2f}: Distance = {dist:10.0f} km")
            
            animator.export_animation('earth_moon_animation.json', duration_days=27.32, frames_count=60)
            print("\n✓ Animation exported to earth_moon_animation.json")
        
        elif args.command == 'generate':
            animator = setup_solar_system()
            if args.ephemeris_date:
                snapshot = apply_horizons_state(animator, args.ephemeris_date)
                print(f"Using JPL Horizons state at {snapshot['metadata']['epoch_returned']} (ICRF / SSB)")
            animator.export_animation(
                args.output,
                duration_days=args.days,
                frames_count=args.frames
            )
            print(f"✓ Animation generated: {args.output}")
            print(f"  Duration: {args.days} days")
            print(f"  Frames: {args.frames}")
        
        elif args.command == 'html':
            animator = setup_solar_system()
            if args.ephemeris_date:
                snapshot = apply_horizons_state(animator, args.ephemeris_date)
                print(f"Using JPL Horizons state at {snapshot['metadata']['epoch_returned']} (ICRF / SSB)")
            animator.create_orbit_visualization_html(args.output)
            print(f"✓ HTML visualization created: {args.output}")
            print(f"  Open in web browser to view interactive animation")
        
        elif args.command == 'ascii':
            animator = setup_earth_moon()
            if args.ephemeris_date:
                snapshot = apply_horizons_state(animator, args.ephemeris_date)
                print(f"Using JPL Horizons state at {snapshot['metadata']['epoch_returned']} (ICRF / SSB)")
            print("\n")
            ascii_viz = animator.generate_2d_ascii_frame(
                args.time,
                width=args.width,
                height=args.height
            )
            print(ascii_viz)
            print("\nLegend: E=Earth, M=Moon, .=Empty space")
        
        elif args.command == 'distances':
            animator = setup_solar_system()
            if args.ephemeris_date:
                snapshot = apply_horizons_state(animator, args.ephemeris_date)
                print(f"Using JPL Horizons state at {snapshot['metadata']['epoch_returned']} (ICRF / SSB)")
            distances = animator.calculate_relative_distances(args.time)
            
            print(f"\n{'='*80}")
            print(f"DISTANCES BETWEEN BODIES (Time: {args.time:.2f} days)")
            print(f"{'='*80}\n")
            
            for body1, dists in distances.items():
                print(f"{body1}:")
                for body2, dist in sorted(dists.items(), key=lambda x: x[1])[:3]:
                    print(f"  to {body2:10} : {dist:15,.0f} km")

        elif args.command == 'ephemeris':
            targets = {name: DEFAULT_TARGET_IDS[name] for name in args.bodies}
            snapshot = fetch_horizons_state_vectors(args.date, targets=targets)
            with open(args.output, 'w', encoding='utf-8') as output_file:
                json.dump(snapshot, output_file, indent=2)
            print(f"Horizons API {snapshot['metadata']['api_version']} snapshot saved to {args.output}")
            print(f"Epoch: {snapshot['metadata']['epoch_returned']} UT | Frame: ICRF | Center: {snapshot['metadata']['center']}")
            print(f"Bodies: {', '.join(snapshot['states'])}")
    
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
