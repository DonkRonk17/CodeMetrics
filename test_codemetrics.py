#!/usr/bin/env python3
"""
Comprehensive test suite for CodeMetrics v1.0.

Tests cover:
- Core functionality (file and project analysis)
- Edge cases (empty files, binary files, huge files)
- Error handling (missing files, invalid paths)
- Output formatting (terminal, JSON, markdown)
- Integration scenarios (compare, languages)
- Platform compatibility

Run: python test_codemetrics.py
"""

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from codemetrics import (
    CodeMetrics,
    FileMetrics,
    ProjectMetrics,
    format_terminal,
    format_json,
    format_markdown,
    format_comparison,
    _format_size,
    _format_number,
    _should_ignore,
    _detect_language,
    _get_comment_markers,
    LANGUAGE_MAP,
    VERSION,
)


class TestFileMetrics(unittest.TestCase):
    """Test FileMetrics data class."""

    def test_initialization(self):
        """Test FileMetrics initializes with correct defaults."""
        fm = FileMetrics("/test/file.py", "Python")
        self.assertEqual(fm.path, "/test/file.py")
        self.assertEqual(fm.language, "Python")
        self.assertEqual(fm.total_lines, 0)
        self.assertEqual(fm.code_lines, 0)
        self.assertEqual(fm.comment_lines, 0)
        self.assertEqual(fm.blank_lines, 0)

    def test_comment_density_zero_code(self):
        """Test comment density when there are zero code lines."""
        fm = FileMetrics("/test/file.py")
        fm.code_lines = 0
        fm.comment_lines = 10
        self.assertEqual(fm.comment_density, 0.0)

    def test_comment_density_calculation(self):
        """Test comment density is calculated correctly."""
        fm = FileMetrics("/test/file.py")
        fm.code_lines = 80
        fm.comment_lines = 20
        self.assertAlmostEqual(fm.comment_density, 20.0, places=1)

    def test_health_grade_good(self):
        """Test health grade A for well-documented small file."""
        fm = FileMetrics("/test/file.py")
        fm.code_lines = 100
        fm.comment_lines = 20
        fm.total_lines = 130
        fm.max_line_length = 80
        fm.has_docstring = True
        fm.has_type_hints = True
        fm.complexity_score = 10
        self.assertIn(fm.health_grade, ["A", "B"])

    def test_health_grade_poor(self):
        """Test health grade F for undocumented complex file."""
        fm = FileMetrics("/test/file.py")
        fm.code_lines = 2000
        fm.comment_lines = 0
        fm.total_lines = 2100
        fm.max_line_length = 300
        fm.complexity_score = 1500
        self.assertIn(fm.health_grade, ["D", "F"])

    def test_to_dict(self):
        """Test FileMetrics serialization to dictionary."""
        fm = FileMetrics("/test/file.py", "Python")
        fm.total_lines = 100
        fm.code_lines = 80
        d = fm.to_dict()
        self.assertEqual(d["path"], "/test/file.py")
        self.assertEqual(d["language"], "Python")
        self.assertEqual(d["total_lines"], 100)
        self.assertEqual(d["code_lines"], 80)
        self.assertIn("health_grade", d)
        self.assertIn("comment_density", d)


