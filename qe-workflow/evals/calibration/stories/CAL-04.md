# HR-412 Annual leave carry-over

As an HR administrator, I want unused annual leave to carry over to the next year according to policy so that employees don't lose leave they are entitled to.

## Acceptance criteria
- AC-1: Given an employee with unused leave at year end (31 Dec), when the carry-over job runs on 1 Jan at 02:00 local time, then up to 5 days are moved to the new year's balance.
- AC-2: Given more than 5 unused days, then the excess is forfeited and the employee receives an email listing days carried and days forfeited.
- AC-3: Given an employee on parental leave on 31 Dec, then all unused days carry over with no cap.
- AC-4: Given part-time employees, then the cap is pro-rated by contracted hours (e.g. 0.6 FTE gives a cap of 3 days), rounded down to the nearest half day.
- AC-5: Running the job twice for the same year makes no further changes.

## Business rules
- Carried-over days expire on 31 March if not used; expiry is a separate story (HR-413).
- Balances are stored in half-day units.

## Scope
In: UK and Ireland entities. Out: US entities (no carry-over), manual adjustments UI.

## Dependencies
HRIS payroll sync runs at 01:00; the job must start after it completes. Email via the existing notifications service.
