---
name: hunt
description: Class-router for the hunting phase. Maps a target surface or suspected vulnerability class to the matching specialist hunting skill in the Claude-BugHunter bundle (elementalsouls/Claude-BugHunter), then wraps it in this kit's discipline — scope check first, dedupe before drafting, evidence-only proof. Triggers on "hunt this", "where do I start on this target", "which class should I test", or when a surface needs a hunting methodology.
---

# Hunt Router

This kit is the discipline layer: dedupe first, evidence only,
scope-bound. For per-class hunting methodology it routes to
[Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter)
by elementalsouls — 85 skills and 681 disclosed-report patterns across
24 core vulnerability classes (code MIT, skill content CC BY 4.0;
install it separately, this kit does not vendor its content).

## Before any hunting

1. **Scope first.** Confirm the asset is in scope for a program you
   are authorized to test, or that you hold written permission.
   No scope, no testing — passive observation and a permission
   request are the only moves.
2. **Read the program rules.** Out-of-scope classes, rate limits,
   test-account rules and disclosure terms override any generic
   methodology.
3. **Dedupe early.** Run `/uhk:dedupe` on the class + asset before
   investing hours; a known issue earns nothing.

## Routing table (surface -> Claude-BugHunter skill)

| Surface / suspected class | Skill |
|---|---|
| Price, coupon, quantity, checkout trust | `hunt-business-logic` |
| Object references, account/order IDs | `hunt-idor` |
| Login, session, password reset | `hunt-auth-bypass`, `hunt-session`, `hunt-forgot-password` |
| Tokens | `hunt-jwt-crypto`, `hunt-oauth`, `hunt-saml` |
| Injection | `hunt-sqli`, `hunt-nosqli`, `hunt-ssti`, `hunt-xxe`, `hunt-ldap` |
| Server-side requests / file access | `hunt-ssrf`, `hunt-lfi`, `hunt-file-upload` |
| Browser-side | `hunt-xss`, `hunt-dom`, `hunt-cors`, `hunt-csrf`, `hunt-clickjacking` |
| APIs | `hunt-graphql`, `hunt-grpc`, `hunt-spa-api`, `hunt-shadow-api`, `hunt-api-misconfig` |
| Race / timing | `hunt-race-condition` |
| Stack-specific | `hunt-laravel`, `hunt-nextjs`, `hunt-nodejs`, `hunt-springboot`, `hunt-aspnet` |
| Cloud / infra | `hunt-cloud-misconfig`, `cloud-iam-deep`, `hunt-k8s`, `hunt-cicd` |
| Recon and triage | `bb-methodology`, `recon-scope-triage`, `web2-recon` |

## While hunting

- One request at a time; never flood a target.
- Minimal proof: the smallest request/response pair that proves
  impact. Never touch other users' data beyond what the proof
  strictly requires, and never complete a real order or payment.
- Record exact requests and responses as you go — the report is
  written from evidence, not memory.
- A lead is not a finding. Label unconfirmed items as leads until
  reproduced with evidence.

## After a candidate verifies

1. `/uhk:dedupe` again on the exact mechanism.
2. `/uhk:gotchas` for the class minimum-proof and N/A traps.
3. `/uhk:write` to draft, `/uhk:triage` before submitting.

## Attribution

Claude-BugHunter is by elementalsouls, dual-licensed MIT (code) and
CC BY 4.0 (skill content). This router references its skill names
only; install the bundle from its own repository.
