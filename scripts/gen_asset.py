#!/usr/bin/env python3
"""
lovgame — Generate game assets via gpt-image-2 on llmapi.lovbrowser.com.

Backend uses the OpenAI-compatible /v1/images/generations endpoint exposed by
the lovbrowser LLM gateway. Reads OPENAI_API_KEY (and optionally OPENAI_BASE_URL,
defaults to https://llmapi.lovbrowser.com/v1).

Known constraint: the gateway has an upstream timeout (~60s). gpt-image-2 typically
finishes in 30-60s, but a hard timeout will surface as a network error — retry.

Usage:
    gen_asset.py "PROMPT" [-o out.png]
                          [-s 1024x1024]                        # 512x512 / 1024x1024 / 1536x1024 / 1024x1536
                          [-q low|medium|high]                  # default low (fastest, ~30s)
                          [-b transparent|white|auto]           # background; transparent = white-bg cutout style
                          [-n 1]                                # number of images
                          [-m gpt-image-2]                      # model override
                          [--retries 2]                         # retry on gateway timeout
                          [--timeout 90]                        # per-attempt seconds
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://llmapi.lovbrowser.com/v1"
DEFAULT_MODEL = "gpt-image-2"
# Cloudflare on llmapi.lovbrowser.com bans Python's default UA (error 1010).
# Pretend to be a real client.
DEFAULT_USER_AGENT = "lovgame-skill/0.1 (curl-compatible)"
VALID_SIZES = {"512x512", "1024x1024", "1024x1536", "1536x1024", "auto"}
VALID_QUALITY = {"low", "medium", "high", "auto"}
VALID_BG = {"transparent", "white", "auto"}


def build_payload(args: argparse.Namespace, idx: int) -> dict:
    payload: dict = {
        "model": args.model,
        "prompt": args.prompt,
        "n": 1,
    }
    if args.size != "auto":
        payload["size"] = args.size
    if args.quality != "auto":
        payload["quality"] = args.quality
    if args.background != "auto":
        payload["background"] = args.background
    return payload


def call_api(base_url: str, api_key: str, payload: dict, timeout: int) -> dict:
    url = base_url.rstrip("/") + "/images/generations"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": DEFAULT_USER_AGENT,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_image_bytes(item: dict) -> bytes:
    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"])
    if item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=30) as r:
            return r.read()
    raise RuntimeError(f"No b64_json or url in response item: keys={list(item.keys())}")


def save_outputs(data_items: list[dict], output: str) -> list[str]:
    base, ext = os.path.splitext(output)
    if not ext:
        ext = ".png"
    saved: list[str] = []
    for i, item in enumerate(data_items):
        path = output if (len(data_items) == 1 and ext) else f"{base}_{i+1}{ext or '.png'}"
        if len(data_items) == 1 and not ext:
            path = base + ".png"
        with open(path, "wb") as f:
            f.write(extract_image_bytes(item))
        saved.append(path)
    return saved


def main() -> int:
    p = argparse.ArgumentParser(description="Generate game assets via gpt-image-2")
    p.add_argument("prompt", help="Image prompt (English recommended for gpt-image-2)")
    p.add_argument("-o", "--output", default="asset.png", help="Output path (default: asset.png)")
    p.add_argument("-s", "--size", default="1024x1024", choices=sorted(VALID_SIZES))
    p.add_argument("-q", "--quality", default="low", choices=sorted(VALID_QUALITY))
    p.add_argument(
        "-b", "--background", default="auto", choices=sorted(VALID_BG),
        help="transparent → cutout / sprite. white → flat product shot. auto → model decides.",
    )
    p.add_argument("-n", "--count", type=int, default=1, help="Number of variants (1-4)")
    p.add_argument("-m", "--model", default=DEFAULT_MODEL)
    p.add_argument("--retries", type=int, default=2, help="Retry count on gateway timeout")
    p.add_argument("--timeout", type=int, default=90, help="Per-request timeout (s)")
    # Note: do NOT default to OPENAI_BASE_URL — that variable on this host points
    # to an internal-only IP that closes incoming connections. Stick to the public
    # gateway unless the user passes --base-url explicitly.
    p.add_argument("--base-url", default=DEFAULT_BASE_URL)
    p.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY"))
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args()

    if not args.api_key:
        print("ERROR: set OPENAI_API_KEY (or pass --api-key)", file=sys.stderr)
        return 2
    if not (1 <= args.count <= 4):
        print("ERROR: --count must be 1..4", file=sys.stderr)
        return 2

    base_url = args.base_url
    if base_url and not base_url.rstrip("/").endswith("/v1"):
        base_url = base_url.rstrip("/") + "/v1"

    payload = build_payload(args, 0)
    payload["n"] = args.count

    if args.verbose:
        redacted = dict(payload)
        print(f"[lovgame] POST {base_url}/images/generations", file=sys.stderr)
        print(f"[lovgame] payload={json.dumps(redacted, ensure_ascii=False)}", file=sys.stderr)

    last_err: Exception | None = None
    for attempt in range(1, args.retries + 2):
        t0 = time.time()
        try:
            print(
                f"[lovgame] attempt {attempt}/{args.retries + 1} — model={args.model} "
                f"size={args.size} quality={args.quality} bg={args.background} "
                f"(gpt-image-2 typically takes 30–60s)",
                file=sys.stderr,
            )
            resp = call_api(base_url, args.api_key, payload, args.timeout)
            elapsed = time.time() - t0
            if "data" not in resp or not resp["data"]:
                print(f"ERROR: unexpected response: {json.dumps(resp)[:500]}", file=sys.stderr)
                return 1
            saved = save_outputs(resp["data"], args.output)
            print(f"[lovgame] done in {elapsed:.1f}s, saved {len(saved)} file(s):", file=sys.stderr)
            for s in saved:
                print(s)
            return 0
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:500]
            last_err = e
            print(f"[lovgame] HTTP {e.code} after {time.time()-t0:.1f}s: {body}", file=sys.stderr)
            if e.code in (400, 401, 403, 404):
                return 1
        except urllib.error.URLError as e:
            last_err = e
            elapsed = time.time() - t0
            print(
                f"[lovgame] network error after {elapsed:.1f}s: {e.reason} "
                f"(gateway 60s upstream timeout is the usual culprit)",
                file=sys.stderr,
            )
        except Exception as e:
            last_err = e
            print(f"[lovgame] error: {e}", file=sys.stderr)
        if attempt <= args.retries:
            time.sleep(2)
    print(f"ERROR: all {args.retries + 1} attempts failed: {last_err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
