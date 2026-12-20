from machine import Pin, I2C, SPI
from sdcard import SDCard
from pico_i2c_lcd import I2cLcd
from scrolling_text import ScrollingText
from button import Button
from player import Player
import uos
import vfs

# LCD I2C pins/address/dimensions
SDA_PIN = 26
SCL_PIN = 27
I2C_ADDR = 0x27

# SD card SPI pins
CS_PIN = 5
MISO_PIN = 4
MOSI_PIN = 3
SCK_PIN = 2

# Button pins
PLAY_PAUSE_PIN = 21
PREVIOUS_PIN = 16
NEXT_PIN = 22

# speaker pins (must be separated by at least 2)
SPEAKER_PINS = [8, 10, 12]

# ---------------------------------------------- (user config ends here)

# flags set from timer callbacks
play_pause_flag = False
prev_flag = False
next_flag = False

def main():
    global play_pause_flag, prev_flag, next_flag

    i2c = I2C(1, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN), freq=400000)
    lcd = I2cLcd(i2c, I2C_ADDR, 2, 16)

    cs = Pin(CS_PIN, Pin.OUT, value=1)
    spi = SPI(0, sck=Pin(SCK_PIN), mosi=Pin(MOSI_PIN), miso=Pin(MISO_PIN))

    play_pause_btn = Button(PLAY_PAUSE_PIN, play_pause_cb)
    prev_btn = Button(PREVIOUS_PIN, prev_cb)
    next_btn = Button(NEXT_PIN, next_cb)

    player = Player(SPEAKER_PINS)

    # states for FSM
    MOUNT_SD = 0
    LOAD_SONG = 1
    PLAYING = 2
    state = MOUNT_SD
    put_sd_card_message(lcd)

    i = 0
    while i == 0:

        if state == MOUNT_SD:
            try:
                # unmount the SD card if it's already mounted
                try:
                    uos.umount("/sd")
                except:
                    pass
                # mount the SD card
                sd = SDCard(spi, cs)
                uos.mount(vfs.VfsFat(sd), "/sd")
                # Get all text files from SD card
                song_files = [f for f in uos.listdir("/sd") if f.lower().endswith(".txt")]
                song_files = sorted(song_files)
                song_index = 0
                state = LOAD_SONG
            except OSError as e:
                state = MOUNT_SD

        if state == LOAD_SONG:
            lcd.clear()
            lcd.move_to(0, 0)
            lcd.putstr("Loading...")
            try:
                filename = song_files[song_index]
                player.load_song("/sd/" + filename)
                # on success loading song, print the title on the screen
                # get only the filename (no extension)
                song_name, _ = filename.rsplit(".", 1)
                # if the message is long, scroll it
                if len(song_name) > 16:
                    scrolling = True
                    title = ScrollingText(song_name, lcd, interval_ms=500)
                else:
                    scrolling = False
                    lcd.clear()
                    lcd.move_to(0, 0)
                    lcd.putstr(song_name)
                # then let the song play and move on
                player.unpause()
                last_timestamp_update = -1000
                state = PLAYING
            except (OSError, IndexError):
                put_sd_card_message(lcd)
                state = MOUNT_SD

        if state == PLAYING:
            player.update()
            if scrolling:
                title.update()

            if play_pause_flag:
                player.toggle_pause()
                play_pause_flag = False

            if next_flag:
                player.pause()
                song_index = (song_index + 1) % len(song_files)
                state = LOAD_SONG
                next_flag = False

            if player.song_has_ended():
                song_index = (song_index + 1) % len(song_files)
                state = LOAD_SONG

            # Previous song skipping works like most music apps here
            # If you press it in the middle of the song it resets  
            # If you press it at the beginning it goes to previous track
            if prev_flag:
                if player.get_time_ms() > 5000:
                    last_timestamp_update = -1000
                    player.reset_song()
                else:
                    player.pause()
                    song_index = (song_index - 1) % len(song_files)
                    state = LOAD_SONG
                prev_flag = False

            # update the timestamp every second
            now = player.get_time_ms()
            if now - last_timestamp_update >= 1000:
                last_timestamp_update = now
                stamp = to_timestamp(now)
                lcd.move_to(0, 1)
                lcd.putstr(stamp)

def play_pause_cb():
    global play_pause_flag
    play_pause_flag = True

def prev_cb():
    global prev_flag
    prev_flag = True

def next_cb():
    global next_flag
    next_flag = True

def put_sd_card_message(lcd):
    lcd.clear()
    lcd.move_to(0, 0)
    lcd.putstr("Waiting for")
    lcd.move_to(0, 1)
    lcd.putstr("SD card...")  

def to_timestamp(ms):
    seconds = ms // 1000
    minutes = seconds // 60
    seconds = seconds % 60
    timestamp = f"{minutes}:{seconds:02d}"
    return timestamp

if __name__ == "__main__":
    main()