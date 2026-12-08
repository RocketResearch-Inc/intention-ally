#!/usr/bin/env python3
"""Install immutable adapter bytes and register local MCP. Starts no audit."""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile

MEMBERS = ['SKILL.md', 'agents/openai.yaml', 'START.sh', 'START.command',
           'scripts/intention-ally.pyz', 'scripts/launch.py', 'scripts/install.py',
           'scripts/upgrade-from.json', 'scripts/bootstrap.py', 'scripts/bootstrap-macos.sh']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def physical(path):
    assert not any(p.is_symlink() for p in [path, *path.parents]), 'Installation paths must be physical.'
    return path


def atomic(path, raw):
    physical(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix='.intention-ally-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def adapter_pin(path):
    raw = physical(path).read_bytes()
    with zipfile.ZipFile(path) as archive:
        inventory = json.loads(archive.read('BUILD.json'))['files']
        assert len(archive.namelist()) == len(set(archive.namelist())), 'Adapter members must be unique.'
        assert set(archive.namelist()) == set(inventory) | {'BUILD.json'}, 'Adapter inventory changed.'
        for name, row in inventory.items():
            value = archive.read(name)
            assert len(value) == row['bytes'] and sha(value) == row['sha256'], 'Adapter inventory mismatch.'
    return sha(raw)


def settings_for(harness, home):
    if harness == 'codex':
        return Path(os.environ.get('CODEX_HOME', str(home/'.codex')))/'config.toml'
    return Path(os.environ['CLAUDE_CONFIG_DIR'])/'.claude.json' if os.environ.get('CLAUDE_CONFIG_DIR') else home/'.claude.json'


def registration(harness, settings):
    physical(settings)
    if not settings.exists():
        return None
    raw = settings.read_bytes()
    value = tomllib.loads(raw.decode()) if harness == 'codex' else json.loads(raw)
    return value.get('mcp_servers' if harness == 'codex' else 'mcpServers', {}).get('intention-ally')


def clean_env():
    names = {'HOME', 'PATH', 'LANG', 'LC_ALL', 'LC_CTYPE', 'USER', 'LOGNAME', 'TMPDIR',
             'CODEX_HOME', 'CLAUDE_CONFIG_DIR', 'XDG_CONFIG_HOME', 'XDG_RUNTIME_DIR',
             'HTTPS_PROXY', 'https_proxy', 'ALL_PROXY', 'all_proxy', 'NO_PROXY', 'no_proxy',
             'SSL_CERT_FILE', 'SSL_CERT_DIR', 'PYTHONDONTWRITEBYTECODE'}
    return {**{k: v for k, v in os.environ.items() if k in names}, 'PYTHONDONTWRITEBYTECODE': '1'}


def register(harness, cli, settings, old, command):
    assert registration(harness, settings) == old, 'Harness registration changed during upgrade; review before replacing it.'
    if old and old['args'] == command[1:]:
        return 'already registered'
    if not cli:
        return 'CLI not found; register after installing the harness.'
    args = [str(cli), 'mcp', 'add', 'intention-ally', '--', *command] if harness == 'codex' else [
        str(cli), 'mcp', 'add', '--scope', 'user', '--transport', 'stdio', 'intention-ally', '--', *command]
    # Codex's supported add replaces this one entry. Claude refuses an existing
    # name: update only its already-recognized stdio command/args atomically,
    # retaining every user setting and avoiding a remove/add failure window.
    if old and harness == 'claude':
        before = settings.read_bytes(); value = json.loads(before)
        value['mcpServers']['intention-ally']['command'] = command[0]
        value['mcpServers']['intention-ally']['args'] = command[1:]
        assert settings.read_bytes() == before, 'Harness settings changed during upgrade; repeat after review.'
        atomic(settings, (json.dumps(value, indent=2)+'\n').encode())
    else:
        result = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, env=clean_env(), timeout=30)
        assert result.returncode == 0, 'MCP registration failed; previous adapter bytes remain intact and no review started.'
    actual = registration(harness, settings)
    assert actual and actual.get('command') == command[0] and actual.get('args') == command[1:], 'MCP registration could not be verified.'
    return 'upgraded registration' if old else 'registered'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--harness', choices=['auto', 'codex', 'claude', 'both'], default='auto')
    p.add_argument('--inspect', action='store_true', help='Detect prerequisites without changes')
    p.add_argument('--upgrade', action='store_true', help='Upgrade recognized files; preserve edits and running code')
    p.add_argument('--codex', type=Path); p.add_argument('--claude', type=Path)
    a = p.parse_args(); assert sys.version_info >= (3, 11), 'Python 3.11 or later is required.'
    source = Path(__file__).resolve().parents[1]; home = Path.home().resolve(); results = []
    previous = json.loads((source/'scripts/upgrade-from.json').read_bytes())['releases']
    clis = {h: getattr(a, h) or shutil.which(h) for h in ('codex', 'claude')}
    native = Path('/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex')
    if not clis['codex'] and native.is_file(): clis['codex'] = native
    if not clis['claude'] and (home/'.local/bin/claude').is_file(): clis['claude'] = home/'.local/bin/claude'
    selected = [h for h in ('codex', 'claude') if clis[h]] if a.harness == 'auto' else (['codex', 'claude'] if a.harness == 'both' else [a.harness])
    if a.inspect:
        print(json.dumps({'python': sys.version.split()[0], 'harnesses': {h: bool(clis[h]) for h in clis},
                          'selected': selected, 'changes_made': False, 'provider_calls': 0}, indent=2)); return
    assert selected, 'No supported harness found. Install Codex or Claude Code, or select --harness explicitly.'
    pin = adapter_pin(source/'scripts/intention-ally.pyz')
    payloads = {name: (source/name).read_bytes() for name in MEMBERS}
    # Serialize only the exact selected profiles. No running broker, controller,
    # source, key, account, budget or monitoring state is touched.
    with contextlib.ExitStack() as locks:
        plans = []
        for harness in selected:
            profile = Path(os.environ.get('CODEX_HOME', str(home/'.codex'))) if harness == 'codex' else Path(os.environ.get('CLAUDE_CONFIG_DIR', str(home/'.claude')))
            destination = physical(profile/'skills/intention-ally')
            physical(profile); profile.mkdir(parents=True, exist_ok=True, mode=0o700)
            lock_path = physical(profile/'.intention-ally-install.lock')
            descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            lock = locks.enter_context(os.fdopen(descriptor, 'a+b'))
            os.chmod(lock.name, 0o600); fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            marker = physical(destination/'INSTALL.json')
            owned = json.loads(marker.read_bytes()).get('files', {}) if marker.exists() else {}
            for name, raw in payloads.items():
                target = physical(destination/name)
                if target.exists():
                    before = target.read_bytes(); digest = sha(before)
                    recognized = owned.get(name) == digest or any(r['files'].get(name) == digest for r in previous)
                    assert before == raw or (a.upgrade and recognized), 'Existing skill differs; recognized upgrades need --upgrade. User edits require review.'
            current = physical(destination/'scripts/CURRENT.json')
            if current.exists():
                digest = sha(current.read_bytes())
                assert owned.get('scripts/CURRENT.json') == digest, 'Adapter selection was edited; review before upgrading.'
            immutable = physical(destination/('scripts/adapters/'+pin+'/intention-ally.pyz'))
            if immutable.exists():
                assert immutable.read_bytes() == payloads['scripts/intention-ally.pyz'], 'Immutable adapter version changed.'
            settings = settings_for(harness, home); old = registration(harness, settings)
            command = [str(Path(sys.executable).absolute()), '-B', str(destination/'scripts/launch.py'), 'mcp']
            if old:
                prior_args = old.get('args')
                known_args = [['-B', str(destination/'scripts/intention-ally.pyz'), 'mcp'], command[1:]]
                existing = Path(old.get('command', ''))
                assert prior_args in known_args and existing.is_absolute() and existing.is_file(), 'Existing MCP server differs; review before replacing it.'
                assert prior_args == command[1:] or a.upgrade, 'Legacy MCP registration needs --upgrade.'
                # Preserve a working private/system interpreter and all other
                # user-controlled server fields rather than replacing them.
                command[0] = old['command']
                if harness == 'codex' and prior_args != command[1:]:
                    assert set(old) <= {'command', 'args', 'env'} and not old.get('env'), 'Customized MCP registration needs review.'
            plans.append((harness, destination, settings, old, command, immutable))
        # Preflight all harnesses before replacing any managed file.
        for harness, destination, settings, old, command, immutable in plans:
            for name, raw in payloads.items():
                target = destination/name
                # Never replace a ZIP an old MCP/broker may lazily import.
                if name == 'scripts/intention-ally.pyz' and target.exists(): continue
                if not target.exists() or target.read_bytes() != raw: atomic(target, raw)
            if not immutable.exists(): atomic(immutable, payloads['scripts/intention-ally.pyz'])
            pointer = {'contract': 'compair.agent-adapter-selection.v1', 'sha256': pin,
                       'path': 'adapters/'+pin+'/intention-ally.pyz'}
            atomic(destination/'scripts/CURRENT.json', (json.dumps(pointer, sort_keys=True)+'\n').encode())
            names = [*MEMBERS, 'scripts/CURRENT.json', 'scripts/adapters/'+pin+'/intention-ally.pyz']
            receipt = {'contract': 'compair.agent-skill-install.v2', 'adapter_sha256': pin,
                       'files': {name: sha((destination/name).read_bytes()) for name in names},
                       'legacy_adapter_preserved': True, 'old_versions_retained': True}
            atomic(destination/'INSTALL.json', (json.dumps(receipt, sort_keys=True)+'\n').encode())
            status = register(harness, clis[harness], settings, old, command)
            results.append({'harness': harness, 'skill_installed': True, 'mcp': status,
                            'adapter_sha256': pin, 'launcher': str(destination/'scripts/launch.py'),
                            'running_brokers_unchanged': True, 'harness_reload_may_be_required': True, 'provider_calls': 0})
    print(json.dumps({'results': results, 'next': 'Reload the harness to discover new tools. Existing work continues on its retained adapter.',
                      'monitoring_started': False}, indent=2))


if __name__ == '__main__': main()
