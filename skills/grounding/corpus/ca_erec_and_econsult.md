# CA:eReC (eReferral/eConsult) and the eConsult alternative

Sources: Canada Health Infoway — pan-Canadian eReferral/eConsult Interoperability
Specification (CA:eReC), FHIR R4; RACE (Rapid Access to Consultative Expertise, BC);
Pathways BC. Retrieved 2026-07. Track CA:eReC v1.2.0-DFT (balloted) / v1.3.0 pre-ballot.

## Data model (FHIR R4)
- The referral request is represented as a FHIR `ServiceRequest`.
- Referral lifecycle/tracking uses a `Task`.
- Supporting documents attach as `DocumentReference`; reasons as `Condition`/coded reasons.
- eReferral (provider -> service/specialist) and eConsult (provider -> provider advice) share
  the CA:eReC building blocks; jurisdictions adapt them to local models (e.g., BC DRO).

## eConsult as an alternative to a full referral
- An eConsult is an asynchronous provider-to-provider advice request (e.g., GP ->
  developmental pediatrician). It can resolve a question WITHOUT a full BCAAN referral, or
  strengthen/clarify a referral before submission.
- In BC, RACE provides rapid specialist advice; Pathways BC lists specialist services,
  wait times, and referral requirements.
- Decision heuristic: if the clinical question is advice-seeking or the autism query is
  uncertain/incomplete, offer an eConsult first; if criteria are clearly met and documentation
  is complete, proceed with the eReferral to BCAAN (or CDBC).
