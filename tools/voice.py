"""The spoken lines of Antlerfall, made with the free Kokoro voices. Usage: python tools/voice.py <folder with the kokoro model>
Writes one small file per line to src/assets/voice and the words to src/lines.json."""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
SR = 24000
# who speaks: voice, speed, semitones, room, extra
WHO = {'wystan': ('Wystan', 'bm_lewis', .88, -1.5, .04, ''), 'maud': ('Maud', 'bf_emma', 1.06, -2.2, .03, ''), 'wood': ('The Old Wood', 'af_nicole', .86, -2, .34, 'twin'), 'king': ('The Drowned King', 'bm_george', .84, -5, .3, 'deep'), 'herald': ('The Old Herald', 'am_onyx', .86, -4, .16, 'deep')}
GHOST = lambda name, voice, st=0, sp=.92: (name, voice, sp, st, .42, 'ghost')
WHO |= {'ferryman': GHOST('A ferryman', 'bm_daniel', -1), 'child': GHOST('A child', 'af_sky', 3.5, .95), 'hunter': GHOST('A hunter', 'am_fenrir', -1), 'midwife': GHOST('A midwife', 'bf_isabella', -1), 'mason': GHOST('A mason', 'bm_fable', -2), 'widow': GHOST('A widow', 'bf_alice', 0, .86), 'eelwife': GHOST('An eel seller', 'bf_lily', 0, 1.02), 'baker': GHOST('A baker', 'am_puck', -1), 'guard': GHOST('A guard', 'am_michael', -1), 'scribe': GHOST('A scribe', 'af_kore', 0), 'gran': GHOST('A bell ringer', 'bf_emma', -3.5, .84), 'priest': GHOST('A priest', 'bm_george', 0, .86)}
L = {}
def say(who, **k):
    for i, t in k.items(): L[i] = (who, t)
# the opening
say('wood', o1='Get up, hunter. You have been dead long enough.', o2='Your king wears my antlers, and he will not lie down.', o4='Past the gate. Past everyone you ever hunted with.')
say('wystan', o3='Where is he?')
# first road
say('wystan', a1='I knew these wolves by name.', a4='Wystan.', a9="He'll receive me.", a11='I know.')
say('maud', a2='Mind your head, thorn boy!', a3="Maud. Last Bellwarden of Lanternrest. That's my bell. It's cracked, and so am I.", a5='A talker. Lovely.', a6='My gran sold eels in this market. Now the eels have the stall.', a7='Hear that? No birds. No frogs. Nothing sings this close to the gate.')
say('herald', a8='The King receives no one.', a10='He gave us. Gladly.')
# second
say('maud', b1="Deeper. It's always deeper. Nobody ever drowned upwards.", b4='He sold you? Your own king?', b8="He's sinking. That's not dying, that's leaving!")
say('wood', b2='Forty hunters, for one dry winter. I thought it a fair price.')
say('wystan', b3='He never asked us.', b5='Forty of us.', b7='Not deep enough.')
say('king', b6='Huntsman. I buried you.', b9='You cannot kill a promise.')
# third
say('maud', c1='He went under the roots. So we go under the roots. I will bring the bell.', c3='Did the trees just say sea?')
say('wood', c2='Each time he falls, I hold a little less of the sea. Do not stop now.')
say('herald', c4='Every time you strike him, the water climbs. Look behind you, huntsman.', c6='Ask the wood what it wants, when he is gone.')
say('wystan', c5="I don't look behind.")
# fourth
say('wystan', d1='The wood wants him dead.', d3="That's what worries me.", d6='A grudge.')
say('maud', d2='So do we!', d4='My gran rang this bell every dusk. It keeps them in their beds, she said. I always thought she meant us.')
say('king', d5='I held the sea on my back for a hundred years. What have you held?', d7='Then you hold the water, when I am gone.')
# fifth
say('maud', e1='If he dies, the sea comes in. If he lives, the wood eats us slowly. I hate this job.', e3="Oh, it doesn't like the bell. It really does not like the bell!")
say('wood', e2='That bell, warden. Leave it in the water.')
say('herald', e4='I had a name once. Do you remember it?', e6='Keep the bow.')
say('wystan', e5='Edric. You owe me a bow.')
# sixth, and the end
say('maud', f1='When the water comes, I ring, and you cut. I ring until my arms fall off.', f3='That is the most you have said all week.', f9="Not while I'm ringing, it isn't!")
say('wystan', f2="Don't stop. Whatever you hear.", f7='You could have asked.', f5='It never loved either of us.')
say('king', f4='Come, then. Let us see which of us the forest loved.', f6='I gave them you, so the children could live.')
say('wood', f8='The debt is void. The kingdom is mine.')
# after the story
say('wood', g1='I have older kings than him, little thorn.', g4='You are still mine, hunter. I only lent you out.', g7='Go further down. Something there still remembers the sun.')
say('maud', g2='How many kings does one forest need?', g5='Ignore it. It sulks.', g8='The village sent soup. I ate it. Sorry.')
say('wystan', g3="Let's count.", g6='Keep ringing.')
say('king', g9='Again, huntsman. The debt dreams me back.', g10='One more winter.')
say('herald', g11='Turn back. This is kindness.', g12='At last.')
# Maud in a fight and on the road
say('maud', m_f1='Here they come!', m_f2='Ring them in!', m_f3="Dinner's early, dogs!", m_f4='Stay behind me. Or in front. Just not under!', m_b1='Ha! Look at them pop!', m_b2='Remind me never to hug you.', m_b3='Now that is gardening!', m_l1='You are bleeding on my good boots. Drink something!', m_l2='Red water, Wystan! Now!', m_l3='Oi! Dead men do not get to die twice!', m_d1='Just resting. Just a small rest.', m_d2='Ow. Give me a moment.', m_u1='Right. Where was I?', m_u2='Up we get, old girl.', m_e1='That one has a name. Never a good sign.', m_e2='Big one! I call the left half!', m_r1='Oh, that is a pretty one. Is it cursed? It looks cursed.', m_r2='If you do not want it, I do.', m_w1='A hundred years of rain, and not one decent roof.', m_w2='You know what I miss? Chairs.', m_w3='Do you hear humming? No? Then neither do I.', m_w4='Lanternrest had a dance on nights like this. I was terrible at it.', m_x1='Get up. Get up, you stubborn weed.', m_x2='I leave you alone for one moment!')
say('wystan', w_e1='Rest now.', w_e2='Go home.', w_r1='This will do.')
# voices left behind at the old places
say('ferryman', lanterntree1='I lit one for every soul I rowed across. I ran out of oil before I ran out of souls.')
say('child', lanterntree2="Papa said to count the lanterns until he comes back. I am at nine thousand.")
say('hunter', skull1='We never hunted the old stag. We only asked him the way. He always told us.')
say('midwife', skull2='Oldhorn lay down here on the day the King put on his crown. The wood went quiet, the way a house does.')
say('mason', statue1='The King said, carve me kneeling. I asked him, to whom? He looked at the trees.')
say('widow', statue2='Forty wives lit forty candles. Nobody told us there was no need to wait up.')
say('eelwife', stalls1='Fresh eel! Fresh eel! Why is there water in the street?')
say('baker', stalls2='They paid me in wet coins that morning. I should have asked where they had been.')
say('guard', stair1='My orders were to guard the stair. Nobody ordered the tower to stay.')
say('scribe', stair2='I wrote the bargain down for him. Forty names. He signed before the first was dry.')
say('gran', bell1='Ring at dusk, girl. Not for the hour. For the trees. They must hear where the village ends.')
say('priest', bell2='We took the bells down to save the towers. That night, the forest walked in.')

