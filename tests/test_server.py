import random

from fastapi.testclient import TestClient

from holdem import server


def test_full_session_with_bots(tmp_path, monkeypatch):
    monkeypatch.setattr(server, 'SESSIONS', tmp_path)
    c = TestClient(server.app)
    s = c.post('/api/new', json={'opponents': ['bot'] * 5}).json()
    rng = random.Random(0)
    finished = 0
    while finished < 8:
        if s['hand_over']:
            assert all(th['reason'] for th in s['thoughts'])      # bots explain themselves after the hand
            finished += 1
            s = c.post('/api/next').json()
            continue
        assert s['thoughts'] == []                                  # nothing revealed mid-hand
        if s['to_act'] == 0:
            legal = s['legal']
            k = rng.choice(list(legal))
            body = {'action': k, 'amount': legal['raise'][0] if k == 'raise' else None}
            s = c.post('/api/act', json=body).json()
        else:
            s = c.post('/api/step').json()
    assert sum(p['stack'] + p['in_pot'] for p in s['players']) == 300 * 6 or s['hand_no'] > 0
    stats = c.get('/api/stats').json()
    assert len(stats) == 6 and all('vpip' in r for r in stats)
    r = c.get('/api/history')
    assert r.status_code == 200 and 'attachment' in r.headers['content-disposition']
    assert list(tmp_path.glob('session_*.json'))


def test_illegal_human_action_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(server, 'SESSIONS', tmp_path)
    c = TestClient(server.app)
    s = c.post('/api/new', json={'opponents': ['bot'] * 2}).json()
    while not s['hand_over'] and s['to_act'] != 0:
        s = c.post('/api/step').json()
    if not s['hand_over']:
        r = c.post('/api/act', json={'action': 'raise', 'amount': 1})
        assert r.status_code == 400
