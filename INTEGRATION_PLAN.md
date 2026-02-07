# CodeMetrics - Integration Plan

**Goal:** 100% Utilization & Compliance
**Target Date:** February 14, 2026
**Owner:** ATLAS (Team Brain)

---

## 🎯 INTEGRATION GOALS

| Goal | Target | Metric |
|------|--------|--------|
| AI Agent Adoption | 100% | 5/5 agents using |
| Daily Usage | 2+ uses/day | SessionReplay logs |
| Quality Gate | All tools graded | Manifested in PROJECT_MANIFEST |

---

## 📦 BCH INTEGRATION

### Overview

CodeMetrics provides code health analysis that can be integrated into BCH as an API endpoint for project quality dashboards.

### API Endpoints

**Endpoint 1:** `/api/tools/codemetrics/analyze`
```python
@router.post("/codemetrics/analyze")
async def analyze_project(project_path: str):
    import sys
    sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/CodeMetrics")
    from codemetrics import CodeMetrics
    cm = CodeMetrics()
    project = cm.analyze_project(project_path)
    return project.to_dict()
```

**Endpoint 2:** `/api/tools/codemetrics/compare`
```python
@router.post("/codemetrics/compare")
async def compare_projects(paths: list):
    from codemetrics import CodeMetrics
    cm = CodeMetrics()
    results = cm.compare_projects(paths)
    return [p.to_dict() for p in results]
```

**Endpoint 3:** `/api/tools/codemetrics/scan`
```python
@router.get("/codemetrics/scan")
async def quick_scan(project_path: str):
    from codemetrics import CodeMetrics
    cm = CodeMetrics()
    project = cm.analyze_project(project_path)
    return {
        "name": project.name,
        "files": project.total_files,
        "loc": project.total_code_lines,
        "grade": project.health_grade
    }
```

### @mention Handler

**Pattern:** `@codemetrics [command] [path]`

**Examples:**
```
User: @codemetrics analyze ./backend
BCH: Project "backend": 45 files, 8,234 LOC, Grade B

User: @codemetrics compare ./frontend ./backend
BCH: Comparison: frontend (12,000 LOC, A) vs backend (8,234 LOC, B)
```

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Use Case | Integration Method | Priority |
|-------|----------|-------------------|----------|
| **Forge** | Review project health before/after tool builds | Python API | HIGH |
| **Atlas** | Verify code quality during tool creation | CLI + Python API | HIGH |
| **Clio** | Analyze Linux projects, CI/CD integration | CLI | MEDIUM |
| **Nexus** | Cross-platform project comparison | Python API | MEDIUM |
| **Bolt** | Quick scans during batch operations | CLI | LOW |

### Agent-Specific Workflows

#### Forge (Orchestrator / Reviewer)
**Primary Use Case:** Quality verification of tools before and after builds

**Integration Steps:**
1. Import CodeMetrics at session start
2. Run analysis before approving tool deployments
3. Track health grades in PROJECT_MANIFEST
4. Use compare feature for ecosystem-wide reviews

**Example Workflow:**
```python
from codemetrics import CodeMetrics

cm = CodeMetrics(include_extensions=[".py"])
project = cm.analyze_project("C:/Users/logan/OneDrive/Documents/AutoProjects/NewTool")

# Check quality before approving
if project.health_grade in ("D", "F"):
    print(f"[!] Tool quality below standard: Grade {project.health_grade}")
    print(f"    Comment density: {project.avg_comment_density:.1f}%")
    print("    Send back to builder for improvements")
else:
    print(f"[OK] Tool approved: Grade {project.health_grade}")
```

#### Atlas (Executor / Builder)
**Primary Use Case:** Self-check code quality during tool creation

**Integration Steps:**
1. Run CodeMetrics after completing Phase 2 (core development)
2. Verify Grade B or above before proceeding
3. Add to Phase 8 quality audit

**Example Workflow:**
```python
from codemetrics import CodeMetrics

cm = CodeMetrics()

# After writing code, check health
project = cm.analyze_project(".")
print(f"Code health: Grade {project.health_grade}")
print(f"Comment density: {project.avg_comment_density:.1f}%")

# Find files needing improvement
for f in project.files:
    if f.health_grade in ("D", "F"):
        print(f"  [!] Fix: {f.path} (Grade {f.health_grade})")
```

#### Clio (Linux / Ubuntu Agent)
**Primary Use Case:** Analyze Linux-based projects, CI pipeline integration

**Platform Considerations:**
- Works natively on Linux with no modifications
- Can be integrated into GitHub Actions or GitLab CI
- Shell-friendly output for piping

**Example:**
```bash
# CI/CD quality gate
python codemetrics.py analyze . --format json | jq '.summary.health_grade'
```

#### Nexus (Multi-Platform Agent)
**Primary Use Case:** Cross-platform project comparison and portfolio overview

**Cross-Platform Notes:**
- Uses pathlib for cross-platform paths
- Works on Windows, Linux, macOS without changes
- JSON output is platform-independent

#### Bolt (Free Executor)
**Primary Use Case:** Quick scans during batch operations

**Cost Considerations:**
- Zero API costs (runs locally)
- Fast execution (< 1 second per project)
- No network required

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With AgentHealth
**Correlation Use Case:** Track code quality alongside agent health metrics

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from codemetrics import CodeMetrics

