"""Require GitHub's verification for the exact annotated release tag."""

import json
import os
import sys
from pathlib import Path


def verified_tag(data: object, *, tag: str, tag_object: str, commit: str) -> bool:
    if not isinstance(data, dict):
        return False
    target = data.get("object")
    verification = data.get("verification")
    return (
        data.get("sha") == tag_object
        and data.get("tag") == tag
        and isinstance(target, dict)
        and target.get("type") == "commit"
        and target.get("sha") == commit
        and isinstance(verification, dict)
        and verification.get("verified") is True
        and verification.get("reason") == "valid"
    )


def main() -> None:
    tag, tag_object, commit = (os.environ[x] for x in ("GITHUB_REF_NAME", "TAG_OBJECT", "GITHUB_SHA"))
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not verified_tag(data, tag=tag, tag_object=tag_object, commit=commit):
        raise SystemExit("Release refused: exact annotated tag was not verified by GitHub")


if __name__ == "__main__":
    main()