class TestProjectMetrics(unittest.TestCase):
    """Test ProjectMetrics data class."""

    def test_initialization(self):
        """Test ProjectMetrics initializes correctly."""
        pm = ProjectMetrics("/test/project", "MyProject")
        self.assertEqual(pm.name, "MyProject")
        self.assertEqual(pm.total_files, 0)
        self.assertEqual(pm.total_lines, 0)

    def test_aggregation(self):
        """Test ProjectMetrics aggregates file metrics correctly."""
        pm = ProjectMetrics("/test/project", "Test")
        f1 = FileMetrics("/test/project/a.py", "Python")
        f1.code_lines = 100
        f1.comment_lines = 20
        f1.total_lines = 130
        f1.blank_lines = 10
        f1.function_count = 5
        f1.class_count = 1
        f1.complexity_score = 30

        f2 = FileMetrics("/test/project/b.py", "Python")
        f2.code_lines = 200
        f2.comment_lines = 30
        f2.total_lines = 250
        f2.blank_lines = 20
        f2.function_count = 10
        f2.class_count = 2
        f2.complexity_score = 50

        pm.files = [f1, f2]

        self.assertEqual(pm.total_files, 2)
        self.assertEqual(pm.total_code_lines, 300)
        self.assertEqual(pm.total_comment_lines, 50)
        self.assertEqual(pm.total_blank_lines, 30)
        self.assertEqual(pm.total_functions, 15)
        self.assertEqual(pm.total_classes, 3)
        self.assertEqual(pm.total_complexity, 80)
        self.assertEqual(pm.total_lines, 380)

    def test_language_breakdown(self):
        """Test language breakdown calculation."""
        pm = ProjectMetrics("/test", "Test")
        f1 = FileMetrics("/test/a.py", "Python")
        f1.code_lines = 100
        f1.total_lines = 120
        f2 = FileMetrics("/test/b.js", "JavaScript")
        f2.code_lines = 50
        f2.total_lines = 60
        pm.files = [f1, f2]

        breakdown = pm.language_breakdown
        self.assertIn("Python", breakdown)
        self.assertIn("JavaScript", breakdown)
        self.assertEqual(breakdown["Python"]["files"], 1)
        self.assertEqual(breakdown["Python"]["code_lines"], 100)

    def test_to_dict(self):
        """Test ProjectMetrics serialization."""
        pm = ProjectMetrics("/test", "Test")
        d = pm.to_dict()
        self.assertEqual(d["project_name"], "Test")
        self.assertIn("summary", d)
        self.assertIn("language_breakdown", d)
        self.assertIn("files", d)

    def test_empty_project_health(self):
        """Test health grade for empty project."""
        pm = ProjectMetrics("/test", "Empty")
        self.assertEqual(pm.health_grade, "N/A")


class TestHelperFunctions(unittest.TestCase):
    """Test helper/utility functions."""

    def test_format_size_bytes(self):
        """Test size formatting for bytes."""
        self.assertEqual(_format_size(500), "500 B")

    def test_format_size_kb(self):
        """Test size formatting for kilobytes."""
        result = _format_size(2048)
        self.assertIn("KB", result)

    def test_format_size_mb(self):
        """Test size formatting for megabytes."""
        result = _format_size(5 * 1024 * 1024)
        self.assertIn("MB", result)

    def test_format_size_gb(self):
        """Test size formatting for gigabytes."""
        result = _format_size(2 * 1024 * 1024 * 1024)
        self.assertIn("GB", result)

    def test_format_number(self):
        """Test number formatting with commas."""
        self.assertEqual(_format_number(1000), "1,000")
        self.assertEqual(_format_number(1234567), "1,234,567")
        self.assertEqual(_format_number(42), "42")

    def test_should_ignore_git(self):
        """Test .git directory is ignored."""
        self.assertTrue(_should_ignore(Path(".git"), [".git"]))

    def test_should_ignore_extension(self):
        """Test file extension ignore patterns."""
        self.assertTrue(_should_ignore(Path("photo.png"), ["*.png"]))
        self.assertFalse(_should_ignore(Path("code.py"), ["*.png"]))

    def test_should_ignore_pycache(self):
        """Test __pycache__ is ignored."""
        self.assertTrue(_should_ignore(Path("src/__pycache__"), ["__pycache__"]))

    def test_detect_language_python(self):
        """Test Python language detection."""
        self.assertEqual(_detect_language(Path("test.py")), "Python")

    def test_detect_language_javascript(self):
        """Test JavaScript language detection."""
        self.assertEqual(_detect_language(Path("app.js")), "JavaScript")

    def test_detect_language_unknown(self):
        """Test unknown extension returns None."""
        self.assertIsNone(_detect_language(Path("data.xyz123")))

    def test_get_comment_markers_python(self):
        """Test Python comment markers."""
        single, multi_start, multi_end = _get_comment_markers("Python")
        self.assertEqual(single, "#")
        self.assertEqual(multi_start, '"""')
        self.assertEqual(multi_end, '"""')

    def test_get_comment_markers_javascript(self):
        """Test JavaScript comment markers."""
        single, multi_start, multi_end = _get_comment_markers("JavaScript")
        self.assertEqual(single, "//")
        self.assertEqual(multi_start, "/*")
        self.assertEqual(multi_end, "*/")


