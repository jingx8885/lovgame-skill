# Prompt Cookbook — gpt-image-2 Game Assets

Battle-tested prompt patterns. Pick the matching template and fill the `<...>`
placeholders. English produces the most consistent results.

## 1. White-Background Item Shot

> Use for inventory icons, store items, marketing product shots.

```
<ITEM>, centered on pure white background, flat product photography,
sharp focus, soft even studio lighting, no cast shadow,
high detail, game asset, 1:1 composition
```

Examples:
- `"a curved samurai katana with red silk wrap"`
- `"a glowing health potion in a round bottle, bright cyan liquid"`
- `"an ornate brass spyglass with leather grip"`

CLI: `-q low -b white -s 1024x1024`

## 2. Transparent-Background Sprite / Cutout

> Use for game-ready sprites that drop straight into a 2D engine.

```
<SUBJECT>, full body, isolated on transparent background,
clean alpha edges, no ground shadow, no environment,
game-ready cutout, sharp silhouette
```

Examples:
- `"a chibi knight holding a long sword, pixel art style"`
- `"a fierce orange tabby cat in attack pose, painterly style"`

CLI: `-q low -b transparent -s 1024x1024`

## 3. UI Icon

> Use for skill icons, ability badges, currency icons, status effects.

```
<CONCEPT> icon, flat vector style, bold outlines, vibrant palette,
centered composition, mobile-game UI aesthetic,
isolated on transparent background, square 1:1
```

Examples:
- `"a lightning bolt skill icon, electric blue with yellow rim"`
- `"a coin currency icon, gold with embossed star, isometric"`
- `"a poison status effect icon, dripping green skull"`

CLI: `-q low -b transparent -s 1024x1024`

## 4. Card Art (vertical, painterly)

> Use for trading-card games, hero cards, collectible art.

```
<CHARACTER OR SCENE>, illustrated card art, painterly digital art,
cinematic lighting, dynamic pose, vertical composition,
detailed background fading to soft frame edges
```

Examples:
- `"a phoenix mage casting fire spell over ancient ruins, dusk lighting"`
- `"a stoic samurai under cherry blossoms, falling petals, soft moonlight"`

CLI: `-q medium -b auto -s 1024x1536`

## 5. Character Portrait (head & shoulders)

```
<CHARACTER>, head and shoulders portrait, looking at camera,
soft rim light, neutral studio backdrop in <COLOR>,
painterly digital art, sharp facial detail
```

CLI: `-q medium -s 1024x1536`

## 6. Tileset / Sprite Sheet

```
top-down 2D tileset, <THEME>, 4 by 4 grid of square tiles,
seamless edges, consistent perspective, pixel-perfect alignment,
transparent background between tiles
```

Examples:
- `"forest grass and dirt path tileset, 4 by 4 grid"`
- `"dungeon stone floor and wall tileset, 4 by 4 grid"`

CLI: `-q medium -b transparent -s 1024x1024`

NOTE: gpt-image-2 doesn't guarantee tile seamlessness — expect to retry or do
post-processing in your engine. Often easier to generate single tiles and
arrange in code.

## 7. Background Plate / Scene

```
<SCENE DESCRIPTION>, wide cinematic composition, painterly digital art,
atmospheric perspective, no characters, no UI, parallax-friendly,
landscape 16:9
```

CLI: `-q medium -s 1536x1024`

## 8. Multi-Object Composition (gpt-image-2 strong suit)

> gpt-image-2 handles multi-object scenes far better than older models.

```
A flat lay arrangement on white background showing:
1) <ITEM A> at top-left,
2) <ITEM B> at top-right,
3) <ITEM C> at center bottom.
Studio lighting, even spacing, sharp focus, game asset reference sheet.
```

CLI: `-q medium -b white -s 1024x1024`

## 9. Mahjong Tile / Cultural Asset (project-specific)

> Project: jingxu8885/mahjong-game uses 80×120 tile sprites.

```
A single Japanese mahjong tile, ivory body with rounded edges,
the character "<CHAR>" engraved in <COLOR>, top-down view,
isolated on pure white background, sharp orthographic projection
```

Examples:
- `"the character 一萬 (one-man) engraved in black"`
- `"the East wind kanji 東 engraved in black"`

CLI: `-q high -b white -s 1024x1024`, then crop+resize to 80×120 in post.

## Anti-Patterns (Avoid)

- ❌ Overlong prompts (>200 words) — gpt-image-2 dilutes focus
- ❌ Conflicting instructions ("photorealistic but cartoon")
- ❌ Negative-only descriptions ("no humans, no buildings, no...") — describe
  what you want, not what you don't
- ❌ Asking for text in images — gpt-image-2 handles short labels OK but
  long copy belongs in an HTML→PNG renderer, not this skill
- ❌ Raw long CJK strings — translate to descriptive English
