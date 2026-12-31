// Marcas de dibujo del estilo plano: eje de la mesa y arco del brazo con su ángulo.
// Se calculan con la posición de los nodos Brazo (pivote) y Modulo1 (cámara);
// si el modelo no los tiene, no se dibuja nada.
import * as THREE from "three";

const SEGMENTOS = 90;
const RADIO_ANGULO = 1.32; // en radios de la cámara: pasa por detrás del teléfono
const GRADOS_MINIMOS = 3; // con el brazo horizontal no hay ángulo que marcar

export function crearCotas({ scene, raiz, anfitrion, linea }) {
  const pivote = raiz.getObjectByName("Brazo");
  const modulo = raiz.getObjectByName("Modulo1");
  if (!pivote || !modulo) return { actualizar() {}, liberar() {} };

  // Cuarto de círculo de radio 1, de horizontal a vertical.
  const puntos = Array.from({ length: SEGMENTOS + 1 }, (_, i) => {
    const a = ((i / SEGMENTOS) * Math.PI) / 2;
    return new THREE.Vector3(Math.cos(a), Math.sin(a), 0);
  });
  const geoArco = new THREE.BufferGeometry().setFromPoints(puntos);
  const geoAngulo = new THREE.BufferGeometry().setFromPoints(puntos);
  const geoEje = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, -0.75, 0),
    new THREE.Vector3(0, 1.15, 0),
  ]);
  const geoBase = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(RADIO_ANGULO, 0, 0),
  ]);

  const matPunteada = new THREE.LineDashedMaterial({
    color: linea,
    dashSize: 0.045,
    gapSize: 0.03,
    transparent: true,
    opacity: 0.6,
    depthWrite: false,
    toneMapped: false,
  });
  const matAcento = new THREE.LineBasicMaterial({ color: "#ffd27a", depthTest: false, toneMapped: false });

  const arco = new THREE.Line(geoArco, matPunteada);
  const eje = new THREE.Line(geoEje, matPunteada);
  const base = new THREE.Line(geoBase, matPunteada);
  const angulo = new THREE.Line(geoAngulo, matAcento);
  for (const l of [arco, eje, base]) l.computeLineDistances();
  for (const l of [arco, eje, base, angulo]) {
    l.renderOrder = 4;
    l.frustumCulled = false;
  }
  angulo.scale.setScalar(RADIO_ANGULO);

  const grupo = new THREE.Group();
  grupo.add(arco, eje, base, angulo);
  scene.add(grupo);

  const etiqueta = document.createElement("span");
  etiqueta.className =
    "absolute left-0 top-0 font-mono text-xs font-semibold tabular-nums text-[#ffd27a] lg:text-sm";
  anfitrion.appendChild(etiqueta);

  const p = new THREE.Vector3();
  const m = new THREE.Vector3();
  const x = new THREE.Vector3();
  const y = new THREE.Vector3(0, 1, 0);
  const z = new THREE.Vector3();
  const base3 = new THREE.Matrix4();

  return {
    actualizar(camera, w, h) {
      pivote.getWorldPosition(p);
      modulo.getWorldPosition(m).sub(p);
      const radio = m.length();
      const elevacion = Math.asin(Math.min(1, Math.max(0, m.y / radio)));
      const grados = Math.round(THREE.MathUtils.radToDeg(elevacion));

      // Cerca de la vertical la dirección horizontal se pierde: se conserva la última.
      x.set(m.x, 0, m.z);
      if (x.length() > radio * 0.02) {
        x.normalize();
        z.crossVectors(x, y);
        grupo.quaternion.setFromRotationMatrix(base3.makeBasis(x, y, z));
      }
      grupo.position.copy(p);
      grupo.scale.setScalar(radio);
      geoAngulo.setDrawRange(0, Math.max(2, Math.round((grados / 90) * SEGMENTOS) + 1));
      const inclinado = grados >= GRADOS_MINIMOS;
      angulo.visible = inclinado;
      etiqueta.style.display = inclinado ? "" : "none";
      grupo.updateMatrixWorld(true);

      const medio = elevacion / 2;
      z.set(Math.cos(medio), Math.sin(medio), 0).multiplyScalar(RADIO_ANGULO + 0.13);
      grupo.localToWorld(z).project(camera);
      const texto = `${grados}°`;
      if (etiqueta.textContent !== texto) etiqueta.textContent = texto;
      etiqueta.style.transform = `translate(${((z.x + 1) / 2) * w}px, ${((1 - z.y) / 2) * h}px) translate(-50%, -50%)`;
    },
    liberar() {
      scene.remove(grupo);
      for (const g of [geoArco, geoAngulo, geoEje, geoBase]) g.dispose();
      matPunteada.dispose();
      matAcento.dispose();
      etiqueta.remove();
    },
  };
}
