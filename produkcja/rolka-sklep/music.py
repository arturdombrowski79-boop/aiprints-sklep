# spokojny podkład (pad + delikatne „dzwonki”), syntezowany, bez licencji: python3 music.py <sekundy> <out.wav>
import numpy as np, wave, sys
SR = 48000; DUR = float(sys.argv[1]); N = int(SR * DUR); out = np.zeros((N, 2))
f = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 67]]  # Cmaj7 Am7 Fmaj7 G
bar = 4 * 60 / 72; rng = np.random.default_rng(3)
for k in range(int(DUR / bar) + 1):
    s = int(k * bar * SR); n = min(int((bar + 1.5) * SR), N - s)
    if n <= 0: break
    tt = np.arange(n) / SR; ch = chords[k % 4]
    e = np.minimum(1, tt / 1.2) * np.clip((bar + 1.5 - tt) / 1.5, 0, 1)
    for i, m in enumerate(ch):
        ph = rng.random() * 6.28; det = 1 + 0.002 * (i - 1.5)
        v = (np.sin(2 * np.pi * f(m) * det * tt + ph) + .25 * np.sin(2 * np.pi * f(m) * 2 * tt)) * e * .06
        pan = .3 + .4 * (i / 3); out[s:s + n, 0] += v * (1 - pan); out[s:s + n, 1] += v * pan
    b = np.sin(2 * np.pi * f(ch[0] - 24) * tt) * e * .10; out[s:s + n] += b[:, None]
    for j in range(4):  # dzwonki – arpeggio na ćwierćnutach, cicho
        sj = s + int(j * bar / 4 * SR * 1.0) + int(bar / 8 * SR) * (j % 2)
        nj = min(int(1.6 * SR), N - sj)
        if nj <= 0 or rng.random() < .35: continue
        tj = np.arange(nj) / SR; m = ch[(j * 2 + k) % 4] + 12
        v = np.sin(2 * np.pi * f(m) * tj) * np.exp(-tj * 2.5) * np.minimum(1, tj / .005) * .05
        pan = rng.random(); out[sj:sj + nj, 0] += v * (1 - pan); out[sj:sj + nj, 1] += v * pan
fade = np.ones(N); fi = int(2 * SR); fade[:fi] = np.linspace(0, 1, fi); fade[-int(4 * SR):] = np.linspace(1, 0, int(4 * SR))
out *= fade[:, None]; out /= np.abs(out).max() / .7
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
