# Spec: Free standard shipping on domestic orders of $50 or more
ID: PAY-102 · From: intent.md (2026-11-28, accepted by PO, SIMULATED for demo) · Status: accepted (by PO, SIMULATED for demo, 2026-11-28) · Owner: PO (e-commerce checkout)

## Summary
Domestic orders with standard shipping get free shipping ($0.00, labelled "Free shipping")
when the item total after any promo discount is $50.00 or more. Shoppers between $35 and
$50 are told how much more to add. The aim is to raise average order value from about $38 to
over $45. The rule sits on top of the carrier rate. Carrier rates (`rates.py`) don't change.

## Acceptance criteria
<!-- Carried forward from intent.md with the same IDs. AC-10 and AC-11 are new. -->
- AC-1: Given a domestic order with standard shipping whose item total after promo discount
  is $50.00 or more, when the order total is calculated, then shipping is $0.00, the order
  total excludes shipping, and the order summary says "Free shipping".
- AC-2: Given a domestic order with standard shipping whose item total after promo discount
  is exactly $50.00, when the order total is calculated, then shipping is $0.00 (the
  threshold is inclusive: "$50 or more").
- AC-3: Given a domestic order whose item total is $50.00 or more before the promo code but
  below $50.00 after the promo discount, when the order total is calculated, then the
  normal standard shipping rate is charged (for example, $52.00 with SAVE10 gives $46.80,
  so $4.99 is charged).
