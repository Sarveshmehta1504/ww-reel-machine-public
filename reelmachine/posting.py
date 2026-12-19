"""Station 9 - posting. Supports Postiz Public API (local file upload + scheduling/publishing) and Instagram Graph API (URL + Resumable Upload + 24h Insights).
Controlled by POSTING_ENABLED=true in .env."""
import datetime as dt
import json
import mimetypes
import os
import pathlib
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from .util import ROOT, read_json, write_json, probe


def enabled():
    return os.environ.get("POSTING_ENABLED", "false").strip().lower() == "true"


def _postiz_headers(extra=None):
    key = os.environ.get("POSTIZ_API_KEY", "").strip()
    if not key:
        raise RuntimeError("POSTIZ_API_KEY is not set in .env")
    headers = {"Authorization": key}
    if extra:
        headers.update(extra)
    return headers


def _postiz_base():
    url = os.environ.get("POSTIZ_URL", "http://localhost:3000").rstrip("/")
    if url.endswith("/public/v1"):
        return url
    if url.endswith("/api") or "api.postiz.com" in url:
        return f"{url}/public/v1"
    if ":4007" in url:
        return f"{url}/api/public/v1"
    return f"{url}/public/v1"


def _multipart_upload(url, field_name, file_path, fields=None, headers=None, timeout=300):
    boundary = f"----ReelMachine{uuid.uuid4().hex}"
    chunks = []
    for k, v in (fields or {}).items():
        chunks.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    fname = os.path.basename(file_path)
    ctype = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    chunks.append(
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field_name}\"; filename=\"{fname}\"\r\n"
        f"Content-Type: {ctype}\r\n\r\n".encode()
    )
    with open(file_path, "rb") as fh:
        chunks.append(fh.read())
    chunks.append(f"\r\n--{boundary}--\r\n".encode())
    body = b"".join(chunks)
    req_headers = {"Content-Type": f"multipart/form-data; boundary={boundary}", **(headers or {})}
    req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def postiz_list_integrations():
    """Return connected integrations from Postiz (find your Instagram integration id)."""
    req = urllib.request.Request(f"{_postiz_base()}/integrations", headers=_postiz_headers(), method="GET")
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def postiz_upload(file_path, adjust=True):
    """Upload a local video/image file to Postiz and wait until ready."""
    res = _multipart_upload(
        f"{_postiz_base()}/upload",
        "file",
        file_path,
        fields={"adjust": "true" if adjust else "false"},
        headers=_postiz_headers(),
    )
    media_id = res.get("id")
    if res.get("status") == "processing" and media_id:
        for _ in range(40):
            time.sleep(5)
            req = urllib.request.Request(
                f"{_postiz_base()}/media/{media_id}/status",
                headers=_postiz_headers(),
                method="GET",
            )
            st = json.loads(urllib.request.urlopen(req, timeout=60).read())
            if st.get("status") == "ready":
                return st
            if st.get("status") in ("error", "failed"):
                raise RuntimeError(f"Postiz media processing failed: {st}")
    return res


def postiz_create_post(
    integration_id,
    caption,
    media_items,
    post_mode="now",
    schedule_iso=None,
    post_type="post",
    provider="instagram",
):
    """Create an Instagram post/Reel/Story via Postiz Public API.
    post_mode: 'now' | 'schedule' | 'draft'
    post_type: 'post' (Reels for single video) | 'story'
    provider: 'instagram' | 'instagram-standalone'
    """
    when = schedule_iso or dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    payload = {
        "type": post_mode,
        "date": when,
        "shortLink": False,
        "tags": [],
        "posts": [
            {
                "integration": {"id": integration_id},
                "value": [
                    {
                        "content": caption,
                        "image": [{"id": m["id"], "path": m["path"]} for m in media_items],
                    }
                ],
                "settings": {
                    "__type": provider,
                    "post_type": post_type,
                },
            }
        ],
    }
    req = urllib.request.Request(
        f"{_postiz_base()}/posts",
        data=json.dumps(payload).encode(),
        headers=_postiz_headers({"Content-Type": "application/json"}),
        method="POST",
    )
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def publish_postiz(video_path, caption, integration_id=None, post_mode="now", schedule_iso=None, post_type="post"):
    """Upload a local video/image and publish or schedule it via Postiz."""
    if not enabled():
        raise PermissionError("posting is disabled (POSTING_ENABLED=false).")
    iid = integration_id or os.environ.get("POSTIZ_IG_INTEGRATION_ID", "").strip()
    if not iid:
        raise RuntimeError("POSTIZ_IG_INTEGRATION_ID is not set in .env")
    media = postiz_upload(video_path, adjust=True)
    provider = os.environ.get("POSTIZ_IG_PROVIDER", "instagram").strip() or "instagram"
    return postiz_create_post(
        integration_id=iid,
        caption=caption,
        media_items=[media],
        post_mode=post_mode,
        schedule_iso=schedule_iso,
        post_type=post_type,
        provider=provider,
    )


