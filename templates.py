# templates.py

INVITE_SUBJECT = ""  # LinkedIn connection invites don't have subjects, just messages.

INVITE_BODY = """
Hi {first_name},

I came across your film criticism work and would love to connect here on LinkedIn.

Best,
{my_first_name}
""".strip()

FOLLOWUP_BODY = """
Hi {first_name},

Thanks so much for connecting!  I'm exploring new collaborations for the Plots audience-driven screening series, and I'd love to schedule a brief 10-minute call.

Does next week work for you?

Cheers,
{signature}
""".strip() 