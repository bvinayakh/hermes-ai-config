#!/usr/bin/env python3
"""wake-status — Real-time wake word status display.
Shows when the configured wake word is detected.
Run in a tmux pane: tmux new-session -d -s wake-status 'python3 wake-status.py'

Usage: python3 wake-status.py
Ctrl+C to exit.
"""

import time
import sys
import os
import subprocess

C = {
    'reset': '\033[0m', 'green': '\033[32m', 'yellow': '\033[33m',
    'blue': '\033[34m', 'cyan': '\033[36m', 'white': '\033[37m',
    'dim': '\033[2m', 'red': '\033[31m', 'bold': '\033[1m',
}

state = {'status': 'connecting', 'lastWake': None, 'lastTranscript': None, 'enabled': True}

def clear_line():
    sys.stdout.write('\033[2K\r')

def render():
    now = time.time()
    time_str = f"{int(now - state['lastWake'])}s ago" if state['lastWake'] else 'never'

    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u2554\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557{C['reset']}\n")

    status_color = C['dim']
    status_text = 'Connecting...'
    if not state['enabled']:
        status_color = C['red']
        status_text = 'Disabled'
    elif state['status'] == 'listening':
        status_color = C['green']
        status_text = '\u25cf Listening'
    elif state['status'] == 'detected':
        status_color = C['yellow']
        status_text = '\u25c6 WAKE WORD DETECTED!'
    elif state['status'] == 'recording':
        status_color = C['yellow']
        status_text = '\u25b8 Recording...'
    elif state['status'] == 'transcribing':
        status_color = C['blue']
        status_text = '\u25f7 Transcribing...'

    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u2551{C['reset']} {C['bold']}  WAKE WORD STATUS{C['reset']}\n")
    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u2551{C['reset']}\n")
    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u2551{C['reset']}  Status:  {status_color}{status_text}{C['reset']}\n")

    if state['lastTranscript']:
        truncated = state['lastTranscript'][:30] + '...' if len(state['lastTranscript']) > 30 else state['lastTranscript']
        clear_line()
        sys.stdout.write(f"{C['bold']}{C['cyan']}\u2551{C['reset']}  Phrase:  {C['dim']}{truncated}{C['reset']}\n")

    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u2551{C['reset']}  Last:    {C['white']}{time_str}{C['reset']}\n")
    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u2551{C['reset']}\n")
    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u2551{C['dim']}  Say your wake word + command{C['reset']}\n")
    clear_line()
    sys.stdout.write(f"{C['bold']}{C['cyan']}\u255a\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255d{C['reset']}\n")

render()

log_file = '/home/hermes/.hermes/logs/gateway.log'
line_num = 0

while True:
    try:
        result = subprocess.run(['pgrep', '-f', 'hermes_cli.main'], capture_output=True, text=True)
        if result.returncode == 0 and state['status'] == 'connecting':
            state['status'] = 'listening'
            render()
        elif result.returncode != 0:
            state['status'] = 'connecting'
            render()

        try:
            with open(log_file, 'r') as f:
                f.seek(0, 2)
                if line_num > 0:
                    f.seek(line_num)
                lines = f.readlines()
                if lines:
                    line_num = f.tell()
                    for line in lines:
                        if 'wake.detected' in line or 'WakeWord' in line or 'sherpa' in line.lower():
                            state['status'] = 'detected'
                            state['lastWake'] = time.time()
                            render()
                            time.sleep(1.5)
                            state['status'] = 'recording'
                            render()
        except FileNotFoundError:
            pass

        time.sleep(0.5)

    except KeyboardInterrupt:
        clear_line()
        sys.stdout.write(f"{C['reset']}\n")
        break
