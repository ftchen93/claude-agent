# GOV-330 Change of address for vehicle registration

As a vehicle owner, I want to update my address on my vehicle registration online so that I receive renewal reminders at my new home.

## Acceptance criteria
- AC-1: Given I'm signed in with a verified identity, when I enter a new address using postcode lookup and confirm, then the registration record shows the new address and I receive a confirmation email and letter.
- AC-2: Given the address isn't found by lookup, when I choose "Enter manually", then I can enter it and it is flagged for manual verification.
- AC-3: Given I own more than one vehicle, then I can choose which vehicles the change applies to; all are selected by default.
- AC-4: Given an address change in the last 30 days, then I see "You changed your address recently. Call us to change it again" and can't submit.

## Business rules
- Address must be in the UK. Change takes effect immediately for correspondence.

## Scope
In: online service. Out: company-owned vehicles, change of name.

## Dependencies
Identity verification service (existing), address lookup API (existing), print and post service for letters.

## NFR
Must meet the government service standard for accessibility (WCAG 2.2 AA) and support assisted digital users.
