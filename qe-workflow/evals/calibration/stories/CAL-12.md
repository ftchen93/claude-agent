# PAY-880 Refund to original payment method

As a customer service agent, I want to refund an order to the customer's original payment method so that customers don't have to wait for a cheque.

## Acceptance criteria
- AC-1: Given a paid order within 90 days, when I enter a refund amount up to the amount still refundable and confirm, then a refund is sent to the original card or wallet and the order shows "Refund pending".
- AC-2: Given the payment provider confirms the refund, then the order shows "Refunded £X.XX" and the customer gets an email.
- AC-3: Given the provider rejects the refund, then the order shows "Refund failed: <provider reason>" and the agent is prompted to issue store credit instead.
- AC-4: Given an order older than 90 days, then the refund button is disabled with the tooltip "Over 90 days: use store credit".
- AC-5: Refunds over £500 require a second agent with the Supervisor role to approve before they are sent.

## Business rules
- Partial refunds allowed; total refunds can't exceed the captured amount.
- Every refund records agent ID, approver ID (if any), amount and reason code.

## Scope
In: card and wallet payments via the current provider. Out: bank transfers, gift cards.

## Dependencies
Payment provider refund API; order service; email service.
