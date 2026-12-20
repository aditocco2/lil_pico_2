# Lil Pico

A music box / tone generator on the Pi Pico. Write songs as text files and play them off an SD card!

<img width="949" height="333" alt="image" src="https://github.com/user-attachments/assets/b3119ec1-db3f-4fea-bcbf-d9d48210f281" />

## Materials

You will need the following:
- Raspberry Pi Pico (I used a Pico 1, but I don't see why it wouldn't work on Pico 2)
- 3 push buttons
- 3 passive buzzer speakers
- MicroSD card (only tested to work on SanDisk, use knock-offs at your own risk)
- MicroSD SPI breakout board (or just an adapter if you're a pro at soldering)
- Jumper wires
- Breadboard

## Wiring
Buttons:
- Play/Pause button -> GPIO 16
- Previous Song button -> GPIO 21
- Next Song button -> GPIO 22

Speakers:
- Speaker 0 -> GPIO 8
- Speaker 1 -> GPIO 10
- Speaker 2 -> GPIO 12

MicroSD Breakout Board:
- CS -> GPIO 5
- SCK -> GPIO 2
- MOSI -> GPIO 3
- MISO -> GPIO 4
- VCC -> VBUS if your breakout board uses 5V, 3V3(OUT) if 3.3V

Refer to the picture below to locate the GPIO pins:

<img width="960" height="613" alt="image" src="https://github.com/user-attachments/assets/20c38a15-42c0-4ba6-a025-73cb89036e3f" />

## Setting Up the Pico
First, install MicroPython on your Pi Pico ([guide here](https://www.raspberrypi.com/documentation/microcontrollers/micropython.html)).

Clone this repository, and copy every file from the `src` folder onto your Pi Pico. There are several ways to access the Pico file system to do this. I personally use VSCode's MicroPico Extension which has a button on the bottom to "Toggle Mpy FS."

## Playing Songs
Put any number of songs in the **base/root directory** on your MicroSD card. I have a few in the `songs` folder, but the only one that demonstrates all three speakers is `morbing.txt`.

Put the SD card in while the Pico is unplugged. THEN plug in the Pico through USB.

Ideally, you'll have a constant LED while your first song loads up, and it'll turn off when done. SD card mounting is finicky, though. If you get a blinking LED, you might have just been unlucky, so try again.

Press Play to start the song and use the other two buttons to switch between them. Songs will be in alphabetical order.

## Writing Songs
This can be thought of as its own language. There are a few different commands you can use to control the speaker:

- `speaker <speaker_num>`: tells every command after it to use the specified speaker, where `speaker_num` can range from 0 to 2
- `bpm <bpm>`: tells the current speaker to play notes at `bpm` beats per minute
- `vol <volume>` or `volume <volume>`: change the volume of the current speaker, where `volume` can range from 0 to 9
- `<note> <duration>`: play a note for `duration` beats. Example: `c#4 2`. Both sharps and flats are supported.
- `r <duration>` or `rest <duration>`: rest for `duration` beats

What's most important to note is that **notes assigned to different speakers will play at the same time**. Add in rests if you want to play them sequentially.

Commands can be separated by commas, newlines, or both.

Anything not recognized as a command is simply skipped, so you can write song lyrics or comments to help keep your place.

### Tips

If you're like me and not musically inclined, it'll help to look up sheet music for the song you want to implement (and possibly also look up how to read said sheet music).

If two instruments are playing the same notes at the same time, you'll probably want to lower or raise one of them an octave. Otherwise, it won't sound like two separate sounds, since the speakers are the same.

It'll help to write your song in sections and test them individually before putting them all together. You can use `test_song.py` to play songs from your text files on your computer, and you can use `join_songs.py` to merge the text files together.

### A Disclaimer
This project should support songs of any reasonable length/tempo. However, the whole song is loaded into memory at once, and that memory is finite. Crazy complex songs with tens of thousands of notes might overload the Pico's memory. If this happens, you'll get a fast blinking light (something like 6 or 7 Hz) upon failure to load the song.

## What if I don't have a MicroSD card or mine won't work?
That's fine - you'll just have to copy song files over to your Pico manually.

Make a folder on your Pico file system called `songs` and copy the songs into it.

Then change the following lines in `main.py` (starting at line 31):

```    
mount_sd_card()
song_files = ["/sd/" + f for f in uos.listdir("/sd") if f.lower().endswith(".txt")]
```

to...

```
song_files = ["/songs/" + f for f in uos.listdir("/songs") if f.lower().endswith(".txt")]
```

Everything else should work the same.

## Why is this code so ass?
I made this as a Christmas gift and I started on December 15th

### Possible Improvements
- Figure out how to make the speaker mimic drum sounds
- Use multiple file pointers so the whole song doesn't have to be loaded into memory at once
- Have the program recover if the SD card is inserted too late
- Rewrite the project in C
