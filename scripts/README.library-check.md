# library-check

Checks every relative link in the library's Markdown (`.md`) files and lists any link whose target file is missing.

## What it does

- Walks all `.md` files under the target library folder (skipping `.git` and `__pycache__`).
- Inspects inline links, image links, angle-bracket links, and reference-style link definitions.
- Decodes URL percent-escapes such as `%20` and `%27`, and strips `#anchor` fragments and `?query` strings before checking disk.
- Ignores web and scheme links (`http:`, `https:`, `mailto:`, `//`), same-page `#anchors`, fenced code blocks, and inline code spans.
- Read-only: changes no files and makes no network requests.

## Usage

```bash
# Check the library root (parent of scripts/)
bash scripts/library-check check

# Short alias
bash scripts/library-check c

# Check a specific library folder
bash scripts/library-check check /path/to/library

# Show help
bash scripts/library-check help
```

Running `library-check` with no arguments prints usage and exits `1`.

## Output

When missing links are found, each one is printed on its own line:

```text
README.md:42: books/Missing%20Book.txt
```

## Exit codes

- `0`: all relative links point to existing files inside the library
- `1`: wrong use (usage shown)
- `2`: target folder not found or Python 3 unavailable
- `3`: one or more relative links point to a missing file

## Tests

```bash
python -B scripts/test_library_check.py -v
```

The tests build a small made-up library in a temporary folder and never modify the real library.

20261226 Created in cooperation with Jeff, Antigravity CLI, and Gemini (pod gemini-clio).
