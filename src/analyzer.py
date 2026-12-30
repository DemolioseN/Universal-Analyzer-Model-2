"""
Core analyzer module for universal code analysis
"""

import ast
import json
from pathlib import Path
from typing import Any, Dict, Optional


class CodeAnalyzer:
    """Main analyzer class for code analysis across multiple Python files"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the analyzer with optional configuration
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.results = {}
        self.errors = []
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze a single Python file
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            analysis = self._analyze_ast(tree)
            analysis['file'] = file_path
            # Count lines without building a full list of substrings
            analysis['lines'] = content.count('\n') + (0 if content.endswith('\n') or not content else 1)
            
            return analysis
        except Exception as e:
            error_msg = f"Error analyzing {file_path}: {str(e)}"
            self.errors.append(error_msg)
            return {'file': file_path, 'error': error_msg}
    
    def analyze_directory(self, directory: str) -> Dict[str, Any]:
        """
        Analyze all Python files in a directory
        
        Args:
            directory: Path to the directory
            
        Returns:
            Dictionary containing analysis results for all files
        """
        results = {'files': {}, 'summary': {}}
        path = Path(directory)
        
        # Skip virtualenvs, caches and VCS folders when walking the tree
        skip_dirs = {'.venv', 'venv', '__pycache__', '.git', '.pytest_cache',
                     '.mypy_cache', 'node_modules', 'dist', 'build', '.tox'}

        for py_file in path.rglob('*.py'):
            if any(part in skip_dirs for part in py_file.parts):
                continue
            rel_path = str(py_file.relative_to(directory))
            results['files'][rel_path] = self.analyze_file(str(py_file))
        
        results['summary'] = self._generate_summary(results['files'])
        return results
    
    def _analyze_ast(self, tree: ast.AST) -> Dict[str, Any]:
        """
        Analyze an AST and extract metrics
        
        Args:
            tree: AST tree to analyze
            
        Returns:
            Dictionary with analysis metrics
        """
        analysis = {
            'classes': [],
            'functions': [],
            'imports': [],
            'module_complexity': self._cyclomatic_complexity(tree),
        }
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                analysis['classes'].append({
                    'name': node.name,
                    'methods': len([
                        child for child in node.body
                        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                    ]),
                    'line': node.lineno,
                    'end_line': getattr(node, 'end_lineno', node.lineno),
                })
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                analysis['functions'].append({
                    'name': node.name,
                    'args': len(node.args.args),
                    'line': node.lineno,
                    'end_line': getattr(node, 'end_lineno', node.lineno),
                    'complexity': self._cyclomatic_complexity(node),
                })
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        analysis['imports'].append(alias.name)
                else:
                    analysis['imports'].append(node.module or '')
        analysis['complexity'] = analysis['module_complexity'] + sum(
            function['complexity'] for function in analysis['functions']
        )
        
        return analysis

    @staticmethod
    def _cyclomatic_complexity(scope: ast.AST) -> int:
        """Return a cyclomatic complexity score for one lexical scope."""
        decisions = 0
        pending = [scope]
        is_root = True

        while pending:
            node = pending.pop()
            if not is_root and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            is_root = False

            if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp)):
                decisions += 1
            elif isinstance(node, ast.BoolOp):
                decisions += max(0, len(node.values) - 1)
            elif isinstance(node, ast.ExceptHandler):
                decisions += 1
            elif isinstance(node, ast.comprehension):
                decisions += len(node.ifs)
            elif hasattr(ast, 'Match') and isinstance(node, ast.Match):
                decisions += max(0, len(node.cases) - 1)

            pending.extend(reversed(list(ast.iter_child_nodes(node))))

        return decisions + 1
    
    def _generate_summary(self, files: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a summary of analysis results
        
        Args:
            files: Dictionary of file analysis results
            
        Returns:
            Summary statistics
        """
        total_classes = sum(len(f.get('classes', [])) for f in files.values())
        total_functions = sum(len(f.get('functions', [])) for f in files.values())
        total_lines = sum(f.get('lines', 0) for f in files.values())
        
        return {
            'total_files': len(files),
            'total_classes': total_classes,
            'total_functions': total_functions,
            'total_lines': total_lines,
            'errors': len(self.errors),
        }
    
    def export_json(self, output_path: str) -> None:
        """
        Export results to JSON file
        
        Args:
            output_path: Path to save JSON file
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2)
    
    def export_report(self, output_path: str) -> None:
        """
        Export analysis report as text
        
        Args:
            output_path: Path to save report file
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("UNIVERSAL ANALYZER REPORT\n")
            f.write("=" * 80 + "\n\n")

            if 'file' in self.results and 'error' not in self.results:
                f.write("FILE ANALYSIS\n")
                f.write("-" * 80 + "\n")
                f.write(f"File: {self.results['file']}\n")
                f.write(f"Lines: {self.results.get('lines', 0)}\n")
                f.write(f"Aggregate cyclomatic complexity: {self.results.get('complexity', 0)}\n")
                f.write("\nFUNCTIONS\n")
                functions = self.results.get('functions', [])
                if functions:
                    for function in functions:
                        f.write(
                            f"- {function['name']} (lines {function['line']}-{function['end_line']}): "
                            f"cyclomatic complexity {function['complexity']}\n"
                        )
                else:
                    f.write("- None\n")
            
            if 'summary' in self.results:
                f.write("SUMMARY\n")
                f.write("-" * 80 + "\n")
                for key, value in self.results['summary'].items():
                    f.write(f"{key.replace('_', ' ').title()}: {value}\n")

            if 'ai_explanation' in self.results:
                explanation = self.results['ai_explanation']
                f.write("\n\nAI EXPLANATION (references are analyzer findings)\n")
                f.write("-" * 80 + "\n")
                f.write(explanation['summary'] + "\n")
                for item in explanation['explanations']:
                    f.write(f"\n[{item['finding_id']}] {item['explanation']}\n")
                    if item['recommendation']:
                        f.write(f"Recommendation: {item['recommendation']}\n")
            
            if self.errors:
                f.write("\n\nERRORS\n")
                f.write("-" * 80 + "\n")
                for error in self.errors:
                    f.write(f"  • {error}\n")