def _graph_call(path, params=None, method="POST", token=None):
    tok = token or os.environ["IG_ACCESS_TOKEN"]
    base = "https://graph.facebook.com/v21.0"
    p = {**(params or {}), "access_token": tok}
    if method == "POST":
        data = urllib.parse.urlencode(p).encode()
        url = f"{base}/{path}"
        req = urllib.request.Request(url, data=data, method="POST")
    else:
        url = f"{base}/{path}?" + urllib.parse.urlencode(p)
        req = urllib.request.Request(url, method="GET")
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"IG Graph API {method} {path} failed ({e.code}): {body[:400]}") from e


def _prepare_video_with_cover(video_path, cover_path):
    """If cover_path exists, append it as a 0.25s end frame so IG thumb_offset extracts our custom cover."""
    vp = pathlib.Path(video_path)
    cp = pathlib.Path(cover_path) if cover_path else None
    if not cp or not cp.exists():
        return str(vp), None, None
    info = probe(str(vp))
    orig_dur = float(info.get("duration") or 0)
    if orig_dur <= 0:
        return str(vp), None, None
    tmp_dir = tempfile.mkdtemp(prefix="ig_cover_")
    out_mp4 = os.path.join(tmp_dir, "ig_upload.mp4")
    # Append a 0.25s silent cover frame at the end; 0-2s hook stays 100% intact.
    fc = (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v0];"
        "[1:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v1];"
        "anullsrc=r=48000:cl=stereo:d=0.25[a1];"
        "[v0][0:a][v1][a1]concat=n=2:v=1:a=1[vout][aout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(vp),
            "-loop", "1", "-t", "0.25", "-i", str(cp),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "22", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    thumb_offset_ms = int((orig_dur + 0.12) * 1000)
    return out_mp4, thumb_offset_ms, tmp_dir


def _stage_tmpfiles(file_path):
    """Upload a local file to catbox.moe and return its direct HTTPS URL."""
    out = subprocess.check_output(
        [
            "curl", "-sS",
            "-F", "reqtype=fileupload",
            "-F", f"fileToUpload=@{file_path}",
            "https://catbox.moe/user/api.php",
        ],
        text=True,
        timeout=300,
    ).strip()
    if not out.startswith("https://"):
        raise RuntimeError(f"catbox upload failed: {out[:300]}")
    return out


def upload_via_url_to_ig(video_path, caption, cover_path=None, trial=False):
    """Stage local Reel MP4 + cover.jpg to temporary HTTPS URLs and publish via IG Graph API."""
    uid = os.environ["IG_USER_ID"]
    tok = os.environ["IG_ACCESS_TOKEN"]
    video_url = _stage_tmpfiles(video_path)
    params = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
    }
    if trial:
        params["trial_params"] = json.dumps({"graduation_strategy": "SS_PERFORMANCE"})
    else:
        params["share_to_feed"] = "true"
    if cover_path and pathlib.Path(cover_path).exists():
        params["cover_url"] = _stage_tmpfiles(cover_path)

    init_res = _graph_call(f"{uid}/media", params, method="POST", token=tok)
    cid = init_res["id"]
    for _ in range(40):
        st = _graph_call(cid, {"fields": "status_code,status"}, method="GET", token=tok)
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code == "ERROR":
            raise RuntimeError(f"Instagram rejected the video container: {st}")
        time.sleep(10)
    else:
        raise RuntimeError("Timed out waiting for Instagram media container to finish processing")

    pub = _graph_call(f"{uid}/media_publish", {"creation_id": cid}, method="POST", token=tok)
    media_id = pub["id"]
    meta = {}
    try:
        meta = _graph_call(media_id, {"fields": "id,permalink,timestamp,username"}, method="GET", token=tok)
    except Exception:
        pass
    return {
        "ok": True,
        "backend": "instagram_graph_url_staged",
        "media_id": media_id,
        "permalink": meta.get("permalink", ""),
        "username": meta.get("username", "followkar.ai"),
        "timestamp": meta.get("timestamp", ""),
        "cover_url_used": bool(params.get("cover_url")),
        "trial": bool(trial),
    }


