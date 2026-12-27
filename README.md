# Kavel for Sublime Text

Kavel is a free AI video generator and AI image generator — 4K clips with sound, and images you can run without an account or a card.

This Sublime Text 4 package lets creators and developers author, validate, and convert structured AI video shot specifications and storyboards directly inside Sublime Text before sending prompts to [Kavel](https://www.kavel.ai/).

## Features

- **Insert AI Video Shot Spec (`Kavel: Insert AI Video Shot Spec (JSON)`)**: Drops a ready-to-edit `kavel.shot-spec/v1` JSON object with camera motion, aspect ratio, duration, and audio cue fields.
- **Validate Shot Spec (`Kavel: Validate Shot Spec JSON`)**: Checks active JSON files locally against supported camera moves (`dolly-in`, `pan-left`, `orbit`, `tracking`, etc.), aspect ratios (`16:9`, `9:16`, `1:1`, `4:3`, `21:9`), and clip duration bounds with zero background network calls.
- **Markdown Script to Shotlist (`Kavel: Convert Markdown Script to Shotlist JSON`)**: Converts `## Scene` headings in Markdown scripts into a structured multi-shot JSON storyboard in a scratch JSON buffer.
- **JSON Completions**: Type `kavel-shot` or `kavel-mcp` in any JSON file to expand shot schemas or remote MCP client configuration.

## Installation

### Via Package Control

1. Open Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`).
2. Run **Package Control: Install Package**.
3. Search for **Kavel** and press Enter.

### Manual Installation

Clone this repository into your Sublime Text `Packages/` directory:

```bash
git clone https://github.com/CodeByJJ/sublime-kavel.git Kavel
```

## Testing

```bash
python3 -m unittest discover -s tests -v
```

## Developer & Platform Links

- Official Website: [Kavel](https://www.kavel.ai/)
- OpenAPI 3.1 Spec: https://www.kavel.ai/api/v1/openapi.json
- API Reference: https://www.kavel.ai/api-reference
- Remote MCP Endpoint: https://www.kavel.ai/api/mcp
- A2A Agent Card: https://www.kavel.ai/.well-known/agent-card.json
- LLMs Index: https://www.kavel.ai/llms.txt

## License

MIT