class TestCodeMetricsCore(unittest.TestCase):
    """Test core CodeMetrics analysis functionality."""

    def setUp(self):
        """Create a temporary directory with test files."""
        self.temp_dir = tempfile.mkdtemp()
        self.cm = CodeMetrics()

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _write_file(self, name: str, content: str) -> str:
        """Helper to write a test file."""
        filepath = os.path.join(self.temp_dir, name)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def test_analyze_python_file(self):
        """Test analysis of a Python file."""
        content = '''#!/usr/bin/env python3
"""Module docstring."""

import os
import sys

# Constants
VERSION = "1.0"

class MyClass:
    """A test class."""

    def method(self, x: int) -> str:
        """Do something."""
        if x > 0:
            return str(x)
        else:
            return "zero"

def helper(a, b):
    # Helper function
    for i in range(a):
        if i > b:
            break
    return True
'''
        filepath = self._write_file("test.py", content)
        metrics = self.cm.analyze_file(filepath)

        self.assertEqual(metrics.language, "Python")
        self.assertGreater(metrics.total_lines, 0)
        self.assertGreater(metrics.code_lines, 0)
        self.assertGreater(metrics.comment_lines, 0)
        self.assertGreater(metrics.blank_lines, 0)
        self.assertEqual(metrics.class_count, 1)
        self.assertEqual(metrics.function_count, 2)  # method + helper
        self.assertEqual(metrics.import_count, 2)
        self.assertTrue(metrics.has_docstring)
        self.assertTrue(metrics.has_type_hints)
        self.assertGreater(metrics.complexity_score, 0)

    def test_analyze_javascript_file(self):
        """Test analysis of a JavaScript file."""
        content = '''// Main application
const express = require("express");

/**
 * Server class
 */
class Server {
    constructor() {
        this.app = express();
    }

    start() {
        if (this.app) {
            console.log("Starting...");
        }
    }
}

function helper() {
    for (let i = 0; i < 10; i++) {
        console.log(i);
    }
}
'''
        filepath = self._write_file("app.js", content)
        metrics = self.cm.analyze_file(filepath)

        self.assertEqual(metrics.language, "JavaScript")
        self.assertGreater(metrics.total_lines, 0)
        self.assertGreater(metrics.code_lines, 0)
        self.assertGreater(metrics.comment_lines, 0)
        self.assertEqual(metrics.class_count, 1)
        self.assertGreater(metrics.complexity_score, 0)

    def test_analyze_empty_file(self):
        """Test analysis of an empty file."""
        filepath = self._write_file("empty.py", "")
        metrics = self.cm.analyze_file(filepath)

        self.assertEqual(metrics.total_lines, 0)
        self.assertEqual(metrics.code_lines, 0)
        self.assertEqual(metrics.comment_lines, 0)
        self.assertEqual(metrics.blank_lines, 0)

    def test_analyze_blank_lines_only(self):
        """Test analysis of a file with only blank lines."""
        filepath = self._write_file("blank.py", "\n\n\n\n\n")
        metrics = self.cm.analyze_file(filepath)

        self.assertEqual(metrics.code_lines, 0)
        self.assertEqual(metrics.comment_lines, 0)
        self.assertEqual(metrics.blank_lines, 5)

    def test_analyze_comments_only(self):
        """Test analysis of a file with only comments."""
        content = "# Comment 1\n# Comment 2\n# Comment 3\n"
        filepath = self._write_file("comments.py", content)
        metrics = self.cm.analyze_file(filepath)

        self.assertEqual(metrics.code_lines, 0)
        self.assertEqual(metrics.comment_lines, 3)

    def test_analyze_nonexistent_file(self):
        """Test analysis of a nonexistent file raises error."""
        with self.assertRaises(FileNotFoundError):
            self.cm.analyze_file("/nonexistent/file.py")

    def test_analyze_directory_as_file(self):
        """Test analysis of a directory path raises error."""
        with self.assertRaises(ValueError):
            self.cm.analyze_file(self.temp_dir)

    def test_analyze_project(self):
        """Test analysis of a project directory."""
        self._write_file("main.py", "def main():\n    print('hello')\n")
        self._write_file("utils.py", "# Utils\ndef helper():\n    pass\n")
        self._write_file("README.md", "# Project\nDescription here.\n")

        project = self.cm.analyze_project(self.temp_dir)

        self.assertGreater(project.total_files, 0)
        self.assertGreater(project.total_lines, 0)
        self.assertIsNotNone(project.health_grade)
        self.assertGreater(len(project.language_breakdown), 0)

    def test_analyze_project_nonexistent(self):
        """Test analysis of nonexistent directory raises error."""
        with self.assertRaises(FileNotFoundError):
            self.cm.analyze_project("/nonexistent/dir")

    def test_analyze_project_file_path(self):
        """Test analysis with file path instead of directory raises error."""
        filepath = self._write_file("single.py", "x = 1\n")
        with self.assertRaises(ValueError):
            self.cm.analyze_project(filepath)

    def test_extension_filter(self):
        """Test filtering by file extensions."""
        self._write_file("code.py", "x = 1\n")
        self._write_file("script.js", "var x = 1;\n")
        self._write_file("doc.md", "# Title\n")

        cm = CodeMetrics(include_extensions=[".py"])
        project = cm.analyze_project(self.temp_dir)

        languages = set(f.language for f in project.files)
        self.assertIn("Python", languages)
        self.assertNotIn("JavaScript", languages)

    def test_ignore_patterns(self):
        """Test custom ignore patterns."""
        self._write_file("main.py", "x = 1\n")
        os.makedirs(os.path.join(self.temp_dir, "vendor"), exist_ok=True)
        self._write_file("vendor/lib.py", "y = 2\n")

        cm = CodeMetrics(ignore_patterns=["vendor"])
        project = cm.analyze_project(self.temp_dir)

        file_paths = [f.path for f in project.files]
        for fp in file_paths:
            self.assertNotIn("vendor", fp)

    def test_compare_projects(self):
        """Test comparing multiple projects."""
        dir1 = os.path.join(self.temp_dir, "proj1")
        dir2 = os.path.join(self.temp_dir, "proj2")
        os.makedirs(dir1)
        os.makedirs(dir2)

        with open(os.path.join(dir1, "a.py"), "w") as f:
            f.write("def func1():\n    pass\n")
        with open(os.path.join(dir2, "b.py"), "w") as f:
            f.write("def func2():\n    return 1\n\ndef func3():\n    return 2\n")

        results = self.cm.compare_projects([dir1, dir2])
        self.assertEqual(len(results), 2)

    def test_max_line_length(self):
        """Test max line length detection."""
        content = "short\n" + "x" * 200 + "\nshort again\n"
        filepath = self._write_file("long.py", content)
        metrics = self.cm.analyze_file(filepath)

        self.assertEqual(metrics.max_line_length, 200)

    def test_multiline_comment_python(self):
        """Test Python multiline comment (docstring) detection."""
        content = '"""\nThis is a\nmultiline docstring\n"""\nx = 1\n'
        filepath = self._write_file("doc.py", content)
        metrics = self.cm.analyze_file(filepath)

        self.assertGreater(metrics.comment_lines, 0)
        self.assertGreater(metrics.code_lines, 0)


