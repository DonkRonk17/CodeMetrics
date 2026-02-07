#!/usr/bin/env python3
"""
CodeMetrics - Project Code Health Analyzer

Analyze any codebase for lines of code, complexity, comment density,
file size distribution, language breakdown, and overall project health.
Generate professional reports in terminal, JSON, or Markdown format.

Zero dependencies - uses only Python standard library.

Author: ATLAS (Team Brain)
For: Logan Smith / Metaphy LLC
Version: 1.0.0
Date: February 7, 2026
License: MIT
"""

import argparse
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ============== CONSTANTS ==============

VERSION = "1.0.0"
TOOL_NAME = "CodeMetrics"

# Language definitions: extension -> (language name, single-line comment, multi-line start, multi-line end)
LANGUAGE_MAP: Dict[str, Tuple[str, str, str, str]] = {
    ".py": ("Python", "#", '"""', '"""'),
    ".js": ("JavaScript", "//", "/*", "*/"),
    ".ts": ("TypeScript", "//", "/*", "*/"),
    ".tsx": ("TypeScript (JSX)", "//", "/*", "*/"),
    ".jsx": ("JavaScript (JSX)", "//", "/*", "*/"),
    ".java": ("Java", "//", "/*", "*/"),
    ".c": ("C", "//", "/*", "*/"),
    ".cpp": ("C++", "//", "/*", "*/"),
    ".h": ("C/C++ Header", "//", "/*", "*/"),
    ".cs": ("C#", "//", "/*", "*/"),
    ".go": ("Go", "//", "/*", "*/"),
    ".rs": ("Rust", "//", "/*", "*/"),
    ".rb": ("Ruby", "#", "=begin", "=end"),
    ".php": ("PHP", "//", "/*", "*/"),
    ".swift": ("Swift", "//", "/*", "*/"),
    ".kt": ("Kotlin", "//", "/*", "*/"),
    ".r": ("R", "#", "", ""),
    ".R": ("R", "#", "", ""),
    ".sh": ("Shell", "#", "", ""),
    ".bash": ("Bash", "#", "", ""),
    ".ps1": ("PowerShell", "#", "<#", "#>"),
    ".sql": ("SQL", "--", "/*", "*/"),
    ".lua": ("Lua", "--", "--[[", "]]"),
    ".pl": ("Perl", "#", "=pod", "=cut"),
    ".html": ("HTML", "", "<!--", "-->"),
    ".css": ("CSS", "", "/*", "*/"),
    ".scss": ("SCSS", "//", "/*", "*/"),
    ".xml": ("XML", "", "<!--", "-->"),
    ".yaml": ("YAML", "#", "", ""),
    ".yml": ("YAML", "#", "", ""),
    ".toml": ("TOML", "#", "", ""),
    ".ini": ("INI", ";", "", ""),
    ".cfg": ("Config", "#", "", ""),
    ".md": ("Markdown", "", "", ""),
    ".json": ("JSON", "", "", ""),
    ".txt": ("Text", "", "", ""),
}

# Default patterns to ignore
DEFAULT_IGNORE_PATTERNS = [
    "__pycache__",
    ".git",
    ".svn",
    ".hg",
    "node_modules",
    ".venv",
    "venv",
    "env",
    ".env",
    ".idea",
    ".vscode",
    ".mypy_cache",
    ".pytest_cache",
    ".tox",
    "dist",
    "build",
    "*.egg-info",
    ".DS_Store",
    "Thumbs.db",
    "*.pyc",
    "*.pyo",
    "*.class",
    "*.o",
    "*.so",
    "*.dll",
    "*.exe",
    "*.png",
    "*.jpg",
    "*.jpeg",
    "*.gif",
    "*.ico",
    "*.svg",
    "*.woff",
    "*.woff2",
    "*.ttf",
    "*.eot",
    "*.mp3",
    "*.mp4",
    "*.wav",
    "*.avi",
    "*.pdf",
    "*.zip",
    "*.tar",
    "*.gz",
    "*.bz2",
    "*.7z",
    "*.db",
    "*.sqlite",
    "*.sqlite3",
]

# Complexity indicators per language
COMPLEXITY_KEYWORDS = {
    "Python": ["if ", "elif ", "else:", "for ", "while ", "try:", "except ", "with ",
               "def ", "class ", "lambda ", "and ", "or ", "not "],
    "JavaScript": ["if ", "else ", "for ", "while ", "switch ", "case ", "try ",
                    "catch ", "function ", "class ", "=> ", "&& ", "|| "],
    "TypeScript": ["if ", "else ", "for ", "while ", "switch ", "case ", "try ",
                    "catch ", "function ", "class ", "=> ", "&& ", "|| ",
                    "interface ", "type "],
    "default": ["if ", "else ", "for ", "while ", "switch ", "case ", "try ",
                "catch ", "function ", "class "],
}


