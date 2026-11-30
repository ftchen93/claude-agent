# EDU-300 Exam accommodation: extra time

As an exams officer, I want to give approved students extra time in online exams so that students with an accommodation get the time they're entitled to.

## Acceptance criteria
- AC-1: Given a student with an approved extra-time accommodation of N% (25% or 50%), when they start an online exam, then their timer is the exam duration plus N%, rounded up to the next whole minute.
- AC-2: Given an accommodation is approved after the exam window opened but before the student starts, then the extra time applies.
- AC-3: Given the student has already started, then changes to their accommodation do not affect the running exam.
- AC-4: The exam's invigilator view shows each student's adjusted end time.
- AC-5: Students without an accommodation see no difference.

## Business rules
- Only users with the Exams Officer role can approve accommodations.
- Accommodation details are sensitive: only the student, exams officers and invigilators can see them, and only the percentage, never the reason.

## Scope
In: online timed exams. Out: in-person exams, rest breaks (separate story).

## Dependencies
Student records system provides approved accommodations nightly.