- AC-4: Given a domestic order with standard shipping whose item total after promo discount
  is from $35.00 up to but not including $50.00 (whether $35.00 itself is included is open:
  see concern 2), when the order summary is shown, then it charges the normal standard rate
  and says "Add $X.XX for free shipping". X.XX is $50.00 minus the item total after
  discount, formatted to 2 decimals (for example, $42.50 shows "Add $7.50 for free
  shipping").
- AC-5: Given a domestic order with standard shipping whose item total after promo discount
  is below $35.00, when the order summary is shown, then the normal standard rate is
  charged and no free-shipping message is shown.
- AC-6: Given a domestic order with an item total after discount of $50.00 or more, when
  the customer chooses express shipping, then the normal express rate is charged
  ("Express shipping is never free") and "Free shipping" is not shown.
- AC-7: Given an international order with any item total, when the order total is
  calculated, then the normal international rate is charged and neither "Free shipping"
  nor the "Add $X.XX for free shipping" message is shown.
- AC-8: Given a domestic standard order that qualified for free shipping, when the customer
  removes items so the item total after discount drops below $50.00 and the total is
  recalculated, then the normal standard rate is charged and "Free shipping" is no longer
  shown.
- AC-9: Given a domestic order with an item total under $50.00 that would reach $50.00 only
  if shipping or tax were added, when the order total is calculated, then the normal
  standard rate is charged (shipping and tax don't count towards the threshold).
- AC-10: (new, from the intent's assumption; pending PO confirmation, see concern 5) Given
  a domestic standard order with an item total of $50.00 or more and a promo code that is
  unrecognised, expired or below the promo minimum spend, when the order total is
  calculated, then no discount applies, the threshold is checked against the undiscounted
  item total, shipping is $0.00, and the promo error is still returned.
- AC-11: (new) Given any order, when the order total is calculated, then the result reports
  the normal carrier rate it would have charged and whether free shipping was applied, so
  the shipping discount can be reported and audited (see concern 9).

## Functional requirements
- FR-1: Work out the qualifying amount as the cart item subtotal minus the promo discount
  actually applied (zero if the code is missing or invalid). Shipping and tax are never
  included. (AC-1, AC-2, AC-3, AC-9, AC-10)
- FR-2: Free shipping applies only when method is `standard`, region is `domestic`, and
  the qualifying amount is ≥ $50.00. Shipping is then `Decimal("0.00")`. (AC-1, AC-2, AC-6,
  AC-7)
- FR-3: When free shipping applies, the result carries the message "Free shipping".
  Otherwise no such message is returned. (AC-1, AC-6, AC-7, AC-8)
- FR-4: For domestic standard orders with a qualifying amount in the nudge band
  ($35.00 ≤ amount < $50.00, lower bound pending concern 2), the result carries
  "Add $X.XX for free shipping", where X.XX = $50.00 − qualifying amount, quantised to 0.01
  with `ROUND_HALF_UP`. No nudge for express or international (express pending
  concern 3). (AC-4, AC-5, AC-7)
- FR-5: Below the nudge band, no free-shipping message is returned. (AC-5)
- FR-6: Every calculation is stateless: recalculating after a cart change gives the
  result for the current cart, with no memory of an earlier free-shipping result.
  (AC-8)
- FR-7: The normal carrier rate always comes from `shipping_cost()`. The free-shipping rule
  overrides the charged amount and never changes `rates.py`. (AC-1, AC-3, AC-6, AC-7,
  AC-11)
- FR-8: The order-total result includes `shipping_rate` (normal carrier rate) and
  `free_shipping` (bool) in addition to the existing keys. (AC-11)

## Business rules and data
- Threshold `FREE_SHIPPING_THRESHOLD = Decimal("50.00")`, inclusive. Nudge floor
  `NUDGE_FLOOR = Decimal("35.00")`. They are module constants (configurability is open, see
  concern 6).
- Qualifying amount = `cart.subtotal() - promo["discount"]`, quantised to 0.01
  `ROUND_HALF_UP` before comparison (concern 8).
- Money is `Decimal` only, never float. Don't use `round()`.
- Eligible: `method == "standard"` and `region == "domestic"`. Every other combination
  pays the carrier rate.
- No data model changes, migrations or persisted data. Retention: n/a.

## Design
### Components and responsibilities
- **New `src/checkout/free_shipping.py`**: pure function
  `evaluate(qualifying_amount: Decimal, method: str, region: str) -> dict` returning
  `{"free": bool, "message": str | None}`. It holds the threshold, the nudge band and the
  message text.
- **`src/checkout/totals.py`** (`order_total`): computes the qualifying amount, gets the
  carrier rate from `shipping_cost()`, calls `free_shipping.evaluate()`, sets the charged
  shipping to $0.00 when free and adds the new keys.
- **Unchanged:** `cart.py`, `promo.py` (PAY-101, already in the codebase),
  `shipping.py` and `rates.py` (generated and protected).

### Interfaces (API, events, UI)
`order_total(cart, method="standard", region="domestic", code="")` keeps its signature. It
returns the existing keys `subtotal`, `discount`, `shipping` (charged amount), `total` and
optional `promo_error`, plus:
- `shipping_rate`: Decimal, the normal carrier rate
- `free_shipping`: bool
- `shipping_message`: `"Free shipping"`, `"Add $X.XX for free shipping"` or `None`

The order summary UI renders `shipping_message` next to the shipping line. This repo has no
UI layer. Where the message appears and whether it updates live are open (concern 10).

### Data flow
cart.subtotal() → apply_code() (if code) → qualifying amount → shipping_cost(method,
region) → free_shipping.evaluate() → charged shipping (0.00 or rate) → total = subtotal −
discount + charged shipping.

### Error handling
- An invalid, expired or below-minimum promo code gives a zero discount and returns
  `promo_error`. The threshold uses the undiscounted amount (AC-10).
- An unknown method or region: `shipping_cost()` raises `ValueError` as it does today,
  before the free-shipping rule runs, even for an order that would qualify. That behaviour
  is unchanged until concern 4 is decided.

## Non-functional requirements
- Performance: pure in-memory arithmetic. Adds O(1) to `order_total`. No target was given
  (concern 11).
- Security: no new inputs, secrets or PII. The messages contain only amounts.
- Accessibility: screen-reader announcement of the messages is a UI concern, not yet
  specified (concern 11).
- Observability: `shipping_rate` and `free_shipping` in the result let callers log or
  report the shipping discount (AC-11). No logging is added in this library.

## Policy compliance
| Policy (skill) | Applied how | Status |
|---|---|---|
| None installed | No organisation policy skills (security, compliance, brand, UX, API design) were found among the installed plugin skills or the user's claude.ai skills on 2026-11-28. No policy was applied. Project conventions from CLAUDE.md were followed instead: Decimal money with ROUND_HALF_UP, `rates.py` left untouched, new module in `src/checkout/`. | concern (see 1) |

## Areas of concern
1. **No policy skills installed.** No security, compliance, brand, UX or API-design policy
   was applied. Customer-facing promotional text ("Free shipping", "Add $X.XX…") and an
   advertised offer usually need brand and legal/consumer-protection review (offer terms,
   exclusions, end date). (owner: PO, with Legal/Compliance and Brand)
2. **Is $35.00 inclusive for the nudge?** AC-4 and AC-5 meet at $35.00. The spec assumes
   inclusive (≥ $35.00) for design only. (owner: J. Mendes / e-commerce marketing)
3. **Nudge for express orders.** Should an express order in the $35–$50 band see "Add $X.XX
   for free shipping", given that express is never free? The spec assumes no nudge.
   International gets no nudge (assumption in the intent, carried into AC-7). (owner:
   marketing + PO)
4. **Rate lookup failure on a qualifying order.** Today a missing rate raises an error. Should
   a qualifying domestic standard order complete at $0.00 anyway? The spec keeps the current
   error. (owner: tech lead + PO)
5. **Invalid or expired promo → undiscounted threshold (AC-10).** This was an assumption in
   the intent and needs confirming as a rule. A below-minimum-spend code ($20) can't happen
   on a $50+ order, but other codes can. (owner: PO)
6. **Fixed or configurable thresholds.** The spec uses constants. Changing them needs a
   release. A feature flag or start and end dates are also undecided, and "the first month"
   needs a launch date to measure from. (owner: PO + marketing; tech lead for the mechanism)
7. **Returns.** If returns from a free-shipping order bring the kept items below $50, is
   shipping clawed back? Not designed. This affects refunds and finance. (owner: PO with
   Finance/Customer service)
8. **Rounding of the qualifying amount.** `cart.subtotal()` isn't quantised. A unit price
   with more than 2 decimals could put an amount like $49.995 next to the threshold. The spec
   quantises with ROUND_HALF_UP before comparing, which would make $49.995 qualify. (owner:
   tech lead)
9. **Audit and reporting of the shipping discount.** AC-11 is new and adds result fields so
   the discount can be measured. Confirm whether audit logging is also required. (owner: PO
   + Finance)
10. **UI placement and live update.** There is no mockup for where the messages appear (order
    summary only, or the cart too) or whether the nudge updates live. (owner: UX / PO)
11. **Unquantified non-functional requirements.** No recalculation latency target and no
    accessibility requirement (screen-reader announcement) were given. (owner: PO + UX)
12. **Segments and channels, and the business case.** Is the offer for all domestic
    customers? Also unvalidated: the $38 → $45 AOV goal against margin. Each qualifying
    order gives up $4.99. AOV must be measurable from existing analytics. (owner: marketing
    + Finance)

## Test strategy notes
- Boundary values on the qualifying amount: $49.99, $50.00, $50.01; nudge floor $34.99,
  $35.00, $35.01; and a sub-cent amount such as $49.995 (concern 8).
- Promo interaction: carts at or above $50 pre-discount that drop below with SAVE10/SAVE15
  (e.g. $52.00 → $46.80), and carts that stay above (e.g. $60.00 SAVE15 → $51.00).
  Invalid code `NOPE`, expired code `OLD2020` and lowercase/whitespace codes (AC-10).
- Matrix: method {standard, express} × region {domestic, international} at a qualifying
  amount. Only standard/domestic is free.
- Nudge text formatting: exact string and 2-decimal amount (e.g. $42.50 → "Add $7.50 for
  free shipping", $49.99 → "Add $0.01 …").
- Recalculation: add → qualify → `cart.remove` → recalc (AC-8).
- Totals: `total == subtotal − discount + shipping` with shipping $0.00. Assert Decimal
  equality, never floats.
- Regression: existing `test_shipping_totals.py`, `test_promo.py` and `test_cart.py` must
  pass unchanged. `rates.py` must not change.
- Layer: unit tests on `free_shipping.evaluate` and `order_total`. There's no UI in this
  repo, so message placement is a manual/UI test elsewhere. Test data: carts built in-test,
  no shared fixtures.

## Out of scope
- Changes to carrier rates or `rates.py`.
- Free express shipping.
- Free or discounted shipping for international orders.
- Returns handling (pending concern 7).
- UI rendering of the messages (no UI in this repo).

## Open questions
- Configurable or fixed threshold and nudge floor? **Open** (concern 6).
- Returns below $50 after a free-shipping order? **Open** (concern 7).
- Is $35 inclusive for the nudge? **Open**, assumed inclusive (concern 2).
- Nudge for express or international? **Open** for express, assumed no. International gets
  no nudge (concern 3).
- Complete at $0.00 when the rate lookup fails? **Open**, current error kept (concern 4).
- Start date, end date or feature flag? **Open** (concern 6).
- All domestic customers or segments/channels? **Open** (concern 12).
- Invalid or expired promo → undiscounted threshold? **Proposed as AC-10, needs
  confirmation** (concern 5).
- Has PAY-101 been delivered? **Partly answered:** `src/checkout/promo.py` (PAY-101)
  exists in the codebase with `apply_code`. The PO should confirm it is released.
- Mockup, placement and live update of messages? **Open** (concern 10).
- Screen-reader announcements, audit logging, recalculation target? **Open** (concerns 9,
  11).
- New: should `shipping_rate`/`free_shipping` be exposed to analytics so marketing can
  measure the offer's cost alongside AOV? (owner: marketing)