# ============== DATA CLASSES ==============

class FileMetrics:
    """Metrics for a single file."""

    def __init__(self, path: str, language: str = "Unknown"):
        self.path: str = path
        self.language: str = language
        self.total_lines: int = 0
        self.code_lines: int = 0
        self.comment_lines: int = 0
        self.blank_lines: int = 0
        self.file_size_bytes: int = 0
        self.complexity_score: int = 0
        self.function_count: int = 0
        self.class_count: int = 0
        self.import_count: int = 0
        self.max_line_length: int = 0
        self.avg_line_length: float = 0.0
        self.has_docstring: bool = False
        self.has_type_hints: bool = False

    @property
    def comment_density(self) -> float:
        """Percentage of comment lines relative to code lines."""
        if self.code_lines == 0:
            return 0.0
        return (self.comment_lines / (self.code_lines + self.comment_lines)) * 100

    @property
    def health_grade(self) -> str:
        """Letter grade based on comment density and complexity."""
        score = 100
        # Penalize low comment density
        if self.comment_density < 5:
            score -= 20
        elif self.comment_density < 10:
            score -= 10
        # Penalize excessive complexity per line of code
        if self.code_lines > 0:
            complexity_ratio = self.complexity_score / self.code_lines
            if complexity_ratio > 0.5:
                score -= 20
            elif complexity_ratio > 0.3:
                score -= 10
        # Penalize very long files
        if self.total_lines > 1000:
            score -= 10
        elif self.total_lines > 500:
            score -= 5
        # Penalize very long lines
        if self.max_line_length > 200:
            score -= 10
        elif self.max_line_length > 120:
            score -= 5
        # Bonus for docstrings
        if self.has_docstring:
            score += 5
        # Bonus for type hints
        if self.has_type_hints:
            score += 5
        # Clamp
        score = max(0, min(100, score))
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "path": self.path,
            "language": self.language,
            "total_lines": self.total_lines,
            "code_lines": self.code_lines,
            "comment_lines": self.comment_lines,
            "blank_lines": self.blank_lines,
            "file_size_bytes": self.file_size_bytes,
            "complexity_score": self.complexity_score,
            "function_count": self.function_count,
            "class_count": self.class_count,
            "import_count": self.import_count,
            "max_line_length": self.max_line_length,
            "avg_line_length": round(self.avg_line_length, 1),
            "comment_density": round(self.comment_density, 1),
            "has_docstring": self.has_docstring,
            "has_type_hints": self.has_type_hints,
            "health_grade": self.health_grade,
        }


class ProjectMetrics:
    """Aggregated metrics for an entire project."""

    def __init__(self, path: str, name: str = ""):
        self.path: str = str(Path(path).resolve())
        resolved = Path(path).resolve()
        self.name: str = name or resolved.name or str(resolved)
        self.files: List[FileMetrics] = []
        self.scan_time: float = 0.0
        self.timestamp: str = datetime.now().isoformat()
        self.ignored_count: int = 0

    @property
    def total_files(self) -> int:
        return len(self.files)

    @property
    def total_lines(self) -> int:
        return sum(f.total_lines for f in self.files)

    @property
    def total_code_lines(self) -> int:
        return sum(f.code_lines for f in self.files)

    @property
    def total_comment_lines(self) -> int:
        return sum(f.comment_lines for f in self.files)

    @property
    def total_blank_lines(self) -> int:
        return sum(f.blank_lines for f in self.files)

    @property
    def total_size_bytes(self) -> int:
        return sum(f.file_size_bytes for f in self.files)

    @property
    def total_functions(self) -> int:
        return sum(f.function_count for f in self.files)

    @property
    def total_classes(self) -> int:
        return sum(f.class_count for f in self.files)

    @property
    def total_complexity(self) -> int:
        return sum(f.complexity_score for f in self.files)

    @property
    def avg_comment_density(self) -> float:
        """Average comment density across all files."""
        total_code = self.total_code_lines
        total_comments = self.total_comment_lines
        if total_code + total_comments == 0:
            return 0.0
        return (total_comments / (total_code + total_comments)) * 100

    @property
    def language_breakdown(self) -> Dict[str, Dict[str, int]]:
        """Breakdown of files and lines by language."""
        breakdown: Dict[str, Dict[str, int]] = {}
        for f in self.files:
            lang = f.language
            if lang not in breakdown:
                breakdown[lang] = {"files": 0, "code_lines": 0, "total_lines": 0}
            breakdown[lang]["files"] += 1
            breakdown[lang]["code_lines"] += f.code_lines
            breakdown[lang]["total_lines"] += f.total_lines
        return dict(sorted(breakdown.items(), key=lambda x: x[1]["code_lines"], reverse=True))

    @property
    def health_grade(self) -> str:
        """Overall project health grade."""
        if not self.files:
            return "N/A"
        grades = [f.health_grade for f in self.files]
        grade_map = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}
        avg = sum(grade_map.get(g, 0) for g in grades) / len(grades)
        if avg >= 3.5:
            return "A"
        elif avg >= 2.5:
            return "B"
        elif avg >= 1.5:
            return "C"
        elif avg >= 0.5:
            return "D"
        else:
            return "F"

    @property
    def largest_files(self) -> List[FileMetrics]:
        """Top 10 largest files by line count."""
        return sorted(self.files, key=lambda f: f.total_lines, reverse=True)[:10]

    @property
    def most_complex_files(self) -> List[FileMetrics]:
        """Top 10 most complex files."""
        return sorted(self.files, key=lambda f: f.complexity_score, reverse=True)[:10]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "project_name": self.name,
            "project_path": self.path,
            "timestamp": self.timestamp,
            "scan_time_seconds": round(self.scan_time, 3),
            "summary": {
                "total_files": self.total_files,
                "total_lines": self.total_lines,
                "code_lines": self.total_code_lines,
                "comment_lines": self.total_comment_lines,
                "blank_lines": self.total_blank_lines,
                "total_size_bytes": self.total_size_bytes,
                "total_size_readable": _format_size(self.total_size_bytes),
                "total_functions": self.total_functions,
                "total_classes": self.total_classes,
                "total_complexity": self.total_complexity,
                "avg_comment_density": round(self.avg_comment_density, 1),
                "health_grade": self.health_grade,
                "ignored_files": self.ignored_count,
            },
            "language_breakdown": self.language_breakdown,
            "files": [f.to_dict() for f in self.files],
        }


