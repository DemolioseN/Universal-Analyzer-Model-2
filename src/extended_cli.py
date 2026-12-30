"""
Extended Space Prediction CLI - Predict orbits for all celestial bodies
"""

import argparse
import sys
import json
from space_predictor import SpacePredictor, SpaceObject
from celestial_database import CelestialDatabase, CelestialBodyData


def create_extended_parser() -> argparse.ArgumentParser:
    """Create argument parser for extended predictions"""
    parser = argparse.ArgumentParser(
        description='Extended Space Prediction - All Celestial Bodies',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python extended_cli.py list
  python extended_cli.py search --name Titan
  python extended_cli.py bodies --type moon
  python extended_cli.py orbiting --parent Jupiter
  python extended_cli.py predict --name Titan --days 100
  python extended_cli.py system --parent Jupiter
  python extended_cli.py compare --body1 Earth --body2 Mars --days 365
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # List command
    subparsers.add_parser('list', help='List all celestial bodies')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search for a body')
    search_parser.add_argument('-n', '--name', required=True, help='Body name')
    
    # Bodies by type
    type_parser = subparsers.add_parser('bodies', help='Get bodies by type')
    type_parser.add_argument('-t', '--type', required=True, 
                            choices=['planet', 'moon', 'asteroid', 'comet', 'space_station'],
                            help='Body type')
    
    # Orbiting command
    orbit_parser = subparsers.add_parser('orbiting', help='Get bodies orbiting a parent')
    orbit_parser.add_argument('-p', '--parent', required=True, help='Parent body')
    
    # Predict command
    pred_parser = subparsers.add_parser('predict', help='Predict body position')
    pred_parser.add_argument('-n', '--name', required=True, help='Body name')
    pred_parser.add_argument('-d', '--days', type=float, default=30, help='Days ahead')
    pred_parser.add_argument('-o', '--output', help='Save to file')
    
    # System command
    sys_parser = subparsers.add_parser('system', help='Show orbital system')
    sys_parser.add_argument('-p', '--parent', required=True, help='Parent body')
    
    # Compare command
    comp_parser = subparsers.add_parser('compare', help='Compare two bodies')
    comp_parser.add_argument('-b1', '--body1', required=True, help='First body')
    comp_parser.add_argument('-b2', '--body2', required=True, help='Second body')
    comp_parser.add_argument('-d', '--days', type=float, default=365, help='Days ahead')
    
    # Statistics
    subparsers.add_parser('stats', help='Show statistics')
    
    return parser


def body_data_to_space_object(body_data: CelestialBodyData) -> SpaceObject:
    """Convert CelestialBodyData to SpaceObject for predictions"""
    return SpaceObject(
        name=body_data.name,
        mass=body_data.mass_kg,
        distance=body_data.orbital_distance_km,
        velocity=body_data.orbital_velocity_kmps,
        orbital_period=body_data.orbital_period_days,
        eccentricity=body_data.eccentricity,
        inclination=body_data.inclination_degrees
    )


def main():
    """Main extended prediction CLI entry point"""
    parser = create_extended_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == 'list':
            print("\n" + "="*100)
            print("CELESTIAL BODIES DATABASE - COMPLETE CATALOG")
            print("="*100)
            CelestialDatabase.list_all()
            
            # Statistics
            all_bodies = CelestialDatabase.get_all_bodies()
            print(f"\nTotal Bodies: {len(all_bodies)}")
            for body_type in ['planet', 'moon', 'asteroid', 'comet', 'space_station']:
                count = len(CelestialDatabase.get_bodies_by_type(body_type))
                print(f"  {body_type.replace('_', ' ').title()}: {count}")
        
        elif args.command == 'search':
            CelestialDatabase.search_body(args.name)
        
        elif args.command == 'bodies':
            bodies = CelestialDatabase.get_bodies_by_type(args.type)
            print(f"\n{'='*100}")
            print(f"{args.type.upper()} - {len(bodies)} Total")
            print(f"{'='*100}\n")
            
            for name, body in sorted(bodies.items()):
                print(f"{name:<20} | Distance: {body.orbital_distance_km:>15.0f} km | Period: {body.orbital_period_days:>10.2f} days | {body.description}")
        
        elif args.command == 'orbiting':
            bodies = CelestialDatabase.get_bodies_orbiting(args.parent)
            print(f"\n{'='*100}")
            print(f"BODIES ORBITING {args.parent.upper()} - {len(bodies)} Total")
            print(f"{'='*100}\n")
            
            for name, body in sorted(bodies.items()):
                print(f"{name:<20} | Distance: {body.orbital_distance_km:>15.0f} km | Period: {body.orbital_period_days:>10.2f} days")
        
        elif args.command == 'predict':
            body_data = CelestialDatabase.get_all_bodies().get(args.name)
            if not body_data:
                print(f"❌ Body '{args.name}' not found")
                sys.exit(1)
            
            predictor = SpacePredictor()
            space_obj = body_data_to_space_object(body_data)
            predictor.add_object(space_obj)
            
            result = predictor.predict_orbital_position(args.name, args.days)
            
            print(f"\n{'='*80}")
            print(f"ORBITAL PREDICTION - {args.name}")
            print(f"{'='*80}\n")
            print(json.dumps(result, indent=2))
            
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(result, f, indent=2)
                print(f"\n✓ Saved to {args.output}")
        
        elif args.command == 'system':
            bodies = CelestialDatabase.get_bodies_orbiting(args.parent)
            print(f"\n{'='*100}")
            print(f"ORBITAL SYSTEM - {args.parent}")
            print(f"{'='*100}\n")
            
            print(f"{'Name':<20} {'Type':<15} {'Distance (km)':<20} {'Period':<20} {'Velocity (km/s)':<20}")
            print("-" * 100)
            
            for name, body in sorted(bodies.items(), key=lambda x: x[1].orbital_distance_km):
                print(f"{name:<20} {body.body_type:<15} {body.orbital_distance_km:<20.0f} {body.orbital_period_days:<20.2f} {body.orbital_velocity_kmps:<20.3f}")
        
        elif args.command == 'compare':
            body1_data = CelestialDatabase.get_all_bodies().get(args.body1)
            body2_data = CelestialDatabase.get_all_bodies().get(args.body2)
            
            if not body1_data or not body2_data:
                print("❌ One or both bodies not found")
                sys.exit(1)
            
            predictor = SpacePredictor()
            predictor.add_object(body_data_to_space_object(body1_data))
            predictor.add_object(body_data_to_space_object(body2_data))
            
            result = predictor.predict_collision_risk(args.body1, args.body2, args.days)
            
            print(f"\n{'='*80}")
            print(f"COMPARISON - {args.body1} vs {args.body2}")
            print(f"{'='*80}\n")
            print(json.dumps(result, indent=2))
        
        elif args.command == 'stats':
            all_bodies = CelestialDatabase.get_all_bodies()
            
            print(f"\n{'='*80}")
            print("CELESTIAL BODIES STATISTICS")
            print(f"{'='*80}\n")
            
            # By type
            print("BY TYPE:")
            for body_type in ['planet', 'moon', 'asteroid', 'comet', 'space_station']:
                count = len(CelestialDatabase.get_bodies_by_type(body_type))
                print(f"  {body_type.replace('_', ' ').title():<20}: {count:>3}")
            
            # By parent
            print("\nBY PARENT:")
            parents = {}
            for body in all_bodies.values():
                if body.parent not in parents:
                    parents[body.parent] = 0
                parents[body.parent] += 1
            
            for parent in sorted(parents.keys(), key=lambda x: parents[x], reverse=True):
                print(f"  {parent:<20}: {parents[parent]:>3} objects")
            
            # Largest/Smallest
            print("\nLARGEST BODIES (by radius):")
            sorted_by_radius = sorted(all_bodies.values(), key=lambda x: x.radius_km, reverse=True)
            for body in sorted_by_radius[:5]:
                print(f"  {body.name:<20}: {body.radius_km:>10.2f} km")
            
            print("\nFASTEST ORBITERS (by velocity):")
            sorted_by_velocity = sorted(all_bodies.values(), key=lambda x: x.orbital_velocity_kmps, reverse=True)
            for body in sorted_by_velocity[:5]:
                print(f"  {body.name:<20}: {body.orbital_velocity_kmps:>10.3f} km/s")
            
            print("\nMOST ELLIPTICAL ORBITS (by eccentricity):")
            sorted_by_ecc = sorted(all_bodies.values(), key=lambda x: x.eccentricity, reverse=True)
            for body in sorted_by_ecc[:5]:
                print(f"  {body.name:<20}: {body.eccentricity:>10.4f}")
    
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
