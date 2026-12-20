from machine import Timer
from speaker import Speaker
from notes import frequencies

class Player:
    speaker_count = 3
    song_time_ms = 0
    paused = True

    # takes a list of pins for each speaker
    def __init__(self, pins):
        self.speaker_count = len(pins)

        self.speakers = []
        for i in range(self.speaker_count):
            self.speakers.append(Speaker(pins[i]))

        # setup info used for each speaker to go through commands
        self.cmd_counters = [0] * self.speaker_count
        self.current_beat_durations_us = [0] * self.speaker_count
        self.next_note_times_us = [0] * self.speaker_count

        # start the song timer to keep track of milliseconds since the song started
        self.timer = Timer(-1)
        self.timer.init(mode = Timer.PERIODIC, period = 1, callback = self.timer_cb)

    def timer_cb(self, _):
        if not self.paused:
            self.song_time_ms += 1

    def pause(self):
        self.paused = True
        for s in self.speakers:
            s.stop()

    def unpause(self):
        self.paused = False

    def toggle_pause(self):
        if self.paused:
            self.unpause()
        else:
            self.pause()

    def get_time_ms(self):
        return self.song_time_ms

    def reset_song(self):
        # empty the info lists
        self.cmd_counters = [0] * len(self.cmd_counters)
        self.current_beat_durations_us = [0] * len(self.current_beat_durations_us)
        self.next_note_times_us = [0] * len(self.next_note_times_us)
        
        # restart the timer
        self.song_time_ms = 0

    # parses the song from a file into a list of commands
    # also resets current song info and timer
    def load_song(self, filename):
        # The song is a list of lists (tuples/dictionaries are too massive)
        # Each index of the high-level list corresponds to a speaker
        # The low level list contains a command/note and its argument/duration
        # over and over again
        self.cmds = [[] for _ in range(self.speaker_count)]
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
                        while len(self.cmds) < speaker_num + 1:
                            self.cmds.append([])
                    
                    elif words[0] == "bpm":
                        cmd = ["bpm", int(words[1])]
                        self.cmds[speaker_num] += cmd
                
                    elif words[0] in ["vol", "volume"]:
                        cmd = ["vol", int(words[1])]
                        self.cmds[speaker_num] += cmd
                    
                    elif words[0] in frequencies:
                        # get note frequency and duration
                        cmd = [frequencies[words[0]], int(words[1])]
                        self.cmds[speaker_num] += cmd

                    # if we don't match anything we can assume it's a comment and ignore it

                    cmd_str = ""
    
                # Break on EOF
                if not char:
                    break

        # empty the info lists
        self.cmd_counters = [0] * len(self.cmd_counters)
        self.current_beat_durations_us = [0] * len(self.current_beat_durations_us)
        self.next_note_times_us = [0] * len(self.next_note_times_us)

        # restart the timer
        self.song_time_ms = 0

    # call in main loop
    def update(self):
        if not self.paused:
            # process current command for all speakers
            for i in range(self.speaker_count):

                # if we're past the end of this speaker's part, ignore
                if self.cmd_counters[i] >= len(self.cmds[i]):
                    continue

                # if it's not our turn yet to play a note, also ignore (feat. unit conversion)
                if self.song_time_ms < self.next_note_times_us[i] // 1000:
                    continue

                # extract the first and second part of a command from the list
                # based on the current command index
                first_part = self.cmds[i][self.cmd_counters[i]]
                second_part = self.cmds[i][self.cmd_counters[i] + 1]
                
                if first_part == "bpm":
                    # second part is a bpm which we convert to time
                    self.current_beat_durations_us[i] = 60000000 // int(second_part)
                    self.cmd_counters[i] += 2

                elif first_part == "vol":
                    # second part is a volume from 0 to 10
                    self.speakers[i].set_volume(second_part)
                    self.cmd_counters[i] += 2

                # if first part is a note frequency
                elif type(first_part) is int:
                    current_freq = first_part
                    # second part is a number of beats, which we convert to note duration
                    note_duration = second_part * self.current_beat_durations_us[i]
                    # update when to play the next note
                    self.next_note_times_us[i] += (note_duration)

                    # if two notes play right next to each other they sound like one note
                    # so we must look ahead to the next note and shorten if that is the case
                    try:
                        lookahead = 2
                        while type(self.cmds[i][self.cmd_counters[i] + lookahead]) is not int:
                            # 7 levels of indentation :)
                            lookahead += 2
                        next_freq = self.cmds[i][self.cmd_counters[i] + lookahead]
                        if next_freq == current_freq:
                            # shorten by 1/4 or 100 ms, whichever is smaller
                            note_duration = max(note_duration - 100000, note_duration * 3//4)
                    # if we go oob, we're at the end of the song and need not shorten
                    except IndexError:
                        pass

                    self.speakers[i].play_tone(current_freq, note_duration // 1000)
                    self.cmd_counters[i] += 2

    def song_has_ended(self):
        # if we're past the end of every speaker's part and next note time
        # conclude the song has ended
        # (add a 1s pause to end)
        for i in range(self.speaker_count):
            if self.cmd_counters[i] < len(self.cmds[i]):
                return False
            if self.song_time_ms < self.next_note_times_us[i] // 1000 + 1000:
                return False
        return True