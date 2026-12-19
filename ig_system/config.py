"""Configuration & path helpers for ig_system."""
import json, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
IG_SKILLS_DIR = ROOT / 'vendor_skills' / 'instagram-agent-skill' / 'skills'
DATA_DIR = ROOT / 'ig_system' / 'data'


def load_env():
    env_path = ROOT / '.env'
    if env_path.exists():
        for ln in env_path.read_text().splitlines():
            ln = ln.split('#', 1)[0].strip()
            if '=' in ln:
                k, v = ln.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip())


def client_dir(client_slug):
    d = DATA_DIR / client_slug
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_client(client_slug):
    cfg_path = ROOT / 'clients' / client_slug / 'client.json'
    if not cfg_path.exists():
        raise FileNotFoundError(f'Client config not found: {cfg_path}')
    return json.loads(cfg_path.read_text())


def graph_credentials():
    load_env()
    return {
        'access_token': os.environ.get('IG_ACCESS_TOKEN', '').strip(),
        'ig_user_id': os.environ.get('IG_USER_ID', '').strip(),
        'media_base_url': os.environ.get('IG_PUBLIC_MEDIA_BASE_URL', '').strip(),
    }
