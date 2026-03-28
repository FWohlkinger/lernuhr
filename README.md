# 🕐 Lernuhr

A German-language interactive clock learning app for children, built with Python and tkinter.

Developed to help children practice reading analogue clocks — from full hours all the way to arbitrary minutes.

![Python](https://img.shields.io/badge/Python-3.x-blue) ![tkinter](https://img.shields.io/badge/GUI-tkinter-green) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## Features

- **Analogue clock** with draggable hour and minute hands
- **Live mode** showing the current time with a running second hand
- **AM/PM toggle** via double-click
- **Time verbalisation** in multiple German formats simultaneously:
  - Colloquial: *Viertel nach 3*, *Halb 5*, *Fünf vor halb 2*
  - Digital: *14:35*
  - Context: *2 Uhr 35 nachmittags*
- **External digital display** (☀ `14:35` ☽) with sun/moon day/night indicator
- **24h ring** on the clock face (optional)
- **Progressive level system** with 6 levels:

| Level | Content |
|-------|---------|
| 1 | Full hours 1–12 |
| 2 | Full hours 0–23 (day/night distinction) |
| 3 | Half hours (:30) |
| 4 | Quarter hours (:15 and :45) |
| 5 | 5-minute steps |
| 6 | Arbitrary times |

- Levels unlock progressively: 5 correct answers in a row → next level opens
- **Task mode**: app asks for a specific time → child sets the hands → instant feedback
- **Hint system**: position hints appear after a wrong attempt
- **Responsive window** size based on screen resolution (320–480px)

---

## Requirements

- Python 3.x
- No external dependencies — uses only the standard library (`tkinter`, `math`, `datetime`, `random`)

---

## Running the App

```bash
python lernuhr.py
```

On Android (tested with [Pydroid 3](https://play.google.com/store/apps/details?id=ru.iiec.pydroid3)):
- Copy `lernuhr.py` to your device
- Open and run in Pydroid 3

---

## Pedagogical Design

- **Level 1** (1–12): Digital display shows 12h format; no day/night indicator (AM/PM irrelevant at this stage — both accepted as correct)
- **Level 2+**: 24h digital display; sun/moon indicator always visible so the child knows whether *9 Uhr* means morning or evening
- Each level focuses **exclusively** on its new content (e.g. Level 3 = only :30 tasks, not a mix with full hours)

---

## License

MIT
