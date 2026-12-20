from machine import Pin
from utime import ticks_ms

class Button:
    last_edge_time = 0

    def __init__(self, pin, press_cb):
        self.gpio_pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.press_cb = press_cb

        # set up one interrupt for the button's edges (it's active low)
        self.gpio_pin.irq(self.handler, Pin.IRQ_RISING | Pin.IRQ_FALLING)

    def handler(self, _):
        # prevent the button from being pressed/released twice in a 10 ms interval
        if ticks_ms() - self.last_edge_time >= 10:
            self.last_edge_time = ticks_ms()
            # if button is down, do the press callback
            if self.gpio_pin.value() == 0:
                self.press_cb()