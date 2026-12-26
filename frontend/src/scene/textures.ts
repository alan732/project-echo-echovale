import * as THREE from "three";

export interface ProceduralTextures {
  grass: THREE.CanvasTexture;
  grassBump: THREE.CanvasTexture;
  cobblestone: THREE.CanvasTexture;
  cobblestoneBump: THREE.CanvasTexture;
  stoneWall: THREE.CanvasTexture;
  timberWall: THREE.CanvasTexture;
  woodPlank: THREE.CanvasTexture;
  soil: THREE.CanvasTexture;
  roofSlate: THREE.CanvasTexture;
  roofTerracotta: THREE.CanvasTexture;
  roofMoss: THREE.CanvasTexture;
  roofChestnut: THREE.CanvasTexture;
  awningStripe: THREE.CanvasTexture;
  clockDial: THREE.CanvasTexture;
  dispose: () => void;
}

function seededRand(seed: number) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

function finalizeTexture(
  canvas: HTMLCanvasElement,
  repeatX: number,
  repeatY: number,
  isColor = true
): THREE.CanvasTexture {
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.anisotropy = 4;
  if (isColor) tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

function createGrass(rand: () => number) {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  ctx.fillStyle = "#5c8041";
  ctx.fillRect(0, 0, size, size);

  const b = document.createElement("canvas");
  b.width = b.height = size;
  const bctx = b.getContext("2d")!;
  bctx.fillStyle = "#808080";
  bctx.fillRect(0, 0, size, size);

  for (let i = 0; i < 1800; i++) {
    const x = rand() * size;
    const y = rand() * size;
    const r = 1 + rand() * 3.5;
    const shade = rand();
    ctx.fillStyle =
      shade > 0.7 ? "#769c50" : shade > 0.35 ? "#577b3d" : "#496933";
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();

    const bv = Math.floor(110 + rand() * 60);
    bctx.fillStyle = `rgb(${bv},${bv},${bv})`;
    bctx.fillRect(x, y, r * 0.8, r * 0.8);
  }
  // Tiny subtle wildflower flecks
  for (let i = 0; i < 40; i++) {
    ctx.fillStyle = rand() > 0.5 ? "#dbe4b0" : "#e8d290";
    ctx.fillRect(rand() * size, rand() * size, 2, 2);
  }
  return {
    color: finalizeTexture(c, 10, 10, true),
    bump: finalizeTexture(b, 10, 10, false),
  };
}

function createCobblestone(rand: () => number) {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  ctx.fillStyle = "#4b4b3d"; // warm mossy grout
  ctx.fillRect(0, 0, size, size);

  const b = document.createElement("canvas");
  b.width = b.height = size;
  const bctx = b.getContext("2d")!;
  bctx.fillStyle = "#303030";
  bctx.fillRect(0, 0, size, size);

  const rows = 8;
  const rowH = size / rows;
  for (let row = 0; row < rows; row++) {
    const offset = row % 2 === 0 ? 0 : 18;
    let x = -offset;
    while (x < size) {
      const w = 24 + rand() * 18;
      const h = rowH - 4;
      const y = row * rowH + 2;
      const base = Math.floor(148 + (rand() - 0.5) * 44);
      const warm = Math.floor((rand() - 0.3) * 18);
      ctx.fillStyle = `rgb(${base + warm},${base + Math.floor(warm * 0.5)},${base - 12})`;
      ctx.beginPath();
      ctx.roundRect(x + 2, y, w - 4, h, 5);
      ctx.fill();

      const bv = Math.floor(195 + rand() * 45);
      bctx.fillStyle = `rgb(${bv},${bv},${bv})`;
      bctx.beginPath();
      bctx.roundRect(x + 2, y, w - 4, h, 5);
      bctx.fill();

      x += w;
    }
  }
  return {
    color: finalizeTexture(c, 5, 5, true),
    bump: finalizeTexture(b, 5, 5, false),
  };
}

function createStoneWall(rand: () => number) {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  ctx.fillStyle = "#524c44";
  ctx.fillRect(0, 0, size, size);

  const rows = 8;
  const rh = size / rows;
  for (let r = 0; r < rows; r++) {
    let x = r % 2 === 0 ? 0 : -22;
    while (x < size) {
      const w = 36 + rand() * 28;
      const lum = Math.floor(126 + (rand() - 0.5) * 38);
      ctx.fillStyle = `rgb(${lum + 8},${lum + 2},${lum - 8})`;
      ctx.beginPath();
      ctx.roundRect(x + 2, r * rh + 2, w - 4, rh - 4, 3);
      ctx.fill();
      x += w;
    }
  }
  return finalizeTexture(c, 2, 1.5, true);
}

function createTimberWall(rand: () => number) {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  // Warm cream plaster
  ctx.fillStyle = "#e6dcc8";
  ctx.fillRect(0, 0, size, size);
  for (let i = 0; i < 600; i++) {
    const shade = 212 + Math.floor(rand() * 24);
    ctx.fillStyle = `rgba(${shade},${shade - 8},${shade - 22},0.35)`;
    ctx.fillRect(rand() * size, rand() * size, 8, 8);
  }
  // Dark oak half-timber beams
  ctx.fillStyle = "#523826";
  ctx.fillRect(0, 0, size, 18);
  ctx.fillRect(0, size - 20, size, 20);
  ctx.fillRect(0, size / 2 - 7, size, 14);
  ctx.fillRect(0, 0, 16, size);
  ctx.fillRect(size - 16, 0, 16, size);
  ctx.fillRect(size / 2 - 7, 0, 14, size);
  // Diagonal braces
  ctx.lineWidth = 10;
  ctx.strokeStyle = "#523826";
  ctx.beginPath();
  ctx.moveTo(12, 12);
  ctx.lineTo(size / 2, size / 2);
  ctx.moveTo(size - 12, 12);
  ctx.lineTo(size / 2, size / 2);
  ctx.stroke();

  return finalizeTexture(c, 1, 1, true);
}

function createWoodPlank(rand: () => number) {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  const planks = 8;
  const ph = size / planks;
  for (let i = 0; i < planks; i++) {
    const base = 118 + Math.floor((rand() - 0.5) * 32);
    ctx.fillStyle = `rgb(${base + 24},${base - 6},${base - 34})`;
    ctx.fillRect(0, i * ph + 1, size, ph - 2);
    ctx.fillStyle = "rgba(40,22,10,0.45)";
    ctx.fillRect(0, i * ph, size, 2);
    // grain lines
    ctx.strokeStyle = "rgba(65,38,18,0.18)";
    for (let g = 0; g < 6; g++) {
      ctx.beginPath();
      const gy = i * ph + 4 + rand() * (ph - 8);
      ctx.moveTo(0, gy);
      ctx.lineTo(size, gy + (rand() - 0.5) * 3);
      ctx.stroke();
    }
  }
  return finalizeTexture(c, 2, 2, true);
}

function createSoil(rand: () => number) {
  const size = 128;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  ctx.fillStyle = "#5c4129";
  ctx.fillRect(0, 0, size, size);
  for (let i = 0; i < 600; i++) {
    const l = 68 + Math.floor(rand() * 36);
    ctx.fillStyle = `rgb(${l + 14},${l - 4},${l - 22})`;
    ctx.fillRect(rand() * size, rand() * size, 3, 3);
  }
  return finalizeTexture(c, 2, 2, true);
}

function createRoofShingles(baseHex: string, darkHex: string, lightHex: string, rand: () => number) {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  ctx.fillStyle = darkHex;
  ctx.fillRect(0, 0, size, size);

  const rows = 10;
  const cols = 8;
  const rh = size / rows;
  const cw = size / cols;
  for (let r = 0; r < rows; r++) {
    const shift = r % 2 === 0 ? 0 : cw / 2;
    for (let col = -1; col <= cols; col++) {
      const pick = rand();
      ctx.fillStyle = pick > 0.7 ? lightHex : pick > 0.25 ? baseHex : darkHex;
      const x = col * cw + shift;
      const y = r * rh;
      ctx.beginPath();
      ctx.roundRect(x + 1.5, y + 1.5, cw - 3, rh - 1.5, [2, 2, 6, 6]);
      ctx.fill();
    }
  }
  return finalizeTexture(c, 2.5, 2, true);
}

function createAwningStripe() {
  const size = 128;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  const stripes = 8;
  const sw = size / stripes;
  for (let i = 0; i < stripes; i++) {
    ctx.fillStyle = i % 2 === 0 ? "#b83d2e" : "#f2e8d5";
    ctx.fillRect(i * sw, 0, sw, size);
  }
  return finalizeTexture(c, 2, 1, true);
}

function createClockDial() {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const ctx = c.getContext("2d")!;
  ctx.fillStyle = "#f2e8ce";
  ctx.beginPath();
  ctx.arc(size / 2, size / 2, 120, 0, Math.PI * 2);
  ctx.fill();
  ctx.lineWidth = 10;
  ctx.strokeStyle = "#8a622a";
  ctx.stroke();

  ctx.fillStyle = "#2b2016";
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
    const x = size / 2 + Math.cos(a) * 92;
    const y = size / 2 + Math.sin(a) * 92;
    ctx.beginPath();
    ctx.arc(x, y, i % 3 === 0 ? 7 : 4, 0, Math.PI * 2);
    ctx.fill();
  }
  // Hands
  ctx.lineCap = "round";
  ctx.strokeStyle = "#241910";
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.moveTo(size / 2, size / 2);
  ctx.lineTo(size / 2 - 42, size / 2 - 36);
  ctx.stroke();
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(size / 2, size / 2);
  ctx.lineTo(size / 2 + 58, size / 2 - 22);
  ctx.stroke();

  ctx.fillStyle = "#c99738";
  ctx.beginPath();
  ctx.arc(size / 2, size / 2, 9, 0, Math.PI * 2);
  ctx.fill();

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

export function buildProceduralTextures(): ProceduralTextures {
  const rand = seededRand(2026);
  const grass = createGrass(rand);
  const cobble = createCobblestone(rand);
  const stoneWall = createStoneWall(rand);
  const timberWall = createTimberWall(rand);
  const woodPlank = createWoodPlank(rand);
  const soil = createSoil(rand);
  const roofSlate = createRoofShingles("#41587a", "#2b3a50", "#567299", rand);
  const roofTerracotta = createRoofShingles("#b55738", "#7f3822", "#cc6f4e", rand);
  const roofMoss = createRoofShingles("#466e46", "#2f4a2f", "#5e8c5d", rand);
  const roofChestnut = createRoofShingles("#7c4d32", "#52321f", "#996444", rand);
  const awningStripe = createAwningStripe();
  const clockDial = createClockDial();

  const all = [
    grass.color,
    grass.bump,
    cobble.color,
    cobble.bump,
    stoneWall,
    timberWall,
    woodPlank,
    soil,
    roofSlate,
    roofTerracotta,
    roofMoss,
    roofChestnut,
    awningStripe,
    clockDial,
  ];

  return {
    grass: grass.color,
    grassBump: grass.bump,
    cobblestone: cobble.color,
    cobblestoneBump: cobble.bump,
    stoneWall,
    timberWall,
    woodPlank,
    soil,
    roofSlate,
    roofTerracotta,
    roofMoss,
    roofChestnut,
    awningStripe,
    clockDial,
    dispose: () => all.forEach((t) => t.dispose()),
  };
}
