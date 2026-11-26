"""The NES's sound chip (the 2A03's APU), enough of it to play back one channel's register writes as a sample: its
two square channels, its triangle and its noise, with their envelopes, length counters, sweeps and linear counter,
clocked by the frame counter's four steps (mod/tools/nes_turtles.py: a sound effect of the NES game alone, taken
from the writes of the channel it plays on while the music is kept off it)."""
import numpy as np

CPU = 1789773
LENGTHS = [10, 254, 20, 2, 40, 4, 80, 6, 160, 8, 60, 10, 14, 12, 26, 14,
           12, 16, 24, 18, 48, 20, 96, 22, 192, 24, 72, 26, 16, 28, 32, 30]
NOISE_PERIODS = [4, 8, 16, 32, 64, 96, 128, 160, 202, 254, 380, 508, 762, 1016, 2034, 4068]
DUTIES = [[0, 1, 0, 0, 0, 0, 0, 0], [0, 1, 1, 0, 0, 0, 0, 0], [0, 1, 1, 1, 1, 0, 0, 0], [1, 0, 0, 1, 1, 1, 1, 1]]
TRIANGLE = list(range(15, -1, -1)) + list(range(16))
QUARTER = 7457                  # (the frame counter's quarter frame, in CPU cycles: envelopes and the linear counter)


class Envelope:
    def __init__(self):
        self.start, self.divider, self.decay = False, 0, 0
        self.loop = self.constant = False
        self.volume = 0

    def clock(self):
        if self.start:
            self.start, self.decay, self.divider = False, 15, self.volume
        elif self.divider == 0:
            self.divider = self.volume
            if self.decay:
                self.decay -= 1
            elif self.loop:
                self.decay = 15
        else:
            self.divider -= 1

    def level(self):
        return self.volume if self.constant else self.decay


class Channel:
    """one channel: 'square1', 'square2', 'triangle' or 'noise'"""
    def __init__(self, kind):
        self.kind = kind
        self.env = Envelope()
        self.length = 0
        self.halt = False
        self.timer = 0
        self.duty = 0
        self.step = 0
        self.phase = 0.0
        self.sweep = (False, 0, False, 0)
        self.sweep_divider, self.sweep_reload = 0, False
        self.lfsr, self.mode = 1, False
        self.linear, self.linear_reload, self.linear_value = 0, False, 0
        self.enabled = True

    def write(self, register, value):
        r = register & 3
        if self.kind in ('square1', 'square2'):
            if r == 0:
                self.duty = value >> 6
                self.halt = self.env.loop = bool(value & 0x20)
                self.env.constant = bool(value & 0x10)
                self.env.volume = value & 15
            elif r == 1:
                self.sweep = (bool(value & 0x80), (value >> 4) & 7, bool(value & 8), value & 7)
                self.sweep_reload = True
            elif r == 2:
                self.timer = (self.timer & 0x700) | value
            else:
                self.timer = (self.timer & 0xFF) | (value & 7) << 8
                if self.enabled:
                    self.length = LENGTHS[value >> 3]
                self.env.start = True
                self.step = 0
        elif self.kind == 'triangle':
            if r == 0:
                self.halt = bool(value & 0x80)
                self.linear_value = value & 0x7F
            elif r == 2:
                self.timer = (self.timer & 0x700) | value
            elif r == 3:
                self.timer = (self.timer & 0xFF) | (value & 7) << 8
                if self.enabled:
                    self.length = LENGTHS[value >> 3]
                self.linear_reload = True
        else:
            if r == 0:
                self.halt = self.env.loop = bool(value & 0x20)
                self.env.constant = bool(value & 0x10)
                self.env.volume = value & 15
            elif r == 2:
                self.mode = bool(value & 0x80)
                self.timer = NOISE_PERIODS[value & 15]
            elif r == 3:
                if self.enabled:
                    self.length = LENGTHS[value >> 3]
                self.env.start = True

    def quarter(self):
        if self.kind == 'triangle':
            if self.linear_reload:
                self.linear = self.linear_value
            elif self.linear:
                self.linear -= 1
            if not self.halt:
                self.linear_reload = False
        else:
            self.env.clock()

    def half(self):
        if self.length and not self.halt:
            self.length -= 1
        if self.kind in ('square1', 'square2'):
            on, period, negate, shift = self.sweep
            change = self.timer >> shift
            target = self.timer + (-change - (1 if self.kind == 'square1' else 0) if negate else change)
            if self.sweep_divider == 0 and on and shift and self.timer >= 8 and target <= 0x7FF:
                self.timer = max(target, 0)
            if self.sweep_divider == 0 or self.sweep_reload:
                self.sweep_divider, self.sweep_reload = period, False
            else:
                self.sweep_divider -= 1

    def run(self, cycles):
        """its output (0 to 15) after 'cycles' CPU cycles more"""
        if self.kind in ('square1', 'square2'):
            period = 2 * (self.timer + 1)
            self.phase += cycles
            steps, self.phase = divmod(self.phase, period)
            self.step = (self.step + int(steps)) & 7
            silent = self.length == 0 or self.timer < 8 or self.timer > 0x7FF
            return 0 if silent else DUTIES[self.duty][self.step] * self.env.level()
        if self.kind == 'triangle':
            if self.length and self.linear and self.timer >= 2:
                period = self.timer + 1
                self.phase += cycles
                steps, self.phase = divmod(self.phase, period)
                self.step = (self.step + int(steps)) & 31
            return TRIANGLE[self.step]
        period = max(self.timer, 1) * 1.0
        self.phase += cycles
        clocks, self.phase = divmod(self.phase, period)
        for _ in range(int(clocks)):
            bit = (self.lfsr ^ (self.lfsr >> (6 if self.mode else 1))) & 1
            self.lfsr = (self.lfsr >> 1) | bit << 14
        return 0 if self.length == 0 or self.lfsr & 1 else self.env.level()


