"""Genereert de timergeluiden in ../sounds/ (WAV, 44.1 kHz, 16-bit mono).

    python3 tools/make_sounds.py

tick.wav  korte piep voor de laatste 3 seconden (3-2-1)
go.wav    lange hoge piep: start WORK
rest.wav  twee dalende tonen: start REST
bell.wav  boksbel ding-ding-ding: workout klaar
"""
import os
import wave
import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'sounds')


def env(n, attack=0.003, release=0.03):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    e[:a] = np.linspace(0, 1, a) ** 2
    e[n - r:] = np.linspace(1, 0, r) ** 2
    return e


def beep(freq, dur, release=0.03):
    """Heldere 'pro timer'-piep: grondtoon + wat boventonen, licht verzadigd
    zodat hij door muziek heen snijdt zonder schel te worden."""
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * freq * t)
         + 0.30 * np.sin(2 * np.pi * 2 * freq * t)
         + 0.12 * np.sin(2 * np.pi * 3 * freq * t))
    x = np.tanh(1.8 * x / np.max(np.abs(x)))
    return x * env(len(t), release=release)


def bell_strike(base=740.0, dur=2.6):
    """Boksbel: inharmonische boventonen met elk een eigen uitsterftijd + aanslag."""
    t = np.arange(int(dur * SR)) / SR
    partials = [  # (verhouding, amplitude, uitsterftijd s)
        (0.50, 0.35, 1.6), (1.00, 1.00, 1.3), (1.19, 0.55, 1.0),
        (1.50, 0.40, 0.9), (2.00, 0.55, 0.8), (2.52, 0.35, 0.55),
        (2.66, 0.30, 0.5), (3.00, 0.22, 0.45), (4.07, 0.18, 0.3),
        (5.40, 0.12, 0.2),
    ]
    rng = np.random.default_rng(1)
    x = np.zeros_like(t)
    for ratio, amp, decay in partials:
        f = base * ratio * (1 + rng.uniform(-0.002, 0.002))
        beat = 1 + 0.08 * np.sin(2 * np.pi * rng.uniform(1.5, 4) * t)  # licht zweven
        x += amp * beat * np.exp(-t / decay) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    # metalen aanslag
    n = int(0.012 * SR)
    click = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.002 * SR))
    click = np.diff(click, prepend=0)  # hoogdoorlaat
    x[:n] += 0.6 * click
    x *= env(len(t), attack=0.0005, release=0.2)
    return x


def place(total, parts):
    out = np.zeros(int(total * SR))
    for start, sig in parts:
        i = int(start * SR)
        j = min(len(out), i + len(sig))
        out[i:j] += sig[: j - i]
    return out


def save(name, x, peak_db=-0.5):
    x = x / np.max(np.abs(x)) * 10 ** (peak_db / 20)
    pcm = (x * 32767).astype('<i2')
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(name, f'{len(x) / SR:.2f}s')


if __name__ == '__main__':
    save('tick.wav', beep(1568, 0.16))                         # G6
    save('go.wav', beep(2093, 0.80, release=0.12))             # C7, lang
    save('rest.wav', place(0.75, [(0, beep(1568, 0.30)),       # G6 -> C6
                                  (0.38, beep(1047, 0.36, release=0.08))]))
    bell = place(3.6, [(0, bell_strike()),
                       (0.42, bell_strike() * 0.9),
                       (0.84, bell_strike())])
    save('bell.wav', np.tanh(2.5 * bell / np.max(np.abs(bell))))  # luider, zonder clippen
