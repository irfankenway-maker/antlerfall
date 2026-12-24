"""The spoken lines of Antlerfall, made with the free Kokoro voices. Usage: python tools/voice.py <folder with the kokoro model>
Writes one small file per line to src/assets/voice and the words to src/lines.json."""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
SR = 24000
# who speaks: voice, speed, semitones, room, extra
WHO = {'wystan': ('Wystan', 'bm_lewis', .88, -1.5, .04, ''), 'maud': ('Maud', 'bf_emma', 1.06, -2.2, .03, ''), 'wood': ('The Old Wood', 'af_nicole', .86, -2, .34, 'twin'), 'king': ('The Drowned Stag King', 'bm_george', .84, -5, .3, 'deep'), 'herald': ('The Old Herald', 'am_onyx', .86, -4, .16, 'deep')}
GHOST = lambda name, voice, st=0, sp=.92: (name, voice, sp, st, .42, 'ghost')
WHO |= {'ferryman': GHOST('A ferryman', 'bm_daniel', -1), 'child': GHOST('A child', 'af_sky', 3.5, .95), 'hunter': GHOST('A hunter', 'am_fenrir', -1), 'midwife': GHOST('A midwife', 'bf_isabella', -1), 'mason': GHOST('A mason', 'bm_fable', -2), 'widow': GHOST('A widow', 'bf_alice', 0, .86), 'eelwife': GHOST('An eel seller', 'bf_lily', 0, 1.02), 'baker': GHOST('A baker', 'am_puck', -1), 'guard': GHOST('A guard', 'am_michael', -1), 'scribe': GHOST('A scribe', 'af_kore', 0), 'gran': GHOST('A bell ringer', 'bf_emma', -3.5, .84), 'priest': GHOST('A priest', 'bm_george', 0, .86)}
WHO |= {'nan': ('Nan Eelwife', 'bf_lily', .92, -2.5, .03, ''), 'tam': ('Tam the boatman', 'bm_fable', .86, -2.5, .03, ''), 'pip': ('Pip', 'af_sky', 1.0, 3.2, .03, ''), 'hild': ('Hild the smith', 'af_kore', .94, -3, .03, ''), 'ysolt': ('Ysolt the healer', 'bf_alice', .84, -1.5, .03, ''), 'osric': ('Osric', 'bm_daniel', .92, -2, .03, ''), 'wenna': ('Wenna', 'bf_isabella', 1.0, .8, .03, ''), 'col': ('Col the baker', 'am_puck', 1.0, -1, .03, ''), 'agnes': ('Agnes the midwife', 'bf_emma', .86, 1, .03, ''), 'brand': ('Brand', 'am_fenrir', .96, -1, .03, ''), 'isa': ('Isa', 'af_heart', 1.0, 0, .03, ''), 'rafe': ('Rafe', 'am_michael', .92, .5, .03, ''), 'lostm': ('A trapped voice', 'am_echo', 1.05, 0, .12, ''), 'lostf': ('A trapped voice', 'af_bella', 1.05, 0, .12, '')}
L = {}
def say(who, **k):
    for i, t in k.items(): L[i] = (who, t)
