from pico_i2c_lcd import I2cLcd
from utime import ticks_ms

class ScrollingText:
    last_scroll_time = 0
    
    def __init__(self, text, lcd, row = 0, separation = 4, interval_ms = 500):
        self.lcd = lcd
        self.row = row
        self.interval = interval_ms

        # gets a buffer of the desired text, repeated enough times to fill the row
        # this will then be shifted around and printed later
        self.text = ""
        while len(self.text) < 16:
            self.text += (" " * separation + text)

    # call repeatedly in main loop
    def update(self):
        if ticks_ms() - self.last_scroll_time >= self.interval:
            self.last_scroll_time = ticks_ms()

            # shift everything 1 position left and print new text
            self.text = self.text[1:] + self.text[0]
            self.lcd.move_to(0, self.row)
            self.lcd.putstr(self.text[0:16])