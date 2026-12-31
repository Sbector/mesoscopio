// Separa las aristas de una malla en dos grupos:
// - duras: el ángulo entre sus dos caras pasa del límite (o tiene una sola cara). Siempre se dibujan.
// - suaves: las de superficies curvas. Solo se dibujan cuando quedan en la silueta,
//   y para saberlo cada vértice lleva las normales de las dos caras (normalA y normalB).
import * as THREE from "three";

const COPLANAR = Math.cos(THREE.MathUtils.degToRad(0.5));

export function separarAristas(geometria, anguloLimite) {
  const pos = geometria.attributes.position;
  const indice = geometria.index;
  const total = indice ? indice.count : pos.count;
  const cosLimite = Math.cos(THREE.MathUtils.degToRad(anguloLimite));

  // Los vértices repetidos en la misma posición cuentan como uno.
  const vistos = new Map();
  const canon = new Uint32Array(pos.count);
  for (let i = 0; i < pos.count; i++) {
    const clave = `${Math.round(pos.getX(i) * 1e3)},${Math.round(pos.getY(i) * 1e3)},${Math.round(pos.getZ(i) * 1e3)}`;
    const previo = vistos.get(clave);
    if (previo === undefined) vistos.set(clave, i);
    canon[i] = previo ?? i;
  }

  const duras = [];
  const suaves = { position: [], normalA: [], normalB: [] };
  const agregar = (lista, i) => lista.push(pos.getX(i), pos.getY(i), pos.getZ(i));

  const normales = new Float32Array(total); // tres por triángulo
  const abiertas = new Map(); // arista dirigida -> triángulo que la espera
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  const c = new THREE.Vector3();

  for (let t = 0; t < total; t += 3) {
    const v = [0, 1, 2].map((k) => canon[indice ? indice.getX(t + k) : t + k]);
    if (v[0] === v[1] || v[1] === v[2] || v[2] === v[0]) continue;
    a.fromBufferAttribute(pos, v[0]);
    b.fromBufferAttribute(pos, v[1]).sub(a);
    c.fromBufferAttribute(pos, v[2]).sub(a);
    b.cross(c).normalize().toArray(normales, t);

    for (let k = 0; k < 3; k++) {
      const i = v[k];
      const j = v[(k + 1) % 3];
      const vecina = abiertas.get(j * pos.count + i);
      if (vecina === undefined) {
        abiertas.set(i * pos.count + j, t);
        continue;
      }
      abiertas.delete(j * pos.count + i);
      const na = [normales[t], normales[t + 1], normales[t + 2]];
      const nb = [normales[vecina], normales[vecina + 1], normales[vecina + 2]];
      const coseno = na[0] * nb[0] + na[1] * nb[1] + na[2] * nb[2];
      if (coseno <= cosLimite) {
        agregar(duras, i);
        agregar(duras, j);
      } else if (coseno < COPLANAR) {
        agregar(suaves.position, i);
        agregar(suaves.position, j);
        suaves.normalA.push(...na, ...na);
        suaves.normalB.push(...nb, ...nb);
      }
    }
  }
  for (const clave of abiertas.keys()) {
    agregar(duras, Math.floor(clave / pos.count));
    agregar(duras, clave % pos.count);
  }

  const crear = (atributos) => {
    const g = new THREE.BufferGeometry();
    for (const [nombre, datos] of Object.entries(atributos)) {
      g.setAttribute(nombre, new THREE.Float32BufferAttribute(datos, 3));
    }
    return g;
  };
  return { duras: crear({ position: duras }), suaves: crear(suaves) };
}
