# AGENTS.md

Working rules for automated contributors to Ordinatics. Read this before editing anything.

## 0. Before you touch anything

High-risk couplings are enforced by CI. Check this table first.

| If you are changing... | You must also... |
|---|---|
| the version, anywhere | bump all five: `pyproject.toml`, `src/ordinatics/__init__.py`, `CITATION.cff`, `.zenodo.json`, and a dated `## X.Y.Z - YYYY-MM-DD` heading in `CHANGELOG.md` |
| dependencies | put it in an optional extra. `dependencies = []` on base import paths is enforced by CI (`stdlib-smoke`) |
| `src/ordinatics/__init__.py` | preserve lazy exports via `_LAZY_EXPORTS` so base imports stay zero-dependency |
| mathematical contracts | preserve non-commutative ordinary operations vs commutative Hessenberg natural operations |
| boundary phrasing in `README.md` | keep exact domain bounds (`< omega**omega`), Apache 2.0 license, and alpha status disclosures |

Then, before you propose a change:

```bash
python -m pytest -q
python scripts/check_presentation.py
```

## 1. What this repository is

Ordinatics provides exact ordinal arithmetic, ordinal calculus, ordinal dynamics, symbolic
specialization, and bounded typed satisfaction for Python. It is the computational
companion to the foundational manuscript *Ordinal Arithmetic: An Ordinal-First Metalanguage
Approach to Definable Arithmetic Truth* by Tyler Roost.

The package distribution is `ordinatics`, the import package is `ordinatics`.

### 1.1 Ecosystem coordinates