# ============== HELPER FUNCTIONS ==============

def _format_size(size_bytes: int) -> str:
    """Format bytes into human-readable string."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"


def _format_number(num: int) -> str:
    """Format number with comma separators."""
    return f"{num:,}"


def _make_bar(value: float, max_value: float, width: int = 20) -> str:
    """Create an ASCII progress bar."""
    if max_value == 0:
        return " " * width
    filled = int((value / max_value) * width)
    filled = min(filled, width)
    return "#" * filled + "-" * (width - filled)


def _should_ignore(path: Path, ignore_patterns: List[str]) -> bool:
    """Check if a path should be ignored based on patterns."""
    path_str = str(path)
    name = path.name
    for pattern in ignore_patterns:
        if pattern.startswith("*."):
            # Extension pattern
            ext = pattern[1:]
            if name.endswith(ext):
                return True
        elif pattern in path_str or name == pattern:
            return True
    return False


def _detect_language(filepath: Path) -> Optional[str]:
    """Detect programming language from file extension."""
    ext = filepath.suffix.lower()
    if ext in LANGUAGE_MAP:
        return LANGUAGE_MAP[ext][0]
    return None


def _get_comment_markers(language: str) -> Tuple[str, str, str]:
    """Get comment markers for a language."""
    for ext, (lang, single, multi_start, multi_end) in LANGUAGE_MAP.items():
        if lang == language:
            return single, multi_start, multi_end
    return "", "", ""


# ============== CORE ANALYSIS ==============

class CodeMetrics:
    """
    Main class for code analysis.

    Analyzes files and directories for lines of code, complexity,
    comment density, and overall project health.

    Example:
        >>> cm = CodeMetrics()
        >>> metrics = cm.analyze_project("/path/to/project")
        >>> print(f"Total LOC: {metrics.total_code_lines}")
    """

    def __init__(self, ignore_patterns: Optional[List[str]] = None,
                 max_file_size_mb: float = 10.0,
                 include_extensions: Optional[List[str]] = None):
        """
        Initialize CodeMetrics analyzer.

        Args:
            ignore_patterns: List of patterns to ignore (files/dirs).
                             Defaults to common patterns (.git, node_modules, etc.)
            max_file_size_mb: Maximum file size to analyze in MB. Default 10MB.
            include_extensions: If provided, only analyze files with these extensions.
                                Example: ['.py', '.js', '.ts']
        """
        self.ignore_patterns = ignore_patterns or DEFAULT_IGNORE_PATTERNS
        self.max_file_size_bytes = int(max_file_size_mb * 1024 * 1024)
        self.include_extensions = include_extensions

    def analyze_file(self, filepath: str) -> FileMetrics:
        """
        Analyze a single file for code metrics.

        Args:
            filepath: Path to the file to analyze.

        Returns:
            FileMetrics object with all computed metrics.

        Raises:
            FileNotFoundError: If the file doesn't exist.
            ValueError: If the file is too large or not a recognized format.
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        if not path.is_file():
            raise ValueError(f"Not a file: {filepath}")

        file_size = path.stat().st_size
        if file_size > self.max_file_size_bytes:
            raise ValueError(
                f"File too large: {_format_size(file_size)} "
                f"(max: {_format_size(self.max_file_size_bytes)})"
            )

        language = _detect_language(path)
        if language is None:
            language = "Unknown"

        metrics = FileMetrics(str(path), language)
        metrics.file_size_bytes = file_size

        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            # Binary or unreadable file
            return metrics

        lines = content.splitlines()
        metrics.total_lines = len(lines)

        if not lines:
            return metrics

        # Get comment markers
        single_comment, multi_start, multi_end = _get_comment_markers(language)

        in_multiline_comment = False
        line_lengths = []

        for line in lines:
            stripped = line.strip()

            # Blank line
            if not stripped:
                metrics.blank_lines += 1
                continue

            line_lengths.append(len(line))
            line_len = len(line)
            if line_len > metrics.max_line_length:
                metrics.max_line_length = line_len

            # Multi-line comment tracking
            if in_multiline_comment:
                metrics.comment_lines += 1
                if multi_end and multi_end in stripped:
                    in_multiline_comment = False
                continue

            # Check for multi-line comment start
            if multi_start and multi_start in stripped:
                metrics.comment_lines += 1
                # Check if it also ends on the same line
                if multi_end and multi_end in stripped:
                    # Check it's not the same position (like """ used for docstring on one line)
                    start_idx = stripped.find(multi_start)
                    end_idx = stripped.find(multi_end, start_idx + len(multi_start))
                    if end_idx == -1:
                        in_multiline_comment = True
                else:
                    in_multiline_comment = True
                continue

            # Single-line comment
            if single_comment and stripped.startswith(single_comment):
                metrics.comment_lines += 1
                continue

            # Code line
            metrics.code_lines += 1

        # Average line length (code lines only)
        if line_lengths:
            metrics.avg_line_length = sum(line_lengths) / len(line_lengths)

        # Language-specific analysis
        self._analyze_structure(content, language, metrics)

        return metrics

    def _analyze_structure(self, content: str, language: str, metrics: FileMetrics) -> None:
        """Analyze code structure: functions, classes, complexity, etc."""

        # Function detection
        if language == "Python":
            metrics.function_count = len(re.findall(r'^\s*def\s+\w+', content, re.MULTILINE))
            metrics.class_count = len(re.findall(r'^\s*class\s+\w+', content, re.MULTILINE))
            metrics.import_count = len(re.findall(r'^\s*(?:import|from)\s+', content, re.MULTILINE))
            metrics.has_docstring = '"""' in content or "'''" in content
            metrics.has_type_hints = bool(re.search(r'def\s+\w+\([^)]*:\s*\w+', content))
        elif language in ("JavaScript", "TypeScript", "TypeScript (JSX)", "JavaScript (JSX)"):
            metrics.function_count = len(re.findall(
                r'(?:function\s+\w+|(?:const|let|var)\s+\w+\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))',
                content
            ))
            metrics.class_count = len(re.findall(r'\bclass\s+\w+', content))
            metrics.import_count = len(re.findall(
                r'(?:import\s+|require\s*\()', content
            ))
            metrics.has_docstring = "/**" in content
            metrics.has_type_hints = language.startswith("TypeScript")
        elif language in ("Java", "C#", "Kotlin"):
            metrics.function_count = len(re.findall(
                r'(?:public|private|protected|static)\s+[\w<>\[\]]+\s+\w+\s*\(', content
            ))
            metrics.class_count = len(re.findall(r'\bclass\s+\w+', content))
            metrics.import_count = len(re.findall(r'^\s*import\s+', content, re.MULTILINE))
            metrics.has_docstring = "/**" in content
            metrics.has_type_hints = True  # Statically typed
        elif language in ("Go", "Rust", "C", "C++"):
            metrics.function_count = len(re.findall(r'\bfunc\s+\w+|\w+\s+\w+\s*\([^)]*\)\s*\{', content))
            metrics.class_count = len(re.findall(r'\b(?:struct|type)\s+\w+', content))
            metrics.import_count = len(re.findall(r'(?:#include|import)\s+', content))
            metrics.has_type_hints = True  # Statically typed
        else:
            # Generic detection
            metrics.function_count = len(re.findall(r'\bfunction\s+\w+|\bdef\s+\w+', content))
            metrics.class_count = len(re.findall(r'\bclass\s+\w+', content))

        # Complexity scoring (language-aware)
        lang_base = language.split(" (")[0]  # Remove (JSX) suffix
        keywords = COMPLEXITY_KEYWORDS.get(lang_base, COMPLEXITY_KEYWORDS["default"])
        for keyword in keywords:
            metrics.complexity_score += content.count(keyword)

    def analyze_project(self, project_path: str, name: str = "") -> ProjectMetrics:
        """
        Analyze an entire project directory.

        Args:
            project_path: Path to the project root directory.
            name: Optional project name. Defaults to directory name.

        Returns:
            ProjectMetrics object with aggregated metrics.

        Raises:
            FileNotFoundError: If the directory doesn't exist.
            ValueError: If the path is not a directory.
        """
        path = Path(project_path)
        if not path.exists():
            raise FileNotFoundError(f"Directory not found: {project_path}")
        if not path.is_dir():
            raise ValueError(f"Not a directory: {project_path}")

        start_time = time.time()
        project = ProjectMetrics(str(path), name)

        for root, dirs, files in os.walk(path):
            root_path = Path(root)

            # Filter out ignored directories (in-place to prevent os.walk descent)
            dirs[:] = [
                d for d in dirs
                if not _should_ignore(root_path / d, self.ignore_patterns)
            ]

            for filename in files:
                filepath = root_path / filename

                # Check ignore patterns
                if _should_ignore(filepath, self.ignore_patterns):
                    project.ignored_count += 1
                    continue

                # Check extension filter
                if self.include_extensions:
                    if filepath.suffix.lower() not in self.include_extensions:
                        project.ignored_count += 1
                        continue

                # Check if it's a recognized file type
                language = _detect_language(filepath)
                if language is None:
                    project.ignored_count += 1
                    continue

                try:
                    file_metrics = self.analyze_file(str(filepath))
                    project.files.append(file_metrics)
                except (ValueError, OSError):
                    project.ignored_count += 1

        project.scan_time = time.time() - start_time
        return project

    def compare_projects(self, paths: List[str]) -> List[ProjectMetrics]:
        """
        Analyze and compare multiple projects.

        Args:
            paths: List of project directory paths.

        Returns:
            List of ProjectMetrics objects for comparison.
        """
        results = []
        for path in paths:
            try:
                metrics = self.analyze_project(path)
                results.append(metrics)
            except (FileNotFoundError, ValueError) as e:
                print(f"[!] Skipping {path}: {e}", file=sys.stderr)
        return results


