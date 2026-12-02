"""scripts/ci/check_docs_drift.py: every DEFAULT_CONFIG key and slash command must be documented.

A config key counts as documented when the docs mention its dotted path (``agent.max_turns``),
a placeholder path covers it (``auxiliary.<task>.timeout``), or a YAML example in the docs nests
it under the right parents. A slash command counts when ``/name`` appears in
``website/docs/reference/slash-commands.md``.

The checker itself is not a step of ``scripts/check`` nor of any workflow, so this file is what
keeps the ratchet alive: a new config key or slash command cannot ship undocumented without a
test going red.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "ci" / "check_docs_drift.py"
sys.path.insert(0, str(SCRIPT.parent))

import check_docs_drift as drift


def test_no_new_undocumented_config_keys_or_slash_commands():
    """Every key outside the baseline is documented in the docs tree."""
    new, _stale = drift.compare(drift.find_gaps(), drift._load_baseline())
    assert not new["config"], (
        f"undocumented config keys (document them in website/docs, or baseline them): {new['config']}"
    )
    assert not new["slash_commands"], (
        f"undocumented slash commands (add them to website/docs/reference/slash-commands.md): "
        f"{new['slash_commands']}"
    )


def test_baseline_has_no_stale_entries():
    """The baseline is a burn-down list, not a policy: an entry the docs now cover is dead weight.

    Refresh it with ``python scripts/ci/check_docs_drift.py --update`` after documenting a
    baselined key.
    """
    _new, stale = drift.compare(drift.find_gaps(), drift._load_baseline())
    assert not stale["config"], (
        f"stale baseline entries (the docs cover them now — run check_docs_drift.py --update): "
        f"{stale['config']}"
    )
    assert not stale["slash_commands"], (
        f"stale baseline entries (run check_docs_drift.py --update): {stale['slash_commands']}"
    )


def test_checker_exits_zero_on_the_current_tree():
    """The CI-step contract: exit 0 while there is no new drift."""
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
        stdin=subprocess.DEVNULL, check=False,
    )
    assert proc.returncode == 0, f"{proc.stdout}\n{proc.stderr}"
