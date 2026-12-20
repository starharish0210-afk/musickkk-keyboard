import time
import board
import touchio
import digitalio
import analogio
import rotaryio
import neopixel
import usb_midi
import adafruit_midi
from adafruit_midi.note_on import NoteOn
from adafruit_midi.note_off import NoteOff
from adafruit_midi.control_change import ControlChange

# sends MIDI over usb
midi = adafruit_midi.MIDI(midi_out=usb_midi.ports[1], out_channel=0)

# touch keys (GP13 to GP7), each one plays a note
key_pins = [board.IO13, board.IO12, board.IO11, board.IO10, board.IO9, board.IO8, board.IO7]
key_notes = [60, 61, 62, 63, 64, 65, 66]

keys = []
for pin in key_pins:
    key = touchio.TouchIn(pin)
    key.threshold = key.raw_value + 400  # change this if the keys are too sensitive
    keys.append(key)
key_was_down = [False] * 7

# 3 switches (GP4, GP5, GP6), other leg goes to ground
switch_pins = [board.IO4, board.IO5, board.IO6]
switch_notes = [72, 73, 74]

switches = []
for pin in switch_pins:
    sw = digitalio.DigitalInOut(pin)
    sw.direction = digitalio.Direction.INPUT
    sw.pull = digitalio.Pull.UP
    switches.append(sw)
switch_was_down = [False] * 3

# sliders (GP2 and GP1)
sliders = [analogio.AnalogIn(board.IO2), analogio.AnalogIn(board.IO1)]
slider_cc = [20, 21]
slider_last = [0, 0]

# encoder on TX and RX, turning it changes the volume
encoder = rotaryio.IncrementalEncoder(board.TX, board.RX)
last_position = encoder.position
volume = 64

# 3 leds on GP3
pixels = neopixel.NeoPixel(board.IO3, 3, brightness=0.3, pixel_order=neopixel.GRB)

while True:
    # touch keys
    for i in range(7):
        down = keys[i].value
        if down and not key_was_down[i]:
            midi.send(NoteOn(key_notes[i], 100))
        if not down and key_was_down[i]:
            midi.send(NoteOff(key_notes[i], 0))
        key_was_down[i] = down

    # switches
    for i in range(3):
        down = not switches[i].value
        if down and not switch_was_down[i]:
            midi.send(NoteOn(switch_notes[i], 100))
        if not down and switch_was_down[i]:
            midi.send(NoteOff(switch_notes[i], 0))
        switch_was_down[i] = down

    # sliders (adc is 0 to 65535, midi is 0 to 127)
    for i in range(2):
        value = sliders[i].value * 127 // 65535
        if abs(value - slider_last[i]) > 1:
            slider_last[i] = value
            midi.send(ControlChange(slider_cc[i], value))

    # encoder
    position = encoder.position
    if position != last_position:
        volume = volume + (position - last_position) * 2
        volume = max(0, min(127, volume))
        last_position = position
        midi.send(ControlChange(7, volume))

    # leds light up when any key or switch is pressed
    if any(key_was_down) or any(switch_was_down):
        pixels.fill((0, 80, 255))
    else:
        pixels.fill((0, 0, 20))

    time.sleep(0.005)
