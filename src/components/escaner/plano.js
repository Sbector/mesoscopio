// Estilo "plano": dibuja cualquier modelo como plano técnico.
// Lo que cuelga del nodo Objeto (la pieza escaneada) conserva su textura y su color.
//
// Cada malla se dibuja con: relleno azul que tapa lo de atrás, aristas visibles,
// aristas ocultas punteadas y silueta de las superficies curvas.
import * as THREE from "three";
import { separarAristas } from "./aristas";
import { crearCotas } from "./cotas";
import { esDescendiente, luminancia } from "./utiles";

const VERTICE = /* glsl */ `
  varying vec3 vNormal;
  void main() {
    vNormal = normalMatrix * normal;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const FRAGMENTO = /* glsl */ `
  uniform vec3 uSombra;
  uniform vec3 uClaro;
  uniform vec3 uBrillo;
  uniform float uFlash;
  uniform float uOpacidad;
  varying vec3 vNormal;
  void main() {
    float tono = dot(normalize(vNormal), normalize(vec3(-0.35, 0.8, 0.5))) * 0.5 + 0.5;
    gl_FragColor = vec4(mix(mix(uSombra, uClaro, tono), uBrillo, uFlash), uOpacidad);
    #include <colorspace_fragment>
  }
`;

// Una arista suave es silueta cuando una de sus caras mira a la cámara y la otra no.
// Las demás se mandan fuera de la pantalla.
const VERTICE_SILUETA = /* glsl */ `
  attribute vec3 normalA;
  attribute vec3 normalB;
  void main() {
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    float a = dot(normalMatrix * normalA, mv.xyz);
    float b = dot(normalMatrix * normalB, mv.xyz);
    gl_Position = a * b > 0.0 ? vec4(0.0, 0.0, 2.0, 1.0) : projectionMatrix * mv;
  }
`;

const FRAGMENTO_SILUETA = /* glsl */ `
  uniform vec3 uLinea;
  void main() {
    gl_FragColor = vec4(uLinea, 1.0);
    #include <colorspace_fragment>
  }
`;

export function aplicarPlano({ scene, raiz, anfitrion, config }) {
  const linea = new THREE.Color(config.colorLinea);
  const objeto = raiz.getObjectByName("Objeto");

  const materiales = new Map();
  const geometrias = [];
  const originales = [];
  const matVisible = new THREE.LineBasicMaterial({ color: linea, toneMapped: false });
  const matOculta = new THREE.LineDashedMaterial({
    color: config.colorOcultas,
    dashSize: 3,
    gapSize: 2.4,
    depthFunc: THREE.GreaterDepth,
    depthWrite: false,
    toneMapped: false,
  });
  const matSilueta = new THREE.ShaderMaterial({
    vertexShader: VERTICE_SILUETA,
    fragmentShader: FRAGMENTO_SILUETA,
    uniforms: { uLinea: { value: linea } },
  });

  const relleno = (original) => {
    if (materiales.has(original)) return materiales.get(original);
    // El tono del relleno sigue al color real de la pieza: lo oscuro queda en azul más profundo.
    const claridad = Math.sqrt(luminancia(original.color ?? new THREE.Color(1, 1, 1)));
    const emite = original.emissive && luminancia(original.emissive) > 0;
    const translucido = original.transparent && !emite;
    const material = new THREE.ShaderMaterial({
      vertexShader: VERTICE,
      fragmentShader: FRAGMENTO,
      uniforms: {
        uSombra: { value: new THREE.Color(config.rellenoSombra) },
        uClaro: {
          value: new THREE.Color(config.rellenoOscuro).lerp(
            new THREE.Color(config.rellenoClaro),
            claridad
          ),
        },
        uBrillo: { value: new THREE.Color(config.colorBrillo) },
        uFlash: { value: 0 },
        uOpacidad: { value: translucido ? 0.12 : 1 },
      },
      transparent: translucido,
      depthWrite: !translucido,
      side: original.side,
      polygonOffset: true,
      polygonOffsetFactor: 1,
      polygonOffsetUnits: 1,
    });
    material.userData.emite = emite;
    materiales.set(original, material);
    return material;
  };

  const mallas = [];
  raiz.traverse((obj) => {
    if (obj.isMesh) mallas.push(obj);
  });
  for (const malla of mallas) {
    if (esDescendiente(malla, objeto)) {
      // Después de las líneas ocultas, para que no se dibujen encima de la pieza.
      malla.renderOrder = 2;
      continue;
    }
    originales.push(malla.material);
    malla.material = relleno(malla.material);

    // Lo que emite luz se dibuja después de las líneas ocultas y las tapa.
    if (malla.material.userData.emite) malla.renderOrder = 2;

    const { duras, suaves } = separarAristas(malla.geometry, config.anguloArista);
    geometrias.push(duras, suaves);
    const ocultas = new THREE.LineSegments(duras, matOculta);
    ocultas.computeLineDistances();
    ocultas.renderOrder = 1;
    const visibles = new THREE.LineSegments(duras, matVisible);
    const siluetas = new THREE.LineSegments(suaves, matSilueta);
    visibles.renderOrder = siluetas.renderOrder = 3;
    malla.add(ocultas, visibles, siluetas);
  }

  // Luz pareja para la pieza escaneada; el resto no usa luces.
  const ambiente = new THREE.HemisphereLight(0xffffff, 0x9fb8d8, config.luzObjeto);
  scene.add(ambiente);

  const cotas = crearCotas({ scene, raiz, anfitrion, linea });

  return {
    actualizar({ camera, w, h, flash }) {
      for (const material of materiales.values()) {
        if (material.userData.emite) material.uniforms.uFlash.value = 0.25 + 0.75 * Math.min(flash, 1);
      }
      cotas.actualizar(camera, w, h);
    },
    liberar() {
      cotas.liberar();
      for (const g of geometrias) g.dispose();
      for (const m of [...materiales.values(), ...originales, matVisible, matOculta, matSilueta]) m.dispose();
    },
  };
}
