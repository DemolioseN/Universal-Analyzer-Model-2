"""
Metrics calculation module for advanced analysis
"""

from typing import Any, Dict, List


class MetricsCalculator:
    """Calculate various code metrics"""
    
    @staticmethod
    def calculate_complexity(analysis: Dict[str, Any]) -> float:
        """
        Calculate cyclomatic complexity score
        
        Args:
            analysis: Analysis result dictionary
            
        Returns:
            Complexity score
        """
        if 'module_complexity' in analysis:
            return float(analysis.get('complexity', analysis['module_complexity']))

        base_complexity = 1
        complexity = base_complexity + analysis.get('complexity', 0)
        return complexity
    
    @staticmethod
    def calculate_maintainability(analysis: Dict[str, Any], lines: int) -> float:
        """
        Calculate maintainability index
        
        Args:
            analysis: Analysis result dictionary
            lines: Number of lines in file
            
        Returns:
            Maintainability score (0-100)
        """
        if lines == 0:
            return 100.0
        
        functions = len(analysis.get('functions', []))
        classes = len(analysis.get('classes', []))
        complexity = analysis.get('complexity', 0)
        
        # Simplified maintainability calculation
        score = 100 - (complexity * 5) - (functions * 2) - (classes * 1)
        return max(0, min(100, score))
    
    @staticmethod
    def calculate_documentation_coverage(content: str, functions: List[Dict]) -> float:
        """
        Estimate documentation coverage
        
        Args:
            content: Source code content
            functions: List of functions
            
        Returns:
            Documentation coverage percentage
        """
        if not functions:
            return 100.0
        
        docstring_count = content.count('"""') // 2 + content.count("'''") // 2
        coverage = (docstring_count / len(functions)) * 100
        return min(100.0, coverage)
