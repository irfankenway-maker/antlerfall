import * as THREE from 'three';
// Reads the packed models made by tools/ (json header + quantised vertex data).
export async function loadPack(url) {
  const buf = await (await fetch(url)).arrayBuffer(), n = new DataView(buf).getUint32(0, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), base = 4 + n, out = {};
  for (const [name, h] of Object.entries(head)) {
    const g = new THREE.BufferGeometry(), q = new Uint16Array(buf, base + h.p, h.nv * 4), pos = new Float32Array(h.nv * 3);
    for (let i = 0; i < h.nv; i++) for (let k = 0; k < 3; k++) pos[i * 3 + k] = q[i * 4 + k] * h.scale + h.off[k];
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf, base + h.n, h.nv * 4), 4, true));
    g.setAttribute('aCol', new THREE.BufferAttribute(new Uint8Array(buf, base + h.c, h.nv * 4), 4, true));
    g.setAttribute('aX', new THREE.BufferAttribute(new Uint8Array(buf, base + h.x, h.nv * 4), 4, true));
    if (h.si !== undefined) {
      g.setAttribute('aBone', new THREE.BufferAttribute(new Uint8Array(buf, base + h.si, h.nv * 4), 4, false));
      g.setAttribute('aWgt', new THREE.BufferAttribute(new Uint8Array(buf, base + h.sw, h.nv * 4), 4, true));
    }
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf, base + h.i, h.ni), 1));
    lighten(g, name); out[name] = { geo: g, bones: h.bones };
  }
  return out;
}

// Fewer triangles for the same model: corners that share a small box (and look the same way) become one. Only the index changes.
function merge(g, cell, dirs) {
  const P = g.attributes.position, N = g.attributes.normal, at = new Map(), to = new Uint32Array(P.count), out = [], I = g.index.array;
  for (let i = 0; i < P.count; i++) { const d = dirs ? (N.getX(i) > 0 ? 1 : 0) + (N.getY(i) > 0 ? 2 : 0) + (N.getZ(i) > 0 ? 4 : 0) : 0, k = Math.floor(P.getX(i) / cell + 512) * 8388608 + Math.floor(P.getY(i) / cell + 512) * 8192 + Math.floor(P.getZ(i) / cell + 512) * 8 + d; if (!at.has(k)) at.set(k, i); to[i] = at.get(k); }
  for (let i = 0; i < I.length; i += 3) { const a = to[I[i]], b = to[I[i + 1]], c = to[I[i + 2]]; if (a !== b && b !== c && a !== c) out.push(a, b, c); } return out;
}
export function lighten(g, name) { // g.userData.low: the index the shadow pass uses
  const n = g.index.count; if (n < 1500) return; g.computeBoundingSphere(); let c = g.boundingSphere.radius / 34, L = null; for (let i = 0; i < 9; i++, c *= 1.25) { L = merge(g, c, false); if (L.length < n * .22) break; }
  if (name === 'tree1' || name === 'tree2') { let c = g.boundingSphere.radius / 90, M = null; for (let i = 0; i < 8; i++, c *= 1.2) { M = merge(g, c, true); if (M.length < n * .55) break; } g.setIndex(new THREE.BufferAttribute(new Uint16Array(M), 1)); }
  if (L.length < n * .7) g.userData.low = new THREE.BufferAttribute(new Uint16Array(L), 1);
}
