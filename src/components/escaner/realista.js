// Estilo "realista": conserva los materiales del modelo y mejora luz, contraste y sombras.
import * as THREE from "three";
import { esDescendiente, luminancia } from "./utiles";

// Estudio con cajas de luz, hecho por código: da reflejos claros sin descargar otra imagen.
function crearEstudio() {
  const estudio = new THREE.Scene();
  const panel = (color, intensidad, ancho, alto, posicion) => {
    const malla = new THREE.Mesh(
      new THREE.PlaneGeometry(ancho, alto),
      new THREE.MeshBasicMaterial({
        color: new THREE.Color(color).multiplyScalar(intensidad),
        side: THREE.DoubleSide,
      })
    );
    malla.position.set(...posicion);
    malla.lookAt(0, 0, 0);
    estudio.add(malla);
  };
  estudio.background = new THREE.Color("#39424f");
  panel("#ffffff", 5, 4, 2, [0, 5, 1]); // cenital
  panel("#fff1e0", 6, 2.5, 4, [-5, 2, 3]); // principal
  panel("#cfe2ff", 5, 1.2, 5, [5, 1.5, -2]); // contra
  panel("#cfe2ff", 4, 1.2, 5, [-4, 1.5, -4]);
  return estudio;
}

export function aplicarRealista({ renderer, scene, raiz, config }) {
  const estudio = crearEstudio();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const entorno = pmrem.fromScene(estudio, 0.03);
  pmrem.dispose();
  estudio.traverse((o) => {
    o.geometry?.dispose();
    o.material?.dispose();
  });
  scene.environment = entorno.texture;
  scene.environmentIntensity = config.intensidadEntorno;

  const nuevos = new Map();
  raiz.traverse((obj) => {
    if (!obj.isMesh) return;
    obj.castShadow = !obj.material.transparent;
    obj.receiveShadow = true;
    const m = obj.material;
    if (m.map || nuevos.has(m)) {
      if (nuevos.has(m)) obj.material = nuevos.get(m);
      return;
    }
    // Los negros puros se leen como huecos: se suben a un gris muy oscuro que sí recibe luz.
    const l = luminancia(m.color);
    if (l < config.negroMinimo) m.color.lerp(new THREE.Color("#8f9bb0"), config.negroMinimo - l);
    if (m.name === "telefono" || m.name === "lente") {
      const pulido = new THREE.MeshPhysicalMaterial({
        name: m.name,
        color: m.color,
        roughness: m.roughness,
        metalness: m.metalness,
        clearcoat: 0.4,
        clearcoatRoughness: 0.15,
      });
      nuevos.set(m, pulido);
      obj.material = pulido;
    }
  });

  // La pieza escaneada se mueve: el piso y las luces se acomodan solo con el aparato.
  const objeto = raiz.getObjectByName("Objeto");
  const caja = new THREE.Box3();
  raiz.updateWorldMatrix(true, true);
  raiz.traverse((obj) => {
    if (obj.isMesh && !esDescendiente(obj, objeto)) caja.union(new THREE.Box3().setFromObject(obj));
  });
  const centro = caja.getCenter(new THREE.Vector3());
  const radio = caja.getSize(new THREE.Vector3()).length() / 2;

  const principal = new THREE.DirectionalLight("#fff4e6", config.luzPrincipal);
  principal.position.copy(centro).add(new THREE.Vector3(-0.6, 1.1, 0.9).multiplyScalar(radio * 1.6));
  principal.target.position.copy(centro);
  principal.castShadow = true;
  principal.shadow.mapSize.setScalar(2048);
  principal.shadow.radius = 4;
  principal.shadow.normalBias = 0.0015;
  const c = principal.shadow.camera;
  c.left = c.bottom = -radio;
  c.right = c.top = radio;
  c.near = 0.01;
  c.far = radio * 5;
  const contra = new THREE.DirectionalLight("#a9ccff", config.luzContra);
  contra.position.copy(centro).add(new THREE.Vector3(0.9, 0.5, -1).multiplyScalar(radio * 2));
  contra.target.position.copy(centro);
  scene.add(principal, principal.target, contra, contra.target);
  renderer.shadowMap.enabled = true;

  const piso = new THREE.Mesh(
    new THREE.PlaneGeometry(radio * 8, radio * 8),
    new THREE.ShadowMaterial({ opacity: 0.45 })
  );
  piso.rotation.x = -Math.PI / 2;
  piso.position.set(centro.x, caja.min.y, centro.z);
  piso.receiveShadow = true;
  scene.add(piso);

  return {
    actualizar() {},
    liberar() {
      entorno.dispose();
      principal.dispose();
      contra.dispose();
      piso.geometry.dispose();
      piso.material.dispose();
      for (const m of nuevos.keys()) m.dispose();
    },
  };
}
