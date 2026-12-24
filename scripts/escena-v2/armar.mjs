// Convierte escena.json + escena.bin (de escena.py) en un GLB con la calabaza escaneada de la escena anterior.
// Uso: node armar.mjs <dir con escena.json> <glb con la calabaza> <salida.glb>
import fs from 'node:fs';
import { NodeIO, Document } from '@gltf-transform/core';
import { ALL_EXTENSIONS, KHRLightsPunctual, KHRMaterialsEmissiveStrength } from '@gltf-transform/extensions';
import { mergeDocuments, prune, unpartition } from '@gltf-transform/functions';
import draco3d from 'draco3dgltf';

const [dir, srcGlb, outGlb] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
  'draco3d.decoder': await draco3d.createDecoderModule(),
  'draco3d.encoder': await draco3d.createEncoderModule(),
});
const info = JSON.parse(fs.readFileSync(`${dir}/escena.json`, 'utf8'));
const bin = fs.readFileSync(`${dir}/escena.bin`);
const view = (r, T) => new T(bin.buffer.slice(bin.byteOffset + r.offset, bin.byteOffset + r.offset + r.length));

const doc = new Document();
const buffer = doc.createBuffer();
const root = doc.getRoot();
const scene = doc.createScene('Web_GLB');
root.setDefaultScene(scene);
const lights = doc.createExtension(KHRLightsPunctual);
const emis = doc.createExtension(KHRMaterialsEmissiveStrength);

// materiales
const mats = {};
for (const [k, m] of Object.entries(info.materiales)) {
  const mat = doc.createMaterial(k).setBaseColorFactor(m.base).setRoughnessFactor(m.rough).setMetallicFactor(m.metal);
  if (m.alpha < 1) mat.setAlphaMode('BLEND');
  if (m.emissive) {
    mat.setEmissiveFactor(m.emissive);
    if (m.emissive_strength && m.emissive_strength !== 1) mat.setExtension('KHR_materials_emissive_strength', emis.createEmissiveStrength().setEmissiveStrength(m.emissive_strength));
  }
  mats[k] = mat;
}

// nodos
const nodes = {};
for (const [name, t] of Object.entries(info.nodes)) {
  const n = doc.createNode(name);
  if (t.translation) n.setTranslation(t.translation);
  if (t.rotation) n.setRotation(t.rotation);
  if (t.scale) n.setScale(t.scale);
  nodes[name] = n;
}
for (const [name, parent] of Object.entries(info.parent)) {
  if (parent) nodes[parent].addChild(nodes[name]); else scene.addChild(nodes[name]);
}
for (const [name, list] of Object.entries(info.meshes)) {
  const mesh = doc.createMesh(name);
  for (const m of list) {
    const pos = doc.createAccessor().setType('VEC3').setArray(view(m.position, Float32Array)).setBuffer(buffer);
    const nor = doc.createAccessor().setType('VEC3').setArray(view(m.normal, Float32Array)).setBuffer(buffer);
    const idx = doc.createAccessor().setType('SCALAR').setArray(view(m.index, Uint32Array)).setBuffer(buffer);
    mesh.addPrimitive(doc.createPrimitive().setAttribute('POSITION', pos).setAttribute('NORMAL', nor).setIndices(idx).setMaterial(mats[m.material]));
  }
  nodes[name].setMesh(mesh);
}

// luz del módulo (la intensidad real la fija el sitio)
const spot = lights.createLight('LUZ_Anillo').setType('spot').setIntensity(1).setColor([1, 0.92, 0.82])
  .setInnerConeAngle(0.35).setOuterConeAngle(0.6).setRange(0.34); // el alcance corto deja oscuro el fondo flocado
nodes['LUZ_Anillo'].setExtension('KHR_lights_punctual', spot);

// cámara y nodos auxiliares (FOV_Web.scale.x = fov vertical en grados, FLASH_Web.scale.x = intensidad relativa)
const cam = doc.createCamera('CAM_Web').setType('perspective').setYFov((30 * Math.PI) / 180).setAspectRatio(16 / 9).setZNear(0.005).setZFar(100);
for (const name of ['CAM_Web', 'FOV_Web', 'FLASH_Web']) { nodes[name] = doc.createNode(name); scene.addChild(nodes[name]); }
nodes['CAM_Web'].setCamera(cam);

// calabaza escaneada de la escena anterior
const src = await io.read(srcGlb);
const sroot = src.getRoot();
let cal = null;
for (const n of sroot.listNodes()) if (n.getMesh() && /Captura1Feb2026/.test(n.getMesh().getName())) cal = n;
if (!cal) throw new Error('no encontré la calabaza');
for (const a of sroot.listAnimations()) a.dispose();
// deja la calabaza sola en la escena (sirve con la escena anterior o con una ya generada por este script)
cal.getParentNode()?.removeChild(cal);
const sc0 = sroot.listScenes()[0];
for (const sc of sroot.listScenes()) for (const c of sc.listChildren()) sc.removeChild(c);
sc0.addChild(cal);
for (const n of sroot.listNodes()) if (n !== cal) n.dispose();
await src.transform(prune());
// centra la calabaza en su propio nodo
const pos = cal.getMesh().listPrimitives()[0].getAttribute('POSITION');
const mn = pos.getMin([]), mx = pos.getMax([]);
const c = [(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2];
cal.setTranslation([-c[0], -c[1], -c[2]]).setRotation([0, 0, 0, 1]).setScale([1, 1, 1]);
console.log('calabaza (m):', (mx[0] - mn[0]).toFixed(4), (mx[1] - mn[1]).toFixed(4), (mx[2] - mn[2]).toFixed(4));
const map = mergeDocuments(doc, src);
const calN = map.get(cal);
for (const sc of root.listScenes()) if (sc !== scene) { for (const ch of sc.listChildren()) sc.removeChild(ch); sc.dispose(); }
// Objeto está en mm y Z arriba; la calabaza en m y Y arriba
const wrap = doc.createNode('Calabaza').setScale([1000, 1000, 1000]).setRotation([Math.SQRT1_2, 0, 0, Math.SQRT1_2]);
wrap.addChild(calN);
nodes['Objeto'].addChild(wrap);

// animación
const times = doc.createAccessor().setType('SCALAR').setArray(view(info.times, Float32Array)).setBuffer(buffer);
const anim = doc.createAnimation('Escaner');
for (const [name, chans] of Object.entries(info.anim)) {
  for (const [path, r] of Object.entries(chans)) {
    const out = doc.createAccessor().setType(path === 'rotation' ? 'VEC4' : 'VEC3').setArray(view(r, Float32Array)).setBuffer(buffer);
    const s = doc.createAnimationSampler().setInput(times).setOutput(out).setInterpolation('LINEAR');
    anim.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(nodes[name]).setTargetPath(path).setSampler(s));
  }
}
await doc.transform(unpartition(), prune({ keepLeaves: true, keepAttributes: true }));
await io.write(outGlb, doc);
fs.writeFileSync(outGlb.replace(/\.glb$/, '.secciones.json'), JSON.stringify({ duracion_s: info.duracion, secciones: info.secciones }, null, 1));
console.log('listo', outGlb);
