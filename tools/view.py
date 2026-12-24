"""Quick contact sheet of packed models (flat software render), to look at shapes without the game."""
import sys, json, struct, numpy as np
from PIL import Image
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[:4])[0]; return json.loads(b[4:4 + n]), b[4 + n:]
def render(h, b, yaw, pitch, S=420):
    nv = h['nv']; v = np.frombuffer(b, '<u2', nv * 4, h['p']).reshape(-1, 4)[:, :3] * h['scale'] + h['off']; n = np.frombuffer(b, 'i1', nv * 4, h['n']).reshape(-1, 4)[:, :3] / 127.
    c = np.frombuffer(b, 'u1', nv * 4, h['c']).reshape(-1, 4) / 255.; x = np.frombuffer(b, 'u1', nv * 4, h['x']).reshape(-1, 4) / 255.
    f = np.frombuffer(b, '<u2' if nv < 65536 else '<u4', h['ni'], h['i']).reshape(-1, 3)
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    R = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    q = (v - (v.max(0) + v.min(0)) / 2) @ R.T; nn = n @ R.T; q = q / (np.linalg.norm(v.max(0) - v.min(0))) * S * 1.05 + [S / 2, S / 2, 0]; q[:, 1] = S - q[:, 1]
    L = np.array([-.5, .7, .55]); L /= np.linalg.norm(L); lit = np.clip(nn @ L, 0, 1)[:, None] * np.array([1.5, 1.45, 1.35]) + .35 * (nn[:, 1:2] * .5 + .7) * np.array([.7, .9, 1.2]) + .8 * np.clip(1 - nn[:, 2:3], 0, 1) ** 3 * np.array([.3, .6, .8])
    col = np.clip(c[:, :3] ** 2.2 * c[:, 3:] * lit + c[:, :3] ** 2.2 * x[:, :1] * 1.5, 0, 1) ** (1 / 2.2)
    img = np.full((S, S, 3), .16); Z = np.full((S, S), -1e9)
    T = q[f]; C = col[f]; ar = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    for i in np.where(ar < 0)[0]:
        t = T[i]; x0, y0 = np.maximum(np.floor(t[:, :2].min(0)), 0).astype(int); x1, y1 = np.minimum(np.ceil(t[:, :2].max(0)) + 1, S).astype(int)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a = ar[i]
        w1 = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (Y - t[0, 1]) * (t[2, 0] - t[0, 0])) / a; w2 = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (t[1, 1] - t[0, 1]) * (X - t[0, 0])) / a; w0 = 1 - w1 - w2
        z = w0 * t[0, 2] + w1 * t[1, 2] + w2 * t[2, 2]; k = (w0 >= -.001) & (w1 >= -.001) & (w2 >= -.001) & (z > Z[y0:y1, x0:x1])
        Z[y0:y1, x0:x1][k] = z[k]; img[y0:y1, x0:x1][k] = (w0[..., None] * C[i, 0] + w1[..., None] * C[i, 1] + w2[..., None] * C[i, 2])[k]
    return Image.fromarray((img * 255).astype('u1'))
if __name__ == '__main__':
    h, b = load(sys.argv[1]); names = sys.argv[3].split(',') if len(sys.argv) > 3 else list(h); S = 420; vs = [(.7, .25), (2.6, .35), (.5, .95)]
    out = Image.new('RGB', (S * len(vs), S * len(names)))
    for j, n in enumerate(names):
        for i, (y, p) in enumerate(vs): out.paste(render(h[n], b, y, p, S), (i * S, j * S))
    out.save(sys.argv[2], quality=88)
