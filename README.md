# Colorful Monet

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Makes Claude Code colorful, so it's not all grey and you never miss a question Claude is waiting on. A homage to Claude Monet: the palettes are named after his paintings.

- Questions Claude asks you get a frame, and a band above your prompt says it's waiting on you
- Permission prompts get a red "NEEDS YOUR OK" frame with the tool's name
- Code blocks get a frame by kind: diff, yaml, ini, json, sql and shell each have their own color
- Replies come out colorful: status as green and red diffs, facts as yaml, options as ini
- 13 palettes, soft or neon, dark or light, for Windows and Mac in any terminal

## See it

| Rouen Cathedral (default) | Water Lilies | Houses of Parliament |
| --- | --- | --- |
| ![Rouen Cathedral](docs/images/rouen-cathedral.png) | ![Water Lilies](docs/images/water-lilies.png) | ![Houses of Parliament](docs/images/houses-of-parliament.png) |

| Giverny | Neon |
| --- | --- |
| ![Giverny](docs/images/giverny.png) | ![Neon](docs/images/neon.png) |

All 13 side by side: open `monet/monet.html`.

## Try it

```bash
claude plugin install colorful-monet --marketplace guy-product/colorful-monet
```

[Pick a palette, set up your terminal, or remove it](docs/palettes.md).

MIT license, see [LICENSE](LICENSE).
