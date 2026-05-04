---
name: lovgame
category: "Image & Design"
tagline: "Game asset generator powered by gpt-image-2 (white-bg cutouts, sprites, UI, tilesets)"
description: >
  Generate game-ready images and game assets via gpt-image-2 on llmapi.lovbrowser.com.
  Specializes in white-background product shots, transparent-background sprites/cutouts,
  UI icons, item cards, character portraits, tilesets, and complex composed scenes.
  Use this skill when the user wants to make game art, sprites, icons, item illustrations,
  card art, character art, or any 游戏资产 / 游戏素材 / 立绘 / 道具图 / 图标 / 白底图
  / 透明底图 / sprite / tileset / portrait / asset.
  Trigger words: gpt-image-2, gpt image 2, lovgame, 生成游戏资产, 生成游戏图片, 游戏立绘,
  道具图, 卡牌图, 白底图, 透明底图, sprite, asset, game art, item icon, card art.
license: MIT
compatibility: >
  Requires: bash, curl, python3 (stdlib only — no extra pip needed).
  Env: OPENAI_API_KEY (and optionally OPENAI_BASE_URL, defaults to https://llmapi.lovbrowser.com/v1).
  Cross-platform: macOS, Windows, Linux.
metadata:
  author: jingx8885
  version: "0.1.0"
  tags: [image, game-asset, gpt-image-2, sprite, icon, white-bg]
allowed-tools: [Bash, Read, Write, Edit]
---

# lovgame — Game Asset Generator (gpt-image-2)

Generate high-quality game assets via the OpenAI-compatible `/v1/images/generations`
endpoint exposed by llmapi.lovbrowser.com. Backed by **gpt-image-2** —
strong at white-background cutouts, transparent sprites, UI iconography, item cards,
and complex composed scenes (multi-object dioramas, stylized characters, tilesets).

## When to Use

- 用户想生成 **游戏资产**：道具、立绘、UI 图标、卡牌、tileset、background plate
- 用户要 **白底产品图** 或 **透明底 sprite**
- 用户提到 **gpt-image-2** / **gpt image 2** / lovgame
- 一句话描述需要的素材，希望直接拿到 PNG 文件落盘

For generic posters/banners with editable text, prefer an HTML→PNG rendering
skill instead of this AI-generation approach.

## Workflow (MANDATORY)

### Step 1: Understand intent — use `AskUserQuestion`

Before calling the script, collect missing fields. Skip a question if the user
already specified that field or it can be reasonably inferred from context.

Recommended question template (drop questions you already know the answer to):

| Field        | Options                                                                |
| ------------ | ---------------------------------------------------------------------- |
| Asset kind   | white-bg item / transparent sprite / UI icon / portrait / tileset / scene |
| Aspect ratio | 1:1 (1024×1024) / portrait (1024×1536) / landscape (1536×1024) / 512²  |
| Quality      | low (~30s, default) / medium / high (slowest)                          |
| Background   | transparent / white / auto                                             |
| Variants     | 1 / 2 / 4                                                              |

### Step 2: Compose the prompt (English; lean and visual)

gpt-image-2 follows visual prompts. Keep it specific. Templates:

- **White-bg item**: `"<item> centered on pure white background, flat product shot,
  sharp focus, even studio lighting, no shadow, game asset"`
- **Transparent sprite**: `"<subject>, full body, isolated on transparent background,
  game-ready cutout, clean alpha edges, no ground shadow"`
- **UI icon**: `"<concept> icon, flat vector style, vibrant palette,
  centered on transparent background, mobile-game UI, 1024x1024"`
- **Card art**: `"<character/scene>, illustrated card art, painterly,
  cinematic lighting, vertical composition"`
- **Tileset**: `"top-down 2D tileset, <theme>, 4×4 grid of seamless tiles,
  pixel-perfect edges, transparent background"`

For Chinese-themed assets, describe the cultural elements in English (e.g.
`"Chinese mahjong tile, 一万 character, ivory body"`) — gpt-image-2 understands
descriptive English better than raw CJK strings.

### Step 3: Generate

```bash
python3 ~/.claude/skills/lovgame/scripts/gen_asset.py \
    "PROMPT_HERE" \
    -o ./out/asset.png \
    -s 1024x1024 \
    -q low \
    -b transparent
```

**Always pass `-q low` first** unless the user asks for higher fidelity —
low quality finishes around 30s and is the safest fit for the gateway's ~60s
upstream timeout. Bump to `medium`/`high` only on iteration if the user wants
better detail.

### Step 4: Display & iterate

After the script writes the file, **`Read` the output PNG** to surface it to
the user, then offer iteration: tweak prompt, switch quality, regenerate.

## CLI Reference

| Argument         | Default       | Notes                                                                |
| ---------------- | ------------- | -------------------------------------------------------------------- |
| `prompt`         | (required)    | English description of the asset                                     |
| `-o, --output`   | `asset.png`   | Output PNG path. With `-n>1`, becomes `<base>_1.png`, `<base>_2.png` |
| `-s, --size`     | `1024x1024`   | `512x512` / `1024x1024` / `1024x1536` / `1536x1024` / `auto`         |
| `-q, --quality`  | `low`         | `low` (~30s) / `medium` / `high` / `auto`                            |
| `-b, --background` | `auto`      | `transparent` / `white` / `auto`                                     |
| `-n, --count`    | `1`           | 1–4 variants                                                         |
| `-m, --model`    | `gpt-image-2` | Override (e.g. `gpt-image-1.5`)                                      |
| `--retries`      | `2`           | Retries on gateway timeout                                           |
| `--timeout`      | `90`          | Per-request seconds                                                  |
| `--base-url`     | env or default | `OPENAI_BASE_URL` or `https://llmapi.lovbrowser.com/v1`              |
| `--api-key`      | env           | `OPENAI_API_KEY`                                                     |
| `-v, --verbose`  | off           | Print payload + timing                                               |

## Mapping User Choices to CLI Args

| User says                  | Flags                                  |
| -------------------------- | -------------------------------------- |
| 白底图 / white background  | `-b white` (or `auto` + prompt says it)|
| 透明底 / cutout / sprite   | `-b transparent`                       |
| 立绘 / portrait / 竖图     | `-s 1024x1536`                         |
| 横版 / banner / 场景图     | `-s 1536x1024`                         |
| 高质量 / 精细              | `-q high`                              |
| 快速预览 / 草图            | `-q low -s 512x512`                    |
| 多张 / 几个版本            | `-n 4`                                 |

## Known Constraints

- **Gateway 60s upstream timeout** (verified 2026-05-04 on llmapi.lovbrowser.com):
  every `/v1/images/generations` call to `gpt-image-2` is cut at exactly ~60.7s
  with empty reply, regardless of `quality`, `size`, prompt length, or
  `stream:true`/`partial_images`. Treat the gateway as **synchronous-only with
  a hard 60s cap**. The script retries 2× by default. If your network/gateway
  later supports longer responses, this skill will start working without code
  changes.
- **`OPENAI_BASE_URL` is intentionally ignored**: on this host it points to an
  internal-only IP (`43.134.133.185:4000`) that closes inbound connections.
  The script always defaults to `https://llmapi.lovbrowser.com/v1`. Override
  with `--base-url` only if you have a working alternate gateway.
- **Cloudflare 1010 (browser signature banned)**: Python `urllib`'s default
  User-Agent is blocked. The script sets a custom UA to bypass this.
- **No streaming**: response only arrives at completion (b64_json or url).
- **Prompt language**: English yields the most reliable results; Chinese works
  but with more variance. Translate Chinese item names into English descriptions
  rather than passing raw CJK.
- **Cost note**: each call hits a paid model — don't loop blindly.

## References

- `references/prompt-cookbook.md` — prompt patterns for common game-asset categories
  (white-bg item, transparent sprite, UI icon, card art, tileset, character portrait, scene)