def upload_resumable_to_ig(video_path, caption, cover_path=None, trial=False):
    """Upload a local Reel MP4 directly to Instagram Graph API via resumable upload."""
    uid = os.environ["IG_USER_ID"]
    tok = os.environ["IG_ACCESS_TOKEN"]
    upload_path, thumb_offset_ms, tmp_dir = _prepare_video_with_cover(video_path, cover_path)
    try:
        params = {
            "media_type": "REELS",
            "upload_type": "resumable",
            "caption": caption,
        }
        if trial:
            params["trial_params"] = json.dumps({"graduation_strategy": "SS_PERFORMANCE"})
        else:
            params["share_to_feed"] = "true"
        if thumb_offset_ms is not None:
            params["thumb_offset"] = str(thumb_offset_ms)

        init_res = _graph_call(f"{uid}/media", params, method="POST", token=tok)
        cid = init_res["id"]
        upload_uri = init_res.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v21.0/{cid}"

        file_size = pathlib.Path(upload_path).stat().st_size
        up_proc = subprocess.run(
            [
                "curl", "-sS", "-X", "POST", upload_uri,
                "-H", f"Authorization: OAuth {tok}",
                "-H", "offset: 0",
                "-H", f"file_size: {file_size}",
                "--data-binary", f"@{upload_path}",
            ],
            capture_output=True,
            text=True,
            timeout=300,
        )
        if up_proc.returncode != 0:
            raise RuntimeError(f"IG resumable upload failed ({up_proc.returncode}): {(up_proc.stderr or up_proc.stdout)[:400]}")
        up_res = json.loads(up_proc.stdout or "{}")
        if not up_res.get("success"):
            raise RuntimeError(f"IG resumable upload failed: {up_proc.stdout[:400]}")

        for _ in range(40):
            st = _graph_call(cid, {"fields": "status_code,status"}, method="GET", token=tok)
            code = st.get("status_code")
            if code == "FINISHED":
                break
            if code == "ERROR":
                raise RuntimeError(f"Instagram rejected the video container: {st}")
            time.sleep(10)
        else:
            raise RuntimeError("Timed out waiting for Instagram media container to finish processing")

        pub = _graph_call(f"{uid}/media_publish", {"creation_id": cid}, method="POST", token=tok)
        media_id = pub["id"]
        meta = {}
        try:
            meta = _graph_call(media_id, {"fields": "id,permalink,timestamp,username"}, method="GET", token=tok)
        except Exception:
            pass
        return {
            "ok": True,
            "backend": "instagram_graph_resumable",
            "media_id": media_id,
            "permalink": meta.get("permalink", ""),
            "username": meta.get("username", "followkar.ai"),
            "timestamp": meta.get("timestamp", ""),
            "thumb_offset_ms": thumb_offset_ms,
        }
    finally:
        if tmp_dir:
            import shutil
            shutil.rmtree(tmp_dir, ignore_errors=True)


def _record_posted_reel(run_key, result, caption, run_dir=None, cover_path=None):
    now = dt.datetime.now(dt.timezone.utc)
    due = now + dt.timedelta(hours=24)
    entry = {
        "run_key": run_key,
        "media_id": result.get("media_id") or result.get("id", ""),
        "permalink": result.get("permalink", ""),
        "username": result.get("username", "followkar.ai"),
        "backend": result.get("backend", "instagram"),
        "posted_at": now.isoformat(),
        "metrics_due_at": due.isoformat(),
        "metrics_24h_fetched": False,
        "caption": caption,
        "cover_path": str(cover_path) if cover_path else "",
        "run_dir": str(run_dir) if run_dir else "",
    }
    db_path = ROOT / "data" / "posted_reels.json"
    records = read_json(db_path, []) or []
    records.append(entry)
    write_json(db_path, records)
    if run_dir:
        write_json(pathlib.Path(run_dir) / "post_receipt.json", entry)
    return entry


