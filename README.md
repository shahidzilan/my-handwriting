# my-handwriting

Turns plain text into A4 pages in my handwriting. The letters are cut from photos of my real writing, not from a font.

![Example page](example.png)

## Use it

```
pip install -r requirements.txt
python write.py example.txt out.pdf
```

Add a number to get a different-looking version of the same text: `python write.py example.txt out.pdf 7`

**With a coding agent:** clone this repo, open it in your agent and say, for example, "write this in the handwriting: ...". The agent instructions are in [AGENTS.md](AGENTS.md).

## What it can write

- `a-z`, `A-Z`, `0-9` and `. , ; : ? ! ' " ( ) [ ] - + = / % < >`
- Any other character stops the program with a list of what is missing.
- Text only: no tables, drawings or equations with raised or lowered symbols.
- Some of my letters look alike (`f` and `t`, `r` and `n`, `c` and `e`). That is how I write.

Size, line spacing, margins and ink colour are the constants at the top of `write.py`.

## Please use it fairly

Good for notes, cards, posters, mock-ups and videos. Don't use it for signatures, to pretend I wrote something, or to hand in work that has to be handwritten.

## Licence

[MIT](LICENSE)
