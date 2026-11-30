# shop-checkout (demo)

Tiny checkout library: cart, promo codes, shipping and totals. Python 3.11+, standard
library plus pytest.

## Commands
- Test (all): `python3 -m pytest -q` (healthy output ends with "N passed")
- Test one file: `python3 -m pytest -q tests/<file>.py`
- JUnit report: `python3 -m pytest -q --junitxml=test-results/junit.xml`
- There's no build or lint step in this demo.

## Verifying your work
- Run the full test command before reporting any task complete, and paste the output.
- If a test fails, fix the code, not the test. Never skip, delete or weaken a test.
- For a bug fix, first write a test that reproduces the bug, run it, confirm it fails for
  the expected reason, and commit it. Then make it pass without editing that test.
- Run each shell command on its own (no `cd`, `&&` or `;`).

## Conventions
- Money is always `Decimal`, never float. Round with `ROUND_HALF_UP` to 2 decimals.
- Tests for designed test cases are named `test_TC_<nnn>_<what>`, e.g. `test_TC_012_rejects_expired`.
- New modules go in `src/checkout/`; tests mirror them in `tests/`.

## Architecture
- `cart.py` lines and subtotal · `promo.py` codes (PAY-101) · `shipping.py` rates lookup ·
  `totals.py` combines them into an order total.
- `rates.py` is generated from the carrier rates service: never edit it (it's protected).

## SDLC artifacts
- Intent, spec and plan live in `sdlc/<ID>/`. QE records live in `qe-artifacts/<ID>/`.
- Don't implement without an accepted `plan.md`. Update its Deviations section in the same
  commit when you deviate.

## Things Claude gets wrong
- Don't compare money with floats or format it with `round()`.
