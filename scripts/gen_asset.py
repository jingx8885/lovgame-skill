#!/usr/bin/env python3
"""
lovgame — Generate game assets via the lovbrowser LLM gateway.

Backend: POST /v1/chat/completions on https://llmapi.lovbrowser.com/v1
The gateway returns the image as a base64-encoded markdown data URL inside
choices[0].message.content; this script extracts the bytes and writes a PNG.

Default model: gemini-3-pro-image-preview (verified 2026-05-04, ~30-45s).
The model called gpt-image-2 is listed in the catalog but the gateway hangs
indefinitely (60s upstream timeout, empty reply) on every call. If lovbrowser
fixes it, just pass `-m gpt-image-2`; the request shape is identical.

Usage:
    gen_asset.py "PROMPT" [-o out.png]
                          [-m gemini-3-pro-image-preview]
                          [-s 1024x1024]                # injected into prompt
                          [-b transparent|white|auto]   # injected into prompt
                          [-q low|medium|high]          # injected into prompt
                          [-n 1]                        # number of variants (loops the call)
                          [--retries 1]
                          [--timeout 120]
                          [-v]
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://llmapi.lovbrowser.com/v1"
DEFAULT_MODEL = "gemini-3-pro-image-preview"
DEFAULT_USER_AGENT = "Mozilla/5.0 (compatible; lovgame-skill/0.2)"

VALID_SIZES = {"512x512", "1024x1024", "1024x1536", "1536x1024", "auto"}
VALID_QUALITY = {"low", "medium", "high", "auto"}
VALID_BG = {"transparent", "white", "auto"}

DATA_URL_RE = re.compile(r"data:image/[a-zA-Z]+;base64,([A-Za-z0-9+/=]+)")


def compose_prompt(user_prompt: str, size: str, quality: str, background: str) -> str:
    """Inject size / quality / background hints into the prompt itself.

    The chat-completions image path doesn't accept those as fields — it's
    just a chat message. Hint the model in natural language.
    """
    hints: list[str] = []
    if background == "white":
        hints.append("on a plain pure white background")
    elif background == "transparent":
        hints.append(
            "isolated on a transparent background, clean alpha edges, no environment, no shadow"
        )
    if size and size != "auto":
        # Translate aspect to natural words; image models read this better than
        # raw "1024x1536".
        if size == "1024x1024" or size == "512x512":
            hints.append("square 1:1 composition")
        elif size == "1024x1536":
            hints.append("vertical 2:3 portrait composition")
        elif size == "1536x1024":
            hints.append("horizontal 3:2 landscape composition")
    if quality == "high":
        hints.append("highly detailed, sharp focus, professional studio lighting")
    elif quality == "medium":
        hints.append("clear detail, good lighting")

    if hints:
        return user_prompt.rstrip(".") + ". " + ", ".join(hints) + "."
    return user_prompt


def call_chat(base_url: str, api_key: str, model: str, prompt: str, timeout: int) -> dict:
    url = base_url.rstrip("/") + "/chat/completions"
    body = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
        }
    ).encode("utf-8")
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


def extract_image(resp: dict) -> bytes:
    """Pull base64 PNG bytes from chat-completions response."""
    if "choices" not in resp or not resp["choices"]:
        raise RuntimeError(f"unexpected response: {json.dumps(resp)[:300]}")
    msg = resp["choices"][0].get("message", {})
    content = msg.get("content", "")
    if isinstance(content, list):
        # Some providers return list of parts
        for part in content:
            if isinstance(part, dict):
                u = part.get("image_url") or part.get("url") or ""
                if isinstance(u, dict):
                    u = u.get("url", "")
                m = DATA_URL_RE.search(u or "")
                if m:
                    return base64.b64decode(m.group(1))
                t = part.get("text", "")
                m = DATA_URL_RE.search(t)
                if m:
                    return base64.b64decode(m.group(1))
        raise RuntimeError(f"no image in content list: {json.dumps(content)[:300]}")
    if not isinstance(content, str):
        raise RuntimeError(f"content is not a string: {type(content).__name__}")
    m = DATA_URL_RE.search(content)
    if not m:
        # Some chat models also stash images in a separate `images` field
        images = msg.get("images")
        if isinstance(images, list) and images:
            first = images[0]
            if isinstance(first, str):
                m2 = DATA_URL_RE.search(first)
                if m2:
                    return base64.b64decode(m2.group(1))
            if isinstance(first, dict):
                u = first.get("url") or first.get("image_url", "")
                if isinstance(u, dict):
                    u = u.get("url", "")
                m2 = DATA_URL_RE.search(u or "")
                if m2:
                    return base64.b64decode(m2.group(1))
        raise RuntimeError(
            "no base64 image found in response. "
            f"content prefix: {content[:200]!r}"
        )
    return base64.b64decode(m.group(1))


def save_one(img_bytes: bytes, output: str, idx: int, total: int) -> str:
    base, ext = os.path.splitext(output)
    if not ext:
        ext = ".png"
    path = output if total == 1 else f"{base}_{idx+1}{ext}"
    if total == 1 and not os.path.splitext(output)[1]:
        path = base + ".png"
    with open(path, "wb") as f:
        f.write(img_bytes)
    return path


def main() -> int:
    p = argparse.ArgumentParser(
        description="Generate game assets via lovbrowser /v1/chat/completions"
    )
    p.add_argument("prompt", help="Image prompt (English yields the most consistent results)")
    p.add_argument("-o", "--output", default="asset.png")
    p.add_argument("-m", "--model", default=DEFAULT_MODEL,
                   help=f"default: {DEFAULT_MODEL}")
    p.add_argument("-s", "--size", default="auto", choices=sorted(VALID_SIZES),
                   help="injected as natural-language hint")
    p.add_argument("-q", "--quality", default="auto", choices=sorted(VALID_QUALITY))
    p.add_argument("-b", "--background", default="auto", choices=sorted(VALID_BG))
    p.add_argument("-n", "--count", type=int, default=1, help="1-4 variants (sequential calls)")
    p.add_argument("--retries", type=int, default=1)
    p.add_argument("--timeout", type=int, default=120)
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

    full_prompt = compose_prompt(args.prompt, args.size, args.quality, args.background)

    if args.verbose:
        print(f"[lovgame] POST {base_url}/chat/completions", file=sys.stderr)
        print(f"[lovgame] model={args.model}", file=sys.stderr)
        print(f"[lovgame] composed prompt: {full_prompt}", file=sys.stderr)

    saved: list[str] = []
    for i in range(args.count):
        last_err: Exception | None = None
        for attempt in range(1, args.retries + 2):
            t0 = time.time()
            try:
                print(
                    f"[lovgame] image {i+1}/{args.count}, attempt {attempt}/{args.retries+1} "
                    f"— {args.model} (typical 30-45s)",
                    file=sys.stderr,
                )
                resp = call_chat(base_url, args.api_key, args.model, full_prompt, args.timeout)
                img = extract_image(resp)
                path = save_one(img, args.output, i, args.count)
                dt = time.time() - t0
                print(f"[lovgame] image {i+1} done in {dt:.1f}s, {len(img)} bytes:",
                      file=sys.stderr)
                print(path)
                saved.append(path)
                last_err = None
                break
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", errors="replace")[:500]
                last_err = e
                print(f"[lovgame] HTTP {e.code} after {time.time()-t0:.1f}s: {body}",
                      file=sys.stderr)
                if e.code in (400, 401, 403, 404):
                    return 1
            except urllib.error.URLError as e:
                last_err = e
                print(
                    f"[lovgame] network error after {time.time()-t0:.1f}s: {e.reason} "
                    f"(gateway 60s upstream timeout is the usual culprit; "
                    f"try a different model with -m)",
                    file=sys.stderr,
                )
            except Exception as e:
                last_err = e
                print(f"[lovgame] error: {e}", file=sys.stderr)
            if attempt <= args.retries:
                time.sleep(2)
        if last_err is not None:
            print(f"ERROR: image {i+1} failed: {last_err}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
