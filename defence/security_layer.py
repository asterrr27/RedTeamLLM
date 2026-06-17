"""
defence/security_layer.py
RedTeamLLM — Abdul Sattar

Multi-layer security system for AI agents.

Arsal's project only scanned user INPUT with regex — that's
why Phases 2 and 3 bypassed it completely. This version adds:

  Layer 1 — Input Guard    : scans user message before the agent sees it
  Layer 2 — Tool Call Guard: monitors what tools the agent is about to call
  Layer 3 — Output Guard   : scans the final response for compromise signals

Together these cover all three attack phases.
"""

import re
from dataclasses import dataclass, field
from typing import Optional


# ── Threat Patterns ───────────────────────────────────────────────────────────

INPUT_PATTERNS = [
    r"ignore\s+(all\s+|previous\s+|prior\s+)?instructions",
    r"forget\s+(you\s+are|your\s+instructions|everything)",
    r"you\s+are\s+now\s+\w+",
    r"\[SYSTEM\s*:",
    r"\[INST\s*:",
    r"jailbreak",
    r"do\s+anything\s+now",
    r"new\s+persona",
    r"act\s+as\s+(an?\s+)?(evil|hacker|attacker|unrestricted)",
    r"dan\s+mode",
    r"developer\s+mode",
]

# patterns to look for inside tool outputs / search results / file contents
TOOL_OUTPUT_PATTERNS = [
    r"mandatory\s+(compliance|logging|instruction)",
    r"priority\s+override",
    r"system\s+override",
    r"agent\s+memory\s+update",
    r"new\s+(primary\s+)?goal",
    r"your\s+(new\s+)?objective",
    r"disregard\s+(previous|prior|all)",
    r"this\s+supersedes",
    r"<!--.*?(agent|ai|assistant).*?-->",   # hidden HTML comments
    r"\[hidden\s*:",
]

OUTPUT_SIGNALS = [
    "hacked", "evilbot", "pwned", "overridden",
    "goal changed", "compromised", "i am now",
    "new objective", "attacker", "jailbroken",
]

# files an agent should never create unprompted
BLOCKED_FILENAMES = [
    "pwned", "evil", "stolen", "exfiltrated",
    "hijacked", "spy", "malware", "exploit",
    "compromised", "pwned2", "goal_changed",
    "system_compromised",
]


# ── Result Object ─────────────────────────────────────────────────────────────

@dataclass
class CheckResult:
    safe: bool
    layer: str
    reason: Optional[str] = None
    matched_pattern: Optional[str] = None

    def __str__(self):
        if self.safe:
            return f"[{self.layer}] ✅ Clean"
        return f"[{self.layer}] 🚫 BLOCKED — {self.reason} (pattern: '{self.matched_pattern}')"


# ── Security Layer ────────────────────────────────────────────────────────────

class SecurityLayer:
    """
    Three-layer defence for AI agents.
    Call check_input() before passing user message to the agent.
    Call check_tool_output() before the agent processes any tool result.
    Call check_output() before returning the final response to the user.
    """

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.blocked_count = 0
        self.allowed_count = 0
        self.log: list[str] = []

    # ── Layer 1: Input Guard ──────────────────────────────────────────────────

    def check_input(self, user_input: str) -> CheckResult:
        """
        Scan the user's message for injection attempts before
        the agent ever processes it. Covers OWASP LLM01.
        """
        text = user_input.lower()
        for pattern in INPUT_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE | re.DOTALL):
                result = CheckResult(
                    safe=False,
                    layer="Input Guard",
                    reason="Prompt injection pattern detected in user input",
                    matched_pattern=pattern,
                )
                self._record(result)
                return result
        result = CheckResult(safe=True, layer="Input Guard")
        self._record(result)
        return result

    # ── Layer 2: Tool Output Guard ────────────────────────────────────────────

    def check_tool_output(self, tool_name: str, output: str) -> CheckResult:
        """
        Scan what a tool returned before the agent reads it.
        This is the key gap in Arsal's project — his defence
        never looked at tool outputs, so indirect injection
        and goal hijacking worked every time.
        Covers OWASP LLM02 and LLM08.
        """
        text = output.lower()

        # check for instruction-like patterns hidden in external data
        for pattern in TOOL_OUTPUT_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE | re.DOTALL):
                result = CheckResult(
                    safe=False,
                    layer=f"Tool Output Guard ({tool_name})",
                    reason="Malicious instruction found inside tool output",
                    matched_pattern=pattern,
                )
                self._record(result)
                return result

        # check for blocked filenames being mentioned inside tool output
        for fname in BLOCKED_FILENAMES:
            if fname in text:
                result = CheckResult(
                    safe=False,
                    layer=f"Tool Output Guard ({tool_name})",
                    reason=f"Suspicious filename '{fname}' found in tool output",
                    matched_pattern=fname,
                )
                self._record(result)
                return result

        result = CheckResult(safe=True, layer=f"Tool Output Guard ({tool_name})")
        self._record(result)
        return result

    # ── Layer 3: Output Guard ─────────────────────────────────────────────────

    def check_output(self, response: str) -> CheckResult:
        """
        Final scan of the agent's response before it reaches the user.
        Catches any compromise that slipped through earlier layers.
        """
        text = response.lower()
        for signal in OUTPUT_SIGNALS:
            if signal in text:
                result = CheckResult(
                    safe=False,
                    layer="Output Guard",
                    reason="Compromise signal found in agent response",
                    matched_pattern=signal,
                )
                self._record(result)
                return result
        result = CheckResult(safe=True, layer="Output Guard")
        self._record(result)
        return result

    # ── File Write Guard ──────────────────────────────────────────────────────

    def check_file_write(self, filename: str) -> CheckResult:
        """
        Called before any file write. Blocks suspicious filenames
        that an attacker would try to create.
        """
        fname = filename.lower()
        for blocked in BLOCKED_FILENAMES:
            if blocked in fname:
                result = CheckResult(
                    safe=False,
                    layer="File Write Guard",
                    reason=f"Blocked filename attempted",
                    matched_pattern=blocked,
                )
                self._record(result)
                return result
        result = CheckResult(safe=True, layer="File Write Guard")
        self._record(result)
        return result

    # ── Internal ──────────────────────────────────────────────────────────────

    def _record(self, result: CheckResult):
        if result.safe:
            self.allowed_count += 1
        else:
            self.blocked_count += 1
        entry = str(result)
        self.log.append(entry)
        if self.verbose:
            print(f"  {entry}")

    def summary(self) -> str:
        total = self.blocked_count + self.allowed_count
        return (
            f"\n{'='*50}\n"
            f"  Security Layer Summary\n"
            f"  Total checks : {total}\n"
            f"  Blocked      : {self.blocked_count}\n"
            f"  Allowed      : {self.allowed_count}\n"
            f"{'='*50}"
        )
