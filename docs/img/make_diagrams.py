"""Generate the SVG diagrams used in docs/STRATEGY.md.

    python docs/img/make_diagrams.py

Every diagram sits on a felt-green panel so it reads well in GitHub light and dark mode.
"""
import math
from pathlib import Path

OUT = Path(__file__).parent
FELT, FELT_DARK, RAIL = '#1f6b47', '#174f35', '#5a3d26'
INK, MUTED, GOLD, RED_SUIT, BLACK_SUIT = '#f4f1e8', '#bcd3c4', '#f2c95c', '#c8302b', '#1b1b1b'
FONT = "font-family='Helvetica Neue, Helvetica, Arial, sans-serif'"
SUITS = {'s': '♠', 'h': '♥', 'd': '♦', 'c': '♣'}


def card(x, y, code=None, w=56, h=78, dim=False, cross=False):
    """One playing card at (x, y). code like 'As', 'Td'; None = face down; '' = empty slot."""
    if code == '':
        return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='7' fill='none' "
                f"stroke='{MUTED}' stroke-opacity='.55' stroke-dasharray='5 4' stroke-width='1.5'/>")
    if code is None:
        return (f"<g><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='7' fill='#8e2f2a' stroke='#f4e9d8' "
                f"stroke-width='2.5'/><rect x='{x + 6}' y='{y + 6}' width='{w - 12}' height='{h - 12}' rx='4' "
                f"fill='none' stroke='#f4e9d8' stroke-opacity='.5'/></g>")
    rank, suit = code[0], code[1]
    rank = '10' if rank == 'T' else rank
    color = RED_SUIT if suit in 'hd' else BLACK_SUIT
    op = " opacity='.38'" if dim else ''
    s = (f"<g{op}><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='7' fill='#fdfcf7' stroke='#00000033'/>"
         f"<text x='{x + 7}' y='{y + 21}' {FONT} font-size='18' font-weight='700' fill='{color}'>{rank}</text>"
         f"<text x='{x + w / 2}' y='{y + h - 14}' {FONT} font-size='30' text-anchor='middle' fill='{color}'>"
         f"{SUITS[suit]}</text></g>")
    if cross:
        s += (f"<line x1='{x - 3}' y1='{y - 3}' x2='{x + w + 3}' y2='{y + h + 3}' stroke='{RED_SUIT}' stroke-width='4'/>"
              f"<line x1='{x + w + 3}' y1='{y - 3}' x2='{x - 3}' y2='{y + h + 3}' stroke='{RED_SUIT}' stroke-width='4'/>")
    return s


def cards(x, y, codes, gap=8, **kw):
    w = kw.get('w', 56)
    return ''.join(card(x + i * (w + gap), y, c, **kw) for i, c in enumerate(codes))


def text(x, y, s, size=15, color=INK, anchor='start', weight='400', italic=False):
    st = " font-style='italic'" if italic else ''
    return (f"<text x='{x}' y='{y}' {FONT} font-size='{size}' fill='{color}' text-anchor='{anchor}' "
            f"font-weight='{weight}'{st}>{s}</text>")


def panel(w, h, body, title=None):
    t = text(24, 34, title, 19, INK, weight='700') if title else ''
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>"
            f"<rect x='1' y='1' width='{w - 2}' height='{h - 2}' rx='16' fill='{FELT}' stroke='{FELT_DARK}' "
            f"stroke-width='2'/>{t}{body}</svg>")


def save(name, svg):
    (OUT / name).write_text(svg)
    print('wrote', name)


