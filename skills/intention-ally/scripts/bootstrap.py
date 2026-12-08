#!/usr/bin/env python3
"""Install the published desktop, then its agent connector. Python 3.9+, stdlib only.

Installation never selects a chat, reads a provider key, creates a budget or
starts work. Re-entry verifies observable completion before advancing a stage.
"""
import argparse
import ctypes.util
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import socket
import ssl
import stat
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.error
import urllib.request
import zipfile

MANIFEST_URL = 'https://www.compair.sh/agent-setup.json'
TEAM = 'NSFQHQVAW9'
FLOOR = 2 * 1024**3


class Refused(Exception):
    pass


class DownloadRefused(Refused):
    """Allowlisted local recovery context, never a raw network response."""
    def __init__(self, reason, download, status=None):
        super().__init__(reason)
        self.download = download
        self.http_status = status


def need(value, reason):
    if not value:
        raise Refused(reason)


def sha(p):
    result = hashlib.sha256()
    with Path(p).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            result.update(block)
    return result.hexdigest()


def physical(p):
    p = Path(p).absolute()
    need('..' not in p.parts and not any(q.is_symlink() for q in [p, *p.parents]), 'bootstrap_physical_path_required')
    return p


def private(p):
    p = physical(p)
    missing = []; ancestor = p
    while not ancestor.exists():
        missing.append(ancestor); ancestor = ancestor.parent
    for q in reversed(missing):
        q.mkdir(mode=0o700)
    s = p.stat()
    need(s.st_uid == os.geteuid() and not s.st_mode & 0o077, 'bootstrap_private_directory_required')
    return p


def save(p, value):
    fd, temporary = tempfile.mkstemp(prefix='.bootstrap-', dir=p.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(value, stream, sort_keys=True); stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, p)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def target():
    if sys.platform == 'darwin':
        need(platform.machine() == 'arm64' and int(platform.mac_ver()[0].split('.')[0]) >= 14,
             'bootstrap_requires_apple_silicon_macos14')
        return 'macos-arm64'
    need(sys.platform == 'linux' and platform.machine() == 'x86_64', 'bootstrap_supported_platform_required')
    fields = {}
    for line in Path('/etc/os-release').read_text().splitlines():
        if '=' in line:
            k, v = line.split('=', 1); fields[k] = v.strip('"')
    need(fields.get('ID') == 'ubuntu' and fields.get('VERSION_ID') == '24.04', 'bootstrap_requires_ubuntu_24_04')
    need(os.geteuid() != 0, 'bootstrap_run_as_desktop_user_without_sudo')
    need(all(ctypes.util.find_library(n) for n in ('gtk-4', 'adwaita-1', 'secret-1')),
         'bootstrap_ubuntu_desktop_libraries_required')
    return 'ubuntu-24.04-amd64'


def approved_url(value, *, artifact=False):
    p = urllib.parse.urlsplit(value)
    need(p.scheme == 'https' and p.hostname == ('downloads.compair.sh' if artifact else 'www.compair.sh')
         and p.port is None and p.username is None and p.password is None and not p.query and not p.fragment,
         'bootstrap_release_url_invalid')
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise Refused('bootstrap_unexpected_redirect')


def fetch(url, destination, size=None, pin=None):
    """Use the desktop proxy/CA settings. Never inherit an API credential."""
    approved_url(url, artifact=pin is not None)
    opener = urllib.request.build_opener(NoRedirect())
    request = urllib.request.Request(url, headers={'Accept-Encoding': 'identity', 'User-Agent': 'Intention-Ally-Bootstrap/1'})
    temporary = physical(destination.with_name(destination.name+'.partial'))
    need(not temporary.exists(), 'bootstrap_partial_download_preserved')
    download = {'url': url, 'cache_destination': str(destination),
                'expected_bytes': size, 'expected_sha256': pin}
    try:
        with opener.open(request, timeout=60) as response, temporary.open('xb') as stream:
            temporary.chmod(0o600)
            need(response.status == 200 and response.headers.get('Content-Encoding', 'identity') == 'identity',
                 'bootstrap_download_response_invalid')
            if response.headers.get('Content-Type', '').split(';', 1)[0].strip().lower() == 'text/html':
                raise DownloadRefused('bootstrap_download_html_response', download, response.status)
            count = 0; h = hashlib.sha256(); bound = size if size is not None else 256*1024
            while True:
                block = response.read(min(65536, bound-count+1))
                if not block:
                    break
                count += len(block); need(count <= bound, 'bootstrap_download_size_invalid')
                stream.write(block); h.update(block)
            stream.flush(); os.fsync(stream.fileno())
        need(size is None or count == size, 'bootstrap_download_size_invalid')
        need(pin is None or h.hexdigest() == pin, 'bootstrap_download_hash_invalid')
        os.replace(temporary, destination)
    except urllib.error.HTTPError as error:
        error.close()
        reason = ('access_refused' if error.code in {401, 403} else
                  'not_found' if error.code == 404 else 'rate_limited' if error.code == 429 else
                  'service_unavailable' if 500 <= error.code <= 599 else 'http_refused')
        raise DownloadRefused('bootstrap_download_'+reason, download, error.code) from None
    except urllib.error.URLError as error:
        reason = ('dns_unavailable' if isinstance(error.reason, socket.gaierror) else
                  'tls_unconfirmed' if isinstance(error.reason, ssl.SSLError) else
                  'timed_out' if isinstance(error.reason, TimeoutError) else 'network_unavailable')
        raise DownloadRefused('bootstrap_download_'+reason, download) from None
    except ssl.SSLError:
        raise DownloadRefused('bootstrap_download_tls_unconfirmed', download) from None
    except TimeoutError:
        raise DownloadRefused('bootstrap_download_timed_out', download) from None
    except Exception:
        # Retain the partial for diagnosis; do not turn an interruption into a
        # second request or automatically delete an owner's evidence.
        raise


