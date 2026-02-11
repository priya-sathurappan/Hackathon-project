import json
from pathlib import Path

def generate_tools(num_per_category=8, out_path=None):
    # Minimal schema per user request: Category, Tool_name, Tool_description, Platform, URL, tags
    # For each category include a short description here so each record contains
    # Category, Tool_name, Tool_description, Platform, URL and tags as requested.
    categories = [
        ("Monitoring", "Tools to monitor system health, metrics and alerts.", ["AcmeSoft", "ObservaCorp", "PulseTech"]),
        ("CI/CD", "Tools to automate builds, tests and deployments.", ["FlowForge", "PipeRun", "BuildWave"]),
        ("API Testing", "Tools for testing, mocking and validating APIs.", ["ReqCheck", "APISim", "PostForge"]),
        ("Logging", "Tools to collect, store and search application logs.", ["Logica", "StreamLog", "TraceHub"]),
        ("Database", "Tools for databases, migrations and storage management.", ["DataCore", "TableWorks", "StoreSphere"]),
        ("Security", "Tools for vulnerability scanning, access control and monitoring.", ["ShieldWorks", "SecureNet", "GuardPoint"]),
        ("Collaboration", "Tools for team collaboration, issue tracking and docs.", ["TeamFlow", "CollaboPro", "SyncBase"]),
        ("Debugging", "Tools to inspect runtime behavior and traces.", ["BugFinder", "TraceMate", "Inspectly"]),
        ("Automation", "Tools to automate repetitive tasks and workflows.", ["AutoPilot", "TaskLoop", "RoboFlow"]),
        ("Analytics", "Tools for dashboards, metrics and data analysis.", ["InsightIQ", "MetricSense", "Analytica"]),
    ]

    # per-category example snippets to build tool-specific descriptions
    cat_snippets = {
        "Monitoring": "provides real-time metric collection, alerting and dashboards to detect system issues quickly.",
        "CI/CD": "automates builds, tests and deployments with pipeline orchestration.",
        "API Testing": "enables contract, functional and load testing for HTTP APIs.",
        "Logging": "centralizes application logs with search and retention controls.",
        "Database": "helps with schema migrations, backups and performance tuning.",
        "Security": "scans for vulnerabilities and helps enforce access controls.",
        "Collaboration": "supports issue tracking, documentation and team communication.",
        "Debugging": "aids runtime inspection, tracing and stack analysis.",
        "Automation": "orchestrates repetitive tasks and scheduled workflows.",
        "Analytics": "builds dashboards and performs metrics analysis for insights.",
    }

    out = []
    idx = 1
    for cat_key, cat_description, vendors in categories:
        for j in range(num_per_category):
            vendor = vendors[j % len(vendors)]
            tool_id = f"tool_{idx:03d}"
            tool_name = f"{vendor.split()[0]}{cat_key.replace('/', '').replace(' ', '')}{j+1}"
            # Create a tool-specific description using the category snippet
            snippet = cat_snippets.get(cat_key, cat_description)
            tool_description = f"{tool_name} by {vendor} {snippet}"
            platform = ["Linux", "Windows", "Docker"] if cat_key not in ("Collaboration", "Analytics") else ["SaaS", "Web"]
            url = f"https://www.example.com/{tool_name.lower()}"
            tags = [cat_key.lower(), "developer-tool"]

            record = {
                "tool_id": tool_id,
                "category": cat_key,
                "tool_name": tool_name,
                "tool_description": tool_description,
                "platform": platform,
                "url": url,
                "tags": tags,
            }
            out.append(record)
            idx += 1

    if out_path is None:
        out_path = Path(__file__).parent / "tools.json"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print(f"Wrote {len(out)} tools to {out_path}")

if __name__ == "__main__":
    generate_tools(num_per_category=8)
