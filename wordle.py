import random
import json
import os
import sys

STATS_FILE = os.path.join(os.path.dirname(__file__), "stats.json")

# 200 common 5-letter words
WORDS = [
    "apple", "brave", "chess", "drive", "eagle", "flame", "grace", "heart",
    "inlet", "joker", "knack", "lunar", "maple", "nerve", "ocean", "piano",
    "queen", "river", "shore", "tiger", "umbra", "viola", "wheat", "xylem",
    "yacht", "zebra", "abide", "blaze", "crisp", "daunt", "elbow", "froth",
    "gloom", "haste", "ivory", "joust", "kneel", "latch", "mirth", "notch",
    "optic", "plumb", "quart", "raven", "snare", "trout", "ulcer", "vapor",
    "whirl", "yearn", "zonal", "algae", "batch", "cleft", "dross", "ember",
    "flint", "gruel", "haven", "ichor", "jumpy", "knave", "ledge", "moult",
    "nymph", "ovoid", "perch", "query", "ridge", "spire", "thane", "untie",
    "verge", "whelp", "xenon", "yodel", "zesty", "alpha", "broil", "chasm",
    "dowry", "expel", "fleck", "guile", "hyena", "index", "jaunt", "karma",
    "lapel", "mound", "naive", "onset", "prism", "quota", "realm", "salve",
    "taboo", "unify", "vouch", "waltz", "expat", "yeoman", "zonal", "annex",
    "blunt", "civil", "depot", "enact", "first", "glint", "hound", "imply",
    "jiffy", "kiosk", "leapt", "monks", "noter", "other", "paint", "quill",
    "roust", "snout", "trove", "using", "vicar", "woken", "axiom", "brash",
    "cache", "denim", "ether", "finch", "groan", "hinge", "inset", "jokey",
    "knelt", "lumpy", "milky", "nurse", "occur", "prose", "qualm", "raspy",
    "smelt", "toxin", "ultra", "venom", "winch", "extra", "young", "zilch",
    "awful", "bloat", "cloak", "digit", "ethic", "fizzy", "gauze", "hippo",
    "irony", "jumbo", "knobs", "lithe", "murky", "nudge", "ovary", "pleat",
    "quirk", "repay", "stomp", "tabby", "unwed", "vigil", "wrath", "exult",
    "yucky", "zappy", "aglow", "below", "catch", "dunno", "equip", "faith",
    "gripe", "hover", "imago", "jazzy", "keeps", "lusty", "manor", "naked",
]
# filter to exactly 5-letter words and deduplicate
WORDS = sorted(set(w for w in WORDS if len(w) == 5))

# ANSI color codes
GREEN  = "\033[42m\033[30m"
YELLOW = "\033[43m\033[30m"
GRAY   = "\033[100m\033[97m"
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"

def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE) as f:
            return json.load(f)
    return {"played": 0, "wins": 0, "streak": 0, "best_streak": 0, "guess_dist": {str(i): 0 for i in range(1, 7)}}

def save_stats(stats):
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f, indent=2)

def score_guess(guess, answer):
    result = ["gray"] * 5
    answer_chars = list(answer)
    # first pass: greens
    for i, (g, a) in enumerate(zip(guess, answer)):
        if g == a:
            result[i] = "green"
            answer_chars[i] = None
    # second pass: yellows
    for i, g in enumerate(guess):
        if result[i] == "green":
            continue
        if g in answer_chars:
            result[i] = "yellow"
            answer_chars[answer_chars.index(g)] = None
    return result

def color_tile(letter, color):
    c = {"green": GREEN, "yellow": YELLOW, "gray": GRAY}[color]
    return f"{c} {letter.upper()} {RESET}"

def render_board(guesses, scores):
    print()
    for i in range(6):
        if i < len(guesses):
            row = "  " + " ".join(color_tile(guesses[i][j], scores[i][j]) for j in range(5))
        else:
            row = "  " + " ".join(f"{DIM}[ ]{RESET}" for _ in range(5))
        print(row)
    print()

def render_keyboard(guesses, scores):
    letter_state = {}
    for guess, score in zip(guesses, scores):
        for letter, color in zip(guess, score):
            current = letter_state.get(letter, "unused")
            if color == "green" or current == "green":
                letter_state[letter] = "green"
            elif color == "yellow" or current == "yellow":
                letter_state[letter] = "yellow"
            else:
                letter_state[letter] = "gray"

    rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
    print()
    for row in rows:
        print("  " + " ".join(
            color_tile(c, letter_state[c]) if c in letter_state else f" {c.upper()} "
            for c in row
        ))
    print()

def render_stats(stats):
    print(f"\n{BOLD}  Stats{RESET}")
    print(f"  Played: {stats['played']}  |  Wins: {stats['wins']}  |  Streak: {stats['streak']}  |  Best: {stats['best_streak']}")
    if stats["played"] > 0:
        print(f"  Win rate: {stats['wins'] * 100 // stats['played']}%")
    dist = stats["guess_dist"]
    max_val = max((dist.get(str(i), 0) for i in range(1, 7)), default=1) or 1
    print(f"\n  {BOLD}Guess distribution{RESET}")
    for i in range(1, 7):
        count = dist.get(str(i), 0)
        bar = "█" * max(1, round(count * 20 / max_val)) if count else ""
        print(f"  {i}: {GREEN}{bar}{RESET} {count}" if count else f"  {i}: {bar} {count}")
    print()

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def play():
    answer = random.choice(WORDS)
    guesses = []
    scores = []
    stats = load_stats()
    won = False

    while len(guesses) < 6:
        clear()
        print(f"\n  {BOLD}WORDLE{RESET}  —  guess {len(guesses)+1}/6\n")
        render_board(guesses, scores)
        render_keyboard(guesses, scores)

        try:
            raw = input("  Your guess: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n  Bye!\n")
            sys.exit(0)

        if len(raw) != 5 or not raw.isalpha():
            print("  Please enter a valid 5-letter word.")
            input("  Press Enter to continue...")
            continue

        score = score_guess(raw, answer)
        guesses.append(raw)
        scores.append(score)

        if raw == answer:
            won = True
            break

    clear()
    print(f"\n  {BOLD}WORDLE{RESET}\n")
    render_board(guesses, scores)

    stats["played"] += 1
    if won:
        stats["wins"] += 1
        stats["streak"] += 1
        stats["best_streak"] = max(stats["streak"], stats["best_streak"])
        stats["guess_dist"][str(len(guesses))] = stats["guess_dist"].get(str(len(guesses)), 0) + 1
        print(f"  {GREEN} YOU GOT IT {RESET}  in {len(guesses)} guess{'es' if len(guesses) != 1 else ''}!\n")
    else:
        stats["streak"] = 0
        print(f"  Better luck next time! The word was {BOLD}{answer.upper()}{RESET}\n")

    save_stats(stats)
    render_stats(stats)

    try:
        again = input("  Play again? (y/n): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        again = "n"

    if again == "y":
        play()
    else:
        print("  Thanks for playing!\n")

if __name__ == "__main__":
    play()
