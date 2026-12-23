# Instructions for coding agents

This repo renders plain text as A4 pages in the repo owner's handwriting.

1. Install once: `pip install -r requirements.txt`
2. Save the user's text, word for word, as a UTF-8 `.txt` file. One line break starts a new line; a blank line separates paragraphs. Long lines wrap by themselves.
3. Run `python write.py input.txt output.pdf [seed]`. A different seed gives a different-looking page.
4. Look at the result before you hand it over.

If it stops with `No handwriting sample for: ...`, tell the user which characters are missing and agree on a replacement (for example `x` for `*`). Do not drop them silently.

Not supported: tables, drawings, superscripts, subscripts, markdown. Write markdown out as plain text first.

Layout and ink are the constants at the top of `write.py`. After changing code, run `python test.py`.

Do not use it for signatures, to make it look as if the owner wrote or agreed to something, or for work that must be physically handwritten.