class TestOutputFormatters(unittest.TestCase):
    """Test output formatting functions."""

    def _make_project(self) -> ProjectMetrics:
        """Create a test ProjectMetrics object."""
        pm = ProjectMetrics("/test/project", "TestProject")
        f1 = FileMetrics("/test/project/main.py", "Python")
        f1.total_lines = 100
        f1.code_lines = 70
        f1.comment_lines = 15
        f1.blank_lines = 15
        f1.function_count = 5
        f1.class_count = 1
        f1.complexity_score = 20
        f1.file_size_bytes = 3000
        pm.files = [f1]
        return pm

    def test_terminal_format(self):
        """Test terminal output format."""
        pm = self._make_project()
        output = format_terminal(pm)
        self.assertIn("CODEMETRICS", output)
        self.assertIn("TestProject", output)
        self.assertIn("SUMMARY", output)
        self.assertIn("LANGUAGE BREAKDOWN", output)

    def test_terminal_verbose(self):
        """Test terminal verbose output includes all files."""
        pm = self._make_project()
        output = format_terminal(pm, verbose=True)
        self.assertIn("ALL FILES", output)
        self.assertIn("main.py", output)

    def test_json_format(self):
        """Test JSON output format is valid JSON."""
        pm = self._make_project()
        output = format_json(pm)
        data = json.loads(output)
        self.assertEqual(data["project_name"], "TestProject")
        self.assertIn("summary", data)
        self.assertIn("files", data)
        self.assertEqual(len(data["files"]), 1)

    def test_markdown_format(self):
        """Test Markdown output format."""
        pm = self._make_project()
        output = format_markdown(pm)
        self.assertIn("# CodeMetrics Report", output)
        self.assertIn("## Summary", output)
        self.assertIn("| Metric | Value |", output)
        self.assertIn("TestProject", output)

    def test_comparison_format(self):
        """Test comparison output format."""
        pm1 = ProjectMetrics("/test/p1", "Project1")
        f1 = FileMetrics("/test/p1/a.py", "Python")
        f1.code_lines = 100
        f1.comment_lines = 10
        f1.function_count = 5
        pm1.files = [f1]

        pm2 = ProjectMetrics("/test/p2", "Project2")
        f2 = FileMetrics("/test/p2/b.py", "Python")
        f2.code_lines = 200
        f2.comment_lines = 20
        f2.function_count = 10
        pm2.files = [f2]

        output = format_comparison([pm1, pm2])
        self.assertIn("Project Comparison", output)
        self.assertIn("Project1", output)
        self.assertIn("Project2", output)
        self.assertIn("TOTAL", output)

    def test_comparison_empty(self):
        """Test comparison with no projects."""
        output = format_comparison([])
        self.assertIn("No projects to compare", output)


