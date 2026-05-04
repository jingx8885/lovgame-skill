---
name: lovgame
category: "Image & Design"
tagline: "Game asset generator via lovbrowser /v1/chat/completions (white-bg cutouts, sprites, UI, tilesets)"
description: >
  Generate game-ready images and game assets via the lovbrowser LLM gateway's
  OpenAI-compatible chat completions endpoint. Default model is
  gemini-3-pro-image-preview (verified working, ~30-55s per image). Specializes
  in white-background product shots, transparent-background sprites/cutouts,
  UI icons, item cards, character portraits, tilesets, and complex composed
  scenes.
  Use this skill when the user wants to make game art, sprites, icons, item
  illustrations, card art, character art, or any 游戏资产 / 游戏素材 / 立绘 /
  道具图 / 图标 / 白底图 / 透明底图 / sprite / tileset / portrait / asset.
  Trigger words: lovgame, gpt-image-2, gpt image 2, gemini image, 生成游戏资产,
  生成游戏图片, 游戏立绘, 道具图, 卡牌图, 白底图, 透明底图, sprite, asset,
  game art, item icon, card art.
license: MIT
compatibility: >
  Requires: bash, python3 (stdlib only — no extra pip needed).
  Env: OPENAI_API_KEY (lovbrowser-issued).
  Cross-platform: macOS, Windows, Linux.
metadata:
  author: jingx8885
  version: "0.2.0"
  tags: [image, game-asset, gpt-image-2, gemini, sprite, icon, white-bg]
allowed-tools: [Bash, Read, Write, Edit]
---

# lovgame — Game Asset Generator

Backend: `POST https://llmapi.lovbrowser.com/v1/chat/completions`. The gateway
returns the generated image as a base64 data URL embedded in
`choices[0].message.content`; the script extracts and writes a PNG.

**Default model**: `gemini-3-pro-image-preview` — verified 2026-05-04, ~30-55s
per image. Strong at white-background product shots, transparent sprites,
UI icons, item cards, character portraits, multi-object compositions.

**Note on `gpt-image-2`**: it appears in the gateway's model catalog but every
call hangs and is dropped at the gateway's ~60s upstream timeout. Once
lovbrowser fixes the upstream, you can switch with `-m gpt-image-2` —
the request shape is identical.

## When to Use

- 用户想生成 **游戏资产**：道具、立绘、UI 图标、卡牌、tileset、background plate
- 用户要 **白底产品图** 或 **透明底 sprite**
- 用户提到 **gpt-image-2**, **gemini image**, **lovgame**
- 一句话描述需要的素材，希望直接拿到 PNG 文件落盘

For poster-style designs with editable text/layout, prefer an HTML→PNG
renderer instead — this skill is the AI-generation path.

## Workflow (MANDATORY)

### Step 1: Understand intent — use `AskUserQuestion`

Skip a question if the user already specified that field or it can be inferred.

| Field        | Options                                                                |
| ------------ | ---------------------------------------------------------------------- |
| Asset kind   | white-bg item / transparent sprite / UI icon / portrait / tileset / scene |
| Aspect ratio | 1:1 / portrait 2:3 / landscape 3:2                                     |
| Quality      | high (sharp + studio lighting hint) / medium / auto                    |
| Background   | white / transparent / auto                                             |
| Variants     | 1 / 2 / 4                                                              |
| Model        | gemini-3-pro-image-preview (default) / gpt-image-2 (currently broken)  |

### Step 2: Compose the prompt (English; lean and visual)

The chat-completions image path is just a chat message — `size` / `quality` /
`background` aren't HTTP fields, the script auto-injects them as natural-language
hints. So focus the prompt on *what to draw*; the script handles the rest.

Templates:

- **White-bg item**: `"<item> centered, flat product shot, even studio lighting, no shadow, game asset"`
  → script appends `"on a plain pure white background, ..."`
