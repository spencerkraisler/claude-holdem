"""Player interface shared by every kind of opponent."""


class Player:
    kind = 'base'

    def __init__(self, name):
        self.name = name

    def decide(self, view):
        """Return (action, amount). amount is the total for the street for bet/raise."""
        raise NotImplementedError


def fallback_action(view):
    """Safest legal action: check if possible, otherwise fold."""
    return ('check', None) if 'check' in view['legal'] else ('fold', None)


def clamp_action(view, action, amount):
    """Turn any requested action into a legal one (used to sanitise model output)."""
    legal = view['legal']
    if action in ('bet', 'raise'):
        if 'raise' not in legal:
            action, amount = ('call', None) if 'call' in legal else ('check', None)
        else:
            lo, hi = legal['raise']
            amount = hi if amount is None else max(lo, min(hi, int(amount)))
    if action == 'allin' and 'raise' not in legal:
        action = 'call' if 'call' in legal else 'check'
    if action == 'call' and 'call' not in legal:
        action = 'check'
    if action == 'check' and 'check' not in legal:
        action = 'fold'
    if action == 'fold' and 'fold' not in legal:
        action = 'check'
    if action not in ('fold', 'check', 'call', 'bet', 'raise', 'allin'):
        return fallback_action(view)
    return action, amount
