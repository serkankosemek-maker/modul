# Modul

**A pixel typeface for the world of barcodes and labels.**

![Modul Regular](documentation/modul-regular.png)

Modul is drawn on a 16-pixel grid so that no digit is mistaken for another: 0 has a dot, 1 has a flag and a foot, l curls, 5 is angular and S is curved. It was made for the line of digits under a barcode, expiry dates, lot numbers, prices and thermal receipts.

| | |
|---|---|
| ![Modul Grid](documentation/modul-grid.png) | ![Modul Dot](documentation/modul-dot.png) |

## Family

- **Modul**: joined pixels, Regular and Bold
- **Modul Grid**: every pixel a separate square (like QR modules), Regular and Bold
- **Modul Dot**: every pixel a dot (like a thermal printer), Regular and Bold

## Specs

- Cap height 10 px, x-height 7 px, ascenders 11 px, descender 3 px; 1 pixel = 128 units of a 2048-unit em
- Sharpest at multiples of 16 px (16, 32, 48, 64 px)
- Latin: Turkish and all Western, Central and Eastern European alphabets (GF Latin Core)
- OpenType: `kern`, `tnum` (tabular figures), `zero` (slashed zero), `ccmp`, `mark`, `mkmk`

## Building

The letters are defined pixel by pixel in Python (`sources/glifler.py`, `sources/genis.py`); accented letters come from an accent system, Bold is derived from Regular.

```
cd sources
pip install -r requirements.txt
python build_pro.py ../fonts   # writes fonts/ttf and fonts/woff2
```

### UFO sources

`sources/ufo/` holds editable UFO sources for all six fonts, for font editors and for the Google Fonts toolchain. They are generated from the Python sources by `sources/ufo.py`, which runs the build above and exports every font with its exact OpenType feature code (`features.fea`), so the two never drift apart. Built with fontmake or gftools, the UFOs give the same glyphs, metrics, features and shaping as the Python build.

```
cd sources
python ufo.py ../fonts          # rebuilds the fonts and regenerates sources/ufo/*.ufo
gftools builder config.yaml     # builds the fonts from the UFO sources (Google Fonts toolchain)
```

## License

Copyright 2026 The Modul Project Authors. This Font Software is licensed under the SIL Open Font License, Version 1.1 (see `OFL.txt`). The license is also available with a FAQ at https://openfontlicense.org

## Author

Serkan Kösemek, Istanbul. More: [barkodyap.com/font](https://barkodyap.com/font)

---

**Türkçe:** Modul, barkod ve etiket dünyası için bir piksel fonttur. Ücretsizdir; SIL Open Font License 1.1 ile kişisel ve ticari işlerde kullanılabilir, değiştirilebilir ve dağıtılabilir.
