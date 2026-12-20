from machine import Pin, PWM, Timer

# 10 volume levels (0-10)
# duty cycle is an 16 bit unsigned integer from 0 to 65535, peaking at 50%
duty_lut = [0, 455, 1441, 2833, 4591, 6712, 9228, 12223, 15894, 20783, 32768]

class Speaker:
    def __init__(self, pin):
        self.pwm = PWM(Pin(pin, Pin.OUT))
        self.timer = Timer(-1, mode=Timer.ONE_SHOT)
        self.set_volume(5)

    def set_volume(self, volume):
        if volume < 0:
            volume = 0
        if volume > 10:
            volume = 10
        self.duty = duty_lut[volume]

    # timer callbacks require an argument but idc about that
    def stop(self, _=None):
        self.pwm.deinit()

    def play_tone(self, freq, duration_ms):
        if(freq > 0):
            self.timer.deinit()
            self.timer.init(period = duration_ms - 1, callback = self.stop)
            self.pwm.freq(freq)
            self.pwm.duty_u16(self.duty)
        