from holdem.engine import Table
from holdem.players.base import clamp_action
from holdem.players.claude_player import ClaudePlayer, describe_state, parse_reply


def test_parse_reply():
    assert parse_reply('Sure. {"action": "raise", "amount": 12.0, "notes": "x", "reason": "value"}') \
        == ('raise', 12, 'x', 'value')
    assert parse_reply('{"action":"Fold"}') == ('fold', None, '', '')


def test_prompt_hides_other_cards():
    t = Table(['You', 'C1', 'C2'], seed=1)
    t.start_hand()
    seat = t.to_act
    text = describe_state(t.view(seat), '')
    from holdem.cards import pretty
    assert pretty(t.hole[seat]) in text
    for p in range(3):
        if p != seat:
            assert pretty(t.hole[p]) not in text


class FakeClaude(ClaudePlayer):
    def __init__(self, replies):
        super().__init__('Fake', backend='api')
        self.replies = list(replies)

    def _ask(self, system, user):
        return self.replies.pop(0)


def test_retry_then_act():
    t = Table(['You', 'C1', 'C2'], seed=2)
    t.start_hand()
    seat = t.to_act
    p = FakeClaude(['I think I will call.', '{"action": "call", "notes": "seat 0 opens wide"}'])
    action, amount = p.decide(t.view(seat))
    assert action == 'call' and p.notes == 'seat 0 opens wide'


def test_bad_output_falls_back_to_legal_action():
    t = Table(['You', 'C1'], seed=3)
    t.start_hand()
    seat = t.to_act
    p = FakeClaude(['nonsense', 'still nonsense'])
    view = t.view(seat)
    action, amount = clamp_action(view, *p.decide(view))
    t.act(seat, action, amount)          # must not raise


def test_illegal_size_is_clamped():
    t = Table(['You', 'C1'], seed=4)
    t.start_hand()
    view = t.view(t.to_act)
    lo, hi = view['legal']['raise']
    assert clamp_action(view, 'raise', 1) == ('raise', lo)
    assert clamp_action(view, 'raise', 10**6) == ('raise', hi)


def test_brief_goes_into_system_prompt():
    seen = {}

    class Spy(ClaudePlayer):
        def _ask(self, system, user):
            seen['system'] = system
            return '{"action": "fold"}'

    t = Table(['You', 'C1'], seed=5)
    t.start_hand()
    Spy('C', backend='api', brief='Always open to 2.7bb.').decide(t.view(t.to_act))
    assert 'Always open to 2.7bb.' in seen['system']