# ============== OUTPUT FORMATTERS ==============

def format_terminal(project: ProjectMetrics, verbose: bool = False) -> str:
    """Format project metrics for terminal display."""
    lines = []
    sep = "=" * 72

    lines.append(sep)
    lines.append(f"  CODEMETRICS v{VERSION} - Project Health Report")
    lines.append(sep)
    lines.append(f"  Project:    {project.name}")
    lines.append(f"  Path:       {project.path}")
    lines.append(f"  Scanned:    {project.timestamp[:19]}")
    lines.append(f"  Scan Time:  {project.scan_time:.3f}s")
    lines.append(sep)

    # Summary
    lines.append("")
    lines.append("  SUMMARY")
    lines.append("  " + "-" * 40)
    lines.append(f"  Total Files:      {_format_number(project.total_files)}")
    lines.append(f"  Total Lines:      {_format_number(project.total_lines)}")
    lines.append(f"  Code Lines:       {_format_number(project.total_code_lines)}")
    lines.append(f"  Comment Lines:    {_format_number(project.total_comment_lines)}")
    lines.append(f"  Blank Lines:      {_format_number(project.total_blank_lines)}")
    lines.append(f"  Total Size:       {_format_size(project.total_size_bytes)}")
    lines.append(f"  Functions:        {_format_number(project.total_functions)}")
    lines.append(f"  Classes:          {_format_number(project.total_classes)}")
    lines.append(f"  Complexity:       {_format_number(project.total_complexity)}")
    lines.append(f"  Comment Density:  {project.avg_comment_density:.1f}%")
    lines.append(f"  Health Grade:     {project.health_grade}")
    lines.append(f"  Ignored Files:    {_format_number(project.ignored_count)}")

    # Language breakdown
    breakdown = project.language_breakdown
    if breakdown:
        lines.append("")
        lines.append("  LANGUAGE BREAKDOWN")
        lines.append("  " + "-" * 40)
        max_code = max(v["code_lines"] for v in breakdown.values()) if breakdown else 1
        lines.append(f"  {'Language':<20} {'Files':>6} {'Code':>8}  {'Bar'}")
        lines.append(f"  {'--------':<20} {'-----':>6} {'----':>8}  {'---'}")
        for lang, data in breakdown.items():
            bar = _make_bar(data["code_lines"], max_code, 20)
            lines.append(
                f"  {lang:<20} {data['files']:>6} {_format_number(data['code_lines']):>8}  [{bar}]"
            )

    # Top files by size
    largest = project.largest_files
    if largest:
        lines.append("")
        lines.append("  LARGEST FILES (by line count)")
        lines.append("  " + "-" * 40)
        lines.append(f"  {'#':>3} {'Lines':>7} {'Grade':>6}  {'File'}")
        lines.append(f"  {'--':>3} {'-----':>7} {'-----':>6}  {'----'}")
        for i, f in enumerate(largest[:10], 1):
            rel_path = f.path
            try:
                rel_path = str(Path(f.path).relative_to(project.path))
            except ValueError:
                pass
            lines.append(
                f"  {i:>3} {_format_number(f.total_lines):>7} {f.health_grade:>6}  {rel_path}"
            )

    # Top files by complexity
    most_complex = project.most_complex_files
    if most_complex and most_complex[0].complexity_score > 0:
        lines.append("")
        lines.append("  MOST COMPLEX FILES")
        lines.append("  " + "-" * 40)
        lines.append(f"  {'#':>3} {'Score':>7} {'Grade':>6}  {'File'}")
        lines.append(f"  {'--':>3} {'-----':>7} {'-----':>6}  {'----'}")
        for i, f in enumerate(most_complex[:10], 1):
            if f.complexity_score == 0:
                break
            rel_path = f.path
            try:
                rel_path = str(Path(f.path).relative_to(project.path))
            except ValueError:
                pass
            lines.append(
                f"  {i:>3} {_format_number(f.complexity_score):>7} {f.health_grade:>6}  {rel_path}"
            )

    # Verbose: all files
    if verbose and project.files:
        lines.append("")
        lines.append("  ALL FILES")
        lines.append("  " + "-" * 40)
        lines.append(f"  {'File':<40} {'Lang':<12} {'Lines':>7} {'Code':>7} {'Cmnt':>5} {'Grade':>6}")
        lines.append(f"  {'----':<40} {'----':<12} {'-----':>7} {'----':>7} {'----':>5} {'-----':>6}")
        for f in sorted(project.files, key=lambda x: x.path):
            rel_path = f.path
            try:
                rel_path = str(Path(f.path).relative_to(project.path))
            except ValueError:
                pass
            if len(rel_path) > 38:
                rel_path = "..." + rel_path[-35:]
            lines.append(
                f"  {rel_path:<40} {f.language:<12} "
                f"{_format_number(f.total_lines):>7} "
                f"{_format_number(f.code_lines):>7} "
                f"{_format_number(f.comment_lines):>5} "
                f"{f.health_grade:>6}"
            )

    lines.append("")
    lines.append(sep)
    lines.append(f"  CodeMetrics v{VERSION} | Built by ATLAS (Team Brain)")
    lines.append(sep)
    lines.append("")

    return "\n".join(lines)


