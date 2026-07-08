"""Grounding skill: retrieval over an authoritative guideline corpus.

Production: Azure AI Search index over the agent's grounding sources.
Demo: simulated local keyword retrieval over the /corpus documents so grounding is exercised
without provisioning Azure AI Search. Every answer must cite its source document.
"""