Ordinatics is part of the TimeLord formal ecosystem:
- **Reference Standard of Excellence**: [`TimeLordRaps/verifier`](https://github.com/TimeLordRaps/verifier) establishes the standard for reproducible CI/CD, presentation gates, release verification, and claim discipline.
- **Adjacent Repositories**:
  - [`TimeLordRaps/hypermath`](https://github.com/TimeLordRaps/hypermath) — primitive foundational algebraic kernel, quadrilateral filtration, Lean 4 bridge. Its L3 layer assumes one instance of `Ordinatics.Transfinite` from `lean4/`, so this is a dependency edge and not only a citation: changing that structure's fields or their types is a breaking change for hypermath.
  - [`TimeLordRaps/grounded-hyperset-theory`](https://github.com/TimeLordRaps/grounded-hyperset-theory) — Aczel's Anti-Foundation Axiom (AFA), Accessible Pointed Graphs (APGs), non-well-founded sets, and quotient abstraction.
  - [`TimeLordRaps/grounded-hypercalculi`](https://github.com/TimeLordRaps/grounded-hypercalculi) — Oracle, Language, Meta, Hyper, Ordinal, and Real Calculi.

### 1.2 Mathematical boundaries

1. **Exact ordinal domain**: Finite polynomials in `omega` with exact nonnegative integer coefficients represent ordinals strictly below `omega**omega`. No floating-point approximations or representations of infinity are permitted.
2. **Operational dualism**:
   - Ordinary operations (`+`, `*`) are noncommutative and follow transfinite ordinal arithmetic (`1 + omega == omega`, `omega + 1 > omega`).
   - Natural operations (`natural_add`, `natural_mul`) are commutative Hessenberg polynomial operations.
3. **Symbolic wrap**: Specialization of rational functions at `X = -1/2` operates strictly in `Q(X)`. Cancelled removable singularities are evaluated; actual poles raise `PoleError`. Wrap is an algebraic value map, not a homomorphism of ordinary ordinal arithmetic.
4. **Typed satisfaction**: The truth hierarchy quotes closed syntax trees at stage `beta`, yielding rank `beta + 1`. Quantifiers are bounded by explicit limits and step budgets. Evaluation failure, ill-typed formulas, and budget exhaustion raise specific exceptions; they are never converted to `False`.

## 2. Prime directive

> Zero required runtime dependencies on base import paths. Changes that strengthen a claim without stronger evidence are non-conforming.

Specifically, never:
- add a required runtime dependency to `dependencies = []` in `pyproject.toml`;
- convert `UNKNOWN` or unevaluated semantic formulas into `False`;
- silently coerce non-integers or booleans to integers;
- conflate noncommutative ordinal addition with commutative Hessenberg natural addition;
- bypass step budgets or quantifier bounds;
- weaken tests to make a suite pass.

## 3. Environment and commands

```bash
python -m pip install ".[test,scientific]"
python -m pytest -q
python scripts/check_presentation.py
python scripts/check_installed_wheel.py
```

Pure standard-library smoke check (enforcing zero runtime dependencies on base import):

```bash
PYTHONPATH=src python -S -c "import ordinatics; from ordinatics.ordinals import OMEGA, Ordinal; print(ordinatics.__version__, OMEGA)"
```

Release artifact generation and multi-platform reproducibility check:

```bash
python scripts/release_artifacts.py build --ref HEAD --release 0.1.0 --output-dir dist/release-integrity
python scripts/release_artifacts.py verify dist/release-integrity/ordinatics-0.1.0.manifest.json
python -m twine check dist/release-integrity/*.whl dist/release-integrity/*.tar.gz
python scripts/check_release_boundary.py dist/release-integrity/*.zip dist/release-integrity/*.whl dist/release-integrity/*.tar.gz
```

Cross-platform reproducibility:

```bash
python scripts/release_artifacts.py compare PATH_TO_LINUX_ARTIFACTS PATH_TO_WINDOWS_ARTIFACTS
```

Lean 4 transfinite declarations (`lean4/`). `scripts/setup_lean.py` installs the
pinned toolchain from a digest-checked Elan release on Linux x86-64 CI; install
Elan yourself when working locally:

```bash
python -u scripts/setup_lean.py
cd lean4 && lake build && lake env lean Probe.lean
```

**On Windows, keep `lean4/.lake/build/lib/` free of a `lean/` subdirectory.**
Lake puts this package's oleans in `lib/Ordinatics/`; a `lib/lean/` tree is
residue from a different Lake layout, and because the filesystem is
case-insensitive it answers to `Lean/` as well. Hypermath adds this directory to
`LEAN_PATH` to consume `Ordinatics`, and its `Hypermath/GroundCode.lean` imports
`Lean.Elab.Tactic.Omega`; with the stray directory present that import resolves
to *this* root, finds no object file there, and fails instead of falling through
to the toolchain. The error names a core module and claims it does not exist,
which points nowhere near the cause, and it appears only once something
invalidates hypermath's cache --- so a change here can break a clean build there
with no local symptom. Delete the directory; `lake build` does not recreate it.

## 4. Layout

- `paper/` — LaTeX manuscript (`ordinal_arithmetic.tex`), Markdown reading copy (`ordinal_arithmetic.md`), and compiled PDF (`ordinal_arithmetic.pdf`).
- `src/ordinatics/` — core implementations:
  - `ordinals.py` — Cantor normal form ordinal arithmetic below `omega**omega`.
  - `algebra.py` — SymPy rational functions and `wrap` specialization at `X = -1/2`.
  - `semantics.py` — ramified truth hierarchy, bounded quantifiers, syntax, and step-budget evaluator.
  - `calculus.py` — ordinal difference operators, normal functions, derivatives, and Veblen hierarchy.
  - `dynamics.py` — ordinal transformations, stage-indexed dynamical systems, orbits, and attractors.
- `scripts/` — `release_artifacts.py`, `check_presentation.py`, `check_release_boundary.py`, `check_installed_wheel.py`, `build_paper.py`, `build_pages.py`.
- `tests/` — pytest test suite covering all modules and presentation surfaces.
- `lean4/` — the Lean 4 library `Ordinatics`, outside the Python distribution:
  - `Ordinatics/Transfinite.lean` — the `Transfinite` structure and its consequences.
  - `Ordinatics/Satisfiable.lean` — two models, so the structure is not an empty assumption: `TwoChainModel`, and `ReachableLimitModel` in which `limitIsLimit` is not vacuous.
  - `Ordinatics/Independence.lean` — `Laws` (the deriver-free content), the proof that `deriverAtLimit` is independent of it, and `only_apply_is_unconstrained`, which sorts the three data fields by whether any clause constrains them.
  - `Ordinatics/WeakPosition.lean` — `TransfiniteWeak`, the same structure with the deriver's position stated at `Simulation` instead of `Eq`, and the three substrates that price the difference.
  - `Probe.lean` — not built by `lake build`; prints each claim's axiom dependencies for CI.

## 5. Invariants that must not be refactored away

1. **Zero required runtime dependencies**: `dependencies = []` in `pyproject.toml`. Third-party libraries (`sympy`, `numpy`, `scipy`) are optional extras (`[project.optional-dependencies]`).
2. **Lazy exports**: `_LAZY_EXPORTS` and `__getattr__` in `src/ordinatics/__init__.py` ensure `import ordinatics` never eagerly loads optional modules.
3. **LF line endings**: `.gitattributes` enforces `eol=lf` across all text files.
4. **Apache-2.0 license**: all code and specifications remain under Apache License 2.0.
5. **The transfinite structure is an interface, not an implementation**: `Ordinatics.Transfinite` stays parameterised over an abstract substrate and states clauses only about that substrate. Never specialize it to a concrete carrier, and never add a clause that a downstream theory would have to satisfy without being able to state it. Every clause added or retyped is a breaking change for every instantiation.
6. **The structure keeps its models**: `Ordinatics.Satisfiable` must continue to exhibit an instance, and `Probe.lean` must continue to show that its proof is closed. A clause that cannot be modelled is an inconsistent assumption handed to every consumer. `ReachableLimitModel` additionally keeps `limitIsLimit` non-vacuous; do not let both models degenerate to a vacuous antecedent, or the strongest law goes untested.
7. **The deriver's position stays a declaration**: `Ordinatics.Independence` proves `deriverAtLimit` is independent of the four laws, which is what entitles downstream theories to call it a declaration rather than a derivation. If a future clause makes the position derivable, that proof breaks and the claim must be retracted everywhere it is made, not the proof deleted.
8. **`apply`'s freedom stays proved rather than assumed**: no law mentions `apply`, and `Transfinite.apply_is_free` and `TwoChainModel.only_apply_is_unconstrained` prove it instead of the docstrings asserting it. Adding a clause that mentions `apply` is a legitimate extension and the structure docstring invites it — but it stops `Transfinite.withApply` from elaborating and stops the first conjunct from being provable, which is the intended signal. Update the claim where it is made (the structure docstring, the `Ordinatics.Independence` header, the README) rather than deleting the theorems, and move the probe counts in the `lean` job with it.
9. **The position stays stated at `Eq`, and the reason stays proved**: `Simulation` is a parameter with no laws, so `deriver = limit` and `Simulation deriver limit` are *incomparable* — `Ordinatics.WeakPosition.position_readings_are_incomparable` exhibits a substrate for each failure. Restating `deriverAtLimit` at `Simulation` is therefore not a weakening but a different clause, and `weak_position_buys_exactly_one_consequence` says what it would cost: `deriverNotFinite` survives given transitivity, `deriverDerivedByPath` does not survive at all, because it speaks `Congruent` and nothing relates the two relations. A downstream theory that closes its top relation as an equivalence *and* ties it to the one below may state the clause there; this interface closes nothing, so it does not. If a law about `Simulation` is ever added here, re-measure both halves rather than assuming the incomparability still holds.

## 6. Commits and change process

Work lands via pull request into `main`. Commits in this repository are GPG-signed (`git commit -S`). Never disable commit signing (`--no-gpg-sign`).
Release creation and package-index publication are maintainer acts executed exclusively through GitHub Actions with OIDC Trusted Publishing.

### Worktree hygiene

- Work in the primary checkout. Prefer a branch to a worktree; open a linked worktree only when two checkouts must exist at once.
- Create linked worktrees under `<repo>-worktrees/<task>`, never in temporary or scratch directories, so they stay discoverable.
- Removing your worktree is part of finishing the task: once its branch is merged, run `git worktree remove <path>` and `git branch -d <branch>`. Both refuse uncommitted or unmerged work; never force either.
- Run `git worktree prune` after removal to clear records of deleted folders.
- Never remove a worktree you did not create, or one that is dirty or unmerged, without the owner's approval.

## 7. Test skip disclosure and rubric classification

To prevent skip slippage, automated contributors and maintainers MUST disclose the
explicit rationale behind every skipped test or unrun check. Skips must clear a
standard checklist of rubricized definitional categories:

1. `OS_CAPABILITY_GUARD`: Underlying operating system capability absent.
2. `OPTIONAL_DEPENDENCY_ABSENT`: Non-core third-party dependency or optional extra not installed (e.g. sympy, numpy).
3. `EXTERNAL_SERVICE_BOUNDARY`: Live network service, external API, or daemon unavailable.
4. `ARCHITECTURAL_PLATFORM_UNSUPPORTED`: Processor architecture or endianness unsupported.
5. `HARDWARE_DEVICE_UNAVAILABLE`: Physical accelerator or specialized hardware absent.
6. `PRIVILEGE_OR_CREDENTIAL_BOUNDARY`: Elevated administrator/root privilege or secret keys absent.
7. `PERFORMANCE_OR_DURATION_EXCLUSION`: Long-running stress, soak, or intensive benchmark excluded.
8. `QUARANTINED_DEFECT`: Known tracked issue isolated under active quarantine.

An omitted or skipped test is never a pass. Pull requests and preflight checks must classify every skip against this rubric.
