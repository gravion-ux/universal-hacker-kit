---
name: discover
description: Random site discovery lane for bug bounty and responsible disclosure. Rotates niche and region to find fresh custom-built ecommerce and SaaS sites, checks for a formal program, VDP, security.txt or disclosure page first, then runs passive-only recon and ranks leads HIGH/MEDIUM/LOW with exact evidence. Triggers on "find fresh sites", "random site bounty", "discover targets", or when starting a hunting batch with no assigned target.
---

# Discover — Random Site Discovery Lane

Most hunters wait for a program to hand them a target. This lane
finds fresh targets yourself — then applies the same discipline as
every other skill in this kit: scope first, dedupe first, evidence
only, no harm.

## 1. Pick a fresh batch

- Rotate niche and region every batch (florists, cycling, music
  retail, fireplaces, small SaaS with signing/upload surfaces...).
  Rotation is what keeps the pool fresh; one niche picked over by
  everyone is a duplicate factory.
- Custom-built ecommerce and small-to-mid SaaS first. Hosted
  storefronts (platform-priced checkout) are low-yield for logic
  bugs — skip them unless the surface is clearly custom.
- Skip: government sites, tiny hobby shops with no real traffic,
  and anything already in your checked-sites registry. A site is
  checked once; never recheck a domain. Record every domain you
  look at, with date and outcome, before moving on.

## 2. Program check comes first — always

Before any recon beyond the homepage, check for a formal route:

1. `/.well-known/security.txt`
2. A security / responsible-disclosure page
3. A bug bounty program or VDP (platform listing, disclosure page)

- **Program exists:** that program is the route. Read its scope,
  exclusions and reward table, and hunt inside it with `/uhk:hunt`.
  Never report around a program that exists.
- **VDP with no rewards:** note it; it fails the earning model.
  Only continue if you deliberately want the acknowledgement.
- **No program:** this is the direct responsible-disclosure lane.
  Find the real contact (security@, support@, contact page) and
  verify it belongs to the site's own domain. Never guess an
  address.

## 3. Passive recon only, until permission exists

Without a program or written permission, observation is passive:

- Public pages, product pages, add-to-cart forms, public JS.
- Quote exact field names and values from public HTML: a
  client-supplied price/amount field, or a product-id field paired
  with a price, is the classic custom-store logic lead.
- Cookie flags, login-page markup, signing/upload endpoints named
  in public JS and whether they answer an unauthenticated GET.
- Disclosure contact and program status from step 2.

Hard guardrails — never cross these on a site with no program:

- No live probing or tampering, no fuzzing, no uploads.
- No account creation, no login attempts, no credential use.
- No other users' data or orders. No completed orders, no
  payments, no data changes or deletion, no financial loss.
- One gentle request at a time. A passive lead is a lead, not a
  finding — label it that way until it is verified with permission
  or in a local lab.

## 4. Rank the leads

| Rank | Signal |
|---|---|
| HIGH | Client-supplied price/amount field, or product-id + price pairing, in an add-to-cart form; unauthenticated signing/upload endpoint in public JS |
| MEDIUM | Sensitive endpoint reachable without auth (GET), weak cookie flags on session cookies, login prefill of sensitive data |
| LOW | Version banners, missing headers, publishable keys alone — record and move on, never report |

Every lead entry carries: exact product/page URL, exact field
names and values quoted from public HTML, program/VDP status,
disclosure contact, date. No evidence fields, no lead.

## 5. From lead to report

1. `/uhk:dedupe` on the mechanism before investing further.
2. Verify only inside a program's scope, with written permission,
   or in a local lab. Unverified stays a lead.
3. A confirmed finding goes out direct, in this order: the bug,
   the proof with real values, the impact actually demonstrated,
   a concrete fix, and an honest line about what was not done.
   A polite credit/reward ask is the closing line only — no
   amount demanded, the vendor decides.
4. `/uhk:gotchas` and `/uhk:triage` before anything is sent.
   Only READY reports leave.

## Attribution

Method by Priyanshu Kumar Thakur, from a live hunting practice:
protection-first, authorized scope, private disclosure, credit
through verified fixes.
