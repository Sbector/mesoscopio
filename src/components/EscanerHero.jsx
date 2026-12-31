import { useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { aplicarPlano } from "./escaner/plano";
import { aplicarRealista } from "./escaner/realista";
import {
  configEscaner,
  estiloPorOmision,
  estilosEscaner,
  textosInterfaz,
  textosSecciones,
  textoSeccionPorDefecto,
} from "../data/escaner";

const GLB_ESTIMADO = 591700;
const REDUCIDO = "(prefers-reduced-motion: reduce)";

function limitar(valor, min, max) {
  return Math.min(max, Math.max(min, valor));
}

function soportaWebGL() {
  try {
    const canvas = document.createElement("canvas");
    return Boolean(
      window.WebGLRenderingContext &&
        (canvas.getContext("webgl2") || canvas.getContext("webgl"))
    );
  } catch {
    return false;
  }
}

// Muestra el texto en los dos idiomas; global.css oculta el que no corresponde a html[data-lang].
function T({ t }) {
  if (!t || typeof t === "string") return t ?? null;
  return (
    <>
      <span data-i18n="es">{t.es}</span>
      <span data-i18n="en">{t.en}</span>
    </>
  );
}

// ?estilo=plano o ?estilo=realista permiten comparar los dos aspectos.
function leerEstilo() {
  const pedido = new URLSearchParams(window.location.search).get("estilo");
  return Object.hasOwn(estilosEscaner, pedido ?? "") ? pedido : estiloPorOmision;
}

// El fondo va en CSS, detrás del lienzo transparente: papel con cuadrícula o degradado de estudio.
function fondoEstilo(nombre) {
  const { colorFondo, colorCentro } = estilosEscaner[nombre];
  const halo = `radial-gradient(ellipse 75% 60% at var(--centro-escena), ${colorCentro}, ${colorFondo})`;
  if (nombre !== "plano") return { backgroundImage: halo };
  const lineas = (alfa) =>
    ["90deg", "0deg"].map(
      (giro) => `linear-gradient(${giro}, rgb(216 235 255 / ${alfa}) 1px, transparent 1px)`
    );
  return {
    backgroundImage: [...lineas(0.1), ...lineas(0.05), halo].join(", "),
    backgroundSize: "120px 120px, 120px 120px, 24px 24px, 24px 24px, 100% 100%",
  };
}

function dosDigitos(n) {
  return String(n).padStart(2, "0");
}

// El scroll se reparte en tramos iguales, uno por tarjeta.
function indiceSeccion(p, total) {
  if (!total) return 0;
  return Math.min(total - 1, Math.max(0, Math.floor(p * total)));
}

function buscarContenedorScroll(el) {
  let actual = el?.parentElement;
  while (actual) {
    const estilo = getComputedStyle(actual);
    if (/(auto|scroll)/.test(estilo.overflowY)) return actual;
    actual = actual.parentElement;
  }
  return null;
}

function liberarObjeto(raiz) {
  if (!raiz) return;
  raiz.traverse((obj) => {
    if (obj.geometry) obj.geometry.dispose();
    if (obj.material) {
      const materiales = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const material of materiales) {
        if (!material) continue;
        for (const clave of Object.keys(material)) {
          const valor = material[clave];
          if (valor && valor.isTexture) valor.dispose();
        }
        if (material.dispose) material.dispose();
      }
    }
  });
}