def pitch(a, st): # deeper or higher at the same length
    if not st: return a
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + '/a.wav', a, SR); r = 2 ** (st / 12); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/a.wav', '-af', f'asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.5f}', d + '/b.wav'], check=True); return sf.read(d + '/b.wav')[0]
def room(a, wet, seed=3, sec=1.5):
    rng = np.random.default_rng(seed); n = int(SR * sec); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 4.2); ir[:int(.012 * SR)] = 0; ir = sosfilt(butter(2, [220, 3600], 'band', fs=SR, output='sos'), ir); ir /= np.sqrt((ir ** 2).sum()); b = np.pad(a, (0, n)); return b + wet * np.pad(fftconvolve(a, ir), (0, 1))[:len(b)]
def shape(a, st, wet, x):
    a = sosfilt(butter(2, 70, 'high', fs=SR, output='sos'), a); b = pitch(a, st)
    if x == 'twin': c = pitch(a, st - 5); n = int(.028 * SR); b = np.pad(b, (0, n)); b[n:n + len(c)] += .7 * c[:len(b) - n]
    if x == 'deep': c = pitch(a, st - 7); n = min(len(b), len(c)); b = b[:n] + .55 * c[:n]; b = np.tanh(b / np.abs(b).max() * 1.7)
    if x == 'ghost': b = sosfilt(butter(2, [260, 4200], 'band', fs=SR, output='sos'), b)
    b = room(b, wet); e = np.sqrt(np.convolve(b ** 2, np.ones(1200) / 1200, 'same')); loud = np.where(e > e.max() * .012)[0]; b = b[:min(len(b), loud[-1] + 2400)]; n = 1600; b[-n:] *= np.linspace(1, 0, n)
    v = np.sqrt((b[e[:len(b)] > e.max() * .2] ** 2).mean()); b = b / v * .13; k = np.abs(b); b = np.where(k > .6, np.sign(b) * (.6 + .35 * np.tanh((k - .6) / .35)), b); return b
if __name__ == '__main__':
    import kokoro_onnx
    d = os.path.expanduser(sys.argv[1]); only = set(sys.argv[2:]); K = kokoro_onnx.Kokoro(d + '/kokoro-v1.0.onnx', d + '/voices-v1.0.bin'); out = 'src/assets/voice'; os.makedirs(out, exist_ok=True); J = json.load(open('src/lines.json')) if os.path.exists('src/lines.json') else {}; J = {k: v for k, v in J.items() if k in L}
    for i, (who, text) in L.items():
        if only and i not in only or not only and i in J and J[i][1] == text and os.path.exists(f'{out}/{i}.ogg'): J[i] = J.get(i) or [who, text, 1]; continue
        name, voice, sp, st, wet, x = WHO[who]; a, r = K.create(text, voice=voice, speed=sp, lang='en-us' if voice[0] == 'a' else 'en-gb'); b = shape(np.asarray(a, float), st, wet, x); sf.write('/tmp/v.wav', b, SR)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/v.wav', '-c:a', 'libvorbis', '-q:a', '3', f'{out}/{i}.ogg'], check=True); J[i] = [who, text, round(len(b) / SR, 2)]
    J = {i: J[i] for i in L if i in J}; J['_who'] = {k: v[0] for k, v in WHO.items()}; json.dump(J, open('src/lines.json', 'w'), indent=0, ensure_ascii=False); print(len(J) - 1, 'lines', round(sum(v[2] for k, v in J.items() if k != '_who')), 'seconds')
