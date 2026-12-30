"""
Advanced Visualization CLI - Zoom, Coordinates, Speed & Acceleration
"""

import argparse
import json

try:
    from .advanced_visualizer import AdvancedSpaceVisualizer
    from .celestial_database import CelestialDatabase, CelestialBodyData
    from .ephemeris import DEFAULT_TARGET_IDS, fetch_horizons_state_vectors, space_predictor_from_snapshot
except ImportError:
    from advanced_visualizer import AdvancedSpaceVisualizer
    from celestial_database import CelestialDatabase, CelestialBodyData
    from ephemeris import DEFAULT_TARGET_IDS, fetch_horizons_state_vectors, space_predictor_from_snapshot


def create_advanced_cli():
    """Create CLI parser for advanced visualization"""
    parser = argparse.ArgumentParser(
        description='Advanced Space Visualization - Zoom, Coordinates & Speed',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate advanced visualization for solar system
  python advanced_cli.py generate

  # Analyze speed changes for Mercury over 24 hours
  python advanced_cli.py speed-analysis --name Mercury --hours 24

  # Get detailed coordinates at specific time
  python advanced_cli.py coordinates --name Earth --time 10.5

  # Export speed data to JSON
  python advanced_cli.py export-speed --name Jupiter --output jupiter_speed.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Generate visualization
    gen_parser = subparsers.add_parser(
        'generate',
        help='Generate advanced HTML visualization'
    )
    gen_parser.add_argument(
        '--output',
        default='advanced_visualization.html',
        help='Output HTML file'
    )
    gen_parser.add_argument(
        '--bodies',
        nargs='+',
        default=['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune'],
        help='Bodies to include'
    )
    gen_parser.add_argument(
        '--ephemeris-date',
        help='Initialize from JPL Horizons state vectors at this UTC date/time'
    )
    
    # Speed analysis
    speed_parser = subparsers.add_parser(
        'speed-analysis',
        help='Analyze speed changes over time'
    )
    speed_parser.add_argument('--name', required=True, help='Body name')
    speed_parser.add_argument('--hours', type=float, default=24, help='Hours to predict ahead')
    speed_parser.add_argument('--output', help='Output JSON file')
    
    # Coordinates
    coord_parser = subparsers.add_parser(
        'coordinates',
        help='Get real-time coordinates and velocity'
    )
    coord_parser.add_argument('--name', required=True, help='Body name')
    coord_parser.add_argument('--time', type=float, default=0, help='Time in days')
    coord_parser.add_argument('--output', help='Output JSON file')
    
    # Acceleration analysis
    accel_parser = subparsers.add_parser(
        'acceleration',
        help='Analyze acceleration over time'
    )
    accel_parser.add_argument('--name', required=True, help='Body name')
    accel_parser.add_argument('--time', type=float, default=0, help='Time in days')
    accel_parser.add_argument('--hours', type=float, default=1, help='Hours to predict')
    accel_parser.add_argument('--output', help='Output JSON file')
    
    # Export speed data
    export_parser = subparsers.add_parser(
        'export-speed',
        help='Export speed data for a body'
    )
    export_parser.add_argument('--name', required=True, help='Body name')
    export_parser.add_argument('--days', type=float, default=365, help='Time period in days')
    export_parser.add_argument('--samples', type=int, default=100, help='Number of samples')
    export_parser.add_argument('--output', required=True, help='Output JSON file')
    
    # Compare speeds
    compare_parser = subparsers.add_parser(
        'compare-speeds',
        help='Compare speeds of multiple bodies'
    )
    compare_parser.add_argument('--bodies', nargs='+', required=True, help='Body names to compare')
    compare_parser.add_argument('--time', type=float, default=0, help='Time in days')
    compare_parser.add_argument('--output', help='Output JSON file')
    
    # Frame data
    frame_parser = subparsers.add_parser(
        'frame-data',
        help='Get complete frame data with all details'
    )
    frame_parser.add_argument('--time', type=float, default=0, help='Time in days')
    frame_parser.add_argument('--output', help='Output JSON file')
    
    return parser


def generate_visualization(bodies_list):
    """Generate advanced visualization"""
    viz = AdvancedSpaceVisualizer()
    
    # Add bodies
    bodies_data = {**CelestialDatabase.PLANETS, **CelestialDatabase.MOONS}
    for name in bodies_list:
        if name in bodies_data:
            body = bodies_data[name]
            viz.add_body(
                body.name,
                body.mass_kg,
                body.orbital_distance_km,
                body.orbital_velocity_kmps,
                body.orbital_period_days,
                body.eccentricity,
                body.inclination_degrees,
                body.color,
                body.radius_km,
                body.parent,
            )
    
    return viz


def print_header(title):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def print_body_coordinates(viz, body_name, time_days):
    """Print detailed coordinate information"""
    print_header(f"COORDINATES: {body_name} @ Day {time_days}")
    
    pos = viz.calculate_orbital_position(body_name, time_days)
    vel, speed = viz.calculate_orbital_velocity_vector(body_name, time_days)
    acc, acc_mag = viz.calculate_acceleration(body_name, time_days)
    
    print(f"\n📍 POSITION (Cartesian Coordinates):")
    print(f"   X: {pos.x:,.2f} km")
    print(f"   Y: {pos.y:,.2f} km")
    print(f"   Z: {pos.z:,.2f} km")
    print(f"   Distance from center: {pos.magnitude():,.2f} km")
    
    print(f"\n⚡ VELOCITY (Speed Vector):")
    print(f"   Vx: {vel.x:,.4f} km/s")
    print(f"   Vy: {vel.y:,.4f} km/s")
    print(f"   Vz: {vel.z:,.4f} km/s")
    print(f"   Total Speed: {speed:,.4f} km/s")
    
    print(f"\n📈 ACCELERATION (Gravitational):")
    print(f"   Ax: {acc.x:,.10e} m/s²")
    print(f"   Ay: {acc.y:,.10e} m/s²")
    print(f"   Az: {acc.z:,.10e} m/s²")
    print(f"   Magnitude: {acc_mag:,.10e} m/s²")


def main():
    """Main CLI function"""
    parser = create_advanced_cli()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == 'generate':
        print_header("GENERATING ADVANCED VISUALIZATION")
        viz = generate_visualization(args.bodies)
        if args.ephemeris_date:
            target_names = ['Sun'] + list(viz.bodies)
            targets = {name: DEFAULT_TARGET_IDS[name] for name in target_names}
            snapshot = fetch_horizons_state_vectors(args.ephemeris_date, targets=targets)
            viz.set_predictor(space_predictor_from_snapshot(snapshot), snapshot['metadata'])
            print(f"Using JPL Horizons state at {snapshot['metadata']['epoch_returned']} (ICRF / SSB)")
        viz.create_advanced_html_visualization(args.output)
        print(f"\n✅ Advanced visualization created: {args.output}")
        print("\nFeatures included:")
        print("  • Real-time zoom controls (0.1x - 10x)")
        print("  • Live coordinate display (X, Y in pixels)")
        print("  • Real-time speed calculations")
        print("  • Acceleration predictions")
        print("  • Motion hints (soft dotted trails)")
        print("  • Center-on-body view")
        print("  • Time speed control (0.1x - 5x)")
        print("  • Grid overlay")
        print("  • FPS counter")
        print("\nOpen in browser to interact!")
    
    elif args.command == 'speed-analysis':
        viz = generate_visualization(['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn'])
        print_header(f"SPEED ANALYSIS: {args.name}")
        
        result = viz.predict_speed_change(args.name, time_days=0, hours_ahead=args.hours)
        
        print(f"\n⏱️  Prediction Time: {args.hours} hours ahead")
        print(f"\n📊 SPEED CHANGES:")
        print(f"   Current Speed: {result['current_speed_kms']} km/s")
        print(f"   Future Speed: {result['future_speed_kms']} km/s")
        print(f"   Δ Speed: {result['speed_change_kms']} km/s")
        print(f"   % Change: {result['speed_change_percent']}%")
        
        print(f"\n🎯 TREND: {result['trend']}")
        print(f"   Status: {'🚀 ACCELERATING' if result['will_speed_up'] else '🌙 DECELERATING'}")
        print(f"   Position: {result['position_type']}")
        print(f"   Distance: {result['position_distance_km']:,.0f} km")
        
        print(f"\n📈 ACCELERATION CHANGES:")
        print(f"   Current Acceleration: {result['current_acceleration_ms2']} m/s²")
        print(f"   Future Acceleration: {result['future_acceleration_ms2']} m/s²")
        print(f"   Δ Acceleration: {result['acceleration_change_ms2']} m/s²")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Data exported to: {args.output}")
    
    elif args.command == 'coordinates':
        viz = generate_visualization(['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn'])
        print_body_coordinates(viz, args.name, args.time)
        
        frame = viz.generate_frame_with_details(args.time)
        body_frame = next((b for b in frame['bodies'] if b['name'] == args.name), None)
        
        if body_frame and args.output:
            with open(args.output, 'w') as f:
                json.dump(body_frame, f, indent=2)
            print(f"\n💾 Data exported to: {args.output}")
    
    elif args.command == 'acceleration':
        viz = generate_visualization(['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn'])
        print_header(f"ACCELERATION ANALYSIS: {args.name}")
        
        acc1, acc_mag1 = viz.calculate_acceleration(args.name, args.time)
        acc2, acc_mag2 = viz.calculate_acceleration(args.name, args.time + args.hours/24)
        
        print(f"\n📊 CURRENT STATE (Day {args.time}):")
        print(f"   Acceleration Magnitude: {acc_mag1:,.10e} m/s²")
        print(f"   Vector: ({acc1.x:.10e}, {acc1.y:.10e}, {acc1.z:.10e})")
        
        print(f"\n📊 FUTURE STATE (Day {args.time + args.hours/24}):")
        print(f"   Acceleration Magnitude: {acc_mag2:,.10e} m/s²")
        print(f"   Vector: ({acc2.x:.10e}, {acc2.y:.10e}, {acc2.z:.10e})")
        
        print(f"\n📈 CHANGE:")
        print(f"   Δ Acceleration: {(acc_mag2 - acc_mag1):,.10e} m/s²")
        print(f"   % Change: {((acc_mag2 - acc_mag1) / acc_mag1 * 100) if acc_mag1 > 0 else 0:.4f}%")
        
        if args.output:
            data = {
                'body': args.name,
                'time_days': args.time,
                'hours_ahead': args.hours,
                'current': {
                    'acceleration_ms2': acc_mag1,
                    'vector': {'x': acc1.x, 'y': acc1.y, 'z': acc1.z}
                },
                'future': {
                    'acceleration_ms2': acc_mag2,
                    'vector': {'x': acc2.x, 'y': acc2.y, 'z': acc2.z}
                },
                'delta': acc_mag2 - acc_mag1
            }
            with open(args.output, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"\n💾 Data exported to: {args.output}")
    
    elif args.command == 'export-speed':
        viz = generate_visualization(['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn'])
        print_header(f"EXPORTING SPEED DATA: {args.name}")
        
        speed_data = {
            'body': args.name,
            'period': args.days,
            'samples': args.samples,
            'data': []
        }
        
        for i in range(args.samples):
            t = (i / args.samples) * args.days
            _, speed = viz.calculate_orbital_velocity_vector(args.name, t)
            speed_data['data'].append({
                'time_days': round(t, 4),
                'speed_kms': round(speed, 4)
            })
        
        with open(args.output, 'w') as f:
            json.dump(speed_data, f, indent=2)
        
        print(f"\n✅ Exported {args.samples} speed samples over {args.days} days")
        print(f"💾 File: {args.output}")
        print(f"\nStatistics:")
        speeds = [d['speed_kms'] for d in speed_data['data']]
        print(f"   Min Speed: {min(speeds):.4f} km/s")
        print(f"   Max Speed: {max(speeds):.4f} km/s")
        print(f"   Avg Speed: {sum(speeds)/len(speeds):.4f} km/s")
    
    elif args.command == 'compare-speeds':
        viz = generate_visualization(args.bodies)
        print_header(f"SPEED COMPARISON @ Day {args.time}")
        
        print(f"\n{'Body':<15} {'Speed (km/s)':<15} {'Trend':<15}")
        print("-" * 45)
        
        comparison = {}
        for body_name in args.bodies:
            _, speed = viz.calculate_orbital_velocity_vector(body_name, args.time)
            acc, acc_mag = viz.calculate_acceleration(body_name, args.time)
            trend = "🚀 ACCEL" if acc_mag > 0 else "🌙 DECEL"
            print(f"{body_name:<15} {speed:<15.4f} {trend:<15}")
            comparison[body_name] = {'speed': speed, 'acceleration': acc_mag}
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump({
                    'time_days': args.time,
                    'comparison': comparison
                }, f, indent=2)
            print(f"\n💾 Data exported to: {args.output}")
    
    elif args.command == 'frame-data':
        viz = generate_visualization(['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn'])
        print_header(f"COMPLETE FRAME DATA @ Day {args.time}")
        
        frame = viz.generate_frame_with_details(args.time)
        
        print(f"\nTime: Day {frame['timestamp']}")
        print(f"Bodies: {len(frame['bodies'])}")
        print("\n" + "-"*70)
        
        for body in frame['bodies']:
            print(f"\n{body['name']}:")
            print(f"  Position: ({body['position']['x_km']:,.1f}, {body['position']['y_km']:,.1f}, {body['position']['z_km']:,.1f}) km")
            print(f"  Distance: {body['position']['distance_from_center_km']:,.1f} km")
            print(f"  Speed: {body['velocity']['speed_kms']:.4f} km/s")
            print(f"  Acceleration: {body['acceleration']['magnitude_ms2']:.2e} m/s²")
            print(f"  Trend: {body['speed_prediction']['trend']}")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(frame, f, indent=2)
            print(f"\n💾 Complete frame data exported to: {args.output}")


if __name__ == '__main__':
    main()
