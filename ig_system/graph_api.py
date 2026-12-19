"""Official Meta Instagram Graph API (v21.0) client with mandatory approval gates."""
import json, statistics, time, urllib.parse, urllib.request
from . import config

BASE = 'https://graph.facebook.com/v21.0'


def _req(path, params=None, method='GET', data=None):
    creds = config.graph_credentials()
    token = creds['access_token']
    if not token:
        raise RuntimeError('IG_ACCESS_TOKEN not set in .env (add IG_ACCESS_TOKEN and IG_USER_ID for live Meta Graph API actions).')
    q = dict(params or {})
    q['access_token'] = token
    url = f'{BASE}/{path.lstrip("/")}?{urllib.parse.urlencode(q)}'
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, data=body, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def publish_reel(video_url, caption, approved=False, share_to_feed=True):
    """Publish a Reel via Meta Graph API. Requires explicit approved=True."""
    if not approved:
        raise PermissionError('Approval gate: Reel publishing requires explicit owner approval (approved=True).')
    creds = config.graph_credentials()
    uid = creds['ig_user_id']
    if not uid:
        raise RuntimeError('IG_USER_ID not set in .env.')

    container = _req(f'{uid}/media', method='POST', data={
        'media_type': 'REELS',
        'video_url': video_url,
        'caption': caption,
        'share_to_feed': 'true' if share_to_feed else 'false',
    })
    cid = container['id']
    for _ in range(30):
        st = _req(cid, params={'fields': 'status_code,status'})
        if st.get('status_code') == 'FINISHED':
            break
        if st.get('status_code') == 'ERROR':
            raise RuntimeError(f'IG media container error: {st}')
        time.sleep(3)
    return _req(f'{uid}/media_publish', method='POST', data={'creation_id': cid})


def fetch_media_and_audit(client_slug, limit=15):
    """Fetch recent IG media + insights and rank by Sends-per-Reach & Outlier Multiple."""
    creds = config.graph_credentials()
    uid = creds['ig_user_id']
    res = _req(f'{uid}/media', params={
        'fields': 'id,caption,media_type,permalink,timestamp,like_count,comments_count',
        'limit': str(limit),
    })
    items = []
    for m in res.get('data', []):
        ins = {}
        try:
            ir = _req(f"{m['id']}/insights", params={'metric': 'reach,plays,saved,shares'})
            for row in ir.get('data', []):
                ins[row['name']] = row['values'][0]['value']
        except Exception:
            pass
        reach = max(1, ins.get('reach', 0))
        shares = ins.get('shares', 0)
        items.append({
            'id': m['id'],
            'permalink': m.get('permalink', ''),
            'media_type': m.get('media_type', ''),
            'timestamp': m.get('timestamp', ''),
            'reach': ins.get('reach', 0),
            'plays': ins.get('plays', 0),
            'saved': ins.get('saved', 0),
            'shares': shares,
            'sends_per_reach': round(shares / reach, 4),
            'likes': m.get('like_count', 0),
            'comments': m.get('comments_count', 0),
            'caption_head': (m.get('caption') or '')[:90],
        })

    med_reach = statistics.median([x['reach'] for x in items]) if items else 1
    for x in items:
        x['outlier_multiple'] = round(x['reach'] / max(1, med_reach), 2)
    items.sort(key=lambda x: x['outlier_multiple'], reverse=True)

    out = config.client_dir(client_slug) / 'analytics.json'
    out.write_text(json.dumps({'median_reach': med_reach, 'posts': items}, ensure_ascii=False, indent=2))
    return items, out


def fetch_comments(media_id, limit=50):
    res = _req(f'{media_id}/comments', params={'fields': 'id,text,username,timestamp', 'limit': str(limit)})
    return res.get('data', [])


def post_comment_reply(comment_id, message, approved=False):
    if not approved:
        raise PermissionError('Approval gate: Posting a reply requires explicit owner approval (approved=True).')
    return _req(f'{comment_id}/replies', method='POST', data={'message': message})
