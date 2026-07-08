"""De-identification & consent enforcement skill.

Enforces PHI-safe handling: redact/pseudonymize identifiers and check consent before any
PHI is used by an agent. Demo uses deterministic pseudonymization; production integrates the
provincial consent directives and (optionally) Azure Health Data Services de-identification.
"""