def publish(client, date, slot, video_url, caption, state, video_path=None, cover_path=None, run_dir=None, trial=False):
    """Publish an approved reel via Postiz (if reachable) or Instagram Graph API (Resumable Upload or URL)."""
    if not enabled():
        raise PermissionError("posting is disabled (POSTING_ENABLED=false). Reels are only sent for approval.")
    if state.get("status") != "approved":
        raise PermissionError("refusing to post: reel is not approved")

    run_key = f"{client}|{date}|{slot}"
    if not trial and os.environ.get("POSTIZ_API_KEY", "").strip() and video_path:
        try:
            res = publish_postiz(video_path=video_path, caption=caption, post_mode="now", post_type="post")
            _record_posted_reel(run_key, {"backend": "postiz", **(res if isinstance(res, dict) else {"raw": res})}, caption, run_dir=run_dir, cover_path=cover_path)
            return res
        except Exception as e:
            # Fall back to Instagram Graph API when Postiz local server is offline
            if not (os.environ.get("IG_USER_ID") and os.environ.get("IG_ACCESS_TOKEN")):
                raise
            print(f"[posting] Postiz unavailable ({e}); falling back to IG Graph API resumable upload")

    if video_path and not video_url:
        try:
            res = upload_via_url_to_ig(video_path=video_path, caption=caption, cover_path=cover_path, trial=trial)
        except Exception as e:
            print(f"[posting] URL staging failed ({e}); trying resumable upload")
            res = upload_resumable_to_ig(video_path=video_path, caption=caption, cover_path=cover_path, trial=trial)
        _record_posted_reel(run_key, res, caption, run_dir=run_dir, cover_path=cover_path)
        return res

    uid = os.environ["IG_USER_ID"]
    cid = _graph_call(f"{uid}/media", {"media_type": "REELS", "video_url": video_url, "caption": caption})["id"]
    for _ in range(40):
        st = _graph_call(cid, {"fields": "status_code"}, "GET").get("status_code")
        if st == "FINISHED":
            break
        if st == "ERROR":
            raise RuntimeError("Instagram rejected the video container")
        time.sleep(15)
    media_id = _graph_call(f"{uid}/media_publish", {"creation_id": cid})["id"]
    res = {"ok": True, "backend": "instagram_graph_url", "media_id": media_id}
    _record_posted_reel(run_key, res, caption, run_dir=run_dir, cover_path=cover_path)
    return media_id


def fetch_insights(media_id):
    """Pull per-reel engagement & insights from Instagram Graph API v21.0."""
    tok = os.environ["IG_ACCESS_TOKEN"]
    summary = {}
    try:
        summary = _graph_call(
            media_id,
            {"fields": "id,permalink,timestamp,like_count,comments_count,media_type"},
            method="GET",
            token=tok,
        )
    except Exception as e:
        summary = {"media_error": str(e)}

    insights = {}
    for metrics in ("views,reach,saved,shares,total_interactions", "reach,saved,shares,total_interactions"):
        try:
            res = _graph_call(f"{media_id}/insights", {"metric": metrics}, method="GET", token=tok)
            for item in res.get("data") or []:
                vals = item.get("values") or []
                insights[item["name"]] = vals[0].get("value") if vals else item.get("value")
            break
        except Exception as e:
            insights["insights_error"] = str(e)
    return {"media_id": media_id, **summary, "insights": insights}


def check_due_metrics(force=False):
    """Fetch 24h metrics for posted reels whose metrics_due_at has passed (or all if force=True)."""
    db_path = ROOT / "data" / "posted_reels.json"
    records = read_json(db_path, []) or []
    if not records:
        return []
    now = dt.datetime.now(dt.timezone.utc)
    updated = False
    reports = []
    for rec in records:
        mid = rec.get("media_id")
        if not mid:
            continue
        if rec.get("metrics_24h_fetched") and not force:
            continue
        due_str = rec.get("metrics_due_at")
        if not force and due_str:
            try:
                due_dt = dt.datetime.fromisoformat(due_str)
                if now < due_dt:
                    continue
            except Exception:
                pass
        rep = fetch_insights(mid)
        rep["run_key"] = rec.get("run_key", "")
        rep["fetched_at"] = now.isoformat()
        rec["metrics_24h_fetched"] = True
        rec["metrics_24h"] = rep
        updated = True
        if rec.get("run_dir"):
            rdir = pathlib.Path(rec["run_dir"])
            if rdir.exists():
                write_json(rdir / "metrics_24h.json", rep)
        reports.append(rep)
    if updated:
        write_json(db_path, records)
    return reports
