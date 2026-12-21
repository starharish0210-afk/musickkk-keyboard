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

# 3 switches (SWITCH 1 = GP3, SWITCH 2 = GP4, SWITCH 3 = GP6), other leg goes to ground
switch_pins = [board.IO3, board.IO4, board.IO6]
switch_notes = [72, 73, 74]

switches = []
for pin in switch_pins:
    sw = digitalio.DigitalInOut(pin)
    sw.direction = digitalio.Direction.INPUT
    sw.pull = digitalio.Pull.UP
    switches.append(sw)
switch_was_down = [False] * 3

# sliders (SLIDER_1 = GP1, SLIDER_2 = GP2)
sliders = [analogio.AnalogIn(board.IO1), analogio.AnalogIn(board.IO2)]
slider_cc = [20, 21]
slider_last = [0, 0]

# encoder on TX (ENC1_A, GPIO43) and RX (ENC1_B, GPIO44), turning it changes the volume
encoder = rotaryio.IncrementalEncoder(board.TX, board.RX)
last_position = encoder.position
volume = 64

# 3 leds on GP5
pixels = neopixel.NeoPixel(board.IO5, 3, brightness=0.3, pixel_order=neopixel.GRB)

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
