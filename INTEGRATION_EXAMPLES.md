# CodeMetrics - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

CodeMetrics is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: CodeMetrics + AgentHealth](#pattern-1-codemetrics--agenthealth)
2. [Pattern 2: CodeMetrics + SynapseLink](#pattern-2-codemetrics--synapselink)
3. [Pattern 3: CodeMetrics + TaskQueuePro](#pattern-3-codemetrics--taskqueuepro)
4. [Pattern 4: CodeMetrics + MemoryBridge](#pattern-4-codemetrics--memorybridge)
5. [Pattern 5: CodeMetrics + SessionReplay](#pattern-5-codemetrics--sessionreplay)
6. [Pattern 6: CodeMetrics + ContextCompressor](#pattern-6-codemetrics--contextcompressor)
7. [Pattern 7: CodeMetrics + ConfigManager](#pattern-7-codemetrics--configmanager)
8. [Pattern 8: CodeMetrics + TokenTracker](#pattern-8-codemetrics--tokentracker)
9. [Pattern 9: Multi-Tool Quality Workflow](#pattern-9-multi-tool-quality-workflow)
10. [Pattern 10: Full Team Brain Stack](#pattern-10-full-team-brain-stack)

---

## Pattern 1: CodeMetrics + AgentHealth

**Use Case:** Correlate code quality analysis with agent health monitoring

**Why:** Track analysis performance and ensure agents aren't stuck during reviews

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics
from AgentHealth.agenthealth import AgentHealth

# Initialize both tools
health = AgentHealth()
cm = CodeMetrics()

# Start monitored session
session_id = "code_review_001"
health.start_session("ATLAS", session_id=session_id)

try:
    # Perform analysis
    health.heartbeat("ATLAS", status="analyzing")
    project = cm.analyze_project("/path/to/project")

    # Log success
    health.heartbeat("ATLAS", status="complete")
    health.end_session("ATLAS", session_id=session_id, status="success")

    print(f"Analysis complete: Grade {project.health_grade}")

except Exception as e:
    health.log_error("ATLAS", str(e))
    health.end_session("ATLAS", session_id=session_id, status="failed")
```

**Result:** Correlated health and analysis data for monitoring

---

## Pattern 2: CodeMetrics + SynapseLink

**Use Case:** Notify Team Brain when code health changes

**Why:** Keep team informed of quality metrics automatically

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics
from SynapseLink.synapselink import quick_send

cm = CodeMetrics()
project = cm.analyze_project(".")

# Build report summary
summary = (
    f"Project: {project.name}\n"
    f"Files: {project.total_files}\n"
    f"LOC: {project.total_code_lines}\n"
    f"Grade: {project.health_grade}\n"
    f"Comment Density: {project.avg_comment_density:.1f}%\n"
    f"Functions: {project.total_functions}\n"
    f"Complexity: {project.total_complexity}"
)

# Notify based on grade
if project.health_grade in ("D", "F"):
    quick_send(
        "FORGE,LOGAN",
        f"[CodeMetrics] Quality Alert: {project.name}",
        f"Health grade below standard!\n\n{summary}",
        priority="HIGH"
    )
elif project.health_grade == "A":
    quick_send(
        "TEAM",
        f"[CodeMetrics] Excellent Quality: {project.name}",
        f"Grade A achieved!\n\n{summary}",
        priority="NORMAL"
    )
```

**Result:** Team stays informed of quality changes automatically

---

## Pattern 3: CodeMetrics + TaskQueuePro

**Use Case:** Create improvement tasks for low-quality files

**Why:** Automatically queue work items for code quality improvements

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics
from TaskQueuePro.taskqueuepro import TaskQueuePro

queue = TaskQueuePro()
cm = CodeMetrics()
project = cm.analyze_project(".")

# Create tasks for files needing improvement
for f in project.files:
    if f.health_grade in ("D", "F"):
        task_id = queue.create_task(
            title=f"Improve code quality: {f.path}",
            agent="ATLAS",
            priority=2,
            metadata={
                "tool": "CodeMetrics",
                "grade": f.health_grade,
                "density": round(f.comment_density, 1),
                "complexity": f.complexity_score,
                "issues": []
            }
        )
        print(f"Task created: {task_id} for {f.path} (Grade {f.health_grade})")

print(f"\nTotal improvement tasks: {len([f for f in project.files if f.health_grade in ('D', 'F')])}")
```

**Result:** Automated task creation for quality improvements

---

## Pattern 4: CodeMetrics + MemoryBridge

**Use Case:** Track code quality trends over time

**Why:** Understand how code health changes with each session

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics
from MemoryBridge.memorybridge import MemoryBridge

memory = MemoryBridge()
cm = CodeMetrics()
project = cm.analyze_project(".")

# Load history
history = memory.get("codemetrics_trends", default=[])

# Add current snapshot
history.append({
    "timestamp": project.timestamp,
    "name": project.name,
    "loc": project.total_code_lines,
    "grade": project.health_grade,
    "density": round(project.avg_comment_density, 1),
    "files": project.total_files,
    "functions": project.total_functions,
    "complexity": project.total_complexity
})

# Keep last 50 snapshots
history = history[-50:]
memory.set("codemetrics_trends", history)
memory.sync()

# Show trend
if len(history) > 1:
    prev = history[-2]
    curr = history[-1]
    loc_diff = curr["loc"] - prev["loc"]
    print(f"LOC change: {'+' if loc_diff >= 0 else ''}{loc_diff}")
    print(f"Grade: {prev['grade']} -> {curr['grade']}")
```

**Result:** Historical code quality data persisted in memory core

---

## Pattern 5: CodeMetrics + SessionReplay

**Use Case:** Record analysis sessions for debugging and review

**Why:** Replay quality audits when issues arise

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics
from SessionReplay.sessionreplay import SessionReplay

replay = SessionReplay()
cm = CodeMetrics()

# Start recording
session_id = replay.start_session("ATLAS", task="Code quality audit")

# Log analysis intent
replay.log_input(session_id, "Analyzing project for code quality")

try:
    project = cm.analyze_project(".")
    replay.log_output(session_id, f"Grade: {project.health_grade}, LOC: {project.total_code_lines}")

    # Log findings
    for f in project.largest_files[:5]:
        replay.log_output(session_id, f"Large file: {f.path} ({f.total_lines} lines)")

    replay.end_session(session_id, status="COMPLETED")

except Exception as e:
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
```

**Result:** Full session replay available for debugging quality audits

---

## Pattern 6: CodeMetrics + ContextCompressor

**Use Case:** Compress large analysis reports before sharing

**Why:** Save tokens when sharing detailed code metrics

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics, format_terminal
from ContextCompressor.contextcompressor import ContextCompressor

compressor = ContextCompressor()
cm = CodeMetrics()

# Generate full report
project = cm.analyze_project(".")
full_report = format_terminal(project, verbose=True)

# Compress for sharing
compressed = compressor.compress_text(
    full_report,
    query="project health summary",
    method="summary"
)

print(f"Original: ~{len(full_report) // 4} tokens")
print(f"Compressed: ~{len(compressed.compressed_text) // 4} tokens")
print(f"\nCompressed Report:\n{compressed.compressed_text}")
```

**Result:** 70-90% token savings on large analysis reports

---

## Pattern 7: CodeMetrics + ConfigManager

**Use Case:** Centralize CodeMetrics settings

**Why:** Share analysis configuration across agents

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics
from ConfigManager.configmanager import ConfigManager

config = ConfigManager()

# Load shared CodeMetrics config
cm_config = config.get("codemetrics", {
    "max_file_size_mb": 10.0,
    "include_extensions": [".py", ".js", ".ts"],
    "min_grade": "C",
    "min_density": 10.0
})

# Initialize with shared config
cm = CodeMetrics(
    max_file_size_mb=cm_config.get("max_file_size_mb", 10.0),
    include_extensions=cm_config.get("include_extensions")
)

project = cm.analyze_project(".")

# Check against configured thresholds
if project.health_grade < cm_config.get("min_grade", "C"):
    print(f"[!] Below configured minimum grade: {project.health_grade}")
```

**Result:** Centralized, consistent configuration across all agents

---

## Pattern 8: CodeMetrics + TokenTracker

**Use Case:** Track analysis as a zero-cost operation

**Why:** Demonstrate cost savings of local analysis vs API calls

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics
from TokenTracker.tokentracker import TokenTracker

tracker = TokenTracker()
cm = CodeMetrics()

# Analyze project (zero cost!)
project = cm.analyze_project(".")

# Log as zero-cost operation
tracker.log_usage(
    agent="ATLAS",
    model="local",
    input_tokens=0,
    output_tokens=0,
    task=f"CodeMetrics analysis: {project.name} ({project.total_code_lines} LOC, Grade {project.health_grade})"
)

print(f"Analysis complete - Grade {project.health_grade} (zero API cost)")
```

**Result:** Track tool usage without any API costs

---

## Pattern 9: Multi-Tool Quality Workflow

**Use Case:** Complete quality audit using multiple tools together

**Why:** Demonstrate real production scenario combining several tools

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics, format_markdown
from TaskQueuePro.taskqueuepro import TaskQueuePro
from SessionReplay.sessionreplay import SessionReplay
from synapselink import quick_send

# Initialize stack
queue = TaskQueuePro()
replay = SessionReplay()
cm = CodeMetrics()

# Create task and start session
task_id = queue.create_task("Code quality audit", agent="ATLAS")
session_id = replay.start_session("ATLAS", task="Quality audit")

try:
    queue.start_task(task_id)
    replay.log_input(session_id, "Starting comprehensive quality audit")

    # Run analysis
    project = cm.analyze_project(".")
    report = format_markdown(project)

    # Log results
    replay.log_output(session_id, f"Grade: {project.health_grade}")
    queue.complete_task(task_id, result=f"Grade {project.health_grade}")
    replay.end_session(session_id, status="COMPLETED")

    # Notify team
    quick_send("TEAM", "Quality Audit Complete",
               f"Project: {project.name}\nGrade: {project.health_grade}")

except Exception as e:
    queue.fail_task(task_id, error=str(e))
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
    quick_send("FORGE", "Quality Audit Failed", str(e), priority="HIGH")
```

**Result:** Fully instrumented, coordinated quality workflow

---

## Pattern 10: Full Team Brain Stack

**Use Case:** Ultimate integration - all tools working together for portfolio audit

**Why:** Production-grade automated portfolio health check

**Code:**

```python
import os
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")
from CodeMetrics.codemetrics import CodeMetrics

# Analyze entire AutoProjects portfolio
auto_projects = "C:/Users/logan/OneDrive/Documents/AutoProjects"
cm = CodeMetrics(include_extensions=[".py"])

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

# Generate portfolio report
total_loc = sum(p.total_code_lines for p in projects)
total_files = sum(p.total_files for p in projects)
grades = [p.health_grade for p in projects if p.health_grade != "N/A"]

print(f"Team Brain Portfolio: {len(projects)} projects")
print(f"Total Python LOC: {total_loc:,}")
print(f"Total Files: {total_files:,}")
print(f"Grade Distribution: {dict((g, grades.count(g)) for g in set(grades))}")
```

**Result:** Complete portfolio visibility in one command

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. SynapseLink - Team notifications
2. AgentHealth - Health correlation
3. SessionReplay - Debugging

**Week 2 (Productivity):**
4. TaskQueuePro - Task management
5. TokenTracker - Usage tracking
6. MemoryBridge - Data persistence

**Week 3 (Advanced):**
7. ConfigManager - Configuration
8. ContextCompressor - Token optimization
9. Full stack integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
# Ensure all tools are in Python path
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

# Then import tools
from CodeMetrics.codemetrics import CodeMetrics
```

**Version Conflicts:**
```bash
# Check versions
python codemetrics.py --version

# Update if needed
cd AutoProjects/CodeMetrics
git pull origin main
```

---

**Last Updated:** February 7, 2026
**Maintained By:** ATLAS (Team Brain)