def failure_result(error):
    reason = str(error) if isinstance(error, Refused) else 'bootstrap_setup_needs_attention'
    next_action = ('Install the Ubuntu desktop libraries libgtk-4-1, libadwaita-1-0 and libsecret-1-0, then resume setup. Administrator permission may be needed.'
                   if reason == 'bootstrap_ubuntu_desktop_libraries_required' else
                   'Preserve setup progress. Resolve the reported prerequisite or OS permission, then resume the same setup.')
    result = {'state': 'setup_needs_attention', 'error': reason, 'next': next_action,
              'monitoring_started': False, 'provider_calls': 0, 'allowance_changed': False}
    if isinstance(error, DownloadRefused):
        result['download'] = error.download
        result['http_status'] = error.http_status
        result['automatic_retry_started'] = False
        if reason in {'bootstrap_download_access_refused', 'bootstrap_download_html_response'}:
            if error.download['expected_sha256'] is not None:
                result['next'] = ('The public download was refused by the delivery service. Open the exact download URL below in a normal browser. '
                    'Keep the downloaded bytes unchanged and save them at cache_destination, then resume this same setup; the published size and SHA-256 '
                    'will be checked before installation. Preserve any .partial file. If the browser is also refused, contact support with this error code.')
            else:
                result['manual_download_page'] = 'https://www.compair.sh/#desktop'
                result['next'] = ('The public setup manifest could not be retrieved. Open manual_download_page in your browser and use its current '
                    'desktop package and published checksum, then resume setup after installation. Do not substitute an unverified manifest. '
                    'Preserve setup progress; no alternate download or installation was started.')
        elif reason == 'bootstrap_download_dns_unavailable':
            result['next'] = 'The download host could not be resolved. Check the desktop DNS/HTTPS proxy connection, then resume the same setup. No alternate download or installation was started.'
        elif reason == 'bootstrap_download_tls_unconfirmed':
            result['next'] = 'The HTTPS certificate could not be verified. Check the desktop proxy and certificate configuration; keep TLS verification enabled. Preserve setup files and resume after the connection is repaired.'
        else:
            result['next'] = 'The download did not complete. Preserve setup progress and any .partial file; inspect that state before resuming. No retry, alternate client or installation was started.'
    return result


def validate_manifest(value, selected):
    need(value.get('contract') == 'compair.public-agent-setup.v1', 'bootstrap_manifest_contract_invalid')
    row = value.get('desktop_installers', {}).get(selected)
    need(isinstance(row, dict) and re.fullmatch('[a-f0-9]{64}', row.get('sha256', ''))
         and re.fullmatch('[a-f0-9]{64}', row.get('runtime_sha256', ''))
         and type(row.get('bytes')) is int and 0 < row['bytes'] <= 220*1024**2,
         'bootstrap_installer_descriptor_invalid')
    approved_url(row['url'], artifact=True)
    need('/sha256/'+row['sha256']+'/' in urllib.parse.urlsplit(row['url']).path, 'bootstrap_installer_url_hash_mismatch')
    return row