export default function EscanerHero() {
  const rootRef = useRef(null);
  const stageRef = useRef(null);
  const canvasHostRef = useRef(null);
  const cotasRef = useRef(null);
  const snapLayerRef = useRef(null);
  const progressRef = useRef(null);
  const debugCamRef = useRef(null);
  const debugPRef = useRef(null);
  const debugSecRef = useRef(null);

  const [status, setStatus] = useState("idle");
  const [carga, setCarga] = useState(0);
  const [secciones, setSecciones] = useState([]);
  const [activa, setActiva] = useState(0);
  const [debug, setDebug] = useState(false);
  const [estilo, setEstilo] = useState(estiloPorOmision);

  const alturaSeccion = useMemo(() => {
    const total = secciones.length || 7;
    return `${total * configEscaner.alturaTramoVh + configEscaner.alturaExtraVh}vh`;
  }, [secciones.length]);

  useEffect(() => {
    const root = rootRef.current;
    const stage = stageRef.current;
    const host = canvasHostRef.current;
    if (!root || !stage || !host) return;

    const esDebug = new URLSearchParams(window.location.search).get("debug") === "1";
    setDebug(esDebug);
    const nombreEstilo = leerEstilo();
    setEstilo(nombreEstilo);

    const mediaReducida = window.matchMedia(REDUCIDO);
    let movimientoReducido = mediaReducida.matches;

    let vivo = true;
    let iniciado = false;
    let listo = false;
    let fallo = false;
    let seccionesActuales = [];
    let indiceActivo = -1;
    let pObjetivo = 0;
    let pActual = 0;
    let velocidad = 0; // progreso de la animación por segundo
    let rafId = 0;
    let necesitaRender = false;
    let ultimoTiempo = { w: 0, h: 0, dpr: 0 };
    let ultimoFrame = 0;
    let snapActivo = false;
    let snapPrevio = null;

    let renderer = null;
    let scene = null;
    let camera = null;
    let mixer = null;
    let clip = null;
    let raizGltf = null;
    let nodoFov = null;
    let nodoFlash = null;
    let luzAnillo = null;
    let helperLuz = null;
    let ejesObjetivo = null;
    let aspecto = null;

    const scroller = buscarContenedorScroll(root);
    const objetivoScroll = scroller || window;

    let glbPct = 0;
    let ultimoPct = -1;

    const reportarCarga = () => {
      const pct = glbPct;
      if (pct - ultimoPct < 0.01 && pct < 1) return;
      ultimoPct = pct;
      if (vivo) setCarga(limitar(pct, 0, 1));
    };

    const aplicarAlturaStage = () => {
      if (fallo) return;
      const h = scroller ? scroller.clientHeight : window.innerHeight;
      if (h > 0) stage.style.height = `${h}px`;
    };

    // Sin 3D no hay recorrido: la sección se reduce al aviso para no dejar pantallas vacías.
    const marcarError = () => {
      fallo = true;
      stage.style.height = "50vh";
      setStatus("error");
    };

    // La apertura del inicio ocupa la primera pantalla; el recorrido espera a que se llegue a él.
    const escenaALaVista = () => {
      const viewportH = scroller ? scroller.clientHeight : window.innerHeight;
      const tope = scroller ? scroller.getBoundingClientRect().top : 0;
      return root.getBoundingClientRect().top - tope < viewportH / 2;
    };

    const progresoActual = () => {
      const viewportH = scroller ? scroller.clientHeight : window.innerHeight;
      const tope = scroller ? scroller.getBoundingClientRect().top : 0;
      const rect = root.getBoundingClientRect();
      const recorrido = root.offsetHeight - viewportH;
      if (recorrido <= 0) return 0;
      return limitar((tope - rect.top) / recorrido, 0, 1);
    };

    const actualizarSnaps = () => {
      const capa = snapLayerRef.current;
      if (!capa) return;
      const contenedor = scroller || document.documentElement;
      const esMovil = window.matchMedia("(max-width: 1023px)").matches;

      if (!esMovil || !seccionesActuales.length) {
        if (snapActivo) {
          contenedor.style.scrollSnapType = snapPrevio?.type ?? "";
          snapActivo = false;
        }
        capa.replaceChildren();
        return;
      }

      if (!snapActivo) {
        snapPrevio = { type: contenedor.style.scrollSnapType };
        contenedor.style.scrollSnapType = "y mandatory";
        snapActivo = true;
      }

      const viewportH = scroller ? scroller.clientHeight : window.innerHeight;
      const recorrido = root.offsetHeight - viewportH;
      if (recorrido <= 0) {
        capa.replaceChildren();
        return;
      }

      const n = seccionesActuales.length;
      const puntos = [0, ...seccionesActuales.slice(1, -1).map((_, i) => (i + 1.5) / n), 1];
      const vistos = new Set();
      const fragmento = document.createDocumentFragment();
      for (const p of puntos) {
        const clave = p.toFixed(5);
        if (vistos.has(clave)) continue;
        vistos.add(clave);
        const ancla = document.createElement("div");
        ancla.style.position = "absolute";
        ancla.style.left = "0";
        ancla.style.right = "0";
        ancla.style.height = "1px";
        ancla.style.top = `${p * recorrido}px`;
        ancla.style.scrollSnapAlign = "start";
        ancla.style.scrollSnapStop = "always";
        ancla.style.pointerEvents = "none";
        ancla.setAttribute("aria-hidden", "true");
        fragmento.appendChild(ancla);
      }
      capa.replaceChildren(fragmento);
    };

    const aplicarCamara = (w, h) => {
      if (!camera) return;
      const aspect = w / h;
      let fov = nodoFov ? nodoFov.scale.x : camera.fov;
      if (!Number.isFinite(fov) || fov <= 0) fov = 22.9;
      const aspectoReferencia = 16 / 9;
      if (aspect < aspectoReferencia) {
        const tanMitad = Math.tan(THREE.MathUtils.degToRad(fov) / 2);
        fov = THREE.MathUtils.radToDeg(
          2 * Math.atan((tanMitad * aspectoReferencia) / aspect)
        );
      }
      camera.fov = fov;
      camera.aspect = aspect;
      camera.near = 0.005;
      camera.far = Math.max(camera.far || 0, 100);
      if (w >= 1024) {
        camera.setViewOffset(
          w,
          h,
          -configEscaner.fovOffsetEscritorio * w,
          0,
          w,
          h
        );
      } else {
        camera.setViewOffset(
          w,
          h,
          0,
          configEscaner.fovOffsetMovilY * h,
          w,
          h
        );
      }
      camera.updateProjectionMatrix();
    };

    const asegurarTamano = (w, h) => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      if (
        ultimoTiempo.w === w &&
        ultimoTiempo.h === h &&
        ultimoTiempo.dpr === dpr
      ) {
        return;
      }
      renderer.setPixelRatio(dpr);
      renderer.setSize(w, h, false);
      ultimoTiempo = { w, h, dpr };
    };

    const renderizar = (p) => {
      if (!renderer || !scene || !camera || !mixer || !clip) return;
      const w = host.clientWidth;
      const h = host.clientHeight;
      if (!w || !h) return;

      const tiempo = Math.min(limitar(p, 0, 1), 0.999) * clip.duration;
      mixer.setTime(tiempo);

      const flash = nodoFlash ? nodoFlash.scale.x : 1;
      if (luzAnillo) {
        luzAnillo.intensity = estilosEscaner[nombreEstilo].intensidadLuz * flash;
        luzAnillo.decay = configEscaner.decayLuz;
      }

      asegurarTamano(w, h);
      aplicarCamara(w, h);

      scene.updateMatrixWorld(true);
      if (helperLuz) helperLuz.update();
      aspecto?.actualizar({ camera, w, h, flash });
      renderer.render(scene, camera);
      if (debugPRef.current) debugPRef.current.textContent = p.toFixed(4);
    };

    const actualizarActiva = (idx) => {
      if (!seccionesActuales.length || idx === indiceActivo) return;
      indiceActivo = idx;
      setActiva(idx);
      const seccion = seccionesActuales[idx];
      if (debugCamRef.current) {
        debugCamRef.current.textContent = seccion?.camara ?? "—";
      }
      if (debugSecRef.current) {
        debugSecRef.current.textContent = `${dosDigitos(idx + 1)} / ${dosDigitos(
          seccionesActuales.length
        )}`;
      }
    };

    const programarRender = () => {
      if (!listo || rafId) return;
      rafId = requestAnimationFrame(tick);
    };

    const tick = () => {
      rafId = 0;
      if (!listo || !vivo) return;

      if (movimientoReducido) {
        if (necesitaRender) {
          necesitaRender = false;
          renderizar(pActual);
        }
        return;
      }

      const ahora = performance.now();
      const dt = ultimoFrame ? Math.min((ahora - ultimoFrame) / 1000, 0.25) : 1 / 60;
      ultimoFrame = ahora;

      // Reproduce el bloque a velocidad constante y se detiene al llegar a su final.
      const diff = pObjetivo - pActual;
      if (Math.abs(diff) > 1e-6) {
        const paso = Math.min(Math.abs(diff), velocidad * dt);
        pActual += Math.sign(diff) * paso;
        necesitaRender = false;
        renderizar(pActual);
        programarRender();
      } else if (necesitaRender) {
        pActual = pObjetivo;
        necesitaRender = false;
        renderizar(pActual);
      } else {
        ultimoFrame = 0;
      }
    };

    // Al llegar a una tarjeta, su bloque corre hasta el final de su tramo de la animación.
    // Hacia atrás rebobina más rápido; un salto largo se acorta a duracionMaximaSalto.
    const irASeccion = (idx) => {
      const seccion = seccionesActuales[idx];
      if (!seccion || !clip) return;
      pObjetivo = seccion.pFin;
      if (movimientoReducido) {
        pActual = pObjetivo;
      } else {
        const duracion = clip.duration || 1;
        const segundos = Math.abs(pObjetivo - pActual) * duracion;
        const ritmo =
          pObjetivo >= pActual
            ? configEscaner.velocidadBloque
            : configEscaner.velocidadRetroceso;
        velocidad =
          Math.max(ritmo, segundos / configEscaner.duracionMaximaSalto) / duracion;
      }
      necesitaRender = true;
      programarRender();
    };

    const actualizarScroll = () => {
      const p = progresoActual();
      if (progressRef.current) {
        progressRef.current.style.transform = `scaleX(${p})`;
      }
      if (!seccionesActuales.length) return;
      if (indiceActivo === -1 && !escenaALaVista()) return;
      const idx = indiceSeccion(p, seccionesActuales.length);
      if (idx === indiceActivo) return;
      actualizarActiva(idx);
      irASeccion(idx);
    };

    const onScroll = () => actualizarScroll();

    const onResize = () => {
      aplicarAlturaStage();
      actualizarSnaps();
      if (!listo) {
        actualizarScroll();
        return;
      }
      necesitaRender = true;
      programarRender();
      actualizarScroll();
    };

    const onMediaChange = (e) => {
      movimientoReducido = e.matches;
      if (listo) {
        if (movimientoReducido) pActual = pObjetivo;
        necesitaRender = true;
        programarRender();
      }
    };

    const iniciarCarga = () => {
      if (iniciado || !vivo) return;
      iniciado = true;

      if (!soportaWebGL()) {
        marcarError();
        return;
      }

      setStatus("loading");

      const cargarSecciones = fetch(configEscaner.secciones).then((r) => {
        if (!r.ok) throw new Error("No se pudo cargar secciones.json");
        return r.json();
      });

      const dracoLoader = new DRACOLoader();
      dracoLoader.setDecoderPath(configEscaner.draco);
      const gltfLoader = new GLTFLoader();
      gltfLoader.setDRACOLoader(dracoLoader);

      const cargarGlb = new Promise((resolve, reject) => {
        gltfLoader.load(
          configEscaner.glb,
          (gltf) => {
            dracoLoader.dispose();
            resolve(gltf);
          },
          (e) => {
            glbPct = e.total
              ? limitar(e.loaded / e.total, 0, 1)
              : limitar(e.loaded / GLB_ESTIMADO, 0, 0.99);
            reportarCarga();
          },
          (error) => {
            dracoLoader.dispose();
            reject(error);
          }
        );
      });

      Promise.all([cargarSecciones, cargarGlb])
        .then(([datosSecciones, gltf]) => {
          if (!vivo) {
            liberarObjeto(gltf?.scene);
            return;
          }

          seccionesActuales = datosSecciones.secciones || [];
          setSecciones(seccionesActuales);

          renderer = new THREE.WebGLRenderer({
            antialias: true,
            alpha: true,
            powerPreference: "high-performance",
          });
          renderer.outputColorSpace = THREE.SRGBColorSpace;
          renderer.toneMapping = THREE.ACESFilmicToneMapping;
          renderer.toneMappingExposure = 1;
          renderer.setClearColor(0x000000, 0);
          renderer.domElement.style.position = "absolute";
          renderer.domElement.style.inset = "0";
          renderer.domElement.style.width = "100%";
          renderer.domElement.style.height = "100%";
          renderer.domElement.style.display = "block";
          host.appendChild(renderer.domElement);

          scene = new THREE.Scene();
          raizGltf = gltf.scene;
          scene.add(raizGltf);

          const nodoCamara = raizGltf.getObjectByName("CAM_Web");
          camera =
            (nodoCamara && nodoCamara.isCamera ? nodoCamara : null) ||
            gltf.cameras?.[0] ||
            nodoCamara;
          if (!camera) throw new Error("No se encontró CAM_Web en el GLB");

          nodoFov = raizGltf.getObjectByName("FOV_Web");
          nodoFlash = raizGltf.getObjectByName("FLASH_Web");

          luzAnillo = raizGltf.getObjectByName("LUZ_Anillo");
          if (!luzAnillo?.isLight) {
            const encontrada = [];
            raizGltf.traverse((obj) => {
              if (obj.isLight) encontrada.push(obj);
            });
            luzAnillo = encontrada.find((l) => l.name === "LUZ_Anillo") || encontrada[0] || null;
          }

          raizGltf.traverse((obj) => {
            if (!obj.isLight) return;
            if (obj !== luzAnillo) {
              obj.intensity = 0;
              return;
            }
            obj.intensity = estilosEscaner[nombreEstilo].intensidadLuz;
            obj.decay = configEscaner.decayLuz;
            obj.color.setRGB(...configEscaner.colorLuz);
            obj.castShadow = false;
            if (obj.target) {
              obj.target.position.set(0, 0, -1);
              if (obj.target.parent !== obj) obj.add(obj.target);
            }
          });

          aspecto =
            nombreEstilo === "realista"
              ? aplicarRealista({ renderer, scene, raiz: raizGltf, config: estilosEscaner.realista })
              : aplicarPlano({
                  scene,
                  raiz: raizGltf,
                  anfitrion: cotasRef.current,
                  config: estilosEscaner.plano,
                });

          if (gltf.animations?.length) {
            if (gltf.animations.length === 1) {
              clip = gltf.animations[0];
            } else {
              const pistas = new Map();
              let duracion = 0;
              for (const anim of gltf.animations) {
                duracion = Math.max(duracion, anim.duration);
                for (const pista of anim.tracks) {
                  pistas.set(pista.name, pista);
                }
              }
              clip = new THREE.AnimationClip("Escaner", duracion, [
                ...pistas.values(),
              ]);
            }
            mixer = new THREE.AnimationMixer(raizGltf);
            const accion = mixer.clipAction(clip);
            accion.setLoop(THREE.LoopOnce, 1);
            accion.clampWhenFinished = true;
            accion.play();
          }

          if (esDebug && luzAnillo) {
            helperLuz = new THREE.SpotLightHelper(luzAnillo, 0x38bdf8);
            scene.add(helperLuz);
            ejesObjetivo = new THREE.AxesHelper(0.03);
            luzAnillo.target.add(ejesObjetivo);
          }

          aplicarAlturaStage();
          listo = true;
          setCarga(1);
          setStatus("ready");

          // Empieza desde el inicio y corre el bloque de la tarjeta visible.
          pActual = 0;
          indiceActivo = -1;
          necesitaRender = true;
          actualizarScroll();
          actualizarSnaps();
          requestAnimationFrame(actualizarSnaps);
          programarRender();
        })
        .catch((error) => {
          console.error("Error al cargar la escena del escáner:", error);
          if (vivo) marcarError();
        });
    };

    aplicarAlturaStage();
    actualizarScroll();

    const observerCarga = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          observerCarga.disconnect();
          iniciarCarga();
        }
      },
      { root: scroller, rootMargin: "100% 0px 100% 0px", threshold: 0 }
    );
    observerCarga.observe(root);

    const observerStage = new ResizeObserver(() => {
      aplicarAlturaStage();
      actualizarSnaps();
      actualizarScroll();
      if (listo) {
        necesitaRender = true;
        programarRender();
      }
    });
    observerStage.observe(scroller || document.documentElement);

    const observerHost = new ResizeObserver(() => {
      if (!listo) return;
      necesitaRender = true;
      programarRender();
    });
    observerHost.observe(host);

    objetivoScroll.addEventListener("scroll", onScroll, { passive: true });
    if (scroller) window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onResize);
    if (mediaReducida.addEventListener) {
      mediaReducida.addEventListener("change", onMediaChange);
    }

    return () => {
      vivo = false;
      observerCarga.disconnect();
      observerStage.disconnect();
      observerHost.disconnect();
      objetivoScroll.removeEventListener("scroll", onScroll);
      if (scroller) window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onResize);
      if (mediaReducida.removeEventListener) {
        mediaReducida.removeEventListener("change", onMediaChange);
      }
      if (rafId) cancelAnimationFrame(rafId);
      if (snapActivo) {
        const contenedor = scroller || document.documentElement;
        contenedor.style.scrollSnapType = snapPrevio?.type ?? "";
      }
      snapLayerRef.current?.replaceChildren();
      if (helperLuz) {
        helperLuz.parent?.remove(helperLuz);
        helperLuz.dispose();
      }
      if (ejesObjetivo) {
        ejesObjetivo.parent?.remove(ejesObjetivo);
        ejesObjetivo.geometry?.dispose();
        ejesObjetivo.material?.dispose();
      }
      if (mixer && raizGltf) mixer.uncacheRoot(raizGltf);
      aspecto?.liberar();
      liberarObjeto(raizGltf);
      if (scene) {
        scene.environment = null;
        scene.clear();
      }
      if (renderer) {
        renderer.dispose();
        renderer.forceContextLoss?.();
        renderer.domElement?.remove();
      }
    };
  }, []);

  const total = secciones.length;
  const seccionActiva = secciones[activa];

  return (
    <section
      id="escaner"
      ref={rootRef}
      aria-label="Recorrido del escáner 3D"
      className="relative w-full bg-(--fondo-escaner) text-earth-50"
      style={{
        height: status === "error" ? "auto" : alturaSeccion,
        "--fondo-escaner": estilosEscaner[estilo].colorFondo,
      }}
    >
      <div
        ref={snapLayerRef}
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 z-0"
      />
      <div
        ref={stageRef}
        className="sticky top-0 w-full overflow-hidden bg-(--fondo-escaner) [--centro-escena:50%_38%] lg:[--centro-escena:68%_45%]"
        style={{ height: "100dvh" }}
      >
        <div className="absolute inset-0 z-0" style={fondoEstilo(estilo)} aria-hidden="true" />
        <div ref={canvasHostRef} className="absolute inset-0 z-0" aria-hidden="true" />
        <div
          ref={cotasRef}
          className="pointer-events-none absolute inset-0 z-0 overflow-hidden"
          aria-hidden="true"
        />

        <div className="pointer-events-none absolute inset-x-0 bottom-0 z-[1] h-[58%] bg-gradient-to-t from-(--fondo-escaner) via-(--fondo-escaner)/75 to-transparent lg:hidden" />
        <div className="pointer-events-none absolute inset-y-0 left-0 z-[1] hidden w-[48%] bg-gradient-to-r from-(--fondo-escaner) via-(--fondo-escaner)/60 to-transparent lg:block" />

        <div className="pointer-events-none absolute inset-0 z-10">
          {secciones.map((seccion, i) => {
            const texto = textosSecciones[seccion.camara] || textoSeccionPorDefecto;
            const visible = i === activa;
            return (
              <article
                key={seccion.camara}
                aria-hidden={!visible}
                className="absolute bottom-16 left-5 right-5 lg:bottom-auto lg:left-[6vw] lg:right-auto lg:top-1/2 lg:w-[min(27rem,36vw)] lg:-translate-y-1/2"
              >
                <div
                  className={`transition-all duration-500 ease-out ${
                    visible ? "translate-y-0 opacity-100" : "translate-y-4 opacity-0"
                  }`}
                >
                  <p className="mb-3 text-[11px] font-medium uppercase tracking-[0.24em] text-clay-300/80">
                    {dosDigitos(i + 1)} / {dosDigitos(total)}
                  </p>
                  <h2 className="mb-3 text-3xl font-bold text-white sm:text-4xl lg:text-5xl">
                    <T t={texto.titulo} />
                  </h2>
                  <p className="text-base leading-relaxed text-earth-200 sm:text-lg">
                    <T t={texto.texto} />
                  </p>
                </div>
              </article>
            );
          })}
        </div>

        <div className="absolute right-4 top-4 z-20 flex items-center gap-3 text-[11px] font-medium uppercase tracking-[0.2em] text-earth-200/80 lg:right-8 lg:top-8">
          <span className="tabular-nums">
            {dosDigitos(total ? activa + 1 : 0)} / {dosDigitos(total || 7)}
          </span>
          <span className="flex items-center gap-1.5" aria-hidden="true">
            {(total ? secciones : Array.from({ length: 7 })).map((_, i) => (
              <span
                key={i}
                className={`h-[2px] w-4 rounded-full transition-colors duration-300 ${
                  i === activa ? "bg-white" : "bg-white/25"
                }`}
              />
            ))}
          </span>
        </div>

        <div
          className="pointer-events-none absolute inset-x-0 bottom-0 z-20 h-[2px] bg-white/10"
          aria-hidden="true"
        >
          <div
            ref={progressRef}
            className="h-full w-full origin-left bg-clay-300/80"
            style={{ transform: "scaleX(0)" }}
          />
        </div>

        <div
          className={`absolute left-4 top-4 z-30 rounded border border-white/10 bg-black/70 px-3 py-2 font-mono text-[11px] leading-relaxed text-emerald-300 backdrop-blur-sm transition-opacity duration-300 lg:left-8 lg:top-8 ${
            debug ? "opacity-100" : "pointer-events-none opacity-0"
          }`}
          aria-hidden={!debug}
        >
          <div>
            cam: <span ref={debugCamRef}>{seccionActiva?.camara ?? "—"}</span>
          </div>
          <div>
            p: <span ref={debugPRef}>0.0000</span>
          </div>
          <div>
            sección: <span ref={debugSecRef}>—</span>
          </div>
        </div>

        <div
          className={`absolute inset-0 z-30 flex flex-col items-center justify-center gap-4 bg-(--fondo-escaner) transition-opacity duration-500 ${
            status === "ready" ? "pointer-events-none opacity-0" : "opacity-100"
          }`}
          aria-hidden={status === "ready"}
          aria-live="polite"
        >
          {status === "error" ? (
            <div className="flex max-w-xs flex-col items-center gap-4 px-6 text-center">
              <p className="text-sm text-earth-200"><T t={textosInterfaz.error} /></p>
              <a
                href="/modelos"
                className="rounded-full border border-white/20 px-4 py-2 text-[11px] font-medium uppercase tracking-[0.2em] text-earth-50 transition-colors hover:bg-white/10"
              >
                <T t={textosInterfaz.verModelos} />
              </a>
            </div>
          ) : (
            <>
              <span
                className="h-8 w-8 animate-spin rounded-full border-2 border-white/20 border-t-white/80 motion-reduce:animate-none"
                aria-hidden="true"
              />
              <p className="text-[11px] font-medium uppercase tracking-[0.24em] text-earth-400">
                <T
                  t={
                    status === "idle"
                      ? textosInterfaz.preparando
                      : textosInterfaz.cargando
                  }
                />
              </p>
              <div className="h-[2px] w-40 overflow-hidden rounded-full bg-white/10">
                <div
                  className="h-full bg-white/70 transition-[width] duration-200"
                  style={{ width: `${Math.round(carga * 100)}%` }}
                />
              </div>
            </>
          )}
        </div>
      </div>
    </section>
  );
}
