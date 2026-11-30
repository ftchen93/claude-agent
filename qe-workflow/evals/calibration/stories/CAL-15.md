# LOG-410 Alert when a cold-chain shipment goes out of range

As a logistics coordinator, I want to be alerted when a temperature-controlled shipment goes outside its allowed range so that I can act before the goods spoil.

## Acceptance criteria
- AC-1: Given a shipment with a range of 2-8 °C, when a sensor reading is outside the range for 10 consecutive minutes, then an alert is created with shipment ID, current temperature and duration.
- AC-2: Given an alert is created, then the assigned coordinator gets an SMS and an email within 2 minutes.
- AC-3: Given the temperature returns to range, then the alert is marked "Recovered" with the total excursion time, and no further messages are sent.
- AC-4: Given no sensor reading for 30 minutes, then a "Sensor offline" alert is created instead.
- AC-5: Single readings outside the range (spikes) do not create alerts.

## Business rules
- Excursion history is kept for 2 years for audit (GDP compliance).

## Scope
In: road shipments with the current sensor vendor. Out: air freight, automatic rerouting.

## Dependencies
Sensor vendor webhook (readings every 60 s); SMS gateway; coordinator assignment from the TMS.

## NFR
Must handle 5,000 active shipments. Alert creation latency under 60 s after the 10-minute window closes.
