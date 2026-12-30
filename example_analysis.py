"""
Example usage of the Universal Analyzer
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzer import CodeAnalyzer
from src.metrics import MetricsCalculator
import json


def example_single_file_analysis():
    """Analyze a single file example"""
    print("=" * 80)
    print("EXAMPLE 1: Single File Analysis")
    print("=" * 80)
    
    analyzer = CodeAnalyzer()
    
    # Analyze this file
    results = analyzer.analyze_file(__file__)
    
    print(f"\nFile: {results.get('file')}")
    print(f"Lines: {results.get('lines')}")
    print(f"Classes: {len(results.get('classes', []))}")
    print(f"Functions: {len(results.get('functions', []))}")
    print(f"Imports: {len(results.get('imports', []))}")
    
    if results.get('classes'):
        print("\nClasses found:")
        for cls in results['classes']:
            print(f"  - {cls['name']} ({cls['methods']} methods) at line {cls['line']}")
    
    if results.get('functions'):
        print("\nFunctions found:")
        for func in results['functions'][:5]:  # Show first 5
            print(f"  - {func['name']} ({func['args']} args) at line {func['line']}")


def example_with_metrics():
    """Example with metric calculations"""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Analysis with Metrics")
    print("=" * 80)
    
    analyzer = CodeAnalyzer()
    results = analyzer.analyze_file(__file__)
    
    # Read file content for documentation coverage
    with open(__file__, 'r') as f:
        content = f.read()
    
    calculator = MetricsCalculator()
    
    # Calculate metrics
    complexity = calculator.calculate_complexity(results)
    maintainability = calculator.calculate_maintainability(
        results, 
        results.get('lines', 0)
    )
    documentation = calculator.calculate_documentation_coverage(
        content,
        results.get('functions', [])
    )
    
    print(f"\nComplexity Score: {complexity:.2f}")
    print(f"Maintainability Index: {maintainability:.2f}/100")
    print(f"Documentation Coverage: {documentation:.2f}%")


def example_export():
    """Example of exporting analysis results"""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Export Results")
    print("=" * 80)
    
    analyzer = CodeAnalyzer()
    analyzer.results = analyzer.analyze_file(__file__)
    
    # Export as JSON
    json_output = 'example_results.json'
    analyzer.export_json(json_output)
    print(f"\n✓ JSON export: {json_output}")
    
    # Export as report
    report_output = 'example_report.txt'
    analyzer.export_report(report_output)
    print(f"✓ Text report: {report_output}")


if __name__ == '__main__':
    example_single_file_analysis()
    example_with_metrics()
    example_export()
    
    print("\n" + "=" * 80)
    print("Examples completed successfully!")
    print("=" * 80)
