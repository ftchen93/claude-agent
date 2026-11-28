# SAS-150 Rate limiting for public API

As an API platform owner, I want per-client rate limits on the public API so that one client can't degrade service for others.

## Acceptance criteria
- AC-1: Given a client on the Standard plan, when it exceeds 100 requests per minute, then further requests in that minute get HTTP 429 with a Retry-After header in seconds.
- AC-2: Given a client on the Enterprise plan, then the limit is 1,000 requests per minute.
- AC-3: Every response includes X-RateLimit-Limit, X-RateLimit-Remaining and X-RateLimit-Reset headers.
- AC-4: Given the rate-limit store is unavailable, then requests are allowed (fail open) and an alert is raised.
- AC-5: Limits are counted per API key, using a sliding one-minute window.

## Business rules
- Plan limits are read from the billing service and cached for 5 minutes.
- Internal clients (tagged internal) are exempt.

## Scope
In: public REST API. Out: GraphQL endpoint, per-endpoint limits.

## Dependencies
Redis cluster (existing); billing service plan API.

## NFR
Rate-limit check adds no more than 2 ms at p99.