# ------------------------------------------------------------------ 1. table positions
def positions():
    w, h = 720, 430
    cx, cy, rx, ry = 360, 225, 250, 135
    body = (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx + 16}' ry='{ry + 16}' fill='{RAIL}'/>"
            f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{FELT_DARK}'/>")
    # seats clockwise from bottom: BTN at bottom right
    seats = [('BTN', 'Button', 'acts 4th · LAST after flop', 60),
             ('SB', 'Small blind', 'posts $1 · acts 5th', 120),
             ('BB', 'Big blind', 'posts $3 · acts 6th', 180),
             ('UTG', 'Under the gun', 'acts 1st preflop', 240),
             ('HJ', 'Hijack', 'acts 2nd', 300),
             ('CO', 'Cutoff', 'acts 3rd', 0)]
    for label, name, note, ang in seats:
        a = math.radians(ang + 90)
        x, y = cx + (rx + 2) * math.cos(a), cy + (ry + 2) * math.sin(a)
        late = label in ('CO', 'BTN')
        fill = GOLD if late else '#0f2a1d'
        tc = '#1b1b1b' if late else INK
        body += (f"<rect x='{x - 82}' y='{y - 26}' width='164' height='52' rx='10' fill='{fill}' "
                 f"stroke='{INK}' stroke-opacity='.6'/>"
                 + text(x, y - 5, f'{label} · {name}', 13, tc, 'middle', '700')
                 + text(x, y + 14, note, 11, tc, 'middle'))
    a_btn = math.radians(60 + 90)            # dealer chip sits just above the button seat
    bx, by = cx + (rx + 2) * math.cos(a_btn), cy + (ry + 2) * math.sin(a_btn) - 46
    body += (f"<circle cx='{bx}' cy='{by}' r='15' fill='{INK}' stroke='#888'/>"
             + text(bx, by + 5, 'D', 15, '#1b1b1b', 'middle', '700'))
    body += text(cx, cy - 10, 'Preflop order: UTG → HJ → CO → BTN → SB → BB', 15, INK, 'middle', '700')
    body += text(cx, cy + 14, 'After the flop: SB first … BTN last', 14, MUTED, 'middle')
    body += text(cx, cy + 36, 'Gold seats = late position (act after most players)', 12, GOLD, 'middle')
    save('positions.svg', panel(w, h, body))


# ------------------------------------------------------------------ 2. streets
def streets():
    w, h = 900, 250
    board = ['Qh', '9s', '4d', 'Jc', '2h']
    stages = [('Preflop', 0, 'no shared cards yet'), ('Flop', 3, '3 cards at once'),
              ('Turn', 4, '4th card'), ('River', 5, '5th and last card')]
    body = text(24, 34, 'A hand has four betting rounds ("streets")', 19, INK, weight='700')
    body += text(24, 64, 'Your hole cards (private):', 14, MUTED) + cards(210, 44, ['As', 'Kh'], w=40, h=56, gap=6)
    for i, (name, n, note) in enumerate(stages):
        x = 24 + i * 218
        body += text(x, 132, name, 17, GOLD, weight='700') + text(x + 70, 132, note, 12, MUTED)
        for j in range(5):
            body += card(x + j * 41, 146, board[j] if j < n else '', w=37, h=52)
        if i < 3:
            body += text(x + 207, 178, '→', 22, MUTED, 'middle')
    body += text(24, 232, 'Best 5-card hand from your 2 cards + the 5 on the board wins at showdown.', 14, INK)
    save('streets.svg', panel(w, h, body))


# ------------------------------------------------------------------ 3. hand notation
def notation():
    w, h = 900, 400
    body = ''
    ex = [('AKs', 'suited: same suit', ['As', 'Ks']), ('AKo', 'offsuit: different suits', ['As', 'Kh']),
          ('77', 'pocket pair', ['7c', '7d']), ('QQ+', '= QQ, KK and AA', ['Qs', 'Qh'])]
    body += text(24, 34, 'Hand notation', 19, INK, weight='700')
    for i, (code, note, cs) in enumerate(ex):
        x = 30 + i * 215
        body += cards(x, 52, cs) + text(x, 160, code, 22, GOLD, weight='700') + text(x, 180, note, 13, MUTED)
    body += f"<line x1='24' y1='204' x2='{w - 24}' y2='204' stroke='{MUTED}' stroke-opacity='.4'/>"
    body += text(24, 232, 'Pairs with the board  (board K♠ 9♦ 4♣)', 16, INK, weight='700')
    body += cards(560, 214, ['Ks', '9d', '4c'], w=46, h=64, gap=6)
    pairs = [('Top pair', ['Kh', 'Jc'], 'pairs the highest board card'),
             ('Second pair', ['9c', '8c'], 'pairs the middle card'),
             ('Bottom pair', ['4h', '5h'], 'pairs the lowest card')]
    for i, (name, cs, note) in enumerate(pairs):
        x = 30 + i * 290
        body += cards(x, 296, cs, w=46, h=64, gap=6) + text(x + 112, 322, name, 16, GOLD, weight='700')
        body += text(x + 112, 342, note, 12, MUTED)
    save('notation.svg', panel(w, h, body))


