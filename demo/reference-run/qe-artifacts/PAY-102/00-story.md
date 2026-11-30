<!-- Source: sdlc/PAY-102/intent.md (copied verbatim for the quality gate, 2026-11-28) -->
# Intent: Free standard shipping on domestic orders of $50 or more
ID: PAY-102 · Author: J. Mendes (e-commerce marketing) · Status: draft · Date: 2026-11-28

## Problem
"Customers abandon carts when they see shipping." Every domestic customer pays the carrier
standard rate today, whatever their order value, and average order value sits at about $38.

As a domestic shopper, I want free standard shipping once my items reach $50, so that
shipping cost doesn't put me off completing the order.

## Proposed outcome
"We want free standard shipping on domestic orders of $50 or more, to push average order
value up from about $38 to over $45." Customers close to the threshold are told how much
more they need to add to get free shipping.

## Success measure
Average order value over the first month after release rises from about $38 to over $45.

## Acceptance criteria (draft)
- AC-1: Given a domestic order with standard shipping whose item total after promo discount
  is $50.00 or more, when the order total is calculated, then shipping is $0.00 and the
  order summary says "Free shipping".
- AC-2: Given a domestic order with standard shipping whose item total after promo discount
  is exactly $50.00, when the order total is calculated, then shipping is $0.00 (the
  threshold is inclusive: "$50 or more").
- AC-3: Given a domestic order whose item total is $50.00 or more before the promo code but
  below $50.00 after the promo discount, when the order total is calculated, then the
  normal standard shipping rate is charged.
- AC-4: Given a domestic order with standard shipping whose item total after promo discount
  is between $35 and $50 (below $50.00), when the order summary is shown, then it charges
  the normal standard rate and says "Add $X.XX for free shipping", where X.XX is $50.00
  minus the item total after discount (for example, $42.50 shows "Add $7.50 for free
  shipping").
- AC-5: Given a domestic order with standard shipping whose item total after promo discount
  is below $35, when the order summary is shown, then the normal standard rate is charged
  and no free-shipping message is shown.
- AC-6: Given a domestic order with an item total after discount of $50.00 or more, when
  the customer chooses express shipping, then the normal express rate is charged
  ("Express shipping is never free").
- AC-7: Given an international order with any item total, when the order total is
  calculated, then the normal international rate is charged and no "Free shipping"
  message is shown.
- AC-8: Given a domestic standard order that qualified for free shipping, when the customer
  removes items so the item total after discount drops below $50.00, then the order is
  recalculated with the normal standard rate and "Free shipping" is no longer shown.
- AC-9: Given a domestic order with an item total under $50.00 that would reach $50.00 only
  if shipping or tax were added, when the order total is calculated, then the normal
  standard rate is charged (shipping and tax don't count towards the threshold).

## Affected users and systems
- Domestic customers at checkout (order summary).
- E-commerce marketing (owner of the offer and the AOV metric).
- `src/checkout/totals.py` (order total), `src/checkout/shipping.py` (rate lookup),
  `src/checkout/promo.py` (discount applied before the threshold check),
  `src/checkout/cart.py` (item subtotal).

## Business rules and data
- Threshold: item total **after** any promo code discount, $50.00 or more. Shipping and
  tax are excluded from the amount.
- Applies to standard shipping on domestic orders only. Express is never free.
  International orders are excluded entirely.
- Free shipping shows as $0.00 with the text "Free shipping".
- Nudge message for item totals between $35 and $50: "Add $X.XX for free shipping".
- Money is `Decimal`, rounded `ROUND_HALF_UP` to 2 decimals (project convention).

## Constraints
- "The carrier rates themselves don't change." `rates.py` is generated from the carrier
  rates service and must not be edited; the free-shipping rule sits on top of the rate.

## Out of scope
- Changes to carrier rates.
- Free express shipping.
- Free or discounted shipping for international orders.

## Dependencies and assumptions
- Depends on PAY-101 promo codes: the discount must be known before the threshold check.
- Assumption (to confirm): an invalid or expired promo code gives no discount, so the
  threshold is checked against the undiscounted item total.
- The AOV metric for the first month must be available to marketing from existing
  analytics; no new tracking was mentioned.

## Open questions
- Should the $50 threshold (and the $35 nudge floor) be configurable, or fixed? (Not
  discussed in the brief.)
- What happens with returns? If a customer returns items from a free-shipping order so the
  kept items fall below $50, is shipping charged back or refunded differently? (Not
  discussed.)
- Is $35 inclusive for the "Add $X.XX for free shipping" message (does exactly $35.00 show
  it)?
- Should the nudge message show when the customer has chosen express shipping, or for
  international orders? Assumed not for international, since they "aren't included at
  all", but unconfirmed.
- If the carrier rates lookup has no rate (today it raises an error), should a qualifying
  free-shipping order still be able to complete at $0.00?
- Is there a start date, end date or feature flag for the offer ("the first month" implies
  a launch date to measure from)?
- Is the offer for all domestic customers, or only certain segments or channels?
- If the promo code is invalid or expired, should the threshold be checked against the
  undiscounted item total? (Listed as an assumption above; needs confirming as a rule.)
- Has PAY-101 (promo codes) been delivered, or does PAY-102 have to wait for it?
- Is there a mockup showing where "Free shipping" and the nudge appear in the order summary
  (and in the cart, if at all)? Should the nudge update live as items change?
- Any non-functional expectations: should screen readers announce the "Free shipping" and
  nudge messages, should the shipping discount be logged for audit, and is there a target
  for how fast the summary recalculates?
