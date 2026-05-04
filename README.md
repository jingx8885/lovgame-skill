# lovgame

![Version](https://img.shields.io/badge/version-0.2.0-CC785C)
![License](https://img.shields.io/badge/license-MIT-blue)

A Claude Code / agent skill that generates **game assets** (white-bg items,
transparent sprites, UI icons, item cards, character portraits, tilesets,
composed scenes) via the
[llmapi.lovbrowser.com](https://llmapi.lovbrowser.com) LLM gateway.

**Default model**: `gemini-3-pro-image-preview` (verified working, ~30-55s
per image).

**On `gpt-image-2`**: listed in the gateway catalog but currently hangs at the
gateway's ~60s upstream timeout regardless of how it's called. The skill ships
with `-m gpt-image-2` as an opt-in flag — once lovbrowser fixes the upstream,
just pass that flag; no other changes needed.

## How it works

```
user prompt
   ↓ AskUserQuestion (size / quality / background / model)
   ↓ compose_prompt() injects hints into the prompt text
   ↓
gen_asset.py  ──POST──>  https://llmapi.lovbrowser.com/v1/chat/completions
                         (model: gemini-3-pro-image-preview)
   ↓
choices[0].message.content contains data:image/png;base64,...
   ↓ regex extract → base64.b64decode → write PNG
   ↓
Read tool surfaces the PNG to the user
```

## Why this skill

| Use case                                         | Tool                                        |
| ------------------------------------------------ | ------------------------------------------- |
| Posters / banners with editable text             | HTML→PNG renderer (other skill)             |
| **Game art, sprites, icons, item illustrations** | **lovgame (this)**                          |
| Generic AI artwork via Gemini direct             | Vendor SDK directly                         |

## Install

### Option A: Claude Code skill (this machine, global)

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
- `OPENAI_API_KEY` (lovbrowser-issued)

```bash
export OPENAI_API_KEY=sk-...
```

## Usage

### From Claude Code

> 给我画一个白底的中世纪宝箱图标
>
> Generate a transparent sprite of a chibi wizard, full body, painterly
>
> 做一张卡牌立绘，主角是凤凰法师，黄昏背景

The skill collects missing options via `AskUserQuestion`, calls the script,
saves the PNG, and surfaces it via `Read`.

### From the command line

```bash
python3 scripts/gen_asset.py \
  "a glowing cyan health potion in a round bottle" \
  -o potion.png \
  -s 1024x1024 \
  -q high \
  -b white
```

Verified output (≈55s, 1024×1024 PNG, real result from the working backend):
glass potion bottle with cork stopper, cyan liquid, on plain white background.

## Options

| Flag                | Default                          | Description                                            |
| ------------------- | -------------------------------- | ------------------------------------------------------ |
| `prompt`            | (required)                       | English description                                    |
| `-o, --output`      | `asset.png`                      | With `-n>1`, becomes `<base>_1.png` etc.               |
| `-m, --model`       | `gemini-3-pro-image-preview`     | Try `gpt-image-2` once gateway fix lands               |
| `-s, --size`        | `auto`                           | `512x512` / `1024x1024` / `1024x1536` / `1536x1024`    |
| `-q, --quality`     | `auto`                           | `high` / `medium` / `auto`                             |
| `-b, --background`  | `auto`                           | `white` / `transparent` / `auto`                       |
| `-n, --count`       | `1`                              | 1–4 variants (sequential)                              |
| `--retries`         | `1`                              | Retry on gateway timeout                               |
| `--timeout`         | `120`                            | Per-request seconds                                    |
| `--base-url`        | gateway                          | `https://llmapi.lovbrowser.com/v1`                     |
| `--api-key`         | env                              | `OPENAI_API_KEY`                                       |
| `-v, --verbose`     | off                              | Print composed prompt + timing                         |

`size` / `quality` / `background` are **not** HTTP fields — the gateway's
chat-completions image path doesn't accept them. The script injects them as
natural-language hints into the prompt itself (e.g. `-b white` appends
"on a plain pure white background"). This is a deliberate workaround.

## Known constraints

- **`gpt-image-2` currently fails on this gateway**: every request hangs and
  is dropped at the ~60s upstream cap. Verified across `/v1/images/generations`,
  `/v1/chat/completions`, `stream:true + partial_images`, all model name
  variants. Default to `gemini-3-pro-image-preview` until lovbrowser fixes the
  upstream.
- **Cloudflare 1010**: Python `urllib`'s default User-Agent is blocked.
  Script sets a custom UA.
- **`OPENAI_BASE_URL` is ignored**: on the maintainer's machine that var
  points to an internal-only IP that closes inbound connections.
- **`-n>1` is sequential** (each variant = one chat call). `-n 4` ≈ 2–4 min.

## Prompt cookbook

Templates for white-bg items, transparent sprites, UI icons, card art,
character portraits, tilesets, scenes, multi-object compositions, and
mahjong-style cultural assets live in
[`references/prompt-cookbook.md`](references/prompt-cookbook.md).

## License

MIT
