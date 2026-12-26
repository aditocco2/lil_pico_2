from notes import frequencies
import numpy as np
import sounddevice as sd
import sys

# Change this to load in your song
song_file = "morbing.txt"

# Or call it from the command line
# Example: py test_song.py morbing.txt

# --------------------------------------------------------------

if len(sys.argv) == 2:
    song_file = sys.argv[1]

def main():
    print(f"Loading song from {song_file}...")
    cmds = load_song(song_file)
    print(f"Building sound wave...")
    wave = build_song(cmds)

    print("Playing...")
    sd.play(wave)
    try:
        sd.wait()
        print("Done")
    except KeyboardInterrupt:
        print("Ended by user")

def load_song(filename):

    # The song is a list of lists (tuples/dictionaries are too massive)
    # Each index of the high-level list corresponds to a speaker
    # The low level list contains a command/note and its argument/duration
    # over and over again
    cmds = [[]]
    speaker_num = 0

    stopping_chars = [",", "\r", "\n", ""]

    with open(filename) as f:
        cmd_str = ""
        while True:
            char = f.read(1)
            if char not in stopping_chars:
                cmd_str += char

            # If we read a non-empty string THEN hit a stopping
            # character, we parse the string into its commands
            if cmd_str and char in stopping_chars:
                cmd_str = cmd_str.lower()
                words = cmd_str.strip().split(" ")
                
                if words[0] == "speaker":
                    # don't add this command to list, instead just update 
                    # speaker_num for future commands to go
                    speaker_num = int(words[1])
            
                    # also make sure the command list has an entry for this
                    # speaker so we don't go out of list bounds
                    while len(cmds) < speaker_num + 1:
                        cmds.append([])
                
                elif words[0] == "bpm":
                    cmd = ["bpm", int(words[1])]
                    cmds[speaker_num] += cmd
            
                elif words[0] in ["vol", "volume"]:
                    cmd = ["vol", int(words[1])]
                    cmds[speaker_num] += cmd
                
                elif words[0] in frequencies:
                    # get note frequency and duration
                    cmd = [frequencies[words[0]], int(words[1])]
                    cmds[speaker_num] += cmd

                # if we don't match anything we can assume it's a comment and ignore it

                cmd_str = ""

            # Break on EOF
            if not char:
                break

    return cmds

def build_song(cmds):
    speaker_count = len(cmds)

    current_volume = 5
    speaker_parts = [[] for _ in range(speaker_count)]
    current_beat_duration_s = 1

    # iterate over each speaker's part separately because
    # we are building the whole audio wave at once
    for s in range(speaker_count):

        i = 0
        while (i < len(cmds[s])):

            # extract the first and second part of a command from the list
            # based on the current command index
            first_part = cmds[s][i]
            second_part = cmds[s][i + 1]

            if first_part == "bpm":
                # second part is a bpm which we convert to time
                current_beat_duration_s = 60 / int(second_part)
                i += 2

            elif first_part == "vol":
                # second part is a volume from 0 to 10
                current_volume = second_part
                i += 2

            # if first part is a note frequency
            elif type(first_part) is int:
                current_freq = first_part
                # second part is a number of beats, which we convert to note duration
                note_duration = second_part * current_beat_duration_s
                shorten_time = 0

                # if two notes play right next to each other they sound like one note
                # so we must look ahead to the next note and shorten if that is the case
                try:
                    lookahead = 2
                    while type(cmds[s][i + lookahead]) is not int:
                        lookahead += 2
                    next_freq = cmds[s][i + lookahead]
                    if next_freq == current_freq:
                        # shorten by 1/4 or 100 ms, whichever is smaller
                        note_duration_original = note_duration
                        note_duration = max(note_duration - 0.1, note_duration * 3/4)
                        shorten_time = note_duration_original - note_duration
                # if we go oob, we're at the end of the song and need not shorten
                except IndexError:
                    pass

                # convert current note to a wave and add it to the end
                wave = note_to_wave(current_freq, note_duration, current_volume, 44100)

                # Apply a 10ms fade-in and fade-out to avoid snap-crackle-popping
                fade_samples = int(44100 * 0.01)
                fade_in = np.linspace(0.0, 1.0, fade_samples)
                fade_out = np.linspace(1.0, 0.0, fade_samples)
                wave[:fade_samples] *= fade_in
                wave[-fade_samples:] *= fade_out

                speaker_parts[s].append(wave)
                if shorten_time > 0:
                    wave2 = note_to_wave(0, shorten_time, current_volume, 44100)
                    speaker_parts[s].append(wave2)
                
                i += 2

    # add up all the np waves, zero padding the smaller ones
    for s in range(speaker_count):
        speaker_parts[s] = np.concatenate(speaker_parts[s])

    max_len = max(len(wave) for wave in speaker_parts)
    for s in range(speaker_count):
        if len(speaker_parts[s]) < max_len:
            pad_len = max_len - len(speaker_parts[s])
            speaker_parts[s] = np.pad(speaker_parts[s], (0, pad_len))

    master_wave = np.sum(speaker_parts, axis=0)

    # Normalize to avoid clipping
    max_amp = np.max(np.abs(master_wave))
    if max_amp > 0:
        master_wave /= max_amp

    return master_wave

def note_to_wave(freq, duration_s, volume, sample_rate=44100):
    t = np.linspace(0, duration_s, int(sample_rate * duration_s), endpoint=False)
    wave = (volume/10) * np.sin(2 * np.pi * freq * t).astype(np.float32)
    return wave

if __name__ == "__main__":
    main()