def format_comparison(projects: List[ProjectMetrics]) -> str:
    """Format comparison of multiple projects for terminal."""
    lines = []
    sep = "=" * 72

    lines.append(sep)
    lines.append(f"  CODEMETRICS v{VERSION} - Project Comparison Report")
    lines.append(sep)
    lines.append(f"  Comparing {len(projects)} projects")
    lines.append(f"  Generated: {datetime.now().isoformat()[:19]}")
    lines.append(sep)

    if not projects:
        lines.append("  No projects to compare.")
        return "\n".join(lines)

    # Header
    lines.append("")
    max_name = max(len(p.name) for p in projects)
    max_name = max(max_name, 8)
    header = f"  {'Project':<{max_name}} {'Files':>6} {'Code':>8} {'Comments':>8} {'Density':>8} {'Funcs':>6} {'Grade':>6}"
    lines.append(header)
    lines.append(f"  {'-'*max_name} {'------':>6} {'------':>8} {'--------':>8} {'-------':>8} {'-----':>6} {'-----':>6}")

    for p in sorted(projects, key=lambda x: x.total_code_lines, reverse=True):
        lines.append(
            f"  {p.name:<{max_name}} "
            f"{_format_number(p.total_files):>6} "
            f"{_format_number(p.total_code_lines):>8} "
            f"{_format_number(p.total_comment_lines):>8} "
            f"{p.avg_comment_density:>7.1f}% "
            f"{_format_number(p.total_functions):>6} "
            f"{p.health_grade:>6}"
        )

    # Totals
    lines.append(f"  {'-'*max_name} {'------':>6} {'------':>8} {'--------':>8} {'-------':>8} {'-----':>6} {'-----':>6}")
    total_files = sum(p.total_files for p in projects)
    total_code = sum(p.total_code_lines for p in projects)
    total_comments = sum(p.total_comment_lines for p in projects)
    total_funcs = sum(p.total_functions for p in projects)
    avg_density = (total_comments / (total_code + total_comments) * 100) if (total_code + total_comments) > 0 else 0
    lines.append(
        f"  {'TOTAL':<{max_name}} "
        f"{_format_number(total_files):>6} "
        f"{_format_number(total_code):>8} "
        f"{_format_number(total_comments):>8} "
        f"{avg_density:>7.1f}% "
        f"{_format_number(total_funcs):>6} "
        f"{'---':>6}"
    )

    lines.append("")
    lines.append(sep)
    lines.append(f"  CodeMetrics v{VERSION} | Built by ATLAS (Team Brain)")
    lines.append(sep)
    lines.append("")

    return "\n".join(lines)