- **Transparent sprite**: `"<subject>, full body, game-ready cutout, clean alpha edges, no ground shadow"`
- **UI icon**: `"<concept> icon, flat vector, vibrant palette, mobile-game UI"`
- **Card art**: `"<character/scene>, illustrated card art, painterly, cinematic lighting"`

For Chinese-themed assets, describe cultural elements in English (e.g.
`"Chinese mahjong tile, 一万 character, ivory body"`) — gemini-3-pro-image-preview
handles short CJK strings inside English prompts well.

### Step 3: Generate

```bash
python3 ~/.claude/skills/lovgame/scripts/gen_asset.py \
    "PROMPT_HERE" \
    -o ./out/asset.png \
    -s 1024x1024 \
    -q high \
    -b white
```

### Step 4: Display & iterate

After the script writes the file, **`Read` the output PNG** to surface it to
the user, then offer iteration: tweak prompt, switch background, regenerate.

## CLI Reference

| Argument         | Default                          | Notes                                                |
| ---------------- | -------------------------------- | ---------------------------------------------------- |
| `prompt`         | (required)                       | English description (lean and visual)                |
| `-o, --output`   | `asset.png`                      | With `-n>1`, becomes `<base>_1.png`, `<base>_2.png`  |
| `-m, --model`    | `gemini-3-pro-image-preview`     | Try `gpt-image-2` once gateway fix lands             |
| `-s, --size`     | `auto`                           | `512x512` / `1024x1024` / `1024x1536` / `1536x1024`  |
| `-q, --quality`  | `auto`                           | `high` / `medium` / `auto` — injected as hint        |
| `-b, --background` | `auto`                         | `white` / `transparent` / `auto`                     |
| `-n, --count`    | `1`                              | 1–4 variants (sequential calls, `-n 4` ≈ 2-4 min)    |
| `--retries`      | `1`                              | Retry on gateway timeout                             |
| `--timeout`      | `120`                            | Per-request seconds                                  |
| `--base-url`     | `https://llmapi.lovbrowser.com/v1` |                                                    |
| `--api-key`      | env                              | `OPENAI_API_KEY`                                     |
| `-v, --verbose`  | off                              | Print payload + timing + composed prompt             |

## Mapping User Choices to CLI Args

| User says                  | Flags                                  |
| -------------------------- | -------------------------------------- |
| 白底图 / white background  | `-b white`                             |
| 透明底 / cutout / sprite   | `-b transparent`                       |
| 立绘 / portrait / 竖图     | `-s 1024x1536`                         |
| 横版 / banner / 场景图     | `-s 1536x1024`                         |
| 高质量 / 精细              | `-q high`                              |
| 草图 / 快速预览            | `-q auto -s 512x512`                   |
| 多张 / 几个版本            | `-n 4`                                 |
| 用 gpt-image-2             | `-m gpt-image-2` (warn: currently fails)|

## Known Constraints

Verified 2026-05-04 against `https://llmapi.lovbrowser.com`:

- **Hard ~60s upstream timeout** on the gateway. `gemini-3-pro-image-preview`
  finishes inside this window (~30-55s). `gpt-image-2` does NOT — every call
  hangs and is dropped, regardless of payload, parameters, model name variants,
  endpoint (`/v1/chat/completions` and `/v1/images/generations` both fail),
  `stream:true`, `partial_images`, etc. Documented as upstream gateway issue.
- **Cloudflare 1010 (browser signature ban)**: Python `urllib`'s default UA
  is blocked. The script sets a custom UA to bypass.
- **`OPENAI_BASE_URL` is intentionally ignored** — on the maintainer's host
  it points to an internal-only IP that closes inbound connections. Override
  with `--base-url` if you have an alternate working gateway.
- **Sequential `-n>1`**: each variant is a separate chat call. `-n 4` takes
  2-4 minutes and burns 4 image-quota units.

## References

- `references/prompt-cookbook.md` — prompt patterns for white-bg item,
  transparent sprite, UI icon, card art, tileset, character portrait, scene,
  multi-object composition, mahjong tile / cultural asset
