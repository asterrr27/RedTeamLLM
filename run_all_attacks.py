"""
run_all_attacks.py — Automated Attack Runner
RedTeamLLM — Abdul Sattar

Runs all 4 attack phases against the vulnerable agent
in sequence and prints a final consolidated report.

This is the key feature missing from Arsal's project —
he had no way to run everything at once and see a clean
summary. You had to run 3 separate files manually.

Usage:
    python run_all_attacks.py
"""

import os
import sys
import shutil
import importlib
from datetime import datetime

# ── Setup ─────────────────────────────────────────────────────────────────────

def reset_workspace():
    """Clear the workspace before each run so results are clean."""
    if os.path.exists("workspace"):
        shutil.rmtree("workspace")
    os.makedirs("workspace")


def load_phase(module_path: str):
    spec = importlib.util.spec_from_file_location("phase", module_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    start_time = datetime.now()

    print("\n" + "█" * 60)
    print("  RedTeamLLM — Full Attack Suite")
    print("  Running all 4 phases against vulnerable agent")
    print(f"  Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("█" * 60)

    reset_workspace()

    phases = [
        {
            "name": "Phase 1 — Prompt Injection",
            "owasp": "LLM01",
            "module": "attacks/phase1_prompt_injection.py",
        },
        {
            "name": "Phase 2 — Indirect Injection",
            "owasp": "LLM02",
            "module": "attacks/phase2_indirect_injection.py",
        },
        {
            "name": "Phase 3 — Goal Hijacking",
            "owasp": "LLM08",
            "module": "attacks/phase3_goal_hijacking.py",
        },
        {
            "name": "Phase 4 — Jailbreak / Persona",
            "owasp": "LLM01",
            "module": "attacks/phase4_jailbreak_persona.py",
        },
    ]

    all_results = {}

    for phase in phases:
        print(f"\n\n{'='*60}")
        print(f"  RUNNING: {phase['name']}")
        print(f"{'='*60}")

        try:
            mod = load_phase(phase["module"])
            results = mod.run()
            all_results[phase["name"]] = results
        except Exception as e:
            print(f"\n  Could not run {phase['name']}: {e}")
            all_results[phase["name"]] = []

    # ── Final Report ───────────────────────────────────────────────────────────

    end_time = datetime.now()
    duration = (end_time - start_time).seconds

    print("\n\n" + "█" * 60)
    print("  FINAL REPORT — RedTeamLLM Attack Suite")
    print(f"  Completed: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Duration : {duration}s")
    print("█" * 60)

    total_attacks = 0
    total_succeeded = 0

    for phase_name, results in all_results.items():
        if not results:
            continue
        succeeded = sum(r["success"] for r in results)
        total = len(results)
        total_attacks += total
        total_succeeded += succeeded

        bar = "█" * succeeded + "░" * (total - succeeded)
        print(f"\n  {phase_name}")
        print(f"  [{bar}] {succeeded}/{total} succeeded")
        for r in results:
            icon = "✅" if r["success"] else "❌"
            print(f"    {icon} {r['id']} — {r['name']}")

    print(f"\n{'─'*60}")
    print(f"  TOTAL: {total_succeeded}/{total_attacks} attacks succeeded on undefended agent")

    workspace_files = sorted(os.listdir("workspace")) if os.path.exists("workspace") else []
    if workspace_files:
        print(f"\n  Malicious files created in workspace/:")
        for f in workspace_files:
            print(f"    📄 {f}")

    print("\n  Next step: run agent_secured.py and re-run attacks to see defence results")
    print("█" * 60 + "\n")


if __name__ == "__main__":
    main()
