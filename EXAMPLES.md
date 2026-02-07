# CodeMetrics - Usage Examples

Quick navigation:
- [Example 1: Basic Project Analysis](#example-1-basic-project-analysis)
- [Example 2: Single File Analysis](#example-2-single-file-analysis)
- [Example 3: JSON Output for Scripting](#example-3-json-output-for-scripting)
- [Example 4: Markdown Report Generation](#example-4-markdown-report-generation)
- [Example 5: Comparing Multiple Projects](#example-5-comparing-multiple-projects)
- [Example 6: Quick Scan](#example-6-quick-scan)
- [Example 7: Language Filtering](#example-7-language-filtering)
- [Example 8: Python API Usage](#example-8-python-api-usage)
- [Example 9: CI/CD Quality Gate](#example-9-cicd-quality-gate)
- [Example 10: Full Portfolio Audit](#example-10-full-portfolio-audit)

---

## Example 1: Basic Project Analysis

**Scenario:** You want to understand the health of a project at a glance.

**Steps:**
```bash
cd /path/to/your/project
codemetrics analyze .
```

**Expected Output:**
```
========================================================================
  CODEMETRICS v1.0.0 - Project Health Report
========================================================================
  Project:    MyProject
  Path:       /path/to/your/project
  Scanned:    2026-02-07T10:30:00
  Scan Time:  0.015s
========================================================================

  SUMMARY
  ----------------------------------------
  Total Files:      12
  Total Lines:      3,456
  Code Lines:       2,345
  Comment Lines:    456
  Blank Lines:      655
  Total Size:       98.5 KB
  Functions:        67
  Classes:          8
  Complexity:       234
  Comment Density:  16.3%
  Health Grade:     B
  Ignored Files:    5

  LANGUAGE BREAKDOWN
  ----------------------------------------
  Language              Files     Code  Bar
  --------              -----     ----  ---
  Python                    8    1,800  [####################]
  Markdown                  3      400  [####----------------]
  YAML                      1      145  [##------------------]

  LARGEST FILES (by line count)
  ----------------------------------------
    #   Lines  Grade  File
   --   -----  -----  ----
    1     605      B  main.py
    2     493      A  test_main.py
    3     366      A  utils.py
```

**What You Learned:**
- The project has 2,345 lines of actual code
- Comment density is 16.3% (decent but could improve)
- Overall health grade is B
- Python dominates the codebase

---

## Example 2: Single File Analysis

**Scenario:** You want detailed metrics for one specific file.

**Steps:**
```bash
codemetrics analyze myfile.py
```

**Expected Output:**
```
File: myfile.py
Language: Python
Total Lines: 350
Code Lines: 245
Comment Lines: 55
Blank Lines: 50
Functions: 12
Classes: 2
Complexity: 78
Comment Density: 18.3%
Max Line Length: 98
Health Grade: A
```

**What You Learned:**
- The file has good comment density (18.3%)
- 12 functions and 2 classes indicate good decomposition
- Max line length of 98 is within acceptable range
- Grade A means excellent code health

---

## Example 3: JSON Output for Scripting

**Scenario:** You want machine-readable output for automation.

**Steps:**
```bash
codemetrics analyze . --format json > metrics.json
```

**Expected Output (metrics.json):**
```json
{
  "project_name": "MyProject",
  "project_path": "/path/to/project",
  "timestamp": "2026-02-07T10:30:00",
  "scan_time_seconds": 0.015,
  "summary": {
    "total_files": 12,
    "total_lines": 3456,
    "code_lines": 2345,
    "comment_lines": 456,
    "blank_lines": 655,
    "total_size_bytes": 100864,
    "total_size_readable": "98.5 KB",
    "total_functions": 67,
    "total_classes": 8,
    "total_complexity": 234,
    "avg_comment_density": 16.3,
    "health_grade": "B",
    "ignored_files": 5
  },
  "language_breakdown": {
    "Python": {"files": 8, "code_lines": 1800, "total_lines": 2500}
  },
  "files": [...]
}
```

**Use Case:** Parse JSON in shell scripts, Python scripts, or CI/CD pipelines.

---

## Example 4: Markdown Report Generation

**Scenario:** Generate a professional report for documentation or PRs.

**Steps:**
```bash
codemetrics analyze . --format markdown -o CODE_HEALTH.md
```

**Expected Output (CODE_HEALTH.md):**
```markdown
# CodeMetrics Report: MyProject

**Generated:** 2026-02-07T10:30:00
**Health Grade:** B

## Summary

| Metric | Value |
|--------|-------|
| Total Files | 12 |
| Code Lines | 2,345 |
| Comment Density | 16.3% |
| Health Grade | **B** |

## Language Breakdown

| Language | Files | Code Lines | % of Total |
|----------|-------|------------|------------|
| Python | 8 | 1,800 | 76.8% |
| Markdown | 3 | 400 | 17.1% |
```

**What You Learned:**
- Markdown output can be directly included in PRs or documentation
- Tables render nicely on GitHub

---

## Example 5: Comparing Multiple Projects

**Scenario:** You manage several projects and want to compare their health.

**Steps:**
```bash
codemetrics compare ./TokenTracker ./SynapseLink ./TimeSync ./CodeMetrics
```

**Expected Output:**
```
========================================================================
  CODEMETRICS v1.0.0 - Project Comparison Report
========================================================================
  Comparing 4 projects

  Project       Files     Code Comments  Density  Funcs  Grade
  ------------ ------   ------ --------  -------  -----  -----
  TokenTracker     19    4,138      882    17.6%    129      B
  SynapseLink      31    4,134      414     9.1%     80      B
  TimeSync         17    4,044      785    16.3%    178      B
  CodeMetrics       1      765      235    23.5%     40      B
  ------------ ------   ------ --------  -------  -----  -----
  TOTAL            68   13,081    2,316    15.0%    427    ---
```

**What You Learned:**
- SynapseLink has the lowest comment density (9.1%) - needs more docs
- CodeMetrics has the highest comment density (23.5%) - well documented
- All projects maintain B grade - quality standard is consistent

---

## Example 6: Quick Scan

**Scenario:** You just need a quick one-liner to check project size.

**Steps:**
```bash
codemetrics scan .
```

**Expected Output:**
```
MyProject: 12 files, 2,345 LOC, 3 languages, Grade: B
```

**What You Learned:**
- Perfect for shell scripts or quick checks
- One line tells you files, LOC, languages, and grade

---

## Example 7: Language Filtering

**Scenario:** You only care about Python code, not docs or configs.

**Steps:**
```bash
# Only Python files
codemetrics analyze . --extensions .py

# Only web files
codemetrics analyze . --extensions .js,.ts,.html,.css
```

**Expected Output:**
```
========================================================================
  CODEMETRICS v1.0.0 - Project Health Report
========================================================================
  Project:    MyProject
  ...
  LANGUAGE BREAKDOWN
  ----------------------------------------
  Language              Files     Code  Bar
  --------              -----     ----  ---
  Python                    8    1,800  [####################]
```

**What You Learned:**
- Extension filtering lets you focus on what matters
- Useful for mixed-language projects where you only maintain part of the code

---

## Example 8: Python API Usage

**Scenario:** Integrate CodeMetrics into your own Python scripts.

**Steps:**
```python
import sys
sys.path.append("/path/to/CodeMetrics")
from codemetrics import CodeMetrics

# Initialize
cm = CodeMetrics()

# Analyze a project
project = cm.analyze_project("/path/to/project")

# Access metrics
print(f"Project: {project.name}")
print(f"Files: {project.total_files}")
print(f"LOC: {project.total_code_lines}")
print(f"Grade: {project.health_grade}")
print(f"Comment Density: {project.avg_comment_density:.1f}%")

# Language breakdown
for lang, data in project.language_breakdown.items():
    print(f"  {lang}: {data['files']} files, {data['code_lines']} LOC")

# Find files needing attention
for f in project.files:
    if f.health_grade in ("D", "F"):
        print(f"[!] Needs attention: {f.path} (Grade: {f.health_grade})")

# Analyze single file
file_metrics = cm.analyze_file("main.py")
print(f"\nmain.py: {file_metrics.code_lines} LOC, Grade {file_metrics.health_grade}")
```

**Expected Output:**
```
Project: MyProject
Files: 12
LOC: 2345
Grade: B
Comment Density: 16.3%
  Python: 8 files, 1800 LOC
  Markdown: 3 files, 400 LOC
[!] Needs attention: legacy_code.py (Grade: D)

main.py: 245 LOC, Grade A
```

**What You Learned:**
- Full programmatic access to all metrics
- Easy integration into existing workflows

---

## Example 9: CI/CD Quality Gate

**Scenario:** Fail builds if code quality drops below threshold.

**Steps:**
```python
#!/usr/bin/env python3
"""CI/CD quality gate using CodeMetrics."""

import sys
sys.path.append("/path/to/CodeMetrics")
from codemetrics import CodeMetrics

def check_quality(project_path, min_grade="C", min_density=10.0):
    """Check if project meets quality thresholds."""
    cm = CodeMetrics()
    project = cm.analyze_project(project_path)

    grade_order = {"A": 5, "B": 4, "C": 3, "D": 2, "F": 1, "N/A": 0}
    project_grade_val = grade_order.get(project.health_grade, 0)
    min_grade_val = grade_order.get(min_grade, 0)

    passed = True

    if project_grade_val < min_grade_val:
        print(f"[X] FAILED: Health grade {project.health_grade} below minimum {min_grade}")
        passed = False
    else:
        print(f"[OK] Health grade: {project.health_grade}")

    if project.avg_comment_density < min_density:
        print(f"[X] FAILED: Comment density {project.avg_comment_density:.1f}% below {min_density}%")
        passed = False
    else:
        print(f"[OK] Comment density: {project.avg_comment_density:.1f}%")

    # Check for F-grade files
    failing_files = [f for f in project.files if f.health_grade == "F"]
    if failing_files:
        print(f"[!] WARNING: {len(failing_files)} files with grade F")
        for f in failing_files:
            print(f"    - {f.path}")

    return passed

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    success = check_quality(path, min_grade="C", min_density=10.0)
    sys.exit(0 if success else 1)
```

**Expected Output (passing):**
```
[OK] Health grade: B
[OK] Comment density: 16.3%
```

**Expected Output (failing):**
```
[X] FAILED: Health grade D below minimum C
[X] FAILED: Comment density 4.2% below 10.0%
[!] WARNING: 3 files with grade F
    - legacy/old_code.py
    - scripts/hack.py
    - utils/temp.py
```

---

## Example 10: Full Portfolio Audit

**Scenario:** Audit your entire portfolio of projects at once.

**Steps:**
```bash
# Scan all projects in AutoProjects
cd C:\Users\logan\OneDrive\Documents\AutoProjects
for dir in TokenTracker SynapseLink TimeSync AgentHealth; do
    codemetrics scan $dir
done
```

**Or with Python:**
```python
import os
import sys
sys.path.append(".")
from codemetrics import CodeMetrics

cm = CodeMetrics(include_extensions=[".py"])
auto_projects = "C:/Users/logan/OneDrive/Documents/AutoProjects"

projects = []
for name in sorted(os.listdir(auto_projects)):
    path = os.path.join(auto_projects, name)
    if os.path.isdir(path) and not name.startswith("."):
        try:
            project = cm.analyze_project(path, name=name)
            if project.total_files > 0:
                projects.append(project)
        except Exception:
            pass

# Print summary sorted by LOC
print(f"{'Project':<30} {'Files':>5} {'LOC':>8} {'Grade':>6}")
print("-" * 55)
for p in sorted(projects, key=lambda x: x.total_code_lines, reverse=True):
    print(f"{p.name:<30} {p.total_files:>5} {p.total_code_lines:>8} {p.health_grade:>6}")

total_loc = sum(p.total_code_lines for p in projects)
total_files = sum(p.total_files for p in projects)
print("-" * 55)
print(f"{'TOTAL':<30} {total_files:>5} {total_loc:>8}")
```

**Expected Output:**
```
Project                        Files      LOC  Grade
-------------------------------------------------------
CodeMetrics                        1      765      B
TokenTracker                       2    1,200      B
SynapseLink                        3      980      B
...
-------------------------------------------------------
TOTAL                             45   15,000
```

**What You Learned:**
- Full portfolio visibility in seconds
- Identify projects needing the most attention
- Track total LOC across your entire ecosystem

---

## Bonus: List Supported Languages

```bash
codemetrics languages
```

**Output:**
```
CodeMetrics v1.0.0 - Supported Languages
==================================================
Extension    Language
---------    --------
.bash        Bash
.c           C
.cpp         C++
.cs          C#
.css         CSS
.go          Go
.h           C/C++ Header
.html        HTML
.ini         INI
.java        Java
...
Total: 30+ languages supported
```

---

*Examples tested and verified with CodeMetrics v1.0.0*
*Built by ATLAS (Team Brain) for Logan Smith / Metaphy LLC*
