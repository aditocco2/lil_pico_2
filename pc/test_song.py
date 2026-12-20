# DISCLAIMER: THIS SCRIPT WAS GENERATED ALMOST ENTIRELY BY CHATGPT
# I just didn't feel like writing this test script myself lol
# some stuff was modified by me. I take full credit for the 7th level of indentation

import sys
import numpy as np
import sounddevice as sd
from polyrhythms import get_song_from_file

# Change this to load in your song
song_file = "morbing_inst_loop_simple.txt"

# Or call it from the command line
# Example: py test_song.py morbing_chorus.txt

if len(sys.argv) == 2:
    song_file = sys.argv[1]

SAMPLE_RATE = 44100

def main():

    song = get_song_from_file(song_file)
    print(f"Loaded song from {song_file}")

    play_song(song)
    print("Finished")

def note_to_wave(freq, duration_sec, volume=0.5):
    if freq == 676767:  # your REST value
        return np.zeros(int(SAMPLE_RATE * duration_sec))
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec), False)
    return volume * np.sin(2 * np.pi * freq * t)

def play_song(song):
    speaker_waves = []

    # First, convert each speaker's commands to a waveform
    for commands in song:
        bpm = 120
        vol = 0.5
        waves = []

        for i, cmd in enumerate(commands):

            # janky ahh code
            if i % 2 == 1:
                continue

            cmd = (commands[i], commands[i + 1])

            if cmd[0] == 'bpm':
                bpm = cmd[1]
            elif cmd[0] == 'vol':
                vol = cmd[1] / 10  # scale volume 0-1
            else:
                freq, length = cmd
                beat_duration = 60 / bpm
                duration_sec = length * beat_duration

                # Check next note for same frequency
                if i + 2 < len(commands):
                    next_cmd = (commands[i + 2], commands[i + 3])
                    if isinstance(next_cmd, tuple) and next_cmd[0] == freq:
                        # Shorten by 0.1s or 1/4 the note duration,
                        # whichever is smaller
                        shorten_time = min(0.1, duration_sec)
                        shortened = max(0, duration_sec - shorten_time)
                        waves.append(note_to_wave(freq, shortened, vol))
                        waves.append(note_to_wave(676767, shorten_time, vol))
                        continue
                
                    if type(next_cmd[0]) is not int and i + 4 < len(commands):
                        next_next_cmd = (commands[i + 4], commands[i + 5])
                        if isinstance(next_next_cmd, tuple) and next_next_cmd[0] == freq:
                            # Shorten by 0.1s or 1/4 the note duration,
                            # whichever is smaller
                            shorten_time = min(0.1, duration_sec)
                            shortened = max(0, duration_sec - shorten_time)
                            waves.append(note_to_wave(freq, shortened, vol))
                            waves.append(note_to_wave(676767, shorten_time, vol))
                            continue
                

                waves.append(note_to_wave(freq, duration_sec, vol))
        
        if waves:
            speaker_wave = np.concatenate(waves)
            speaker_waves.append(speaker_wave)

    # Pad shorter speakers with zeros so all arrays are the same length
    max_len = max(len(w) for w in speaker_waves)
    for i in range(len(speaker_waves)):
        if len(speaker_waves[i]) < max_len:
            pad_len = max_len - len(speaker_waves[i])
            speaker_waves[i] = np.pad(speaker_waves[i], (0, pad_len))

    # Mix all speakers
    final_wave = np.sum(speaker_waves, axis=0)

    # Normalize to avoid clipping
    max_amp = np.max(np.abs(final_wave))
    if max_amp > 0:
        final_wave /= max_amp

    sd.play(final_wave, SAMPLE_RATE)
    sd.wait()

if __name__ == "__main__":
    main()