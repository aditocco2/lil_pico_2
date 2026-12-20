freq_lut = {
    "c2": 65,
    "c#2": 69, "db2": 69,
    "d2": 73,
    "d#2": 78, "eb2": 78,
    "e2": 82,
    "f2": 87,
    "f#2": 92, "gb2": 92,
    "g2": 98,
    "g#2": 104, "ab2": 104,
    "a2": 110,
    "a#2": 117, "bb2": 117,
    "b2": 123,

    "c3": 131,
    "c#3": 139, "db3": 139,
    "d3": 147,
    "d#3": 156, "eb3": 156,
    "e3": 165,
    "f3": 175,
    "f#3": 185, "gb3": 185,
    "g3": 196,
    "g#3": 208, "ab3": 208,
    "a3": 220,
    "a#3": 233, "bb3": 233,
    "b3": 247,

    "c4": 262,
    "c#4": 277, "db4": 277,
    "d4": 294,
    "d#4": 311, "eb4": 311,
    "e4": 330,
    "f4": 349,
    "f#4": 370, "gb4": 370,
    "g4": 392,
    "g#4": 415, "ab4": 415,
    "a4": 440,
    "a#4": 466, "bb4": 466,
    "b4": 494,

    "c5": 523,
    "c#5": 554, "db5": 554,
    "d5": 587,
    "d#5": 622, "eb5": 622,
    "e5": 659,
    "f5": 698,
    "f#5": 740, "gb5": 740,
    "g5": 784,
    "g#5": 831, "ab5": 831,
    "a5": 880,
    "a#5": 932, "bb5": 932,
    "b5": 988,

    "c6": 1046,
    "c#6": 1109, "db6": 1109,
    "d6": 1175,
    "d#6": 1245, "eb6": 1245,
    "e6": 1319,
    "f6": 1397,
    "f#6": 1480, "gb6": 1480,
    "g6": 1568,
    "g#6": 1661, "ab6": 1661,
    "a6": 1760,
    "a#6": 1865, "bb6": 1865,
    "b6": 1976,

    "c7": 2093,

    "r": 676767,
    "rest": 676767
}

import gc

max_speakers = 5

# Defaults if not specified
speaker_num = 0

cmd_cntr = 0

def get_song_from_file(filename):

    # The song is a list of lists
    # Each index of the high-level list corresponds to a speaker
    # The low level list contains a command/note and its argument/duration
    # over and over again
    song = [[] for _ in range(max_speakers)]

    stopping_chars = [",", "\r", "\n", ""] # comma, newline, eof

    with open(filename) as f:

        command_str = ""

        while True:

            char = f.read(1)

            # string must not be empty for this
            if command_str and char in stopping_chars:
                process_command(song, command_str)
                command_str = ""
            else:
                command_str += char

            if not char: # eof
                break

    gc.collect()
    return song

def process_command(song, command_str):
    # turn string command into tuple

    global speaker_num

    command_str = command_str.lower()
    words = command_str.strip().split(" ")
    
    if words[0] == "speaker":
        speaker_num = int(words[1])
        # if no dict entry for this speaker yet, add it
        # don't add this command to list, instead just update 
        # speaker_num for future commands to go
        return
    
    elif words[0] == "bpm":
        cmd = ["bpm", int(words[1])]

    elif words[0] in ["vol", "volume"]:
        cmd = ["vol", int(words[1])]
    
    elif words[0] in freq_lut.keys():
        # frequency and duration
        cmd = [freq_lut[words[0]], int(words[1])]

    # If no valid note/command assume it was a comment
    else:
        return   

    song[speaker_num] += cmd

    global cmd_cntr
    
    cmd_cntr += 1
    if cmd_cntr % 100 == 0:
        gc.collect()