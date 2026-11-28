# LOG-480 Driver hours compliance warning

As a transport planner, I want a warning when a planned route would break driver hours rules so that I don't assign illegal shifts.

## Acceptance criteria
- AC-1: Given a route plan, when total planned driving time for the driver would exceed 9 hours in the day, then a warning is shown.
- AC-2: Given continuous driving would exceed 4.5 hours without a 45-minute break, then a warning is shown.
- AC-3: Warnings block saving the plan.
- AC-4: Planners can save the plan anyway after acknowledging the warning.

## Business rules
Rules follow EU regulation 561/2006.

## Scope
In: route planner. Out: real-time tracking of actual hours.
