I've written `sdlc/PAY-102/spec.md` and changed no other file. The structure and traceability check passes (`SPEC CHECK OK`).

**There are no policy skills to apply.** I found no security, compliance, brand, UX or API-design policy skill, either in the installed plugins or in your claude.ai skills. The Policy compliance section says so, and I followed the project conventions in `CLAUDE.md` instead. That gap is the first area of concern.

## Areas of concern (the PO resolves these with each owner)
1. **No policy skills installed.** The "Free shipping" and "Add $X.XX…" wording is customer-facing offer text, and nothing has checked it for brand or legal/consumer-protection rules. *Owner: PO, with Legal/Compliance and Brand*
2. **Is $35.00 itself in the nudge range?** The spec assumes yes. *Owner: marketing*
3. **Should express orders get the nudge?** The spec assumes no, since express is never free. International orders get no nudge. *Owner: marketing and PO*
4. **The rate lookup fails on an order that qualifies.** The spec keeps today's error rather than completing at $0.00. *Owner: tech lead and PO*
5. **AC-10 (new):** an invalid or expired promo code means the $50 check uses the undiscounted item total. This was only an assumption in the intent and needs confirming as a rule. *Owner: PO*
6. **Fixed or configurable thresholds.** The spec uses fixed values. A feature flag and the launch date to measure "the first month" from are also undecided. *Owner: PO, marketing, tech lead*
7. **Returns** that bring the kept items below $50 aren't designed. *Owner: PO with Finance and customer service*
8. **Rounding.** The cart subtotal isn't rounded to cents. The spec rounds it (`ROUND_HALF_UP`) before the $50 comparison, so $49.995 would qualify. *Owner: tech lead*
9. **AC-11 (new):** the result shows the normal rate and whether free shipping applied, so the shipping discount can be measured. Whether audit logging is also needed is open. *Owner: PO and Finance*
10. **No mockup** for where the messages appear or whether they update live. *Owner: UX and PO*
11. **No targets** for recalculation speed or for screen-reader accessibility. *Owner: PO and UX*
12. **Who gets the offer, and the business case.** It's unclear whether all domestic customers get it. The $38 → $45 order-value goal hasn't been weighed against the $4.99 given up on each qualifying order. *Owner: marketing and Finance*

## Summary
- **Acceptance criteria:** AC-1 to AC-9 keep their IDs, with sharper wording and worked examples. AC-10 and AC-11 are new and labelled.
- **Requirements:** FR-1 to FR-8, each traced to one or more criteria.
- **Design:** a new pure function in `src/checkout/free_shipping.py` holds the threshold, nudge range and messages. `order_total` in `totals.py` uses it to set shipping to $0.00 and returns three new fields: `shipping_rate`, `free_shipping` and `shipping_message`. Its signature and existing fields stay the same. `rates.py`, `shipping.py`, `promo.py` and `cart.py` don't change.
- **PAY-101:** the promo code module is already in the codebase, so that open question is partly answered. The PO should confirm it has been released.
- **Test strategy:** covers boundary values, how promo codes interact with the threshold, the method × region combinations, exact message wording, recalculation after removing items, and running the existing tests unchanged.

## Next steps
- The PO resolves the concerns above and accepts the spec, bringing in a tech lead because pricing and money logic change.
- In parallel, QE runs **qe-workflow:test-case-generation** and **qe-workflow:definition-of-ready** on this spec.
- Then the implementation plan (**dev-workflow:implementation-plan**).