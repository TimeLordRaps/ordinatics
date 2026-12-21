from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest

spec = spec_from_file_location("check_release_tag", Path(__file__).parents[1] / "scripts/check_release_tag.py")
assert spec is not None and spec.loader is not None
mod = module_from_spec(spec)
spec.loader.exec_module(mod)

COORDINATES = {"tag": "v0.4.0", "tag_object": "a" * 40, "commit": "b" * 40}
VERIFIED = {"tag": "v0.4.0", "sha": "a" * 40, "object": {"type": "commit", "sha": "b" * 40},
            "verification": {"verified": True, "reason": "valid"}}


def test_exact_verified_annotated_tag():
    assert mod.verified_tag(VERIFIED, **COORDINATES)


@pytest.mark.parametrize(("key", "nested", "wrong"), [
    ("tag", None, "v0.3.0"), ("sha", None, "c" * 40),
    ("object", "type", "tag"), ("object", "sha", "c" * 40),
    ("verification", "verified", False), ("verification", "verified", "true"),
    ("verification", "reason", "unsigned"), ("verification", None, None),
])
def test_reject_wrong_tag_or_missing_verification(key, nested, wrong):
    doc = deepcopy(VERIFIED)
    if nested is None:
        doc[key] = wrong
    else:
        doc[key][nested] = wrong
    assert not mod.verified_tag(doc, **COORDINATES)
