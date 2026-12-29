# morsekit

A tiny command-line Morse code translator: international (ITU) code and
Japanese wabun code (katakana), with a sending-time estimate at a given
speed. Python standard library only.

## Usage

```console
$ python3 morsekit.py SOS
... --- ...
(27 units, ~1.6s at 20 wpm)

$ python3 morsekit.py -d "... --- ..."
SOS

$ python3 morsekit.py --wabun モールス
-..-. .--.- -.--. ---.-

$ python3 morsekit.py --wabun -d "-..-. .--.- -.--. ---.-"
モールス
```

Input can also come from stdin. Words are separated by ` / ` in Morse.

## Options

- `-d`, `--decode` — decode Morse to text instead of encoding.
- `--wabun` — use Japanese wabun code. Input is katakana; dakuten and
  handakuten are separate marks (`カ゛` for ガ), and `ー` is the long-vowel
  mark, as in real wabun practice. Small kana (ャュョッ etc.) are sent as
  their full-size forms, so トウキョウ decodes back as トウキヨウ.
- `--wpm N` — speed for the duration estimate (default 20). Timing uses
  the PARIS standard: one unit = 1200 / WPM milliseconds, with dit = 1,
  dah = 3, element gap = 1, letter gap = 3, word gap = 7 units.
- `--strict` — fail on characters or codes with no mapping (by default
  unknown characters are skipped when encoding and shown as `�` when
  decoding).
- `--json` — machine-readable output.

## Library use

```python
from morsekit import encode, decode, units, duration_seconds

encode("HELLO")                 # '.... . .-.. .-.. ---'
decode(".... ..")               # 'HI'
encode("トウキョウ", "wabun")     # '..-.. ..- -.-.. -.-- --'
duration_seconds("... --- ...", wpm=20)  # 1.62
```

## Tests

```console
$ python3 -m unittest
```

## License

MIT
