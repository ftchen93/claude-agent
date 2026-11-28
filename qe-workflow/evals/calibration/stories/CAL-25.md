# HLT-201 Lab results notification

As a patient, I want to be notified when my lab results are ready so that I don't have to keep checking.

## Acceptance criteria
- AC-1: Given a lab result is released by the clinician, when it is published to my record, then I get a push notification and email saying "You have new test results" with no result details.
- AC-2: Given the clinician marks the result "Discuss in person", then no notification is sent and the result is not visible to me until after the appointment.
- AC-3: Given I've turned off result notifications in Settings, then only the email is sent.
- AC-4: Given I open the notification, then I must sign in again with 2FA before results are shown.

## Business rules
- Notifications must never contain result values, test names or clinician names (privacy).
- Each notification is logged with patient ID, result ID, channel and time for audit.

## Scope
In: patient app and email. Out: SMS, results for dependants (minors).

## Dependencies
EHR results feed (HL7 v2 ORU messages, existing interface); notification service; identity service for 2FA.

## NFR
Notification within 15 minutes of release. Accessible: WCAG 2.1 AA.
