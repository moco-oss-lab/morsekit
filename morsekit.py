#!/usr/bin/env python3
"""morsekit - Morse code translator (ITU + Japanese wabun) with timing.

Encode text to Morse code and decode it back, in either the international
(ITU) alphabet or Japanese wabun code (katakana). Also estimates how long
a message takes to send at a given speed in words per minute (PARIS
standard: one unit = 1200 / WPM milliseconds).

Python standard library only.
"""

import argparse
import json
import sys

ITU = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.", "!": "-.-.--",
    "/": "-..-.", "(": "-.--.", ")": "-.--.-", "&": ".-...", ":": "---...",
    ";": "-.-.-.", "=": "-...-", "+": ".-.-.", "-": "-....-", "_": "..--.-",
    '"': ".-..-.", "$": "...-..-", "@": ".--.-.",
}

# Japanese wabun code (katakana). Dakuten/handakuten and small kana are
# sent as separate marks: ゛= ..  ゜= ..--.  and the long-vowel mark ー = .--.-
WABUN = {
    "ア": "--.--", "イ": ".-", "ウ": "..-", "エ": "-.---", "オ": ".-...",
    "カ": ".-..", "キ": "-.-..", "ク": "...-", "ケ": "-.--", "コ": "----",
    "サ": "-.-.-", "シ": "--.-.", "ス": "---.-", "セ": ".---.", "ソ": "---.",
    "タ": "-.", "チ": "..-.", "ツ": ".--.", "テ": ".-.--", "ト": "..-..",
    "ナ": ".-.", "ニ": "-.-.", "ヌ": "....", "ネ": "--.-", "ノ": "..--",
    "ハ": "-...", "ヒ": "--..-", "フ": "--..", "ヘ": ".", "ホ": "-..",
    "マ": "-..-", "ミ": "..-.-", "ム": "-", "メ": "-...-", "モ": "-..-.",
    "ヤ": ".--", "ユ": "-..--", "ヨ": "--",
    "ラ": "...", "リ": "--.", "ル": "-.--.", "レ": "---", "ロ": ".-.-",
    "ワ": "-.-", "ヰ": ".-..-", "ヱ": ".--..", "ヲ": ".---", "ン": ".-.-.",
    "゛": "..", "゜": "..--.", "ー": ".--.-",
    "、": ".-.-.-", "。": ".-.-..", "（": "-.--.-", "）": ".-..-.",
}

TABLES = {"itu": ITU, "wabun": WABUN}

# Small kana have no wabun codes of their own; they are sent as the
# full-size kana (so トウキョウ decodes back as トウキヨウ).
SMALL_KANA = str.maketrans("ァィゥェォッャュョヮ", "アイウエオツヤユヨワ")


def encode(text, table="itu", strict=False):
    """Encode text to Morse. Words separated by ' / ', letters by spaces.

    Unknown characters are skipped unless strict, which raises ValueError.
    Wabun input is expected in katakana; spaces separate words.
    """
    mapping = TABLES[table]
    if table == "wabun":
        text = text.translate(SMALL_KANA)
    words = []
    for word in text.split():
        codes = []
        for ch in word:
            key = ch.upper() if table == "itu" else ch
            if key in mapping:
                codes.append(mapping[key])
            elif strict:
                raise ValueError(f"no {table} code for {ch!r}")
        if codes:
            words.append(" ".join(codes))
    return " / ".join(words)


def decode(morse, table="itu", strict=False):
    """Decode Morse back to text. '/' separates words."""
    reverse = {code: ch for ch, code in TABLES[table].items()}
    words = []
    for word in morse.replace("|", "/").split("/"):
        chars = []
        for code in word.split():
            if code in reverse:
                chars.append(reverse[code])
            elif strict:
                raise ValueError(f"unknown {table} code {code!r}")
            else:
                chars.append("�")
        if chars:
            words.append("".join(chars))
    return " ".join(words)


def units(morse):
    """Length of a Morse string in units (dit=1, dah=3, gaps 1/3/7)."""
    total = 0
    words = [w.split() for w in morse.replace("|", "/").split("/") if w.split()]
    for wi, letters in enumerate(words):
        if wi:
            total += 7  # word gap
        for li, code in enumerate(letters):
            if li:
                total += 3  # letter gap
            for si, symbol in enumerate(code):
                if si:
                    total += 1  # element gap
                total += 1 if symbol == "." else 3
    return total


def duration_seconds(morse, wpm=20):
    """Sending time at the given speed (PARIS standard)."""
    if wpm <= 0:
        raise ValueError("wpm must be positive")
    return units(morse) * 1.2 / wpm


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="morsekit",
        description="Translate between text and Morse code (ITU or wabun).")
    parser.add_argument("text", nargs="*", help="text or Morse (default: stdin)")
    parser.add_argument("-d", "--decode", action="store_true",
                        help="decode Morse to text instead of encoding")
    parser.add_argument("--wabun", action="store_true",
                        help="use Japanese wabun code (katakana)")
    parser.add_argument("--wpm", type=float, default=20,
                        help="speed for the duration estimate (default 20)")
    parser.add_argument("--strict", action="store_true",
                        help="fail on characters/codes with no mapping")
    parser.add_argument("--json", action="store_true", help="JSON output")
    args = parser.parse_args(argv)

    text = " ".join(args.text) if args.text else sys.stdin.read().strip()
    if not text:
        parser.error("no input given")
    table = "wabun" if args.wabun else "itu"
    try:
        if args.decode:
            result = decode(text, table, args.strict)
            morse = text
        else:
            result = encode(text, table, args.strict)
            morse = result
        seconds = duration_seconds(morse, args.wpm)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({
            "input": text, "output": result, "table": table,
            "units": units(morse), "wpm": args.wpm,
            "seconds": round(seconds, 3),
        }, ensure_ascii=False))
    else:
        print(result)
        print(f"({units(morse)} units, ~{seconds:.1f}s at {args.wpm:g} wpm)",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
