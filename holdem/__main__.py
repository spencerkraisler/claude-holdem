"""Run the app:  python -m holdem  [--port 8000] [--no-browser]"""
import argparse
import threading
import webbrowser

import uvicorn

from .players.claude_player import available_backend


def main():
    ap = argparse.ArgumentParser(description="Play No-Limit Hold'em against Claude.")
    ap.add_argument('--port', type=int, default=8000)
    ap.add_argument('--no-browser', action='store_true')
    args = ap.parse_args()
    backend = available_backend()
    msg = {'api': 'Anthropic API (ANTHROPIC_API_KEY)', 'cli': 'Claude Code CLI (your Claude login)'}.get(
        backend, 'none found, Claude seats will use the offline strategy bot')
    url = f'http://127.0.0.1:{args.port}'
    print(f'Claude backend: {msg}\nOpen {url}')
    if not args.no_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    uvicorn.run('holdem.server:app', host='127.0.0.1', port=args.port, log_level='warning')


if __name__ == '__main__':
    main()