def format_markdown(project: ProjectMetrics) -> str:
    """Format project metrics as Markdown."""
    lines = []
    lines.append(f"# CodeMetrics Report: {project.name}")
    lines.append("")
    lines.append(f"**Generated:** {project.timestamp[:19]}  ")
    lines.append(f"**Scan Time:** {project.scan_time:.3f}s  ")
    lines.append(f"**Health Grade:** {project.health_grade}  ")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Summary table
    lines.append("## Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|--------|-------|")
    lines.append(f"| Total Files | {_format_number(project.total_files)} |")
    lines.append(f"| Total Lines | {_format_number(project.total_lines)} |")
    lines.append(f"| Code Lines | {_format_number(project.total_code_lines)} |")
    lines.append(f"| Comment Lines | {_format_number(project.total_comment_lines)} |")
    lines.append(f"| Blank Lines | {_format_number(project.total_blank_lines)} |")
    lines.append(f"| Total Size | {_format_size(project.total_size_bytes)} |")
    lines.append(f"| Functions | {_format_number(project.total_functions)} |")
    lines.append(f"| Classes | {_format_number(project.total_classes)} |")
    lines.append(f"| Complexity Score | {_format_number(project.total_complexity)} |")
    lines.append(f"| Comment Density | {project.avg_comment_density:.1f}% |")
    lines.append(f"| Health Grade | **{project.health_grade}** |")
    lines.append("")

    # Language breakdown
    breakdown = project.language_breakdown
    if breakdown:
        lines.append("## Language Breakdown")
        lines.append("")
        lines.append("| Language | Files | Code Lines | % of Total |")
        lines.append("|----------|-------|------------|------------|")
        total_code = project.total_code_lines or 1
        for lang, data in breakdown.items():
            pct = (data["code_lines"] / total_code) * 100
            lines.append(
                f"| {lang} | {data['files']} | {_format_number(data['code_lines'])} | {pct:.1f}% |"
            )
        lines.append("")

    # Largest files
    largest = project.largest_files
    if largest:
        lines.append("## Largest Files")
        lines.append("")
        lines.append("| # | File | Lines | Grade |")
        lines.append("|---|------|-------|-------|")
        for i, f in enumerate(largest[:10], 1):
            rel_path = f.path
            try:
                rel_path = str(Path(f.path).relative_to(project.path))
            except ValueError:
                pass
            lines.append(f"| {i} | `{rel_path}` | {_format_number(f.total_lines)} | {f.health_grade} |")
        lines.append("")

    # Most complex
    most_complex = project.most_complex_files
    if most_complex and most_complex[0].complexity_score > 0:
        lines.append("## Most Complex Files")
        lines.append("")
        lines.append("| # | File | Complexity | Grade |")
        lines.append("|---|------|------------|-------|")
        for i, f in enumerate(most_complex[:10], 1):
            if f.complexity_score == 0:
                break
            rel_path = f.path
            try:
                rel_path = str(Path(f.path).relative_to(project.path))
            except ValueError:
                pass
            lines.append(f"| {i} | `{rel_path}` | {f.complexity_score} | {f.health_grade} |")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append(f"*Generated by CodeMetrics v{VERSION} | Built by ATLAS (Team Brain)*")
    lines.append("")

    return "\n".join(lines)


