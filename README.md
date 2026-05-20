# Wordle

A Wordle clone in two flavors: a Python terminal app and a browser-based version.

## How to play

Guess the hidden 5-letter word in 6 tries. After each guess:

- **Green** — correct letter, correct position
- **Yellow** — correct letter, wrong position
- **Gray** — letter not in the word

## Python (terminal)

**Requirements:** Python 3.7+

```bash
python wordle.py
```

Stats are saved to `stats.json` in the same directory.

## Browser

Open `wordle.html` directly in any modern browser — no server needed.

Stats are saved to your browser's `localStorage`.
