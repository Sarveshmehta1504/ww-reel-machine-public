"""CLI entrypoint for ig_system (invoked directly or via `python3 machine.py ig ...`)."""
import argparse, datetime, json, pathlib, sys
from . import config, graph_api, growth_engine


def main(argv=None):
    p = argparse.ArgumentParser(prog='machine.py ig', description='Instagram Growth, Publishing, Reply & Audit System')
    sub = p.add_subparsers(dest='action', required=True)

    s_st = sub.add_parser('status')
    s_st.add_argument('--client', default='krishna-jewellers')

    s_hk = sub.add_parser('score-hook')
    s_hk.add_argument('--text', nargs='+', required=True)

    s_pl = sub.add_parser('plan')
    s_pl.add_argument('--client', default='krishna-jewellers')

    s_pr = sub.add_parser('prepare-post')
    s_pr.add_argument('--client', default='krishna-jewellers')
    s_pr.add_argument('--video', required=True)
    s_pr.add_argument('--caption', required=True)
    s_pr.add_argument('--approve', action='store_true', help='Publish via Meta Graph API (only with explicit owner approval)')

    s_tr = sub.add_parser('triage-comments')
    s_tr.add_argument('--client', default='krishna-jewellers')
    s_tr.add_argument('--media-id', default='')
    s_tr.add_argument('--sample', action='store_true', help='Run triage on sample comments when IG_ACCESS_TOKEN is not set')

    s_au = sub.add_parser('audit')
    s_au.add_argument('--client', default='krishna-jewellers')

    a = p.parse_args(argv)

    if a.action == 'status':
        creds = config.graph_credentials()
        c = config.load_client(a.client)
        cdir = config.client_dir(a.client)
        print(json.dumps({
            'client': a.client,
            'brand': c.get('name'),
            'graph_api_configured': bool(creds['access_token'] and creds['ig_user_id']),
            'public_media_base_url_set': bool(creds['media_base_url']),
            'skills_dir_exists': config.IG_SKILLS_DIR.exists(),
            'data_dir': str(cdir),
        }, ensure_ascii=False, indent=2))
        return 0

    if a.action == 'score-hook':
        res = growth_engine.score_hooks(a.text)
        print(res['report'])
        return res['returncode']

    if a.action == 'plan':
        plan, out = growth_engine.build_weekly_plan(a.client)
        print(f'Weekly plan saved: {out} ({len(plan["schedule"])} days)')
        return 0

    if a.action == 'prepare-post':
        vpath = pathlib.Path(a.video).resolve()
        if not vpath.exists():
            print(f'Video not found: {vpath}', file=sys.stderr)
            return 1
        cap_info = growth_engine.lint_and_humanize_caption(a.caption)
        hook_line = cap_info['humanized'].splitlines()[0] if cap_info['humanized'] else a.caption
        hook_res = growth_engine.score_hooks([hook_line])

        qpath = config.client_dir(a.client) / 'pending_posts.json'
        queue = json.loads(qpath.read_text()) if qpath.exists() else []
        entry = {
            'created_at': datetime.datetime.now().isoformat(timespec='seconds'),
            'video': str(vpath),
            'caption': cap_info['humanized'],
            'feed_preview_125': cap_info['feed_preview_125'],
            'approved': bool(a.approve),
            'published': False,
        }
        if a.approve:
            creds = config.graph_credentials()
            if not creds['media_base_url']:
                print('Error: IG_PUBLIC_MEDIA_BASE_URL must be set in .env to publish via Graph API.', file=sys.stderr)
                return 1
            vurl = f"{creds['media_base_url'].rstrip('/')}/{vpath.name}"
            pub = graph_api.publish_reel(vurl, entry['caption'], approved=True)
            entry['published'] = True
            entry['publish_response'] = pub
        queue.append(entry)
        qpath.write_text(json.dumps(queue, ensure_ascii=False, indent=2))
        print(json.dumps({'staged_file': str(qpath), 'feed_preview_125': entry['feed_preview_125'], 'published': entry['published']}, ensure_ascii=False, indent=2))
        print(hook_res['report'])
        return 0

    if a.action == 'triage-comments':
        if a.media_id:
            comments = graph_api.fetch_comments(a.media_id)
        elif a.sample or not config.graph_credentials()['access_token']:
            comments = [
                {'id': 'c1', 'username': 'patel_dipti', 'text': 'HUID'},
                {'id': 'c2', 'username': 'shah_rohan', 'text': 'Where is your shop in Sanand and rate?'},
                {'id': 'c3', 'username': 'mehta_kajal', 'text': 'BIS CARE app thi kevi rite check karvanu?'},
                {'id': 'c4', 'username': 'raj_solanki', 'text': 'Super'},
            ]
        else:
            print('Pass --media-id <id> or --sample for dry-run triage.', file=sys.stderr)
            return 1
        triaged, out = growth_engine.classify_and_draft_replies(a.client, comments)
        print(f'Reply queue saved: {out} ({len(triaged)} comments triaged)')
        return 0

    if a.action == 'audit':
        creds = config.graph_credentials()
        if not (creds['access_token'] and creds['ig_user_id']):
            rubric = json.loads((config.IG_SKILLS_DIR / 'ig-profile' / 'rubric.json').read_text())
            print(json.dumps({'mode': 'offline_rubric', 'rubric_categories': len(rubric) if isinstance(rubric, list) else len(rubric.keys()), 'note': 'Set IG_ACCESS_TOKEN and IG_USER_ID in .env for live Graph API outlier insights.'}, indent=2))
            return 0
        items, out = graph_api.fetch_media_and_audit(a.client)
        print(f'Analytics audit saved: {out} ({len(items)} posts)')
        return 0

    return 0


if __name__ == '__main__':
    sys.exit(main())
