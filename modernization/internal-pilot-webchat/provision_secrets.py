"""Provision pilot secrets without writing them to source or command output."""
import base64, hashlib, json, os, secrets, subprocess
from pathlib import Path

def az(*args):
    p = subprocess.run(['az', *args], shell=os.name == 'nt', capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError('Azure provisioning failed; secret output suppressed')
    return p.stdout

root = Path(os.environ['USERPROFILE']) / '.codex' / 'private' / 'smid-internal-pilot'
root.mkdir(parents=True, exist_ok=True)
access = {f'member{i:02}': secrets.token_urlsafe(24) for i in range(1, 21)}
hashes = {}
for user, password in access.items():
    salt = secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=salt.encode(), n=32768, r=8, p=1, maxmem=67108864).hex()
    hashes[user] = f'scrypt:32768:8:1${salt}${digest}'
(root / 'member-access.json').write_text(json.dumps(access, indent=2))
secret = secrets.token_hex(32)
# REST body file keeps JSON and secrets out of command arguments and logs.
body = root / 'azure-secrets.json'
body.write_text(json.dumps({'properties': {'configuration': {'secrets': [
    {'name': 'session-secret', 'value': secret},
    {'name': 'member-hashes', 'value': json.dumps(hashes)}]}}}))
url = 'https://management.azure.com/subscriptions/a5bc333b-cd24-4c66-95e0-18013949c94f/resourceGroups/rg-smid-compass-dev/providers/Microsoft.App/containerApps/smid-compass-chat-dev?api-version=2025-01-01'
az('rest', '--method', 'patch', '--url', url, '--body', '@' + str(body), '--output', 'none')
body.unlink()
print('Credentials saved outside repository:', root / 'member-access.json')
