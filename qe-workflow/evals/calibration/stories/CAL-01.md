# BNK-210 Freeze a lost debit card in the app

As a retail banking customer, I want to freeze my debit card from the mobile app so that nobody can use it while I look for it.

## Acceptance criteria
- AC-1: Given an active card, when I tap "Freeze card" and confirm, then card status becomes FROZEN within 5 seconds and the card screen shows "Frozen".
- AC-2: Given a frozen card, when a card-present or online payment is attempted, then it is declined with reason code 62 and no amount is reserved.
- AC-3: Given a frozen card, when I tap "Unfreeze" and pass biometric or PIN check, then status returns to ACTIVE.
- AC-4: Given the card service is unavailable, when I tap "Freeze card", then I see "We couldn't freeze your card. Call us on the number on the back of your card" and no status change is shown.
- AC-5: Direct debits and standing orders continue while the card is frozen.

## Business rules
- Freezing does not cancel the card or change its number.
- Every freeze and unfreeze creates an audit event with customer ID, card ID, channel and timestamp.

## Scope
In: iOS and Android app. Out: web banking, credit cards, cancelling and reissuing.

## Dependencies
Card management API v3 (`PATCH /cards/{id}/status`), already live in staging. Biometric SDK in use for login.

## NFR
Freeze must work for the 99th percentile within 5 s. Screens must meet WCAG 2.1 AA.

## Design
Figma: "Card controls v2", frames "Freeze" and "Frozen state".
