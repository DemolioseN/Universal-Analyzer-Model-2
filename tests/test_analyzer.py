"""
Unit tests for the analyzer module
"""

import unittest
import tempfile
import os
from pathlib import Path

# Add parent directory to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzer import CodeAnalyzer


class TestCodeAnalyzer(unittest.TestCase):
    """Test suite for CodeAnalyzer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = CodeAnalyzer()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def create_test_file(self, name: str, content: str) -> str:
        """Helper to create test files"""
        file_path = os.path.join(self.temp_dir, name)
        with open(file_path, 'w') as f:
            f.write(content)
        return file_path
    
    def test_analyze_simple_file(self):
        """Test analyzing a simple Python file"""
        code = """
def hello():
    return "world"

class MyClass:
    def method(self):
        pass
"""
        file_path = self.create_test_file('test.py', code)
        result = self.analyzer.analyze_file(file_path)
        
        self.assertEqual(len(result['functions']), 2)  # Counts hello() and method()
        self.assertEqual(len(result['classes']), 1)
        self.assertEqual(result['classes'][0]['name'], 'MyClass')
    
    def test_analyze_with_imports(self):
        """Test analyzing imports"""
        code = """
import os
from pathlib import Path
import json as j
"""
        file_path = self.create_test_file('imports.py', code)
        result = self.analyzer.analyze_file(file_path)
        
        self.assertGreater(len(result['imports']), 0)

    def test_function_complexity_and_source_range(self):
        code = (
            'def classify(items, enabled):\n'
            '    if enabled and items:\n'
            '        for item in items:\n'
            '            if item:\n'
            '                return "yes"\n'
            '    return "yes" if enabled else "no"\n'
        )
        file_path = self.create_test_file('complexity.py', code)
        result = self.analyzer.analyze_file(file_path)

        function = result['functions'][0]
        self.assertEqual(function['line'], 1)
        self.assertEqual(function['end_line'], 6)
        self.assertEqual(function['complexity'], 6)
        self.assertEqual(result['module_complexity'], 1)
        self.assertEqual(result['complexity'], 7)

    def test_nested_function_complexity_is_counted_separately(self):
        code = (
            'def outer(value):\n'
            '    def inner(item):\n'
            '        if item:\n'
            '            return item\n'
            '    return inner(value)\n'
        )
        file_path = self.create_test_file('nested.py', code)
        result = self.analyzer.analyze_file(file_path)

        complexities = {function['name']: function['complexity'] for function in result['functions']}
        self.assertEqual(complexities, {'outer': 1, 'inner': 2})
        self.assertEqual(result['complexity'], 4)

    def test_async_class_method_has_source_range(self):
        code = 'class Worker:\n    async def run(self):\n        return None\n'
        file_path = self.create_test_file('async_class.py', code)
        result = self.analyzer.analyze_file(file_path)

        self.assertEqual(result['classes'][0]['methods'], 1)
        self.assertEqual(result['classes'][0]['end_line'], 3)
        self.assertEqual(result['functions'][0]['name'], 'run')
        self.assertEqual(result['functions'][0]['end_line'], 3)
    
    def test_analyze_nonexistent_file(self):
        """Test error handling for nonexistent file"""
        result = self.analyzer.analyze_file('/nonexistent/file.py')
        self.assertIn('error', result)
    
    def test_analyze_directory(self):
        """Test analyzing directory"""
        # Create multiple test files
        self.create_test_file('file1.py', 'def func1(): pass')
        self.create_test_file('file2.py', 'def func2(): pass')
        
        result = self.analyzer.analyze_directory(self.temp_dir)
        
        self.assertIn('files', result)
        self.assertIn('summary', result)
        self.assertEqual(result['summary']['total_files'], 2)


class TestMetricsCalculator(unittest.TestCase):
    """Test suite for MetricsCalculator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        from src.metrics import MetricsCalculator
        self.calculator = MetricsCalculator()
    
    def test_calculate_complexity(self):
        """Test complexity calculation"""
        analysis = {'complexity': 5}
        complexity = self.calculator.calculate_complexity(analysis)
        self.assertGreater(complexity, 0)
    
    def test_calculate_maintainability(self):
        """Test maintainability calculation"""
        analysis = {'complexity': 2, 'functions': [1, 2], 'classes': [1]}
        score = self.calculator.calculate_maintainability(analysis, 100)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)


if __name__ == '__main__':
    unittest.main()