# the opening
say('wood', o0='Again, then, hunter. He is still down there.', o1='Get up, hunter. You have been dead long enough.', o2='Your king wears my antlers, and he will not lie down.', o4='Past the gate. Past everyone you ever hunted with.')
say('wystan', o3='Where is he?')
# first road
say('wystan', a1='I knew these wolves by name.', a4='Wystan.', a9="He'll receive me.", a11='I know.')
say('maud', a2='Mind your head, thorn boy!', a3="Maud. Last Bellwarden of Lanternrest. That's my bell. Nobody else touches it.", a5='A talker. Lovely.', a6='My mother sold eels in this market. Now the eels have the stall.', a7='Hear that? No birds. No frogs. Nothing sings this close to the gate.')
say('herald', a8='The King of Merrowen receives no one.', a10='He gave us. Gladly.')
# second
say('maud', b1="Deeper. It's always deeper. Nobody ever drowned upwards.", b4='He sold you? Your own king?', b8="He's sinking. That's not dying, that's leaving!")
say('wood', b2='Forty hunters, for one dry winter. I thought it a fair price.')
say('wystan', b3='He never asked us.', b5='Forty of us.', b7='Not deep enough.')
say('king', b6='Huntsman. I buried you.', b9='You cannot kill a promise.')
# third
say('maud', c1="He went under the roots. So we go under the roots. I'll bring the bell.", c3="Did the trees just say it's nothing? It's never nothing.")
say('wood', c2='There is water in your boots, little thorn. It is nothing. Go on.')
say('herald', c4='He holds back the sea, huntsman. Every time you strike him, it climbs. Look behind you.', c6='Ask the wood what it wants, when he is gone.')
say('wystan', c5="I don't look behind.")
# fourth
say('wystan', d1='The wood wants him dead.', d3="That's what worries me.", d6='A grudge.')
say('maud', d2='So do we!', d4='My gran rang this bell every dusk. It keeps them in their beds, she said. I always thought she meant us.')
say('king', d5='I have held the sea on my back for thirty years. What have you held?', d7='Then you hold the water, when I am gone.')
# fifth
say('maud', e1='If he dies, the sea comes in. If he lives, the wood eats us slowly. And nobody asked the village.', e3="It's afraid of the bell. All this time, it was afraid of the bell.")
say('wood', e2='That bell, warden. Leave it in the water.')
say('herald', e4='I had a name once. Do you remember it?', e6='Keep the bow.')
say('wystan', e5='Edric. You owe me a bow.')
# sixth, and the end
say('maud', f1="When the water comes, I'll ring, and you cut. My gran did it alone, once. I've got you.", f3="That's the most you've said all week.", f9="Not while I'm ringing, it isn't!")
say('wystan', f2="Don't stop. Whatever you hear.", f7='You could have asked.', f5='It never loved either of us.', f10='It was never yours.')
say('king', f4='Come, then. Let us see which of us the forest loved.', f6='I gave it forty of you, so the children could live.')
say('wood', f8='The debt is void. The kingdom is mine.')
# after the story
say('wood', g1='I have older kings than him, little thorn.', g4='You are still mine, hunter. I only lent you out.', g7='Go further down. Something there still remembers the sun.')
say('maud', g2='How many kings does one forest need?', g5='Ignore it. It sulks.', g8='The village sent soup. I ate it. Sorry.')
say('wystan', g3="Let's count.", g6='Keep ringing.')
say('king', g9='Again, huntsman. The debt dreams me back.', g10='One more winter.')
say('herald', g11='Turn back. This is kindness.', g12='At last.')
say('king', g15='The sea asks after you.', g16='Tell it I kept the winter out.', g17='I dreamed I was a man. You were there.', g18='Wake me gently, next time.', g19='How deep will you follow me?', g21='Good. I was lonely.')
say('wystan', g20='Deeper.')
say('herald', g13='There is no King behind this gate now. I stay anyway.', g14='Then whom do I announce?', g22='I counted you all in, that morning. Forty.', g23='One short.', g24='I have forgotten the words. Fight me anyway.', g25='That was well said.')
# the White Reach
say('wystan', i1='The sea stops here.', i4='She carries their dead.', i6='Put them down. It is over.', i9='Then we ask her to stop.', i10='Rest, old one.', i11='She is looking for a grave.', i13='We dig.', i15='The same water.')
say('maud', i2="My gran said giants walked out on it and lay down. I thought that was a bedtime story.", i3="Under the snow! Wystan, they're under the snow!", i5="All of them? Where is she taking them?", i7="Look. The candles are going out, one by one. I think that's good.", i8="She's walking again. Nobody told her they're all gone.", i12="What happens when she finds one big enough?", i14="Nothing that size should ever have to be afraid. What were they running from?")
# when he comes back from a death to the same lord
say('herald', t_h1='Again?', t_h2='You came back wet.', t_h3='The answer is still no.')
say('king', t_k1='Still standing, huntsman?', t_k2='I can drown you all night.', t_k3='You are late.')
# Maud in a fight and on the road
say('maud', m_f1='Here they come!', m_f2='Ring them in!', m_f3="Dinner's early, dogs!", m_f4='Stay behind me. Or in front. Just not under!', m_b1='Ha! Look at them pop!', m_b2='Remind me never to hug you.', m_b3='Now that is gardening!', m_l1="You're bleeding on my good boots. Drink something!", m_l2='Red water, Wystan! Now!', m_l3="Oi! Dead men don't get to die twice!", m_d1='Just resting. Just a small rest.', m_d2='Ow. Give me a moment.', m_u1='Right. Which one of you did that?', m_u2='Up we get, old girl.', m_e1='That one has a name. Never a good sign.', m_e2='Big one! I call the left half!', m_r1="Oh, that's a pretty one. Is it cursed? It looks cursed.", m_r2="If you don't want it, I'll have it.", m_w1='Thirty years of rain, and not one decent roof.', m_w2='You know what I miss? Chairs.', m_w3='Do you hear humming? No? Then neither do I.', m_w4="We used to dance on nights like this. The baker's boy was the best of us. He's down here somewhere.", m_x1='Get up. Get up, you stubborn weed.', m_x2='I leave you alone for one moment!')
say('wystan', v_d1='Go. I will stand.', v_d2='A moment.', v_u1='Again.', v_u2='Not done yet.', v_x1='Maud!', v_x2='Get up, Bellwarden. The bell is heavy.', v_b1='Loud.', v_b2='They heard that one in the capital.', v_s2='I will try to keep up.', v_l1='Maud. Drink.', v_l2='You are bleeding.', v_l3='Behind me. Now.')
say('maud', v_s1='My turn in front, then. Mind the swing, Wystan.')
say('wystan', w_e1='Rest now.', w_e2='Go home.', w_r1='This will do.')
# Lanternrest, the last village
say('maud', hv1='There. Lanternrest. Mind the third plank.', hv3='Every road you win back, we light another lantern. That is the rule now.', hb1="Hear that? My gran's bell. Nobody has rung her since the water came.", m_h1='Home! Somebody put the kettle on!', m_h2='Look at it. You can see it from the marsh now.', m_h3='Wipe your boots, thorn boy.', m_c1="There's someone in those roots!", m_c2="Hold on! We're coming!")
say('wystan', hv2='It was brighter once.', w_p1='Forty.')
say('pip', pip1="You're the thorn man! I count the lanterns. It's my job.", pip2="There's one for every hunter who didn't come home. How many is that?", pip3="When it's all lit, Papa will see it from wherever he is.", pip4="Forty! It's forty! I counted twice!")
say('nan', nan1='Everything the water takes, it brings back to me. For a price, love.', nan2='That one bit me on the way out. It must be good.', nan3="No refunds. The river doesn't give them either.")
say('tam', tam1="Boat's dry, more or less. Where are we going?", tam2="I row you out, you walk back. That's the arrangement.", tam3="The wood has moved again. It does that when it's worried.")
say('hild', hild0='About time! Those roots have no manners.', hild1='My forge! Cold as a fish. Give me a minute, and give me that blade.', hild2='Who sharpened this? A goose?', hild3='Amber in the steel. Old trick. The wood hates it.')
say('ysolt', ysolt0='Slowly, hunter. My knees grew into that.', ysolt1='The red water is only berries and stubbornness. I can make it stronger.', ysolt2='Show me your hands. No, the ones under the blood.', ysolt3='You are not dead. I have checked.')
say('osric', osric1="I guarded the wrong door for thirty years. I'd like to try this one.", osric2='All quiet on the south stilts, sir.')
say('wenna', wenna1="I light them at dusk. It's always dusk. I'm very busy.", wenna2="They float better than you'd think, candles.")
say('col', col1="First loaf in a hundred years. It's mostly reeds. You're welcome.", col2="Warm bread. That's how you win a war.")
say('agnes', agnes1='Nobody has been born here in a long time. I kept the towels.', agnes2='The children sleep when the bell rings. So do I.')
say('brand', brand1='You look like him. The huntsman in the song.', brand2="I'll hold the bridge. You hold everything else.")
say('isa', isa1="I can hear the wood from here. It's complaining.", isa2='I mend nets. And roofs. And now, nets made of roofs.')
say('rafe', rafe1='Did you see my brother out there? No. No, of course not.', rafe2="There's a light in every window again. Nearly.")
say('lostm', call1='Here! In the roots!', free1='Lanternrest? It still stands?')
say('lostf', call2='Help! Over here!', free2='Bless you, hunter. I can find my own way home.')
# voices left behind at the old places
say('ferryman', lanterntree1='I lit one for every soul I rowed across. I ran out of oil before I ran out of souls.')
say('child', lanterntree2='Papa said to count the lanterns until he comes back. I am at nine thousand.')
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

# 0.6.0: the halls below
say('wystan', u1='Stairs. And a light that should not be burning.', u3='Merrowen buried its kings below the water line. It thought that was clever.', u6='When it stands up, do not be under it.', u9='The candles are not for the kings. They are for whoever comes to rob them.', u10='Something down here is singing to them. Cut the singer first.')
say('maud', u2='Down there? With the dead kings? Lovely. After you.', u4='It is nearly dry! I have slept in worse.', u5='Oh. That one has been eating well.', u7='Sky! Ugly, wet sky. I missed you.', u8='Who lights all these candles?')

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
