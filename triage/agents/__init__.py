from triage.agents import billing, complaint, general, shipping, technical

MODULES = {"billing": billing, "technical": technical, "general": general,
           "complaint": complaint, "shipping": shipping}