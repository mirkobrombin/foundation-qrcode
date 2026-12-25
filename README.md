# qrcode

QR codes for Foundation programs, as SVG images or drawn in a terminal.

- `Encode` makes the smallest code of a text. The `Level` tells how much of it may be lost: `.L` about 7 percent,
  `.M` 15, `.Q` 25 and `.H` 30. When the code does not grow by it, a higher level is taken.
- `NewPlan` returns a `Plan` with more to choose: the versions, the pattern, and whether the level may rise. Its
  `Encode` takes any bytes.
- `SVG` draws an image and `Text` block letters for a terminal, both with the free border that readers need. To draw
  a code in another way, ask `Size` and `IsDark`.

All 40 versions are there, up to 7089 digits or 2953 bytes. Digits, capitals and other bytes are mixed so that the
code gets the shortest. Texts with more than plain letters are marked as UTF-8, for some readers guess wrong without
it, and `MarksText` of the plan turns that off. Micro codes and the special form for Kanji are not supported, and the
package does not read codes.

## Use

```
dependency qrcode ^0.1.0 registry foundation
```

```foundation
import qrcode

fn ticket(address String) String {
    const code = qrcode.Encode(address, .M) else reason {
        return "no code: " + reason
    }
    code.SVG()
}
```

The tests compare 280 codes, among them every version at every level, with those of the qrcode package of Python,
field by field. `gen/main.py` makes them, and finds the best pattern by the rules of the standard.

## License

MIT OR Apache-2.0.
