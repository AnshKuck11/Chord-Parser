import re
import pretty_midi
import subprocess
import winsound
from config import SOUNDFONT, PROGRESSION_FILE, MIDI_OUT, WAV_OUT

NOTE_TO_SEMITONE = {
    "C": 0, "B#": 0,
    "C#": 1, "Db": 1,
    "D": 2,
    "D#": 3, "Eb": 3,
    "E": 4, "Fb": 4,
    "F": 5, "E#": 5,
    "F#": 6, "Gb": 6,
    "G": 7,
    "G#": 8, "Ab": 8,
    "A": 9,
    "A#": 10, "Bb": 10,
    "B": 11, "Cb": 11,
}

QUALITY_INTERVALS = {
    "":      [0, 4, 7],
    "maj":   [0, 4, 7],
    "m":     [0, 3, 7],
    "dim":   [0, 3, 6],
    "aug":   [0, 4, 8],
    "6":     [0, 4, 7, 9],
    "m6":    [0, 3, 7, 9],
    "7":     [0, 4, 7, 10],
    "maj7":  [0, 4, 7, 11],
    "maj9":  [0, 4, 7, 11, 14],
    "m7":    [0, 3, 7, 10],
    "m7b5":  [0, 3, 6, 10],
    "dim7":  [0, 3, 6, 9],
    "sus2":  [0, 2, 7],
    "sus4":  [0, 5, 7],
    "7sus4": [0, 5, 7, 10],
    "add9":  [0, 4, 7, 14],
    "add11": [0, 4, 7, 17],
    "add13": [0, 4, 7, 21],
}

# Semitone offset from root for each extension token, including altered ones.
# Plain extensions use bare numbers ("9","11","13"); altered ones carry
# a sign prefix ("b9","#9","#11","b13").
EXTENSION_INTERVALS = {
    "9":   14,
    "11":  17,
    "13":  21,
    "b9":  13,
    "#9":  15,
    "#11": 18,
    "b13": 20,
}


def parse_chord(chord_str: str) -> dict:
    chord_str = chord_str.strip()
    bass = None
    extensions = []

    if "/" in chord_str:
        chord_str, bass = chord_str.split("/")

    # Single note shortcut, e.g. "A.", "F#.", "Bb."
    single_match = re.match(r"^([A-G][#b]?)\.$", chord_str)
    if single_match:
        return {
            "root": single_match.group(1),
            "quality": "single",
            "extensions": [],
            "bass": bass,
        }

    # Doubled root letter = octave shortcut, e.g. "AA", "C#C#", "BbBb"
    octave_match = re.match(r"^([A-G][#b]?)\1$", chord_str)
    if octave_match:
        return {
            "root": octave_match.group(1),
            "quality": "octave",
            "extensions": [],
            "bass": bass,
        }

    match = re.search(r"\(([^)]+)\)", chord_str)
    if match:
        ext_str = match.group(1)
        # Keep extensions as strings (not int()) so altered tokens like
        # "b9" or "#9" survive -- plain "9"/"11"/"13" work the same way.
        extensions = [x.strip() for x in ext_str.split(",")]
        chord_str = chord_str[:match.start()]

    root_match = re.match(r"^[A-G][#b]?", chord_str)
    root = root_match.group()
    quality = chord_str[root_match.end():]

    return {
        "root": root,
        "quality": quality,
        "extensions": extensions,
        "bass": bass,
    }


def chord_to_notes(parsed_chord: dict, octave: int = 4) -> list[int]:
    root = parsed_chord["root"]
    quality = parsed_chord["quality"]
    extensions = parsed_chord["extensions"]
    bass = parsed_chord["bass"]

    root_semitone = NOTE_TO_SEMITONE[root]
    base_midi = root_semitone + (octave + 1) * 12

    if quality == "single":
        return [base_midi]

    if quality == "octave":
        return sorted(set([base_midi, base_midi + 12]))

    implied_extensions = []
    if quality in ("9", "11", "13"):
        implied_extensions = [str(n) for n in (9, 11, 13) if n <= int(quality)]
        quality = "7"
    elif quality in ("m9", "m11", "m13"):
        number = quality[1:]  # strip the "m", leaving "9"/"11"/"13"
        implied_extensions = [str(n) for n in (9, 11, 13) if n <= int(number)]
        quality = "m7"

    intervals = QUALITY_INTERVALS[quality]
    notes = [base_midi + i for i in intervals]

    all_extensions = extensions + implied_extensions
    for ext in all_extensions:
        notes.append(base_midi + EXTENSION_INTERVALS[ext])

    if bass:
        bass_semitone = NOTE_TO_SEMITONE[bass]
        bass_midi = bass_semitone + octave * 12
        notes = [bass_midi] + notes

    return sorted(set(notes))


def parse_progression_file(filepath):
    with open(filepath, "r") as f:
        text = f.read()

    lines = text.strip().splitlines()
    bpm = 120
    default_octave = 4
    pairs = []

    for line in lines:
        line = line.strip()
        if not line or line.startswith(("#", "//")):
            continue
        if line.lower().startswith("tempo"):
            bpm = int(line.split(":")[1].strip())
            continue
        if line.lower().startswith("octave"):
            default_octave = int(line.split(":")[1].strip())
            continue

        parts = line.split()
        chord_str = parts[0]
        beats = float(parts[1])
        octave = int(parts[2]) if len(parts) >= 3 else default_octave

        pairs.append((chord_str, beats, octave))

    return pairs, bpm


def progression_to_midi(pairs, bpm=120):
    midi = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    piano = pretty_midi.Instrument(program=0)

    seconds_per_beat = 60.0 / bpm
    current_time = 0.0

    for chord_str, beats, octave in pairs:
        parsed = parse_chord(chord_str)
        notes = chord_to_notes(parsed, octave=octave)
        duration = beats * seconds_per_beat
        end_time = current_time + duration

        for note_num in notes:
            note = pretty_midi.Note(
                velocity=90,
                pitch=note_num,
                start=current_time,
                end=end_time,
            )
            piano.notes.append(note)

        current_time = end_time

    midi.instruments.append(piano)
    return midi


def play_progression(midi_path, soundfont_path, wav_path):
    result = subprocess.run([
        "fluidsynth", "-ni",
        "-F", wav_path,
        "-r", "44100",
        soundfont_path,
        midi_path
    ], capture_output=True, text=True)

    if result.returncode != 0:
        print("FluidSynth failed:")
        print(result.stderr)
        return

    winsound.PlaySound(wav_path, winsound.SND_FILENAME)


if __name__ == "__main__":
    pairs, bpm = parse_progression_file(PROGRESSION_FILE)
    midi = progression_to_midi(pairs, bpm=bpm)
    midi.write(MIDI_OUT)
    play_progression(MIDI_OUT, SOUNDFONT, WAV_OUT)