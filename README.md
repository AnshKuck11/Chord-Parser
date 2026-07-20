# Chord Progression File — Syntax Reference

## File structure

Each line is either a **header setting**, a **comment**, or a **chord/note line**.
Headers must appear before the chord lines they affect — everything reads top to bottom.

```
tempo: 84
octave: 3

# comments start with # or //
Gm9 4
D9 2
```

---

## Headers

| Line | Effect |
|---|---|
| `tempo: <bpm>` | Sets playback tempo. Defaults to 120 if omitted. |
| `octave: <n>` | Sets the **default octave** used by any chord line that doesn't specify its own. Defaults to 4 if omitted. |

Once set, `octave:` applies to every line below it until changed again with another `octave:` line.

---

## Comments

Start a line with `#` or `//` — the whole line is ignored.

```
# this is a comment
// this also works
```

---

## Standard chord line

```
<Chord> <beats> [octave]
```

- **Chord** — a chord symbol (see below for supported qualities/extensions)
- **beats** — how long it plays, as a number of beats (see *Beats & rhythm* below)
- **octave** *(optional)* — overrides the default octave for just this line

```
Gmaj7 4          # plays at the default octave
Gmaj7 4 5        # plays at octave 5, just for this line
```

If no octave is given, the line uses whatever the current `octave:` default is (or 4, if no `octave:` header was ever set).

---

## Chord qualities supported

| Symbol | Type | Example |
|---|---|---|
| *(nothing)*, `maj` | Major triad | `C`, `Cmaj` |
| `m` | Minor triad | `Cm` |
| `dim` | Diminished triad | `Cdim` |
| `aug` | Augmented triad | `Caug` |
| `6` | Major 6th | `C6` |
| `m6` | Minor 6th | `Cm6` |
| `7` | Dominant 7th | `C7` |
| `maj7` | Major 7th | `Cmaj7` |
| `maj9` | Major 9th (maj7 + 9, no altered 7th) | `Cmaj9` |
| `m7` | Minor 7th | `Cm7` |
| `m7b5` | Half-diminished | `Cm7b5` |
| `dim7` | Diminished 7th | `Cdim7` |
| `sus2` | Suspended 2nd | `Csus2` |
| `sus4` | Suspended 4th | `Csus4` |
| `7sus4` | Dominant 7 sus4 | `C7sus4` |
| `add9` | Major triad + 9, no 7th | `Cadd9` |
| `add11` | Major triad + 11, no 7th | `Cadd11` |
| `add13` | Major triad + 13, no 7th | `Cadd13` |

### Bare-number shorthand (implies a 7th)

Writing just a number after the root implies a full stack up through that extension, built on a 7th chord:

```
G9    ->  G7 + 9              (dominant 7, plus 9th)
G11   ->  G7 + 9 + 11
G13   ->  G7 + 9 + 11 + 13
Gm9   ->  Gm7 + 9              (minor 7, plus 9th)
Gm11  ->  Gm7 + 9 + 11
Gm13  ->  Gm7 + 9 + 11 + 13
```

### Explicit extensions in parentheses

Add specific extensions on top of any chord, comma-separated, **no spaces**:

```
Bb7(9,13)      # dominant 7 with a 9th and 13th added
```

Altered (sharped/flatted) extensions are also supported:

| Token | Meaning |
|---|---|
| `9` | natural 9 |
| `b9` | flat 9 |
| `#9` | sharp 9 |
| `11` | natural 11 |
| `#11` | sharp 11 |
| `13` | natural 13 |
| `b13` | flat 13 |

```
D7(b9)
D7(#9)
G7(9,13)
G7(#11,b13)
```

⚠️ No spaces inside the parentheses — `Bb7(9, 13)` will break; use `Bb7(9,13)`.

---

## Slash chords (specified bass note)

```
Cm/Eb          # C minor, with Eb in the bass
Aadd9/C#       # A add9, with C# in the bass
```

The bass note is placed one octave below the chord's root.

---

## Doubled-letter octave shortcut

Typing a root letter **twice in a row** (no quality) plays just that note plus the same note one octave up — nothing else.

```
AA 1 4     # plays A4 + A5, held for 1 beat
GG 1       # plays G + G one octave up, at whatever the current default octave is
F#F# 1 4   # works with sharps/flats too
```

The octave number (if given) sets the **lower** note's octave — the upper note is automatically one octave above it.

---

## Single note

A root letter followed by a period plays **just that one note** — no chord.

```
F. 0.5     # single F, held for half a beat
A. 1 5     # single A at octave 5, held for 1 beat
```

Useful for transition/passing tones between chords.

---

## Beats & rhythm

`beats` accepts decimals, not just whole numbers — so you're not limited to quarter/half/whole notes.

| Value | Note length (if 1 beat = quarter note) |
|---|---|
| `0.25` | sixteenth note |
| `0.5` | eighth note |
| `1` | quarter note |
| `1.5` | dotted quarter |
| `2` | half note |
| `3` | dotted half |
| `4` | whole note |
| `0.3333` | triplet eighth (three notes filling one beat) |

---

## Root note spelling

Both sharps and flats are recognized: `C#`/`Db`, `D#`/`Eb`, `F#`/`Gb`, `G#`/`Ab`, `A#`/`Bb`. Enharmonic spellings (`B#`, `Cb`, `E#`, `Fb`) also work.
