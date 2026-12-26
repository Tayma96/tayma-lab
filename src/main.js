import "./style.css";
import {
  Engine, Scene, Vector3, Color4, Color3, HemisphericLight, DirectionalLight,
  MeshBuilder, StandardMaterial, ArcRotateCamera, ShadowGenerator
} from "@babylonjs/core";

const canvas = document.querySelector("#renderCanvas");
const engine = new Engine(canvas, true, { preserveDrawingBuffer: true, stencil: true, antialias: true });
const scene = new Scene(engine);
scene.clearColor = new Color4(0.055, 0.075, 0.11, 1);

const camera = new ArcRotateCamera("camera", -Math.PI / 2, 1.12, 11, new Vector3(0, 1, 0), scene);
camera.attachControl(canvas, true);
camera.lowerRadiusLimit = 6;
camera.upperRadiusLimit = 18;
camera.wheelPrecision = 45;
camera.panningSensibility = 0;
camera.lowerBetaLimit = 0.55;
camera.upperBetaLimit = 1.42;

const hemi = new HemisphericLight("ambient", new Vector3(0, 1, 0), scene);
hemi.intensity = 0.72;
const sun = new DirectionalLight("sun", new Vector3(-0.5, -1, 0.35), scene);
sun.position = new Vector3(8, 14, -8);
sun.intensity = 1.1;

const ground = MeshBuilder.CreateGround("ground", { width: 90, height: 90, subdivisions: 2 }, scene);
const groundMat = new StandardMaterial("ground-material", scene);
groundMat.diffuseColor = new Color3(0.18, 0.23, 0.25);
groundMat.specularColor = new Color3(0.08, 0.08, 0.08);
ground.material = groundMat;

const platform = MeshBuilder.CreateCylinder("spawn-platform", { diameter: 7, height: 0.28, tessellation: 48 }, scene);
platform.position.y = 0.14;
const platformMat = new StandardMaterial("platform-material", scene);
platformMat.diffuseColor = new Color3(0.28, 0.34, 0.39);
platformMat.emissiveColor = new Color3(0.025, 0.045, 0.06);
platform.material = platformMat;

const player = MeshBuilder.CreateCapsule("player", { height: 2, radius: 0.42, tessellation: 16 }, scene);
player.position.y = 1.15;
const playerMat = new StandardMaterial("player-material", scene);
playerMat.diffuseColor = new Color3(0.55, 0.68, 0.78);
playerMat.metallic = 0.18;
playerMat.roughness = 0.55;
player.material = playerMat;

const head = MeshBuilder.CreateSphere("helmet", { diameter: 0.62, segments: 16 }, scene);
head.parent = player;
head.position.y = 0.62;
const headMat = new StandardMaterial("helmet-material", scene);
headMat.diffuseColor = new Color3(0.78, 0.68, 0.48);
head.material = headMat;

const shadow = new ShadowGenerator(1024, sun);
shadow.useBlurExponentialShadowMap = true;
shadow.blurKernel = 24;
shadow.addShadowCaster(player);
ground.receiveShadows = true;
platform.receiveShadows = true;

for (let i = 0; i < 18; i++) {
  const angle = (i / 18) * Math.PI * 2;
  const radius = 13 + (i % 3) * 2.5;
  const height = 2.5 + (i % 5) * 0.8;
  const rock = MeshBuilder.CreateBox("distant-ruin", { width: 1.3 + (i % 2), height, depth: 1.2 + (i % 3) * 0.35 }, scene);
  rock.position.set(Math.cos(angle) * radius, height / 2, Math.sin(angle) * radius);
  rock.rotation.y = angle * 0.4;
  const mat = new StandardMaterial("ruin-mat-" + i, scene);
  mat.diffuseColor = new Color3(0.19, 0.22, 0.25);
  mat.specularColor = new Color3(0.02, 0.02, 0.02);
  rock.material = mat;
}

const held = new Set();
const keyMap = { w: "forward", ArrowUp: "forward", s: "back", ArrowDown: "back", a: "left", ArrowLeft: "left", d: "right", ArrowRight: "right" };
window.addEventListener("keydown", (event) => {
  const action = keyMap[event.key];
  if (action) { event.preventDefault(); held.add(action); }
});
window.addEventListener("keyup", (event) => {
  const action = keyMap[event.key];
  if (action) held.delete(action);
});
window.addEventListener("blur", () => held.clear());

document.querySelectorAll("[data-move]").forEach((button) => {
  const action = button.dataset.move;
  const start = (event) => { event.preventDefault(); held.add(action); button.classList.add("active"); button.setPointerCapture?.(event.pointerId); };
  const stop = (event) => { event.preventDefault(); held.delete(action); button.classList.remove("active"); };
  button.addEventListener("pointerdown", start);
  button.addEventListener("pointerup", stop);
  button.addEventListener("pointercancel", stop);
  button.addEventListener("lostpointercapture", stop);
});

scene.onBeforeRenderObservable.add(() => {
  const forward = Number(held.has("forward")) - Number(held.has("back"));
  const side = Number(held.has("right")) - Number(held.has("left"));
  if (!forward && !side) return;
  const direction = new Vector3(side, 0, forward).normalize();
  const angle = camera.alpha;
  const rotated = new Vector3(direction.x * Math.cos(angle) - direction.z * Math.sin(angle), 0, direction.x * Math.sin(angle) + direction.z * Math.cos(angle));
  player.position.addInPlace(rotated.scale(0.095));
  player.rotation.y = Math.atan2(rotated.x, rotated.z);
  camera.target.x = player.position.x;
  camera.target.z = player.position.z;
});

engine.runRenderLoop(() => scene.render());
window.addEventListener("resize", () => engine.resize());