class TestLanguageSupport(unittest.TestCase):
    """Test language detection and support."""

    def test_python_detection(self):
        """Test Python file detection."""
        self.assertEqual(_detect_language(Path("app.py")), "Python")

    def test_typescript_detection(self):
        """Test TypeScript file detection."""
        self.assertEqual(_detect_language(Path("app.ts")), "TypeScript")
        self.assertEqual(_detect_language(Path("app.tsx")), "TypeScript (JSX)")

    def test_css_detection(self):
        """Test CSS file detection."""
        self.assertEqual(_detect_language(Path("style.css")), "CSS")

    def test_shell_detection(self):
        """Test Shell script detection."""
        self.assertEqual(_detect_language(Path("deploy.sh")), "Shell")

    def test_yaml_detection(self):
        """Test YAML file detection."""
        self.assertEqual(_detect_language(Path("config.yml")), "YAML")
        self.assertEqual(_detect_language(Path("config.yaml")), "YAML")

    def test_go_detection(self):
        """Test Go file detection."""
        self.assertEqual(_detect_language(Path("main.go")), "Go")

    def test_rust_detection(self):
        """Test Rust file detection."""
        self.assertEqual(_detect_language(Path("lib.rs")), "Rust")

    def test_language_map_completeness(self):
        """Test that all language map entries have required fields."""
        for ext, (lang, single, multi_start, multi_end) in LANGUAGE_MAP.items():
            self.assertTrue(ext.startswith("."), f"Extension {ext} should start with .")
            self.assertIsInstance(lang, str)
            self.assertTrue(len(lang) > 0, f"Language name for {ext} is empty")


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.cm = CodeMetrics()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_file_with_special_characters(self):
        """Test analysis of file with special characters in name."""
        filepath = os.path.join(self.temp_dir, "test-file_v2.0.py")
        with open(filepath, "w") as f:
            f.write("x = 1\n")
        metrics = self.cm.analyze_file(filepath)
        self.assertEqual(metrics.code_lines, 1)

    def test_deeply_nested_project(self):
        """Test analysis of deeply nested directory structure."""
        deep_path = os.path.join(self.temp_dir, "a", "b", "c", "d")
        os.makedirs(deep_path)
        with open(os.path.join(deep_path, "deep.py"), "w") as f:
            f.write("x = 1\n")

        project = self.cm.analyze_project(self.temp_dir)
        self.assertEqual(project.total_files, 1)

    def test_empty_project_directory(self):
        """Test analysis of empty directory."""
        project = self.cm.analyze_project(self.temp_dir)
        self.assertEqual(project.total_files, 0)
        self.assertEqual(project.total_lines, 0)
        self.assertEqual(project.health_grade, "N/A")

    def test_file_size_limit(self):
        """Test that files exceeding size limit are rejected."""
        cm = CodeMetrics(max_file_size_mb=0.001)  # 1KB limit
        filepath = os.path.join(self.temp_dir, "big.py")
        with open(filepath, "w") as f:
            f.write("x = 1\n" * 1000)  # ~6KB

        with self.assertRaises(ValueError) as ctx:
            cm.analyze_file(filepath)
        self.assertIn("too large", str(ctx.exception).lower())

    def test_version_constant(self):
        """Test version constant is set."""
        self.assertEqual(VERSION, "1.0.0")


def run_tests():
    """Run all tests with formatted output."""
    print("=" * 70)
    print(f"TESTING: CodeMetrics v{VERSION}")
    print("=" * 70)

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestFileMetrics))
    suite.addTests(loader.loadTestsFromTestCase(TestProjectMetrics))
    suite.addTests(loader.loadTestsFromTestCase(TestHelperFunctions))
    suite.addTests(loader.loadTestsFromTestCase(TestCodeMetricsCore))
    suite.addTests(loader.loadTestsFromTestCase(TestOutputFormatters))
    suite.addTests(loader.loadTestsFromTestCase(TestLanguageSupport))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 70)
    passed = result.testsRun - len(result.failures) - len(result.errors)
    print(f"RESULTS: {result.testsRun} tests run")
    print(f"[OK] Passed: {passed}")
    if result.failures:
        print(f"[X] Failed: {len(result.failures)}")
    if result.errors:
        print(f"[X] Errors: {len(result.errors)}")
    print("=" * 70)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