def render(kind, writes, start, end, rate=22050):
    """a channel's sound from CPU cycle 'start' to 'end', its writes [(cycle, register, value)] played in order
    (register 0 to 3 of the channel's four; 0x15 the chip's enable): 8-bit unsigned samples at 'rate'"""
    channel = Channel(kind)
    writes = sorted(writes)
    at, index = start, 0
    next_quarter, quarter_count = start + QUARTER, 0
    per_sample = CPU / rate
    out = np.zeros(int((end - start) / per_sample), dtype=np.float32)
    bit = {'square1': 1, 'square2': 2, 'triangle': 4, 'noise': 8}[kind]
    for i in range(len(out)):
        t = start + (i + 1) * per_sample
        while index < len(writes) and writes[index][0] <= t:
            cycle, register, value = writes[index]
            if register == 0x15:
                channel.enabled = bool(value & bit)
                if not channel.enabled:
                    channel.length = 0
            else:
                channel.write(register, value)
            index += 1
        while next_quarter <= t:
            channel.quarter()
            quarter_count += 1
            if quarter_count % 2 == 0:
                channel.half()
            next_quarter += QUARTER
        level = channel.run(t - at)
        at = t
        out[i] = level / 15.0
    return out


def high_pass(samples, rate, cutoff=90.0):
    """the NES's output filter's first stage (about 90 Hz): its sound about the middle"""
    a = 1.0 / (1.0 + 2 * np.pi * cutoff / rate)
    out = np.zeros_like(samples)
    previous_in = previous_out = 0.0
    for i, x in enumerate(samples):
        previous_out = a * (previous_out + x - previous_in)
        previous_in = x
        out[i] = previous_out
    return out


def to_unsigned(samples):
    """8-bit unsigned, its loudest at nine tenths"""
    out = samples.astype(np.float32)
    peak = np.abs(out).max() if len(out) else 0
    if peak > 0:
        out = out / peak * 0.9
    return np.clip(out * 127 + 128, 0, 255).astype(np.uint8)