def extract(archive, output, selected):
    """Exact archive names, regular files and bounded expansion; no ZIP links."""
    need(not output.exists(), 'bootstrap_extraction_already_exists')
    with zipfile.ZipFile(archive) as z:
        rows = z.infolist(); names = [r.filename for r in rows]
        need(len(names) == len(set(names)) and 0 < len(rows) <= 15000, 'bootstrap_archive_inventory_invalid')
        total = 0
        for r in rows:
            name = r.filename.rstrip('/'); p = PurePosixPath(name); mode = r.external_attr >> 16
            need(name and not p.is_absolute() and str(p) == name and '..' not in p.parts
                 and '\\' not in name and '\x00' not in name, 'bootstrap_archive_path_invalid')
            need(stat.S_IFMT(mode) in (0, stat.S_IFREG, stat.S_IFDIR), 'bootstrap_archive_link_or_special_file')
            need(not r.flag_bits & 1 and r.file_size <= 100*1024**2, 'bootstrap_archive_member_invalid')
            total += r.file_size; need(total <= 600*1024**2, 'bootstrap_archive_expansion_invalid')
        roots = {PurePosixPath(n.rstrip('/')).parts[0] for n in names}
        # macOS ZIPs can include harmless Finder metadata. It is never executed.
        expected = 'Intention Ally.app' if selected == 'macos-arm64' else 'Intention-Ally-Setup'
        need(expected in roots and roots <= {expected, '__MACOSX'}, 'bootstrap_archive_root_invalid')
        if selected == 'macos-arm64' and sys.platform == 'darwin':
            # Restore Apple's stapled-ticket metadata as well as file bytes.
            subprocess.run(['/usr/bin/ditto', '-x', '-k', str(archive), str(output)], check=True,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
            return output/expected
        output.mkdir(mode=0o700)
        for r in rows:
            p = output/r.filename
            if r.is_dir():
                p.mkdir(parents=True, exist_ok=True, mode=0o700); continue
            p.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            with p.open('xb') as stream, z.open(r) as source:
                shutil.copyfileobj(source, stream, 65536)
            p.chmod(0o700 if r.external_attr >> 16 & 0o111 else 0o600)
    return output/expected


def clean_env(home):
    names = {'PATH', 'LANG', 'LC_ALL', 'LC_CTYPE', 'CODEX_HOME', 'CLAUDE_CONFIG_DIR',
        'XDG_DATA_HOME', 'XDG_RUNTIME_DIR', 'XDG_CONFIG_HOME', 'DBUS_SESSION_BUS_ADDRESS',
        'DISPLAY', 'WAYLAND_DISPLAY', 'XAUTHORITY', 'HTTPS_PROXY', 'https_proxy',
        'ALL_PROXY', 'all_proxy', 'NO_PROXY', 'no_proxy', 'SSL_CERT_FILE', 'SSL_CERT_DIR'}
    return {**{k:v for k,v in os.environ.items() if k in names}, 'HOME': str(home),
        'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}


class Bootstrap:
    def __init__(self, package, *, home=None, selected=None, fetcher=fetch, runner=None):
        self.package = physical(package)
        self.home = physical(home or Path.home())
        self.selected = selected or target()
        base = self.home/('Library/Application Support/Compair' if self.selected == 'macos-arm64' else '.local/state/compair')
        self.root = base/'agent-bootstrap-v1'
        self.fetch = fetcher
        self.runner = runner or self.run_child
        self.value = {'contract':'compair.agent-bootstrap.v1', 'target':self.selected, 'steps':{},
            'monitoring_started':False, 'provider_calls':0, 'allowance_changed':False, 'credentials_read':False}

    def run_child(self, args, timeout=900, *, json_result=False):
        # Setup commands receive no API-key environment variables. Raw account
        # output (which may contain a short-lived pairing URL) is never logged.
        try:
            result = subprocess.run([str(a) for a in args], stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, env=clean_env(self.home))
        except subprocess.TimeoutExpired:
            raise Refused('bootstrap_command_completion_unknown') from None
        need(result.returncode == 0, 'bootstrap_command_failed_'+Path(str(args[0])).name.replace('.', '_'))
        need(len(result.stdout) <= 2*1024**2, 'bootstrap_command_output_bound')
        return json.loads(result.stdout) if json_result else None

    def persist(self):
        save(self.root/'PROGRESS.json', self.value)

    def step(self, name, args, timeout=900, **kwargs):
        prior = self.value['steps'].get(name)
        need(prior != 'started', 'bootstrap_prior_'+name+'_completion_unknown')
        if prior == 'complete':
            return None
        self.value['steps'][name] = 'started'; self.persist()
        result = self.runner(args, timeout, **kwargs)
        self.value['steps'][name] = 'complete'; self.persist()
        return result

    def mac_paths(self, app):
        recipe = app/'Contents/Resources/recipe/RECIPE.json'
        value = json.loads(recipe.read_bytes())
        pin = sha(recipe)
        need(value['target'] == self.selected, 'bootstrap_recipe_target_mismatch')
        base = self.home/'Library/Application Support/Compair'
        return value, base/('alpha-a44-'+pin[:12]), base/('setup-'+pin[:12])

    def mac_verify(self, app):
        self.runner(['/usr/bin/codesign', '--verify', '--deep', '--strict', '-R',
            '=anchor apple generic and certificate leaf[subject.OU] = "'+TEAM+'"', app], 60)
        self.runner(['/usr/sbin/spctl', '--assess', '--type', 'execute', app], 60)
        self.runner([app/'Contents/MacOS/CompairSetup', '--check'], 30)

    def installed(self):
        if self.selected == 'macos-arm64':
            candidates = [p for p in (self.home/'Applications/Intention Ally.app', Path('/Applications/Intention Ally.app')) if p.is_dir()]
            need(len(candidates) <= 1, 'bootstrap_choose_existing_app')
            if not candidates:
                return None
            app = physical(candidates[0]); self.mac_verify(app)
            recipe, prefix, prepared = self.mac_paths(app)
            receipt = prefix/'INSTALLATION.json'
            if not receipt.exists():
                return {'app':app, 'prefix':prefix, 'prepared':prepared, 'recipe':recipe, 'ready':False}
            need(json.loads(receipt.read_bytes()).get('runtime_manifest_sha256') == recipe['runtime_sha256'],
                 'bootstrap_existing_runtime_mismatch')
            python = physical(prefix/'runtime/python/bin/python3.14')
            need(python.is_file(), 'bootstrap_existing_runtime_incomplete')
            local = json.loads((app/'Contents/Resources/LOCAL-SETUP.json').read_bytes())
            need(sha(python) == local.get('private_python_sha256'), 'bootstrap_existing_interpreter_changed')
            return {'app':app, 'prefix':prefix, 'prepared':prepared, 'recipe':recipe, 'python':python, 'ready':True}
        prefix = physical(self.home/'.local/share/compair/intention-ally')
        if not prefix.exists():
            return None
        receipt = prefix/'DESKTOP-INSTALLATION.json'
        need(receipt.is_file(), 'bootstrap_existing_installation_incomplete')
        row = json.loads(receipt.read_bytes())
        need(row.get('contract') == 'compair.customer-linux-desktop-install.v1' and row.get('native_readonly_inspection_passed') is True,
             'bootstrap_existing_installation_unrecognized')
        python = physical(prefix/'core/runtime/python/bin/python3.14')
        self.runner([prefix/'bin/intention-ally', '--inspect-installation', prefix], 120)
        return {'prefix':prefix, 'python':python, 'ready':True}

    def execute(self, *, consent=False, inspect=False, harness='auto', connect=True):
        need(harness in {'auto','codex','claude','both'}, 'bootstrap_harness_invalid')
        current = self.installed()
        if inspect:
            return {**self.value, 'state':'installed' if current and current['ready'] else 'installation_required',
                'changes_made':False, 'next':'Run bootstrap with --consent-install to install and resume setup.'}
        need(consent is True, 'bootstrap_install_consent_required')
        private(self.root)
        fd = os.open(self.root/'bootstrap.lock', os.O_CREAT|os.O_WRONLY|os.O_NOFOLLOW, 0o600)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                raise Refused('bootstrap_already_running') from None
            progress = self.root/'PROGRESS.json'
            if progress.exists():
                physical(progress)
                self.value = json.loads(progress.read_bytes())
                need(self.value.get('contract') == 'compair.agent-bootstrap.v1' and self.value.get('target') == self.selected,
                     'bootstrap_progress_identity_changed')
            self.persist()
            if not current or not current['ready']:
                margin = 300*1024**2 if self.selected == 'macos-arm64' else 600*1024**2
                need(shutil.disk_usage(self.root).free >= FLOOR+margin, 'bootstrap_installation_disk_headroom_required')
                if not current:
                    manifest = self.root/'RELEASE.json'
                    if not manifest.exists():
                        self.fetch(MANIFEST_URL, manifest)
                    row = validate_manifest(json.loads(manifest.read_bytes()), self.selected)
                    archive = self.root/(row['sha256']+'.zip')
                    if not archive.exists():
                        self.fetch(row['url'], archive, row['bytes'], row['sha256'])
                    need(sha(archive) == row['sha256'] and archive.stat().st_size == row['bytes'], 'bootstrap_cached_installer_changed')
                    expanded = self.root/('release-'+row['sha256'][:12])
                    source = expanded/('Intention Ally.app' if self.selected == 'macos-arm64' else 'Intention-Ally-Setup')
                    if not expanded.exists():
                        source = extract(archive, expanded, self.selected)
                        self.value['archive_extracted'] = row['sha256']; self.persist()
                    need(self.value.get('archive_extracted') == row['sha256'], 'bootstrap_partial_extraction_preserved')
                    if self.selected == 'macos-arm64':
                        self.mac_verify(source)
                        destination = self.home/'Applications/Intention Ally.app'
                        private(destination.parent)
                        physical(destination); need(not destination.exists(), 'bootstrap_app_destination_exists')
                        # Same filesystem atomic rename; never replace a user's app.
                        os.rename(source, destination)
                        recipe, prefix, prepared = self.mac_paths(destination)
                        need(recipe['runtime_sha256'] == row['runtime_sha256'], 'bootstrap_installer_runtime_mismatch')
                        current = {'app':destination, 'prefix':prefix, 'prepared':prepared, 'recipe':recipe, 'ready':False}
                    else:
                        private(self.home/'.local/share/compair')
                        self.step('install_desktop', ['/bin/sh', source/'START.sh', self.home/'.local/share/compair/intention-ally'])
                        current = self.installed()
                if self.selected == 'macos-arm64' and not current['ready']:
                    private(current['prefix'].parent)
                    prepared = physical(current['prepared'])
                    if (prepared/'ASSEMBLY.json').is_file() and json.loads((prepared/'ASSEMBLY.json').read_bytes()).get('complete') is True:
                        self.value['steps']['download_prerequisites'] = 'complete'; self.persist()
                    else:
                        self.step('download_prerequisites', [current['app']/'Contents/MacOS/CompairSetup', '--download-to', prepared])
                    need(not current['prefix'].exists(), 'bootstrap_incomplete_installation_preserved')
                    self.step('install_desktop', [current['app']/'Contents/MacOS/CompairSetup', '--install-prepared', prepared, current['prefix']])
                    current = self.installed()
                need(current and current['ready'], 'bootstrap_installation_not_confirmed')
            # Installation succeeded even if the process died before its stage
            # receipt. This does not imply a review was admitted or retried.
            self.value['steps']['install_desktop'] = 'complete'; self.persist()
            registration = self.runner([current['python'], '-B', self.package/'scripts/install.py', '--harness', harness, '--upgrade'],
                                       60, json_result=True)
            need(isinstance(registration, dict) and isinstance(registration.get('results'), list)
                 and registration['results'], 'bootstrap_connector_registration_unconfirmed')
            registered = all(r.get('mcp') in {'registered', 'already registered', 'upgraded registration'} for r in registration['results'])
            self.value['steps']['register_connector'] = 'complete'; self.persist()
            if not registered:
                return {**self.value, 'state':'connector_registration_required', 'connector':registration,
                    'next':'The app and skill are installed. Make the selected harness CLI available, then resume setup to register MCP.'}
            if not connect:
                return {**self.value, 'state':'installed', 'connector':registration, 'account_connection_requested':False,
                    'next':'Run bootstrap again to continue account setup, or reload the harness and call setup resume.'}
            # Prefer the installed stable launcher; package extraction may later
            # be removed while a retained broker still needs immutable bytes.
            launchers = [r.get('launcher') for r in registration['results'] if r.get('launcher')]
            adapter = physical(Path(launchers[0])) if launchers else self.package/'scripts/intention-ally.pyz'
            command = [current['python'], '-B', adapter, 'resume']
            if self.selected == 'macos-arm64':
                command += ['--app', current['app']]
            result = self.runner(command, 120, json_result=True)
            self.value['account_stage'] = result.get('stage', 'account_check'); self.persist()
            # Pairing URL is returned to this caller only; never put it in the
            # progress journal, diagnostic file, or credential storage.
            return {**result, 'bootstrap':self.value, 'connector':registration, 'harness_reload_may_be_required':True}
        finally:
            os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--consent-install', action='store_true')
    parser.add_argument('--inspect', action='store_true')
    parser.add_argument('--harness', choices=['auto','codex','claude','both'], default='auto')
    parser.add_argument('--no-connect', action='store_true', help='Finish inactive installation and registration only')
    args = parser.parse_args()
    try:
        result = Bootstrap(Path(__file__).resolve().parents[1]).execute(consent=args.consent_install,
            inspect=args.inspect, harness=args.harness, connect=not args.no_connect)
        print(json.dumps(result, sort_keys=True)); return 0
    except Exception as error:
        print(json.dumps(failure_result(error))); return 2


if __name__ == '__main__':
    raise SystemExit(main())
