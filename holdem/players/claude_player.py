"""An opponent that asks Claude for every decision.

Backends, picked automatically (override with HOLDEM_BACKEND=api|cli):
  api : Anthropic API, if ANTHROPIC_API_KEY is set (pip install anthropic)
  cli : the Claude Code command line (`claude -p ...`), using your existing Claude login
If neither is available, `available_backend()` returns None and the app uses StrategyBot.

Each ClaudePlayer keeps its own short notes on opponents and sees only what
its seat is allowed to see (its own cards, the public log, showdowns).
"""
import json
import os
import re
import shutil
import subprocess
import tempfile

from ..cards import pretty
from .base import Player, fallback_action

DEFAULT_MODEL = os.environ.get('HOLDEM_MODEL', 'claude-opus-5-5')

SYSTEM = """You are an expert No-Limit Texas Hold'em cash-game player at a {n}-handed table, \
${sb}/${bb} blinds. Your only goal is to maximize your own winnings. Decide with poker \
judgment: ranges, position, pot odds, stack depth, and what you have learned about each \
opponent. Opponents may be other AI players or a human.

Reply with ONLY a JSON object, no other text:
{{"action": "fold|check|call|bet|raise|allin", "amount": <total for this street, only for bet/raise>, \
"reason": "<one short sentence on why; shown to the table only after the hand ends>", \
"notes": "<updated private notes on opponents, max 60 words>"}}
"amount" is your TOTAL bet for the current street ("raise to"), not the increment."""


def available_backend():
    forced = os.environ.get('HOLDEM_BACKEND')
    if forced in ('api', 'cli'):
        return forced
    if forced == 'none':
        return None
    if os.environ.get('ANTHROPIC_API_KEY'):
        try:
            import anthropic  # noqa: F401
            return 'api'
        except ImportError:
            pass
    if shutil.which('claude'):
        return 'cli'
    return None


def describe_state(view, notes):
    me = view['players'][view['seat']]
    lines = [f"Hand {view['hand_no']}, street: {view['street']}. You are {me['name']} "
             f"({me['position']}), stack ${me['stack']}.",
             f"Your cards: {pretty(me['cards'])}.  Board: {pretty(view['board'])}.  Pot: ${view['pot']}.",
             'Players:']
    for p in view['players']:
        if p['seat'] == view['seat']:
            continue
        status = 'folded' if p['folded'] else ('all-in' if p['allin'] else f"stack ${p['stack']}")
        lines.append(f"  {p['name']} ({p['position']}): {status}, bet this street ${p['bet']}, "
                     f"session net {'+' if p['net'] >= 0 else '-'}${abs(p['net'])}")
    lines.append('Recent action (this hand and the previous ones):')
    lines += ['  ' + t for t in view['log'][-60:]]
    legal = view['legal']
    opts = []
    if 'check' in legal:
        opts.append('check')
    if 'call' in legal:
        opts += ['fold', f"call ${legal['call']}"]
    if 'raise' in legal:
        lo, hi = legal['raise']
        word = 'bet' if view['current_bet'] == 0 else 'raise'
        opts.append(f'{word} to any total from ${lo} to ${hi} (${hi} = all-in)')
    lines.append('Legal options: ' + '; '.join(opts))
    lines.append(f'Your notes so far: {notes or "(none yet)"}')
    return '\n'.join(lines)


def parse_reply(text):
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        raise ValueError(f'No JSON in reply: {text[:200]}')
    d = json.loads(m.group(0))
    action = str(d.get('action', '')).lower().strip()
    amount = d.get('amount')
    amount = int(round(float(amount))) if amount not in (None, '') else None
    return action, amount, str(d.get('notes', ''))[:500], str(d.get('reason', ''))[:300]


class ClaudePlayer(Player):
    kind = 'claude'

    def __init__(self, name, backend=None, model=DEFAULT_MODEL, timeout=120, brief=''):
        """brief: optional strategy text the player starts from (e.g. docs/STRATEGY.md)."""
        super().__init__(name)
        self.brief = brief
        self.backend = backend or available_backend()
        self.model = model
        self.timeout = timeout
        self.notes = ''
        self.last_reason = ''
        self.last_error = None
        self._client = None

    def _ask(self, system, user):
        if self.backend == 'api':
            if self._client is None:
                import anthropic
                self._client = anthropic.Anthropic()
            msg = self._client.messages.create(
                model=self.model, max_tokens=400, system=system,
                messages=[{'role': 'user', 'content': user}])
            return ''.join(b.text for b in msg.content if getattr(b, 'type', '') == 'text')
        if self.backend == 'cli':
            # No tools, our own system prompt, no saved session, and an empty working folder:
            # the opponent must not be able to read files (saved histories contain hole cards).
            cmd = ['claude', '-p', user, '--system-prompt', system, '--tools', '',
                   '--no-session-persistence', '--output-format', 'json']
            if self.model:
                cmd += ['--model', self.model]
            with tempfile.TemporaryDirectory(prefix='holdem-') as cwd:
                out = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout, cwd=cwd)
            try:
                d = json.loads(out.stdout)
            except json.JSONDecodeError:
                if out.returncode != 0:
                    raise RuntimeError(out.stderr.strip()[:300] or 'claude CLI failed')
                return out.stdout
            if d.get('is_error') or out.returncode != 0:
                raise RuntimeError(f"claude CLI: {d.get('result') or d.get('terminal_reason') or 'error'}"
                                   ' (is `claude` logged in? run `claude` once to sign in)')
            return d.get('result', '')
        raise RuntimeError('No Claude backend available (set ANTHROPIC_API_KEY or install the claude CLI).')

    def decide(self, view):
        system = SYSTEM.format(n=len(view['players']), sb=view['sb'], bb=view['bb'])
        if self.brief:
            system += ('\n\nStarting strategy from earlier sessions. Treat it as a hypothesis and '
                       'deviate when your judgment says to:\n' + self.brief)
        user = describe_state(view, self.notes)
        for attempt in range(2):
            try:
                action, amount, notes, reason = parse_reply(self._ask(system, user))
                if notes:
                    self.notes = notes
                self.last_reason = reason
                self.last_error = None
                return action, amount
            except Exception as e:  # network, parse or timeout problems
                self.last_error = str(e)
                user += f'\n\nYour previous reply could not be used ({e}). Reply with the JSON object only.'
        self.last_reason = '(no usable reply; made the safest legal move)'
        return fallback_action(view)
