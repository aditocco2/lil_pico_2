# Lil Pico 2

An IMPROVED music player / tone generator for the Pi Pico (2). Write songs on text files and play
them off an SD card using passive buzzers.

<img width="2268" height="2033" alt="image1" src="https://github.com/user-attachments/assets/32463a89-1332-46a6-9fd4-6d4e5769b8cb" />

[Video Demo](https://youtu.be/oRW5sp0r0k8)

## Background

The original [Lil Pico](https://github.com/aditocco2/lil_pico) was a rushed Christmas 2025 gift
conceptualized on 12/15. This year, I sought to improve it into what the project "should have been."
I made the following improvements:

- Cleaned up the code A LOT
- Implemented SD card recovery and resistance to "card swapping"
- Added an LCD screen to display the current song title and timestamp
- Gave the project a proper 3D-printed enclosure

## How it Works

Songs are written in a custom format, including each note's frequency, duration, volume, and 
assigned speaker. They are stored as `.txt` files in the root directory of the SD card.

When an SD card is inserted and mounted, the program reads a song file and translates it into a list
of commands for each speaker. It then keeps track of each note's intended duration as it plays each
speaker's notes simultaneously using PWM.

The program looks ahead to detect two notes of the same pitch right next to each other. If this is
the case, the first note is slightly shortened to avoid the two notes sounding like one.

Songs are ordered alphabetically by their title (filename). The Play/Pause, Previous, and Next
buttons control playback in the same way they would on a typical music player app.

## Materials

You will need the following to build the circuit:
- Raspberry Pi Pico (1 or 2 are both fine)
- MicroSD card (only tested to work with SanDisk, use off-brands at your own risk)
- MicroSD card breakout board (preferably 3.3V)
- 3 push buttons
- 3 passive buzzer speakers
- Jumper wires
- Breadboard

If you use the 3D printed enclosure, you will also need:
- 2 prototype/perf boards, 90 mm X 70 mm each
- 12 M2.5 screws (preferably 6 mm long)
- Soldering iron & 3D printer access

## Wiring

The pin choices I used are mainly left over from Lil Pico 1, where I optimized for the cleanest breadboard
arrangement. They don't make much sense now. You are free to wire components to the Pico however you want,
as long as it makes sense (use valid SPI and I2C pin arrangements, and keep the speaker pins on different
PWM slices). You can change the pins at the top of `pico\main.py`.

With that being said, here are the pins I used:

SD Card Breakout Board (SPI):
- SCK -> GPIO 2
- MOSI -> GPIO 3
- MISO -> GPIO 4
- CS -> GPIO 5
- VCC -> 3V3(OUT) (but use VBUS if your breakout board uses 5V)
- GND -> GND

LCD Display (I2C):
- SDA -> GPIO 26
- SCL -> GPIO 27
- VCC -> VBUS (but use 3V3(OUT) if your display uses 3.3V)
- GND -> GND

Buttons:
- Play/Pause -> GPIO 21
- Previous -> GPIO 16
- Next -> GPIO 22

Speakers:
- Speaker 0 -> GPIO 8
- Speaker 1 -> GPIO 10
- Speaker 2 -> GPIO 12

## Setting Up the Pico

First, install MicroPython on your Pi Pico 
([guide here](https://www.raspberrypi.com/documentation/microcontrollers/micropython.html)).

Clone this repository, and copy every file from the `pico` folder onto your Pi Pico over USB. 
There are several ways to access the Pico file system to do this. I personally use VSCode's 
MicroPico extension, which shows the board's file system underneath your current project folder.

## Writing Songs
This can be thought of as its own language. There are a few different commands you can use to control the speakers:

- `speaker <speaker_num>`: tells every command after it to use the specified speaker, where `speaker_num` can range from 0 to 2
- `bpm <bpm>`: tells the current speaker to play notes at `bpm` beats per minute
- `vol <volume>` or `volume <volume>`: change the volume of the current speaker, where `volume` can range from 0 to 9
- `<note> <duration>`: play a note for `duration` beats. Example: `c#4 2`. Both sharps and flats are supported.
- `r <duration>` or `rest <duration>`: rest for `duration` beats

What's most important to note is that **notes assigned to different speakers will play at the same time**. Add in rests if you want to play them sequentially.

Commands can be separated by commas, newlines, or both.

Anything not recognized as a command is simply skipped, so you can write song lyrics or comments to help keep your place.

## Tips

If you're like me and not musically inclined, it'll help to look up sheet music for the song you want to implement (and possibly also look up how to read said sheet music).

If two instruments are playing the same notes at the same time, you'll probably want to lower or raise one of them an octave. Otherwise, it won't sound like two separate sounds, since the speakers are the same.

It'll help to write your song in sections and test them individually before putting them all together. You can use `test_song.py` (in the `pc` folder) to play songs from your text files on your computer, and you can use `join_songs.py` to merge the text files together.

## Playing Songs

Put any number of songs in the **base/root directory** on your MicroSD card. I have a few in the `pc` folder, but the only one that demonstrates all three speakers is `morbing.txt`.

Plug in the Pico through USB and insert the SD card.

## Soldering and 3D Printing

This project does not use a custom PCB; two prototype boards were used instead. The Pi Pico 2 and SD card go on the bottom prototype board, and the buttons, speakers, and LCD go on the top prototype board.

I soldered the components first and built the 3D model around them, but you probably would want to do it the other way around
now that the model is made. The models for the enclosure are in the `models` folder. Refer to the images below to see how components are arranged.

My soldering job was absolutely horrendous for this. Do your due diligence and look up some perf-board soldering tutorials so you don't suffer the same fate.

<img width="300" height="168" alt="PXL_20261217_054253614" src="https://github.com/user-attachments/assets/ced5f402-9462-459a-a3a1-d782a1437abc" />
<img width="300" height="168" alt="PXL_20261217_060853875" src="https://github.com/user-attachments/assets/9ec28136-25a6-45e5-8149-9a0b45f7ac6f" />
<img width="300" height="168" alt="PXL_20261221_184957306" src="https://github.com/user-attachments/assets/131e0343-baf9-49c0-bd1b-74da88e3dea8" />

## A Disclaimer
This project should support songs of any reasonable length/tempo. However, the whole song is loaded into memory at once, and that memory is finite. Crazy complex songs with tens of thousands of notes might overload the Pico's memory and cause it to crash.
