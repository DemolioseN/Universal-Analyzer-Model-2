"""
Command-line interface for Universal Analyzer
"""

import argparse
import sys

try:
    # Package-style import (e.g. `python -m src.cli` or when src is a package)
    from .analyzer import CodeAnalyzer
except ImportError:
    # Fallback when executed directly as a script
    from analyzer import CodeAnalyzer


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure argument parser
    
    Returns:
        ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description='Universal Python Code Analyzer',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py analyze --file mycode.py
  python cli.py analyze --directory src/
  python cli.py analyze --file script.py --output report.txt
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze code')
    analyze_group = analyze_parser.add_mutually_exclusive_group(required=True)
    analyze_group.add_argument('-f', '--file', help='Analyze a single file')
    analyze_group.add_argument('-d', '--directory', help='Analyze all files in directory')
    
    analyze_parser.add_argument(
        '-o', '--output',
        help='Output file for report (default: stdout)'
    )
    analyze_parser.add_argument(
        '--format',
        choices=['text', 'json'],
        default='text',
        help='Output format (default: text)'
    )
    analyze_parser.add_argument(
        '--ai-explain',
        action='store_true',
        help='Add an evidence-grounded explanation using an OpenAI-compatible endpoint'
    )
    analyze_parser.add_argument(
        '--include-source',
        action='store_true',
        help='Explicitly include bounded function excerpts in the AI request (requires --ai-explain)'
    )
    
    # Version command
    subparsers.add_parser('version', help='Show version')
    
    return parser


def main():
    """Main CLI entry point"""
    parser = create_parser()
    args = parser.parse_args()

    if args.command == 'analyze':
        if args.include_source and not args.ai_explain:
            parser.error('--include-source requires --ai-explain')
        if args.ai_explain and args.directory:
            parser.error('--ai-explain currently supports one file at a time; pass --file')
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == 'version':
        print("Universal Analyzer v1.0.0")
        sys.exit(0)
    
    elif args.command == 'analyze':
        analyzer = CodeAnalyzer()
        
        try:
            if args.file:
                print(f"Analyzing file: {args.file}")
                analyzer.results = analyzer.analyze_file(args.file)
            elif args.directory:
                print(f"Analyzing directory: {args.directory}")
                analyzer.results = analyzer.analyze_directory(args.directory)

            if args.ai_explain and 'error' not in analyzer.results:
                try:
                    from .ai_explainer import AIExplanationError, explain_analysis
                except ImportError:
                    from ai_explainer import AIExplanationError, explain_analysis

                source = None
                if args.include_source:
                    from pathlib import Path
                    source = Path(args.file).read_text(encoding='utf-8')
                try:
                    analyzer.results['ai_explanation'] = explain_analysis(analyzer.results, source=source)
                except AIExplanationError as error:
                    print(
                        f"AI explanation unavailable; deterministic analysis is unchanged: {error}",
                        file=sys.stderr,
                    )
            
            # Output results
            if args.format == 'json':
                output_path = args.output or 'analysis_results.json'
                analyzer.export_json(output_path)
                print(f"Results saved to {output_path}")
            else:
                output_path = args.output or 'analysis_report.txt'
                analyzer.export_report(output_path)
                print(f"Report saved to {output_path}")
        
        except (FileNotFoundError, Exception) as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == '__main__':
    main()
