# RTL-640 Click-and-collect slot booking

As an online grocery customer, I want to choose a one-hour collection slot so that I can pick up my order when it suits me.

## Acceptance criteria
- AC-1: Given I'm at checkout with a collection store selected, when I open the slot picker, then I see one-hour slots for the next 7 days between store opening hours, each showing "Available" or "Full".
- AC-2: Given a slot with capacity remaining, when I select it, then it is held for me for 15 minutes and shown in my basket summary.
- AC-3: Given my hold expires before I pay, then the slot is released and I see "Your slot has expired. Please choose another."
- AC-4: Given a slot reaches capacity (default 20 orders per slot per store), then it shows "Full" and can't be selected.
- AC-5: Given I pay successfully, then the slot is confirmed and appears in my order confirmation email.

## Business rules
- Capacity per slot is configurable per store by store managers (separate story RTL-641).
- Slots closer than 2 hours from now are not offered.

## Scope
In: web and app checkout. Out: delivery slots, changing a slot after payment.

## Dependencies
Store hours from the store directory API; order service for capacity counts.

## NFR
Slot picker loads within 1.5 s at p95 during the Friday 17:00-20:00 peak (about 3,000 concurrent users).

## Design
Figma: "Checkout v4 / Collection slot".
