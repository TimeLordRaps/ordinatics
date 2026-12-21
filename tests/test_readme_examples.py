"""Keep the documented ordinal-calculus example runnable."""

import re
from pathlib import Path


def test_readme_ordinal_calculus_and_dynamics_example() -> None:
    path = Path(__file__).resolve().parents[1] / "README.md"
    readme = path.read_text(encoding="utf-8")
    section = re.search(r"^## Ordinal calculus and dynamics\n(.*?)(?=^## |\Z)",
                        readme, flags=re.MULTILINE | re.DOTALL)
    assert section is not None
    blocks = list(re.finditer(
        r"^\x60{3}python\n(.*?)^\x60{3}[ \t]*$",
        section.group(1), flags=re.MULTILINE | re.DOTALL,
    ))
    assert len(blocks) == 1, "expected the documented Python example"
    block = blocks[0]
    preceding_lines = readme.count("\n", 0, section.start(1) + block.start(1))
    # Execute only this repository-owned example, not arbitrary Markdown supplied by a caller.
    exec(compile("\n" * preceding_lines + block.group(1), str(path), "exec"), {})
