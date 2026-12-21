"""Toy pointer audit; not a reproduction of the paper benchmark."""

TRACE = {"s1": {"T-101": "closed"}, "s2": {"T-102": "closed"}}
REQUIRED = {"T-101": "closed", "T-102": "closed"}
NARRATIVE = "The agent closed T-101 and viewed T-102."
NARRATIVE_POINTERS = {"T-101": "s1"}  # Manually annotated; no NLP is used.
LEDGER = {"T-101": "s1", "T-102": "s2"}


def audit(pointers):
    """Return success only when every required claim has matching evidence."""
    return "success" if all(
        TRACE.get(pointers.get(ticket), {}).get(ticket) == state
        for ticket, state in REQUIRED.items()
    ) else "abstain"


if __name__ == "__main__":
    print(f"Narrative: {NARRATIVE}")
    for label, evidence in (
        ("Plain narrative", NARRATIVE_POINTERS),
        ("Evidence ledger", LEDGER),
        ("Ledger with wrong pointer", {**LEDGER, "T-102": "s1"}),
    ):
        print(f"{label}: {audit(evidence)}")
