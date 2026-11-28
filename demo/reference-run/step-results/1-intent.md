I've written `sdlc/PAY-102/intent.md`. It passes the structural check, but it scored 67.5 on the QE quality gate, just under the 70 needed to pass. Nothing is committed.

**What it contains**
- **Problem, outcome and success measure** are taken from the brief: carts get abandoned at shipping, the offer is free standard shipping on domestic orders of $50 or more, and success is average order value rising from about $38 to over $45 in the first month.
- **Nine acceptance criteria, AC-1 to AC-9:**
  - orders at or over $50, with exactly $50 counting as over
  - the $50 is the item total after the promo discount
  - the "Add $X.XX for free shipping" message between $35 and $50, with a worked example
  - no message below $35
  - express shipping is never free, and international orders are excluded
  - shipping goes back to the normal rate when items are removed
  - shipping and tax don't count towards the $50
- **Constraints:** carrier rates don't change, and the generated `rates.py` must not be edited.
- **Open questions:** the two topics the brief says weren't discussed (whether the threshold is configurable, and returns), plus the gaps I or the gate found:
  - whether exactly $35.00 shows the "Add $X.XX" message
  - whether that message shows for express or international orders
  - what happens when the carrier rate lookup fails
  - whether an invalid promo code means the undiscounted total is used
  - whether PAY-101 (promo codes) is delivered yet
  - the launch date or feature flag, and which customers or channels get the offer
  - a design mockup, and whether the message updates live
  - accessibility and audit logging

**Quality gate:** an independent reviewer scored it 67.5 against a threshold of 70, with no hard fails. Business rules, non-functional requirements and design detail scored low because their answers are still open questions. I didn't make up answers to push the score over 70. Once the originator answers the questions about the $35 boundary, failed rate lookups and invalid promo codes, adding matching criteria should be enough to pass a re-run. The gate's full report is at `<tmp-path>`.

**Not in the brief:** I wrote the one-line "As a domestic shopper…" story myself from the brief. The note that money is rounded half-up to 2 decimals comes from the project's conventions. The originator should confirm both.

**Next step:** have the originator answer the open questions and re-run the gate. Then commit `intent.md` and ask the product owner to accept it.