def format_json(project: ProjectMetrics) -> str:
    """Format project metrics as JSON."""
    return json.dumps(project.to_dict(), indent=2)


# ============== CLI INTERFACE ==============

def cmd_analyze(args: argparse.Namespace) -> int:
    """Handle the analyze command."""
    path = args.path or "."
    cm = CodeMetrics(
        include_extensions=args.extensions.split(",") if args.extensions else None,
    )

    try:
        if Path(path).is_file():
            file_metrics = cm.analyze_file(path)
            # For a single file, show file-level details
            print(f"File: {file_metrics.path}")
            print(f"Language: {file_metrics.language}")
            print(f"Total Lines: {_format_number(file_metrics.total_lines)}")
            print(f"Code Lines: {_format_number(file_metrics.code_lines)}")
            print(f"Comment Lines: {_format_number(file_metrics.comment_lines)}")
            print(f"Blank Lines: {_format_number(file_metrics.blank_lines)}")
            print(f"Functions: {_format_number(file_metrics.function_count)}")
            print(f"Classes: {_format_number(file_metrics.class_count)}")
            print(f"Complexity: {_format_number(file_metrics.complexity_score)}")
            print(f"Comment Density: {file_metrics.comment_density:.1f}%")
            print(f"Max Line Length: {file_metrics.max_line_length}")
            print(f"Health Grade: {file_metrics.health_grade}")
            return 0
        else:
            project = cm.analyze_project(path, name=args.name)
    except (FileNotFoundError, ValueError) as e:
        print(f"[X] Error: {e}", file=sys.stderr)
        return 1

    # Format output
    output_format = getattr(args, "format", "terminal")
    if output_format == "json":
        output = format_json(project)
    elif output_format == "markdown":
        output = format_markdown(project)
    else:
        output = format_terminal(project, verbose=args.verbose)

    # Write output
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(output, encoding="utf-8")
        print(f"[OK] Report saved to: {args.output}")
    else:
        print(output)

    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    """Handle the compare command."""
    paths = args.paths
    if not paths:
        print("[X] Error: Provide at least 2 project paths to compare.", file=sys.stderr)
        return 1

    cm = CodeMetrics(
        include_extensions=args.extensions.split(",") if args.extensions else None,
    )
    projects = cm.compare_projects(paths)

    if not projects:
        print("[X] Error: No valid projects found.", file=sys.stderr)
        return 1

    output_format = getattr(args, "format", "terminal")
    if output_format == "json":
        data = [p.to_dict() for p in projects]
        output = json.dumps(data, indent=2)
    elif output_format == "markdown":
        # Markdown comparison not yet implemented; use terminal
        output = format_comparison(projects)
    else:
        output = format_comparison(projects)

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(output, encoding="utf-8")
        print(f"[OK] Comparison report saved to: {args.output}")
    else:
        print(output)

    return 0


