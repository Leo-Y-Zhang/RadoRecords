# Principles
Checked: 2026-12-31

## Product principles
- Thirty terms of OEIS A250026, a(31) to a(60). Each has a colouring of 1 to a(n) - 1 that anyone can
  check, and a refutation that no colouring of 1 to a(n) works.
- `python rado/verify_all.py` checks the claims on a machine without a solver, with nothing to install.
- What was only reproduced, a(28) to a(30), is called reproduced, not new.
- A term is claimed only when two different encodings agree at both ends.
- It claims nothing about a(61) and later.

## Design principles
- The checker of colourings reads the equation, never the formula given to the solver:
  `rado/verify_witness.py`.
- Every clause carries the solution that justifies it, and the arithmetic is done again before the clause
  is used, so the search that found it needs no trust: `rado/lazy.py`, `rado/drat_certify.py`.
- A refutation of some of the clauses refutes all of them. That is why a few hundred clauses can stand in
  for tens of millions: `rado/lazy.py`.
- Only the whole line `s VERIFIED` counts, and `s NOT VERIFIED` is looked for first:
  `rado/drat_certify.py`.
- The reading of the problem is pinned against published values by trying every colouring:
  `rado/brute_force.py`.

## Threat model
Worth protecting: thirty numbers the OEIS now shows to everybody. The danger is a number that is wrong and
looks proven: a clause that is not a solution, a refutation with holes, another reading of the problem.
Left out on purpose: speed, and a hostile author, who could rewrite the tests as well. The text of the
OEIS entry has its own checks in `tools/oeis_lint.py`; a wrong word there is a nuisance, not a wrong
number.

| What could go wrong | What stops it | Proof |
| :-- | :-- | :-- |
| A refutation has lost clauses and refutes nothing, but its record still says "unsatisfiable" | A plain Python search refutes each committed clause set again, a(37) to a(60) | `tests/test_upper_bounds.py::test_the_committed_clauses_are_real_solutions_and_have_no_colouring` |
| For a(28) to a(36) no clauses are committed, only a verdict | The same search decides both ends from the equation alone | `tests/test_upper_bounds.py::test_a_term_without_committed_clauses_follows_from_the_equation` |
| A clause forbids something that is not a solution | The arithmetic of every clause is checked, whole numbers only | `tests/test_lazy.py::test_corrupted_justification_is_rejected` |
| A colouring is called good and is not | The checker is compared with plain arithmetic on every small colouring | `tests/test_witness.py::test_dp_matches_arithmetic_for_every_small_coloring` |
| We solve another problem than the OEIS means | Four published values by trying every colouring; the other readings contradict them | `rado/verify_all.py::rejected convention variants stay rejected` |
| The README states a value the data does not hold | All values in its tables are compared with the claims | `tests/test_upper_bounds.py::test_the_readme_states_the_claimed_values_and_no_others` |
| The weekly run finds no solver, skips every proof and stays green | The weekly run uses `--require-solver`, under which a missing tool is a failure; a misspelt option is refused | `tests/test_gate.py::test_a_missing_solver_fails_only_where_it_is_required`, `tests/test_gate.py::test_an_unknown_option_is_refused` |
| The proof checker is replaced at its source | drat-trim is built from one file at a fixed commit, compared with its SHA-256; kissat's commit is compared as well | `.github/workflows/certificates.yml` |
