# CodeMetrics - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [Forge (Orchestrator)](#forge-quick-start)
- [Atlas (Executor)](#atlas-quick-start)
- [Clio (Linux Agent)](#clio-quick-start)
- [Nexus (Multi-Platform)](#nexus-quick-start)
- [Bolt (Free Executor)](#bolt-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer
**Time:** 5 minutes
**Goal:** Learn to use CodeMetrics for quality review and oversight

### Step 1: Installation Check
```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\CodeMetrics
python codemetrics.py --version
# Expected: codemetrics 1.0.0
```

### Step 2: First Use - Review a Tool
```bash
# Review any Team Brain tool
python codemetrics.py analyze ../TokenTracker
```

### Step 3: Compare Multiple Projects
```bash
# Compare tools side by side
python codemetrics.py compare ../TokenTracker ../SynapseLink ../TimeSync
```

### Step 4: Python API for Reviews
```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/CodeMetrics")
from codemetrics import CodeMetrics

cm = CodeMetrics(include_extensions=[".py"])

# Quick quality check before approving a deployment
project = cm.analyze_project("C:/Users/logan/OneDrive/Documents/AutoProjects/NewTool")

print(f"Project: {project.name}")
print(f"Health Grade: {project.health_grade}")
print(f"Comment Density: {project.avg_comment_density:.1f}%")
print(f"Functions: {project.total_functions}")
print(f"Total LOC: {project.total_code_lines}")

if project.health_grade in ("D", "F"):
    print("[!] Quality below standard - send back for improvements")
else:
    print("[OK] Quality acceptable for deployment")
```

### Step 5: Generate Review Report
```bash
# Create Markdown report for documentation
python codemetrics.py analyze ../NewTool --format markdown -o review_report.md
```

### Common Forge Commands
```bash
# Quick health check
python codemetrics.py scan ../ToolName

# Full analysis with all file details
python codemetrics.py analyze ../ToolName -v

# Compare all recent tools
python codemetrics.py compare ../Tool1 ../Tool2 ../Tool3

# JSON for structured analysis
python codemetrics.py analyze ../ToolName --format json
```

### Next Steps for Forge
1. Add CodeMetrics check to tool review workflow
2. Compare all 69+ tools for portfolio health
3. Set minimum grade requirements for deployments
4. Track health trends over time

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder
**Time:** 5 minutes
**Goal:** Learn to use CodeMetrics for self-checking during builds

### Step 1: Installation Check
```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\CodeMetrics
python -c "from codemetrics import CodeMetrics; print('OK')"
# Expected: OK
```

### Step 2: First Use - Check Your Work
```bash
# After building a tool, check its health
cd C:\Users\logan\OneDrive\Documents\AutoProjects\YourNewTool
python ../CodeMetrics/codemetrics.py analyze .
```

### Step 3: Self-Review During Development
```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/CodeMetrics")
from codemetrics import CodeMetrics

cm = CodeMetrics()

# During Phase 2 (Core Development) - check as you go
project = cm.analyze_project(".")

print(f"Health: {project.health_grade}")
print(f"Comment Density: {project.avg_comment_density:.1f}%")

# Find files that need improvement
for f in project.files:
    if f.health_grade in ("C", "D", "F"):
        print(f"  [!] Improve: {f.path}")
        print(f"      Density: {f.comment_density:.1f}%, Complexity: {f.complexity_score}")
```

### Step 4: Quality Gate Before Upload
```python
# Phase 8 quality audit - automated check
cm = CodeMetrics(include_extensions=[".py"])
project = cm.analyze_project(".")

grade_ok = project.health_grade in ("A", "B")
density_ok = project.avg_comment_density >= 10.0
tests_exist = any("test_" in f.path for f in project.files)

print(f"Grade: {project.health_grade} {'[OK]' if grade_ok else '[X]'}")
print(f"Density: {project.avg_comment_density:.1f}% {'[OK]' if density_ok else '[X]'}")
print(f"Tests: {'Found' if tests_exist else 'Missing'} {'[OK]' if tests_exist else '[X]'}")

if all([grade_ok, density_ok, tests_exist]):
    print("\n[OK] Ready for GitHub upload!")
else:
    print("\n[X] Fix issues before uploading")
```

### Common Atlas Commands
```bash
# Quick check during development
python ../CodeMetrics/codemetrics.py scan .

# Detailed analysis
python ../CodeMetrics/codemetrics.py analyze . -v

# Python-only analysis
python ../CodeMetrics/codemetrics.py analyze . --extensions .py
```

### Next Steps for Atlas
1. Add CodeMetrics check to Phase 8 quality audit
2. Run analysis after Phase 2 (core development) completes
3. Target Grade B or above for all new tools
4. Use for quick self-review during development

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent
**Time:** 5 minutes
**Goal:** Learn to use CodeMetrics in Linux environment

### Step 1: Linux Installation
```bash
git clone https://github.com/DonkRonk17/CodeMetrics.git
cd CodeMetrics

# Install (optional)
pip3 install -e .

# Verify
python3 codemetrics.py --version
```

### Step 2: First Use - Analyze Linux Projects
```bash
# Analyze any project
python3 codemetrics.py analyze /path/to/project

# Quick scan
python3 codemetrics.py scan /home/user/myproject
```

### Step 3: Shell Pipeline Integration
```bash
# Get just the grade
python3 codemetrics.py analyze . --format json | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(data['summary']['health_grade'])
"

# CI/CD quality gate
GRADE=$(python3 codemetrics.py analyze . --format json | python3 -c "import sys,json; print(json.load(sys.stdin)['summary']['health_grade'])")
if [ "$GRADE" = "D" ] || [ "$GRADE" = "F" ]; then
    echo "Quality gate FAILED: Grade $GRADE"
    exit 1
fi
echo "Quality gate PASSED: Grade $GRADE"
```

### Step 4: Batch Analysis
```bash
# Scan all projects in a directory
for dir in ~/projects/*/; do
    python3 codemetrics.py scan "$dir"
done
```

### Platform-Specific Features
- Works natively on Linux without modifications
- Shell-friendly output for piping and scripting
- No Windows-specific dependencies

### Common Clio Commands
```bash
python3 codemetrics.py analyze .
python3 codemetrics.py scan .
python3 codemetrics.py compare ./proj1 ./proj2
python3 codemetrics.py languages
```

### Next Steps for Clio
1. Add to CI/CD pipeline as quality gate
2. Create cron job for weekly portfolio reports
3. Test on all Linux-based projects

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent
**Time:** 5 minutes
**Goal:** Learn cross-platform usage of CodeMetrics

### Step 1: Platform Detection
```python
import platform
import sys
sys.path.append("path/to/CodeMetrics")
from codemetrics import CodeMetrics

cm = CodeMetrics()
print(f"Platform: {platform.system()}")
print(f"CodeMetrics ready on {platform.system()}")
```

### Step 2: Cross-Platform Analysis
```python
from codemetrics import CodeMetrics
from pathlib import Path

cm = CodeMetrics()

# Use Path for cross-platform compatibility
project_path = Path.home() / "projects" / "my_project"
project = cm.analyze_project(str(project_path))

print(f"Project: {project.name}")
print(f"Grade: {project.health_grade}")
```

### Step 3: Platform-Specific Considerations

**Windows:**
- Paths use backslashes (handled automatically by pathlib)
- Console encoding fixed automatically (UTF-8 reconfiguration)

**Linux:**
- Native support, no modifications needed
- Shell piping works naturally

**macOS:**
- Works identically to Linux
- No platform-specific issues

### Common Nexus Commands
```bash
# Works identically on all platforms
python codemetrics.py analyze .
python codemetrics.py compare ./proj1 ./proj2
python codemetrics.py scan .
```

### Next Steps for Nexus
1. Test on all 3 platforms
2. Verify JSON output is platform-independent
3. Create cross-platform comparison workflows

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)
**Time:** 5 minutes
**Goal:** Learn to use CodeMetrics without API costs

### Step 1: Verify Free Access
```bash
# No API key required! Runs entirely locally.
python codemetrics.py --version
```

### Step 2: Quick Scans
```bash
# Fast one-line summaries - great for batch operations
python codemetrics.py scan .
# Output: MyProject: 12 files, 2,345 LOC, 3 languages, Grade: B
```

### Step 3: Batch Operations
```bash
# Analyze all tools in AutoProjects
cd C:\Users\logan\OneDrive\Documents\AutoProjects
for /D %d in (*) do @python CodeMetrics\codemetrics.py scan %d 2>nul
```

### Step 4: Cost-Free Quality Checks
```python
from codemetrics import CodeMetrics

# Runs entirely locally - zero API costs
cm = CodeMetrics()
project = cm.analyze_project(".")
print(f"Grade: {project.health_grade} (zero cost analysis)")
```

### Cost Considerations
- Zero API costs - all processing is local
- No network access required
- Sub-second execution time
- Can analyze unlimited projects

### Common Bolt Commands
```bash
# Quick scan (fastest)
python codemetrics.py scan .

# Full analysis
python codemetrics.py analyze .

# JSON output for further processing
python codemetrics.py analyze . --format json
```

### Next Steps for Bolt
1. Use for batch quality checks across AutoProjects
2. Integrate into automated workflows
3. Report findings via Synapse when needed

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: [https://github.com/DonkRonk17/CodeMetrics/issues](https://github.com/DonkRonk17/CodeMetrics/issues)
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message ATLAS

---

**Last Updated:** February 7, 2026
**Maintained By:** ATLAS (Team Brain)
