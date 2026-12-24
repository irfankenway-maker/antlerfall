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
    out[name] = { geo: g, bones: h.bones };
  }
  return out;
}
