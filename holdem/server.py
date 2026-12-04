"""FastAPI server: you sit in seat 0 and the other seats are AI players."""
import json
import os
import threading
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from .engine import Table, IllegalAction
from .players.base import clamp_action, fallback_action
from .stats import compute as compute_stats
from .players.claude_player import ClaudePlayer, available_backend, DEFAULT_MODEL
from .players.strategy_bot import StrategyBot

STATIC = Path(__file__).parent / 'static'
SESSIONS = Path(os.environ.get('HOLDEM_SESSIONS', Path.cwd() / 'sessions'))

app = FastAPI(title='Claude Hold\'em')
lock = threading.Lock()
game = {}


class NewGame(BaseModel):
    name: str = 'You'
    opponents: list[str] = ['claude'] * 5      # each 'claude' or 'bot'
    stack: int = 300
    sb: int = 1
    bb: int = 3
    model: str = DEFAULT_MODEL


class Action(BaseModel):
    action: str
    amount: int | None = None


def _state():
    if not game:
        return {'started': False, 'backend': available_backend(), 'default_model': DEFAULT_MODEL}
    t = game['table']
    v = t.view(0, log_hands=1)
    v['started'] = True
    v['kinds'] = ['human'] + [p.kind for p in game['players'][1:]]
    v['backend'] = available_backend()
    v['last_error'] = game.get('last_error')
    # AI reasoning is revealed only once the hand is over
    v['thoughts'] = game['thoughts'].get(t.hand_no, []) if t.hand_over else []
    return v


def _session_data():
    t = game['table']
    return {'names': t.names, 'kinds': ['human'] + [p.kind for p in game['players'][1:]],
            'stack': t.start_stack, 'sb': t.sb, 'bb': t.bb, 'buyins': t.buyins,
            'stacks': t.stacks, 'history': t.history, 'actions': t.actions}


def _save():
    SESSIONS.mkdir(parents=True, exist_ok=True)
    (SESSIONS / f"session_{game['id']}.json").write_text(json.dumps(_session_data(), indent=1))


@app.get('/')
def index():
    return FileResponse(STATIC / 'index.html')


@app.get('/api/state')
def state():
    with lock:
        return _state()


@app.post('/api/new')
def new_game(cfg: NewGame):
    backend = available_backend()
    players, names = [None], [cfg.name]
    for i, kind in enumerate(cfg.opponents[:9]):
        if kind == 'claude' and backend:
            players.append(ClaudePlayer(f'Claude {i + 1}', backend=backend, model=cfg.model))
        else:
            players.append(StrategyBot(f'Bot {i + 1}'))
        names.append(players[-1].name)
    with lock:
        game.clear()
        game.update(table=Table(names, cfg.stack, cfg.sb, cfg.bb), players=players,
                    id=time.strftime('%Y%m%d_%H%M%S'), thoughts={})
        game['table'].start_hand()
        return _state()


@app.post('/api/act')
def act(a: Action):
    with lock:
        if not game:
            raise HTTPException(400, 'No game.')
        try:
            game['table'].act(0, a.action, a.amount)
        except IllegalAction as e:
            raise HTTPException(400, str(e))
        if game['table'].hand_over:
            _save()
        return _state()


@app.post('/api/step')
def step():
    """Let the AI player whose turn it is make one decision."""
    with lock:
        if not game:
            raise HTTPException(400, 'No game.')
        t = game['table']
        if t.hand_over or t.to_act == 0:
            return _state()
        seat = t.to_act
        view = t.view(seat, log_hands=3)
        player = game['players'][seat]
        table_at_start = t
    # think outside the lock so /api/state stays responsive
    try:
        action, amount = player.decide(view)
    except Exception as e:          # never let one bad decision freeze the table
        action, amount = fallback_action(view)
        player.last_error = f'{type(e).__name__}: {e}'
    with lock:
        t = game.get('table')
        if t is not table_at_start or t.hand_over or t.to_act != seat:
            return _state()        # a new game was started, or the hand moved on, while thinking
        action, amount = clamp_action(view, action, amount)
        n_events = len(t.events)
        try:
            t.act(seat, action, amount)
        except IllegalAction:
            t.act(seat, *clamp_action(view, 'check', None))
        game['last_error'] = getattr(player, 'last_error', None)
        reason = getattr(player, 'last_reason', '')
        if reason:
            game['thoughts'].setdefault(t.hand_no, []).append(
                {'name': player.name, 'street': view['street'], 'action': t.events[n_events]['text'],
                 'reason': reason})
        if t.hand_over:
            _save()
        return _state()


@app.post('/api/next')
def next_hand():
    with lock:
        if not game:
            raise HTTPException(400, 'No game.')
        try:
            game['table'].start_hand()
        except IllegalAction as e:
            raise HTTPException(400, str(e))
        return _state()


@app.get('/api/history')
def history():
    with lock:
        if not game:
            raise HTTPException(400, 'No game.')
        return JSONResponse(_session_data(), headers={
            'Content-Disposition': f"attachment; filename=holdem_session_{game['id']}.json"})


@app.get('/api/stats')
def stats():
    with lock:
        if not game or not game['table'].history:
            return []
        return compute_stats(_session_data())
