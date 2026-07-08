# Synthetic demo data — BCAAN Autism Referral

**SIMULATED. No real PHI.** These referral scenarios drive the seller demo golden paths and
the eval suite. Each file is a single referral "intake" as the agent would receive it.

| Scenario file | Illustrates |
|---|---|
| `happy_path` | Complete BCAAN referral, correct HA/form → proceed |
| `missing_community_letter` | Child > 5 with no community-provider letter → completeness gap caught |
| `missing_consult_report` | Consult report not based on direct interaction → gap caught |
| `wrong_program_cdbc` | FASD/complex picture → routed to CDBC (not BCAAN) |
| `econsult_instead` | Advice-seeking / uncertain query → eConsult recommended to avoid referral |

## Field reference
- `patient_id`, `patient_age`, `bc_resident`, `health_authority`
- `referrer_role` (physician | pediatrician | child_psychiatrist | nurse_practitioner)
- `primary_autism_query`, `fasd_concern`, `multiple_functional_domains`
- `form_completed`, `consult_report_direct_interaction`, `developmental_history_included`,
  `community_provider_letter`, `hearing_vision_done`
- `acute_mental_health_risk`
- `question_type` (diagnostic_referral | advice), `reason_text`, `clinical_note`

Production replaces these with Synthea FHIR bundles conformed to CA Core / CA:eReC.