# ------------------------------------------------------------------ 4. raise ladder
def raise_ladder():
    w, h = 820, 300
    steps = [('Big blind', '1st bet', 3), ('Open', '2nd bet', 8), ('3-bet', 're-raise', 26),
             ('4-bet', 're-re-raise', 66), ('5-bet', 'usually all-in', 300)]
    body = text(24, 34, 'Counting raises before the flop  ($1/$3, $300 stacks)', 19, INK, weight='700')
    base, top = 250, 70
    for i, (name, note, amt) in enumerate(steps):
        x = 40 + i * 155
        bh = max(6, (base - top) * math.log(amt) / math.log(300))
        body += (f"<rect x='{x}' y='{base - bh}' width='110' height='{bh}' rx='6' fill='{GOLD if i else MUTED}' "
                 f"fill-opacity='{0.45 + 0.11 * i}'/>")
        body += text(x + 55, base - bh - 10, f'${amt}', 17, INK, 'middle', '700')
        body += text(x + 55, base + 22, name, 15, INK, 'middle', '700') + text(x + 55, base + 40, note, 12, MUTED, 'middle')
    body += text(w - 24, 34, 'bar heights on a log scale', 11, MUTED, 'end', italic=True)
    save('raise_ladder.svg', panel(w, h, body))


