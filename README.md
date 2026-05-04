# lovgame

![Version](https://img.shields.io/badge/version-0.1.0-CC785C)
![License](https://img.shields.io/badge/license-MIT-blue)

A Claude Code / agent skill that generates **game assets** (white-bg items,
transparent sprites, UI icons, item cards, character portraits, tilesets,
composed scenes) via **gpt-image-2** on
[llmapi.lovbrowser.com](https://llmapi.lovbrowser.com)'s
OpenAI-compatible `/v1/images/generations` endpoint.

## Why this skill

| Use case                          | Tool                                |
| --------------------------------- | ----------------------------------- |
| Posters / banners with editable text | HTML→PNG renderer (other skill)  |
| **Game art, sprites, icons, item illustrations** | **lovgame (this)** |
| Book covers / generic AI artwork  | gpt-image-2 also works, but this skill is tuned for game assets |

## Install

### Option A: as a Claude Code skill (global, this machine)

```bash
git clone https://github.com/jingx8885/lovgame-skill.git ~/projects/lovgame-skill
ln -s ~/projects/lovgame-skill ~/.claude/skills/lovgame
```

### Option B: standalone CLI

```bash
git clone https://github.com/jingx8885/lovgame-skill.git
cd lovgame-skill
python3 scripts/gen_asset.py --help
```

### Requirements

- Python 3.8+ (stdlib only — no `pip install` needed)
- `OPENAI_API_KEY` env var (the lovbrowser-issued key)
- Optional: `OPENAI_BASE_URL` (defaults to `https://llmapi.lovbrowser.com/v1`;
  the script ignores this env var by default and uses the public gateway, since
  on the maintainer's machine `OPENAI_BASE_URL` points to an internal IP)

```bash
export OPENAI_API_KEY=sk-...
```

## Usage

### From Claude Code

Trigger by intent:

> 用 gpt-image-2 给我画一个白底的中世纪宝箱图标
>
> Generate a transparent sprite of a chibi wizard, full body, painterly
>
> 做一张卡牌立绘，主角是凤凰法师，黄昏背景

The skill collects missing options via `AskUserQuestion`, calls the script,
saves the PNG, and surfaces it via `Read`.

### From the command line

```bash
python3 scripts/gen_asset.py \
  "a glowing health potion in a round bottle, bright cyan liquid, on pure white background" \
  -o potion.png \
  -s 1024x1024 \
  -q low \
  -b white
```

## Options

| Flag                | Default       | Description                                                           |
| ------------------- | ------------- | --------------------------------------------------------------------- |
| `prompt`            | (required)    | English description of the asset                                      |
| `-o, --output`      | `asset.png`   | Output PNG path (with `-n>1`, becomes `<base>_1.png` etc.)            |
| `-s, --size`        | `1024x1024`   | `512x512` / `1024x1024` / `1024x1536` / `1536x1024` / `auto`          |
| `-q, --quality`     | `low`         | `low` (~30s, recommended) / `medium` / `high` / `auto`                |
| `-b, --background`  | `auto`        | `transparent` / `white` / `auto`                                      |
| `-n, --count`       | `1`           | 1–4 variants                                                          |
| `-m, --model`       | `gpt-image-2` | Override (e.g. `gpt-image-1.5`)                                       |
| `--retries`         | `2`           | Retries on gateway timeout                                            |
| `--timeout`         | `90`          | Per-request seconds                                                   |
| `--base-url`        | gateway       | `https://llmapi.lovbrowser.com/v1`                                    |
| `--api-key`         | env           | `OPENAI_API_KEY`                                                      |
| `-v, --verbose`     | off           | Print payload + timing                                                |

## Known constraints

Verified 2026-05-04 against `https://llmapi.lovbrowser.com`:

- **Hard ~60s upstream timeout** on `/v1/images/generations` for `gpt-image-2`.
  Calls longer than that return empty reply. `quality=low` is the safest default;
  the script retries 2× on timeout. `stream:true` and `partial_images` are
  *not* honored — gateway is synchronous-only.
- **Cloudflare 1010 (browser-signature ban)**: Python `urllib`'s default UA is
  blocked. The script sets a custom UA to bypass.
- **`OPENAI_BASE_URL` is intentionally ignored** — on the maintainer's host
  it points to an internal-only IP that closes inbound connections. Override
  with `--base-url` if you have an alternate working gateway.

## Prompt cookbook

Templates for white-bg items, transparent sprites, UI icons, card art,
character portraits, tilesets, scenes, multi-object compositions, and
mahjong-style cultural assets live in
[`references/prompt-cookbook.md`](references/prompt-cookbook.md).

## How it works

```
user prompt
   ↓ AskUserQuestion (size / quality / background)
   ↓
gen_asset.py  ──POST──>  https://llmapi.lovbrowser.com/v1/images/generations
                         (model: gpt-image-2)
   ↓
b64_json or url  →  decoded → PNG saved to disk
   ↓
Read tool surfaces the PNG to the user
```

## License

MIT
