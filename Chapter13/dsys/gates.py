"""Evidence gates as contracts. A record enters a claim's history
only if it satisfies the contract of its verdict and level; the
orchestrator turns every refusal into an escalation."""

from .evidence import Level


def admit(e, proposer):
    """(True, "") or (False, the reason for the refusal)."""
    if not e.scope:
        return False, "no scope"
    if e.by == proposer or e.checked_by == proposer:
        return False, "evidence from the claim's own proposer"
    if e.checked_by and e.checked_by == e.by:
        return False, "checked by its own producer"
    if e.verdict == "fails" and "witness" not in e.scope:
        return False, "a refutation needs a witness"
    if e.verdict == "holds" and e.level in (
            Level.VALIDATED, Level.CERTIFIED) and not (
            e.scope.get("all") and "n" in e.scope):
        return False, "a census must cover every object"
    if e.level >= Level.CERTIFIED and not (
            e.artifact and e.checked_by):
        return False, "certified evidence needs a checked artifact"
    if e.level == Level.FORMALLY_VERIFIED and not (
            e.checked_by.startswith(("human:", "template:"))):
        return False, "a formal statement needs human approval"
    return True, ""
