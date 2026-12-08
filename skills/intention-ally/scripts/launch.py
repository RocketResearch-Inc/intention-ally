#!/usr/bin/env python3
"""Stable local entrypoint. Exec an immutable adapter; never import mutable ZIPs."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys


def main():
    root = Path(__file__).absolute().parent
    pointer = root/'CURRENT.json'
    for path in [pointer, *pointer.parents]:
        if path.is_symlink(): raise RuntimeError('adapter_launcher_path_must_be_physical')
    value = json.loads(pointer.read_bytes())
    pin = value.get('sha256')
    if value.get('contract') != 'compair.agent-adapter-selection.v1' or not isinstance(pin, str) or not re.fullmatch('[0-9a-f]{64}', pin):
        raise RuntimeError('adapter_selection_invalid')
    relative = 'adapters/'+pin+'/intention-ally.pyz'
    if value.get('path') != relative: raise RuntimeError('adapter_selection_path_invalid')
    adapter = root/relative
    if any(p.is_symlink() for p in [adapter, *adapter.parents]): raise RuntimeError('adapter_launcher_path_must_be_physical')
    if hashlib.sha256(adapter.read_bytes()).hexdigest() != pin: raise RuntimeError('adapter_selected_bytes_changed')
    os.execv(sys.executable, [sys.executable, '-B', str(adapter), *sys.argv[1:]])


if __name__ == '__main__':
    try: main()
    except Exception as error:
        # No configuration/source/credential values belong in an MCP stderr.
        print('Intention Ally launcher needs attention: '+(str(error) if isinstance(error, RuntimeError) else 'adapter_selection_unavailable'), file=sys.stderr)
        raise SystemExit(2)
