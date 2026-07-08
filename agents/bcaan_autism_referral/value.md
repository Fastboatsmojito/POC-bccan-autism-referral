# Value narrative — BCAAN Autism Referral

> ROI is anchored to the **customer's own baseline** during a POC. The figures below are
> placeholders/illustrative structure, not claims. Fill from customer data.

## The problem (waste in BC autism referrals)
BC autism/neurodevelopmental referrals are highly fragmented and manual:
- **5 health-authority-specific fax forms**; referrer must pick the right one by home community.
- **BCAAN vs CDBC** routing confusion (autism vs complex developmental / FASD).
- **Strict completeness rules** → referrals are **declined** or returned as **"need more info"**
  (missing community-provider letter for age > 5, phone-only consult reports, missing history).
- **Wait times 12–48 months**; every rework loop adds delay.

## Levers this agent pulls
| Pain today (manual) | Agent lever |
|---|---|
| Incomplete packet → decline / "need more info" rework | Completeness check **before** submission |
| Wrong program (BCAAN vs CDBC) or wrong HA form | Program routing + correct-form selection |
| Unnecessary/uncertain referrals added to the queue | eConsult alternative (RACE / dev. peds) |
| Uncoded reason → downstream friction | ICD-10-CA / SNOMED CT-CA reason coding |
| No structure / interoperability | CA:eReC (FHIR R4) `ServiceRequest` output |

## ROI structure (fill from customer baseline during POC)
```
coordinator/provider minutes saved per referral   × annual referral volume
+ reduction in decline / "need-more-info" rework rate (%)  × rework cost
+ referrals avoided via eConsult (%)                        × assessment cost & queue relief
- run cost (Foundry consumption + Azure)
= net value
```
Note: BCAAN is a **public provincial program** — the value is **time saved, rework avoided,
and queue relief**, NOT out-of-network revenue recapture (that lever does not apply here).

## Proof points to capture in POC
- Baseline decline / return-for-info rate vs. after.
- Median coordinator handling time per referral, before/after.
- % of referrals where an eConsult was the more appropriate action.
