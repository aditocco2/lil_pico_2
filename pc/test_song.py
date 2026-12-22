# this code is kinda awful but whatever it works

from notes import frequencies
import numpy as np
import sounddevice as sd
from threading import Thread
import time
import sys

# Change this to load in your song
song_file = "morbing.txt"

# Or call it from the command line
# Example: py test_song.py morbing_chorus.txt

# --------------------------------------------------------------

if len(sys.argv) == 2:
    song_file = sys.argv[1]

speaker_count = 0

cmds = []
cmd_counters = []
current_beat_durations_s = []

def main():

    load_song(song_file)
    s = build_song()    
    sd.play(s)
    sd.wait()

# parses the song from a file into a list of commands
# also resets current song info
def load_song(filename):

    global cmds, speaker_count, cmd_counters, current_beat_durations_s, next_note_times_s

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

    speaker_count = len(cmds)

    # empty the info lists
    cmd_counters = [0] * speaker_count
    current_beat_durations_s = [0] * speaker_count
    next_note_times_s = [0] * speaker_count

def note_to_wave(freq, duration_s, volume, sample_rate=44100):
    t = np.linspace(0, duration_s, int(sample_rate * duration_s), endpoint=False)
    wave = volume/10 * np.sin(2 * np.pi * freq * t).astype(np.float32)
    return wave

def build_song():
    volume = 5
    speaker_parts = [[] for i in range(speaker_count)]
    
    while True:
        if song_has_ended():
            break

        for i in range(speaker_count):
            # if we're past the end of this speaker's part, ignore
            if cmd_counters[i] >= len(cmds[i]):
                continue

            # extract the first and second part of a command from the list
            # based on the current command index
            first_part = cmds[i][cmd_counters[i]]
            second_part = cmds[i][cmd_counters[i] + 1]

            if first_part == "bpm":
                # second part is a bpm which we convert to time
                current_beat_durations_s[i] = 60 / int(second_part)
                cmd_counters[i] += 2

            elif first_part == "vol":
                # second part is a volume from 0 to 10
                volume = second_part
                cmd_counters[i] += 2

            # if first part is a note frequency
            elif type(first_part) is int:
                current_freq = first_part
                # second part is a number of beats, which we convert to note duration
                note_duration = second_part * current_beat_durations_s[i]
                shorten_time = 0

                # if two notes play right next to each other they sound like one note
                # so we must look ahead to the next note and shorten if that is the case
                try:
                    lookahead = 2
                    while type(cmds[i][cmd_counters[i] + lookahead]) is not int:
                        lookahead += 2
                    next_freq = cmds[i][cmd_counters[i] + lookahead]
                    if next_freq == current_freq:
                        # shorten by 1/4 or 100 ms, whichever is smaller
                        note_duration_original = note_duration
                        note_duration = max(note_duration - 0.1, note_duration * 3/4)
                        shorten_time = note_duration_original - note_duration
                # if we go oob, we're at the end of the song and need not shorten
                except IndexError:
                    pass

                # convert current note to a wave and add it to the end
                wave = note_to_wave(current_freq, note_duration, volume, 44100)

                # Apply a 10ms fade-in and fade-out
                fade_samples = int(44100 * 0.01)
                fade_in = np.linspace(0.0, 1.0, fade_samples)
                fade_out = np.linspace(1.0, 0.0, fade_samples)
                wave[:fade_samples] *= fade_in
                wave[-fade_samples:] *= fade_out

                speaker_parts[i].append(wave)
                if shorten_time > 0:
                    wave2 = note_to_wave(0, shorten_time, volume, 44100)
                    speaker_parts[i].append(wave2)
                
                cmd_counters[i] += 2

    # add up all the np waves, zero padding the smaller ones
    for i in range(speaker_count):
        speaker_parts[i] = np.concatenate(speaker_parts[i])

    max_len = max(len(w) for w in speaker_parts)
    for i in range(len(speaker_parts)):
        if len(speaker_parts[i]) < max_len:
            pad_len = max_len - len(speaker_parts[i])
            speaker_parts[i] = np.pad(speaker_parts[i], (0, pad_len))
    song = np.sum(speaker_parts, axis=0)

    # Normalize to avoid clipping
    max_amp = np.max(np.abs(song))
    if max_amp > 0:
        song /= max_amp

    return song

def song_has_ended():
        # if we're past the end of every speaker's part
        # conclude the song has ended
        for i in range(speaker_count):
            if cmd_counters[i] < len(cmds[i]):
                return False
        return True
        
if __name__ == "__main__":
    main()