health = AgentHealth()
cm = CodeMetrics()

session_id = "audit_123"
health.start_session("ATLAS", session_id=session_id)

project = cm.analyze_project("/path/to/project")
health.heartbeat("ATLAS", status="analyzing")

health.end_session("ATLAS", session_id=session_id,
                   status="success",
                   metadata={"grade": project.health_grade})
```

### With SynapseLink
**Notification Use Case:** Share code health reports with team

**Integration Pattern:**
```python
from synapselink import quick_send
from codemetrics import CodeMetrics

cm = CodeMetrics()
project = cm.analyze_project(".")

quick_send(
    "TEAM",
    f"Code Health: {project.name}",
    f"Files: {project.total_files}\n"
    f"LOC: {project.total_code_lines}\n"
    f"Grade: {project.health_grade}\n"
    f"Comment Density: {project.avg_comment_density:.1f}%",
    priority="NORMAL"
)
```

### With TaskQueuePro
**Task Management Use Case:** Create tasks for quality improvements

**Integration Pattern:**
```python
from taskqueuepro import TaskQueuePro
from codemetrics import CodeMetrics

queue = TaskQueuePro()
cm = CodeMetrics()
project = cm.analyze_project(".")

# Create tasks for files needing improvement
for f in project.files:
    if f.health_grade in ("D", "F"):
        queue.create_task(
            title=f"Improve code quality: {f.path}",
            agent="ATLAS",
            priority=2,
            metadata={"grade": f.health_grade, "density": f.comment_density}
        )
```

### With MemoryBridge
**Context Persistence Use Case:** Store project metrics for trend analysis

**Integration Pattern:**
```python
from memorybridge import MemoryBridge
from codemetrics import CodeMetrics

memory = MemoryBridge()
cm = CodeMetrics()
project = cm.analyze_project(".")

# Store metrics snapshot
history = memory.get("codemetrics_history", default=[])
history.append({
    "timestamp": project.timestamp,
    "name": project.name,
    "loc": project.total_code_lines,
    "grade": project.health_grade,
    "density": project.avg_comment_density
})
memory.set("codemetrics_history", history)
memory.sync()
```

### With SessionReplay
**Debugging Use Case:** Record analysis sessions for review

### With ContextCompressor
**Token Optimization Use Case:** Compress large analysis reports before sharing

### With ConfigManager
**Configuration Use Case:** Store default analysis settings

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)
**Goal:** All agents aware and can use basic features

**Steps:**
1. Tool deployed to GitHub
2. Quick-start guides sent via Synapse
3. Each agent tests basic workflow
4. Feedback collected

**Success Criteria:**
- All 5 agents have used tool at least once
- No blocking issues reported

### Phase 2: Integration (Week 2-3)
**Goal:** Integrated into daily workflows

**Steps:**
1. Add to agent startup routines (quality check)
2. Create integration examples with existing tools
3. Update agent-specific workflows
4. Monitor usage patterns

**Success Criteria:**
- Used daily by at least 3 agents
- Integration examples tested

### Phase 3: Optimization (Week 4+)
**Goal:** Optimized and fully adopted

**Steps:**
1. Collect efficiency metrics
2. Implement v1.1 improvements
3. Create advanced workflow examples
4. Full Team Brain ecosystem integration

**Success Criteria:**
- Measurable time savings
- Positive feedback from all agents
- v1.1 improvements identified

---

## 📊 SUCCESS METRICS

**Adoption Metrics:**
- Number of agents using tool: Target 5/5
- Daily usage count: Target 2+
- Integration with other tools: Target 3+

**Efficiency Metrics:**
- Time saved per code review: 10+ minutes
- Projects analyzed per week: All active projects
- Quality issues caught early: Track count

**Quality Metrics:**
- Bug reports: Target 0 blocking
- Feature requests: Track and prioritize
- User satisfaction: Qualitative feedback

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Import Paths
```python
# Standard import
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/CodeMetrics")
from codemetrics import CodeMetrics

# Or if pip installed
from codemetrics import CodeMetrics
```

### Configuration Integration
**No config file needed** - CodeMetrics uses sensible defaults.
Override via constructor parameters:
```python
cm = CodeMetrics(
    ignore_patterns=["vendor", "*.min.js"],
    max_file_size_mb=20.0,
    include_extensions=[".py", ".js"]
)
```

### Error Handling Integration
**Standardized Error Codes:**
- 0: Success
- 1: General error (file not found, invalid path)

### Logging Integration
**Log Format:** Standard print to stdout/stderr
**Export:** JSON format for structured logging

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy
- Minor updates (v1.x): As needed
- Major updates (v2.0+): Quarterly review
- Bug fixes: Immediate

### Support Channels
- GitHub Issues: Bug reports and feature requests
- Synapse: Team Brain discussions
- Direct to ATLAS: Complex issues

### Known Limitations
- Binary files are skipped (by design)
- Complexity scoring is heuristic-based (not AST)
- Multi-line comment detection may miss edge cases

---

## 📚 ADDITIONAL RESOURCES

- Main Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Quick Start Guides: [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- GitHub: [https://github.com/DonkRonk17/CodeMetrics](https://github.com/DonkRonk17/CodeMetrics)

---

**Last Updated:** February 7, 2026
**Maintained By:** ATLAS (Team Brain)
