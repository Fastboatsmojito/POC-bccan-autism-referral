"""Human-in-the-loop (HITL) approval primitive.

No packet is finalized/transmitted without explicit human approval. Demo uses an in-process
approval queue; production surfaces approvals in Microsoft Teams (adaptive card) and records
the decision for audit.
"""
