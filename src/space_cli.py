"""
Space CLI - Command line interface for space predictions
"""

import argparse
import sys
import json
from pathlib import Path
from space_predictor import SpacePredictor, SpaceObject


def create_space_parser() -> argparse.ArgumentParser:
    """Create argument parser for space predictions"""
    parser = argparse.ArgumentParser(
        description='Space Prediction Software - Orbital Mechanics & Analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python space_cli.py predict --object ISS --days 30
  python space_cli.py risk --object1 ISS --object2 Hubble
  python space_cli.py trajectory --object ISS --steps 12
  python space_cli.py stability --object ISS
  python space_cli.py sample
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Predict command
    predict_parser = subparsers.add_parser('predict', help='Predict orbital position')
    predict_parser.add_argument('-o', '--object', required=True, help='Object name')
    predict_parser.add_argument('-d', '--days', type=float, default=30, help='Days ahead')
    predict_parser.add_argument('--output', help='Save results to JSON')
    
    # Collision risk command
    risk_parser = subparsers.add_parser('risk', help='Check collision risk')
    risk_parser.add_argument('-o1', '--object1', required=True, help='First object')
    risk_parser.add_argument('-o2', '--object2', required=True, help='Second object')
    risk_parser.add_argument('-d', '--days', type=float, default=365, help='Days ahead')
    risk_parser.add_argument('--output', help='Save results to JSON')
    
    # Trajectory command
    traj_parser = subparsers.add_parser('trajectory', help='Predict trajectory')
    traj_parser.add_argument('-o', '--object', required=True, help='Object name')
    traj_parser.add_argument('-s', '--steps', type=int, default=10, help='Time steps')
    traj_parser.add_argument('--output', help='Save results to JSON')
    
    # Stability command
    stab_parser = subparsers.add_parser('stability', help='Analyze orbital stability')
    stab_parser.add_argument('-o', '--object', required=True, help='Object name')
    stab_parser.add_argument('--output', help='Save results to JSON')
    
    # Escape velocity command
    escape_parser = subparsers.add_parser('escape', help='Calculate escape velocity')
    escape_parser.add_argument('-o', '--object', required=True, help='Object name')
    escape_parser.add_argument('--output', help='Save results to JSON')
    
    # Sample data command
    subparsers.add_parser('sample', help='Run with sample space objects')
    
    # Report command
    subparsers.add_parser('report', help='Generate summary report')
    
    return parser


def setup_sample_data() -> SpacePredictor:
    """Setup sample space objects for demonstration"""
    predictor = SpacePredictor()
    
    # ISS (International Space Station)
    iss = SpaceObject(
        name='ISS',
        mass=4.2e5,  # kg
        distance=408,  # km from Earth surface
        velocity=7.66,  # km/s
        orbital_period=0.067,  # days (90 minutes)
        eccentricity=0.0005,
        inclination=51.6
    )
    
    # Hubble Space Telescope
    hubble = SpaceObject(
        name='Hubble',
        mass=1.1e4,
        distance=569,
        velocity=7.57,
        orbital_period=0.0639,
        eccentricity=0.0008,
        inclination=28.5
    )
    
    # Moon
    moon = SpaceObject(
        name='Moon',
        mass=7.342e22,
        distance=384400,
        velocity=1.022,
        orbital_period=27.32,
        eccentricity=0.0549,
        inclination=5.145
    )
    
    # Geostationary Satellite
    geo_sat = SpaceObject(
        name='GeoSat',
        mass=2e3,
        distance=35786,
        velocity=3.075,
        orbital_period=1.0,
        eccentricity=0.0002,
        inclination=0.1
    )
    
    predictor.add_object(iss)
    predictor.add_object(hubble)
    predictor.add_object(moon)
    predictor.add_object(geo_sat)
    
    return predictor


def print_result(result: dict, title: str = '') -> None:
    """Pretty print results"""
    if title:
        print(f"\n{'='*80}")
        print(f"{title.upper()}")
        print(f"{'='*80}\n")
    
    if 'error' in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(json.dumps(result, indent=2))


def main():
    """Main CLI entry point"""
    parser = create_space_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    predictor = setup_sample_data()
    
    try:
        if args.command == 'predict':
            result = predictor.predict_orbital_position(args.object, args.days)
            print_result(result, f'Orbital Position Prediction - {args.object}')
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(result, f, indent=2)
                print(f"\n✓ Results saved to {args.output}")
        
        elif args.command == 'risk':
            result = predictor.predict_collision_risk(args.object1, args.object2, args.days)
            print_result(result, f'Collision Risk Analysis')
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(result, f, indent=2)
                print(f"\n✓ Results saved to {args.output}")
        
        elif args.command == 'trajectory':
            result = predictor.predict_trajectory(args.object, args.steps)
            print_result(result, f'Trajectory Prediction - {args.object}')
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(result, f, indent=2)
                print(f"\n✓ Results saved to {args.output}")
        
        elif args.command == 'stability':
            result = predictor.analyze_orbital_stability(args.object)
            print_result(result, f'Orbital Stability Analysis - {args.object}')
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(result, f, indent=2)
                print(f"\n✓ Results saved to {args.output}")
        
        elif args.command == 'escape':
            result = predictor.predict_escape_velocity(args.object)
            print_result(result, f'Escape Velocity - {args.object}')
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(result, f, indent=2)
                print(f"\n✓ Results saved to {args.output}")
        
        elif args.command == 'sample':
            print("\n" + "="*80)
            print("SAMPLE SPACE OBJECTS LOADED")
            print("="*80 + "\n")
            print("Available objects:")
            for name, obj in predictor.objects.items():
                print(f"  • {name:15} - Distance: {obj.distance:10.0f} km, Velocity: {obj.velocity:6.3f} km/s")
            print("\nRun commands like:")
            print("  python space_cli.py predict --object ISS --days 30")
            print("  python space_cli.py risk --object1 ISS --object2 Hubble")
            print("  python space_cli.py trajectory --object Moon --steps 12")
        
        elif args.command == 'report':
            result = predictor.generate_summary_report()
            print_result(result, 'Space Objects Summary Report')
            with open('space_report.json', 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n✓ Report saved to space_report.json")
    
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