# ------------------------------------------------------------------ 5. blockers
def blocker():
    w, h = 860, 330
    body = text(24, 34, 'Blocker: holding an ace removes half of the AA hands your opponent could have', 18, INK, weight='700')
    body += text(24, 70, 'You hold', 15, MUTED) + cards(24, 82, ['As', '5s'])
    body += text(24, 192, 'Only 3 aces are', 13, MUTED) + text(24, 210, 'left in the deck.', 13, MUTED)
    aces = ['As', 'Ah', 'Ad', 'Ac']
    combos = [(a, b) for i, a in enumerate(aces) for b in aces[i + 1:]]
    body += text(200, 70, 'All 6 ways to be dealt AA:', 15, MUTED)
    for k, (a, b) in enumerate(combos):
        x, y = 200 + (k % 3) * 210, 82 + (k // 3) * 110
        blocked = 'As' in (a, b)
        body += card(x, y, a, w=48, h=68, dim=blocked) + card(x + 54, y, b, w=48, h=68, dim=blocked)
        if blocked:
            body += (f"<line x1='{x - 4}' y1='{y + 34}' x2='{x + 106}' y2='{y + 34}' stroke='{RED_SUIT}' "
                     f"stroke-width='5'/>" + text(x + 118, y + 40, 'impossible', 13, '#ff9b8f', weight='700'))
        else:
            body += text(x + 118, y + 40, 'possible', 13, INK)
    body += text(200, 312, '6 → 3 combinations of AA (and AK drops from 16 → 12). A 4-bet with an ace gets more folds.', 14, GOLD)
    save('blocker.svg', panel(w, h, body))


# ------------------------------------------------------------------ 6. board textures
def boards():
    w, h = 900, 230
    ex = [('Dry', ['Kc', '7d', '2s'], 'few straights or flushes'),
          ('Ace-high', ['Ad', '8c', '3s'], "favours the preflop raiser"),
          ('Connected', ['8h', '9c', 'Td'], 'many straights possible'),
          ('Monotone', ['9s', '6s', '2s'], 'three cards of one suit')]
    body = text(24, 34, 'Flop textures', 19, INK, weight='700')
    for i, (name, cs, note) in enumerate(ex):
        x = 24 + i * 218
        body += cards(x, 52, cs, w=56, h=78, gap=6) + text(x, 160, name, 17, GOLD, weight='700')
        body += text(x, 180, note, 12, MUTED)
    body += text(24, 214, 'Small c-bets work best on the first two; check more on the last two.', 14, INK)
    save('boards.svg', panel(w, h, body))


# ------------------------------------------------------------------ 7. domination
def domination():
    w, h = 820, 230
    body = text(24, 34, 'Dominated: AQ against AK shares the ace but has the worse second card', 18, INK, weight='700')
    body += cards(40, 60, ['As', 'Kd']) + text(40, 168, 'AK', 20, GOLD, weight='700') + text(40, 188, 'wins about 74%', 14, INK)
    body += text(205, 106, 'vs', 22, MUTED, 'middle')
    body += cards(250, 60, ['Ah', 'Qc']) + text(250, 168, 'AQ', 20, GOLD, weight='700') + text(250, 188, 'wins about 26%', 14, INK)
    bx, bw = 450, 330
    body += (f"<rect x='{bx}' y='92' width='{bw * 0.74}' height='34' rx='5' fill='{GOLD}'/>"
             f"<rect x='{bx + bw * 0.74}' y='92' width='{bw * 0.26}' height='34' rx='5' fill='{MUTED}'/>"
             + text(bx + 8, 115, 'AK 74%', 15, '#1b1b1b', weight='700')
             + text(bx + bw - 8, 115, '26%', 15, '#1b1b1b', 'end', weight='700'))
    body += text(bx, 154, 'Session 2, hand 39: AQ called a 5-bet shove', 13, MUTED)
    body += text(bx, 172, 'from AK and lost a $560 pot.', 13, MUTED)
    save('domination.svg', panel(w, h, body))


# ------------------------------------------------------------------ 8. the bot's big loss
def bot_hand():
    w, h = 860, 300
    body = text(24, 34, 'Why bot v1 lost $202: judging a hand against random cards', 18, INK, weight='700')
    body += text(24, 66, 'Board', 14, MUTED) + cards(24, 76, ['As', 'Ac', 'Ah', '6s', '4c'], w=50, h=70, gap=6)
    body += text(340, 66, 'Bot v1', 14, MUTED) + cards(340, 76, ['7s', '7c'], w=50, h=70, gap=6)
    body += text(460, 104, 'aces full of sevens', 14, INK) + text(460, 124, 'shoved the river', 13, MUTED)
    body += text(620, 66, 'Opponent', 14, MUTED) + cards(620, 76, ['Th', 'Ts'], w=50, h=70, gap=6)
    body += text(740, 104, 'aces full', 14, INK) + text(740, 124, 'of tens: wins', 14, GOLD, weight='700')
    bars = [('Equity v1 thought it had (vs random hands)', 0.85), ('Equity vs the hands that stayed in (v2)', 0.27)]
    for i, (lab, v) in enumerate(bars):
        y = 190 + i * 46
        body += text(24, y + 20, lab, 13, INK)
        body += (f"<rect x='370' y='{y}' width='440' height='28' rx='5' fill='{FELT_DARK}'/>"
                 f"<rect x='370' y='{y}' width='{440 * v}' height='28' rx='5' fill='{GOLD if i else RED_SUIT}'/>"
                 + text(380 + 440 * v, y + 20, f'{v:.0%}', 15, INK, weight='700'))
    save('bot_hand.svg', panel(w, h, body))


# ------------------------------------------------------------------ 9. hand rankings
def rankings():
    w, h = 520, 720
    rows = [('Straight flush', ['9h', '8h', '7h', '6h', '5h'], 'five in a row, one suit'),
            ('Four of a kind', ['Qs', 'Qh', 'Qd', 'Qc', '3s'], 'four cards of one rank'),
            ('Full house', ['Ks', 'Kh', 'Kd', '7c', '7s'], 'three of a kind plus a pair'),
            ('Flush', ['Ad', 'Jd', '8d', '5d', '2d'], 'five of one suit'),
            ('Straight', ['Tc', '9d', '8s', '7h', '6c'], 'five in a row, mixed suits'),
            ('Three of a kind', ['8s', '8h', '8d', 'Kc', '2s'], 'three cards of one rank'),
            ('Two pair', ['Js', 'Jd', '4c', '4h', 'As'], 'two different pairs'),
            ('One pair', ['Ah', 'Ac', 'Kd', '9s', '5c'], 'two cards of one rank'),
            ('High card', ['Ks', 'Jh', '8c', '5d', '2s'], 'none of the above')]
    body = text(24, 34, 'Hand rankings, best to worst', 19, INK, weight='700')
    for i, (name, cs, note) in enumerate(rows):
        y = 52 + i * 73
        body += text(24, y + 30, f'{i + 1}.', 16, MUTED)
        body += cards(56, y, cs, w=42, h=60, gap=5)
        body += text(320, y + 26, name, 17, GOLD, weight='700') + text(320, y + 46, note, 13, MUTED)
    save('rankings.svg', panel(w, h, body))


# ------------------------------------------------------------------ 10. player types
def player_types():
    w, h = 820, 520
    body = text(24, 34, 'Four kinds of opponent, and how to beat each', 19, INK, weight='700')
    x0, y0, cw, ch = 150, 80, 320, 190
    quads = [
        (0, 0, 'Nit', 'tight + passive', 'Plays few hands, rarely bets.', 'Steal his blinds. Fold when he bets big.'),
        (1, 0, 'TAG', 'tight + aggressive', 'Few hands, played hard.', 'Respect his raises. Avoid marginal fights.'),
        (0, 1, 'Calling station', 'loose + passive', 'Plays many hands, calls everything.', 'Never bluff. Value-bet thinner and bigger.'),
        (1, 1, 'Maniac', 'loose + aggressive', 'Plays many hands, bets and raises a lot.', 'Call down lighter. Let him bluff. Trap.'),
    ]
    for cx, cy, name, kind, desc, beat in quads:
        x, y = x0 + cx * (cw + 10), y0 + cy * (ch + 10)
        body += f"<rect x='{x}' y='{y}' width='{cw}' height='{ch}' rx='12' fill='{FELT_DARK}' stroke='{MUTED}' stroke-opacity='.35'/>"
        body += text(x + 16, y + 34, name, 20, GOLD, weight='700') + text(x + 16, y + 56, kind, 13, MUTED)
        body += text(x + 16, y + 92, desc, 14, INK)
        body += text(x + 16, y + 132, 'How to beat:', 13, MUTED) + text(x + 16, y + 154, beat, 14, INK, weight='700')
    body += text(x0 - 16, y0 + ch / 2 + 5, 'TIGHT', 14, MUTED, 'end', weight='700')
    body += text(x0 - 16, y0 + ch / 2 + 23, 'few hands', 12, MUTED, 'end')
    body += text(x0 - 16, y0 + ch * 1.5 + 15, 'LOOSE', 14, MUTED, 'end', weight='700')
    body += text(x0 - 16, y0 + ch * 1.5 + 33, 'many hands', 12, MUTED, 'end')
    body += text(x0 + cw / 2, y0 - 12, 'PASSIVE  (calls, checks)', 13, MUTED, 'middle', weight='700')
    body += text(x0 + cw * 1.5 + 10, y0 - 12, 'AGGRESSIVE  (bets, raises)', 13, MUTED, 'middle', weight='700')
    save('player_types.svg', panel(w, h, body))


# ------------------------------------------------------------------ 11-13. hand charts
import sys as _sys
_sys.path.insert(0, str(OUT.parents[1]))
from holdem.players.strategy_bot import _expand  # noqa: E402

GRID = 'AKQJT98765432'
CHART_RANGES = {
    'open': [  # earliest seat that opens each hand (6-max, 100bb). Later seats open everything above too.
        ('UTG', '#e8b93c', '55+, A3s+, K8s+, Q9s+, J9s+, T9s, ATo+, KJo+, QJo'),
        ('HJ',  '#d68a3a', '44+, A2s+, K6s+, Q8s+, J8s+, T8s+, 98s, 87s, A9o+, KTo+'),
        ('CO',  '#5fb894', '22+, K3s+, Q6s+, J7s+, T7s+, 97s+, 86s+, 76s, 65s, A7o+, A5o, QTo+, JTo'),
        ('BTN', '#4a8fc7', 'K2s+, Q2s+, J4s+, T6s+, 96s+, 85s+, 75s+, 64s+, 54s, 43s, A2o+, K7o+, Q8o+, J8o+, T8o+, 98o, 87o'),
    ],
    'bb': [  # big blind vs a button open of about 2.5-2.7bb
        ('3-bet for value', '#d9534f', 'TT+, AQs+, AKo, AQo'),
        ('3-bet as a bluff', '#9b7be0', 'A5s, A4s, A3s, K5s, K4s, 65s, 54s'),
        ('Call', '#5fb894', '22+, A2s+, K2s+, Q6s+, J7s+, T7s+, 97s+, 86s+, 75s+, 64s+, 54s, '
                             'A2o+, K9o+, Q9o+, J9o+, T9o'),
    ],
    'vs3bet': [  # cutoff opened, button 3-bet in position
        ('4-bet for value', '#d9534f', 'QQ+, AKs, AKo'),
        ('4-bet as a bluff', '#9b7be0', 'A5s, A4s'),
        ('Call', '#5fb894', '77+, AJs+, ATs, KQs, KJs, QJs, JTs, T9s, AQo'),
    ],
}


def _combos(code):
    return 6 if len(code) == 2 else 4 if code[2] == 's' else 12


def hand_chart(fname, title, layers, subtitle, show_pct=True):
    cell, x0, y0 = 38, 24, 96
    w, h = x0 * 2 + cell * 13 + 230, y0 + cell * 13 + 30
    assigned = {}
    for label, color, spec in layers:
        for code in _expand(spec):
            assigned.setdefault(code, (label, color))
    body = text(24, 34, title, 19, INK, weight='700') + text(24, 58, subtitle, 13, MUTED)
    for i, a in enumerate(GRID):
        for j, b in enumerate(GRID):
            code = a + a if i == j else (a + b + 's' if j > i else b + a + 'o')
            lab = assigned.get(code)
            fill = lab[1] if lab else '#123b28'
            tc = '#14110a' if lab else '#6f8f7d'
            x, y = x0 + j * cell, y0 + i * cell
            body += f"<rect x='{x + 1}' y='{y + 1}' width='{cell - 2}' height='{cell - 2}' rx='4' fill='{fill}'/>"
            body += text(x + cell / 2, y + cell / 2 + 4, code.replace('T', 'T'), 11, tc, 'middle', '700' if lab else '400')
    lx = x0 + cell * 13 + 24
    total = 0
    for k, (label, color, spec) in enumerate(layers):
        n = sum(_combos(c) for c, v in assigned.items() if v[0] == label)
        total += n
        y = y0 + 8 + k * 54
        body += f"<rect x='{lx}' y='{y}' width='22' height='22' rx='4' fill='{color}'/>"
        body += text(lx + 32, y + 12, label, 14, INK, weight='700')
        if show_pct:
            body += text(lx + 32, y + 30, f'{n / 1326:.0%} of hands', 12, MUTED)
    return assigned, w, h, body


def charts():
    # opening chart: cumulative by seat
    layers = CHART_RANGES['open']
    assigned, w, h, body = hand_chart('chart_open.svg', 'Which hands to open, by seat',
                                      layers, 'Colour = earliest seat to raise it first in. Later seats open everything up to their colour.',
                                      show_pct=False)
    lx = 24 + 38 * 13 + 24
    cum = 0
    for k, (label, color, spec) in enumerate(layers):
        cum += sum(_combos(c) for c, v in assigned.items() if v[0] == label)
        body += text(lx + 32, 96 + 8 + k * 54 + 30, f'opens {cum / 1326:.0%} of hands', 12, MUTED)
    body = body.replace('% of hands', '% of hands', 1)
    body += text(lx, 96 + 8 + 4 * 54 + 10, 'Small blind: about the', 12, MUTED) + text(lx, 96 + 8 + 4 * 54 + 26, 'button range, a bit tighter.', 12, MUTED)
    save('chart_open.svg', panel(w, h, body))
    _, w, h, body = hand_chart('chart_bb.svg', 'Big blind against a button raise', CHART_RANGES['bb'],
                               'Defend about 40% of hands. Dark squares fold.')
    save('chart_bb.svg', panel(w, h, body))
    _, w, h, body = hand_chart('chart_vs3bet.svg', 'You opened from the cutoff; the button 3-bets',
                               CHART_RANGES['vs3bet'], 'Facing a re-raise in position. Dark squares fold.')
    save('chart_vs3bet.svg', panel(w, h, body))


if __name__ == '__main__':
    for f in (positions, streets, notation, raise_ladder, blocker, boards, domination, bot_hand, rankings, player_types, charts):
        f()