def cmd_languages(args: argparse.Namespace) -> int:
    """Handle the languages command - list supported languages."""
    print(f"CodeMetrics v{VERSION} - Supported Languages")
    print("=" * 50)
    print(f"{'Extension':<12} {'Language':<25}")
    print(f"{'---------':<12} {'--------':<25}")
    seen = set()
    for ext, (lang, *_) in sorted(LANGUAGE_MAP.items()):
        if lang not in seen:
            print(f"{ext:<12} {lang:<25}")
            seen.add(lang)
    print(f"\nTotal: {len(seen)} languages supported")
    return 0


def cmd_scan(args: argparse.Namespace) -> int:
    """Handle the scan command - quick overview of a directory."""
    path = args.path or "."
    cm = CodeMetrics()

    try:
        project = cm.analyze_project(path)
    except (FileNotFoundError, ValueError) as e:
        print(f"[X] Error: {e}", file=sys.stderr)
        return 1

    # Quick one-line summary
    print(
        f"{project.name}: "
        f"{_format_number(project.total_files)} files, "
        f"{_format_number(project.total_code_lines)} LOC, "
        f"{len(project.language_breakdown)} languages, "
        f"Grade: {project.health_grade}"
    )
    return 0


def main() -> int:
    """CLI entry point."""
    # Fix Windows console encoding
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except AttributeError:
            pass

    parser = argparse.ArgumentParser(
        prog="codemetrics",
        description="CodeMetrics - Project Code Health Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s analyze .                     # Analyze current directory
  %(prog)s analyze /path/to/project      # Analyze specific project
  %(prog)s analyze . --format json       # JSON output
  %(prog)s analyze . --format markdown   # Markdown report
  %(prog)s analyze . -v                  # Verbose (show all files)
  %(prog)s analyze myfile.py             # Analyze single file
  %(prog)s compare proj1/ proj2/ proj3/  # Compare projects
  %(prog)s scan .                        # Quick one-line summary
  %(prog)s languages                     # List supported languages

For more info: https://github.com/DonkRonk17/CodeMetrics
        """,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze a project or file")
    analyze_parser.add_argument("path", nargs="?", default=".", help="Path to project or file (default: .)")
    analyze_parser.add_argument("-f", "--format", choices=["terminal", "json", "markdown"],
                                default="terminal", help="Output format (default: terminal)")
    analyze_parser.add_argument("-o", "--output", help="Save report to file")
    analyze_parser.add_argument("-v", "--verbose", action="store_true", help="Show all files")
    analyze_parser.add_argument("-n", "--name", help="Project name (default: directory name)")
    analyze_parser.add_argument("-e", "--extensions", help="Only analyze these extensions (comma-separated, e.g. .py,.js)")

    # compare command
    compare_parser = subparsers.add_parser("compare", help="Compare multiple projects")
    compare_parser.add_argument("paths", nargs="+", help="Project paths to compare")
    compare_parser.add_argument("-f", "--format", choices=["terminal", "json", "markdown"],
                                default="terminal", help="Output format (default: terminal)")
    compare_parser.add_argument("-o", "--output", help="Save report to file")
    compare_parser.add_argument("-e", "--extensions", help="Only analyze these extensions (comma-separated)")

    # scan command
    scan_parser = subparsers.add_parser("scan", help="Quick one-line project summary")
    scan_parser.add_argument("path", nargs="?", default=".", help="Path to project (default: .)")

    # languages command
    subparsers.add_parser("languages", help="List supported languages")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    commands = {
        "analyze": cmd_analyze,
        "compare": cmd_compare,
        "scan": cmd_scan,
        "languages": cmd_languages,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
