import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

interface Props {
  minuteOfDay: number;
  weather: "clear" | "rain" | "overcast" | "golden";
}

function lerpColor(a: THREE.Color, b: THREE.Color, t: number, out: THREE.Color) {
  out.copy(a).lerp(b, Math.max(0, Math.min(1, t)));
}

const SKY_VERT = `
  varying vec3 vWorldPos;
  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vWorldPos = wp.xyz;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

const SKY_FRAG = `
  uniform vec3 uZenith;
  uniform vec3 uHorizon;
  varying vec3 vWorldPos;
  void main() {
    float h = normalize(vWorldPos).y;
    float t = pow(max(h, 0.0), 0.55);
    vec3 col = mix(uHorizon, uZenith, t);
    gl_FragColor = vec4(col, 1.0);
  }
`;

export function SkyAndWeather({ minuteOfDay, weather }: Props) {
  const sunRef = useRef<THREE.DirectionalLight>(null);
  const hemiRef = useRef<THREE.HemisphereLight>(null);
  const moonRef = useRef<THREE.DirectionalLight>(null);
  const fogRef = useRef<THREE.Fog>(null);
  const rainRef = useRef<THREE.LineSegments>(null);
  const starsRef = useRef<THREE.Points>(null);
  const cloudsRef = useRef<THREE.Group>(null);

  const skyMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        uniforms: {
          uZenith: { value: new THREE.Color("#4f7cb8") },
          uHorizon: { value: new THREE.Color("#f0caa0") },
        },
        vertexShader: SKY_VERT,
        fragmentShader: SKY_FRAG,
      }),
    []
  );

  // Stars field
  const starGeo = useMemo(() => {
    const count = 420;
    const pos = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      const r = 85 + Math.random() * 25;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.random() * Math.PI * 0.44;
      pos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      pos[i * 3 + 1] = r * Math.cos(phi) + 6;
      pos[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    return g;
  }, []);

  // Rain streaks (elongated diagonal lines so rain reads unmistakably as rain, not snow)
  const rainGeo = useMemo(() => {
    const count = 650;
    const pos = new Float32Array(count * 6);
    for (let i = 0; i < count; i++) {
      const x = (Math.random() - 0.5) * 60;
      const y = Math.random() * 26;
      const z = (Math.random() - 0.5) * 60;
      pos[i * 6] = x;
      pos[i * 6 + 1] = y;
      pos[i * 6 + 2] = z;
      pos[i * 6 + 3] = x - 0.14;
      pos[i * 6 + 4] = y - 1.35;
      pos[i * 6 + 5] = z;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    return g;
  }, []);

  const clouds = useMemo(
    () => [
      { x: -24, y: 22, z: -26, s: 1.5 },
      { x: 18, y: 24, z: -28, s: 1.8 },
      { x: -6, y: 25, z: -38, s: 2.1 },
      { x: 30, y: 21, z: -12, s: 1.4 },
      { x: -32, y: 23, z: 8, s: 1.6 },
    ],
    []
  );

  // Reusable palette colors (avoid GC per frame)
  const palette = useMemo(
    () => ({
      nightZ: new THREE.Color("#0b1224"),
      nightH: new THREE.Color("#1d2842"),
      dawnZ: new THREE.Color("#4d699e"),
      dawnH: new THREE.Color("#f0b57c"),
      dayZ: new THREE.Color("#4f86c6"),
      dayH: new THREE.Color("#d9e9f6"),
      duskZ: new THREE.Color("#3a4574"),
      duskH: new THREE.Color("#e89763"),
      rainZ: new THREE.Color("#36414f"),
      rainH: new THREE.Color("#6e7b87"),
      sunDay: new THREE.Color("#fff3dd"),
      sunGold: new THREE.Color("#ffb668"),
      sunNight: new THREE.Color("#7ba0d6"),
      tmpZ: new THREE.Color(),
      tmpH: new THREE.Color(),
      tmpS: new THREE.Color(),
    }),
    []
  );

  useFrame((_, delta) => {
    const hour = minuteOfDay / 60; // 0..24
    // Sun arc: sunrise 5.5, noon 12.5, sunset 19.5
    const sunAngle = ((hour - 6) / 12) * Math.PI;
    const elevation = Math.sin(sunAngle); // >0 day, <0 night
    const sunX = Math.cos(sunAngle) * 34;
    const sunY = Math.max(-10, elevation * 34);
    const sunZ = 18;

    let starOpacity = 0;
    let sunIntensity = 0;
    let hemiIntensity = 0.35;
    let moonIntensity = 0;

    if (elevation > 0.25) {
      // Full day
      const t = Math.min(1, (elevation - 0.25) / 0.5);
      lerpColor(palette.dawnZ, palette.dayZ, t, palette.tmpZ);
      lerpColor(palette.dawnH, palette.dayH, t, palette.tmpH);
      lerpColor(palette.sunGold, palette.sunDay, t, palette.tmpS);
      sunIntensity = 2.4 + t * 0.6;
      hemiIntensity = 0.72 + t * 0.18;
      starOpacity = 0;
    } else if (elevation > -0.1) {
      // Golden hour / dusk / dawn
      const t = (elevation + 0.1) / 0.35;
      const isMorning = hour < 12;
      lerpColor(palette.nightZ, isMorning ? palette.dawnZ : palette.duskZ, t, palette.tmpZ);
      lerpColor(palette.nightH, isMorning ? palette.dawnH : palette.duskH, t, palette.tmpH);
      palette.tmpS.copy(palette.sunGold);
      sunIntensity = Math.max(0.15, t * 2.3);
      hemiIntensity = 0.28 + t * 0.45;
      starOpacity = Math.max(0, 1 - t * 1.4);
      moonIntensity = Math.max(0, (1 - t) * 0.45);
    } else {
      // Deep cozy night (readable silhouettes with warm lantern contrast)
      palette.tmpZ.copy(palette.nightZ);
      palette.tmpH.copy(palette.nightH);
      palette.tmpS.copy(palette.sunNight);
      sunIntensity = 0;
      hemiIntensity = 0.44;
      moonIntensity = 0.92;
      starOpacity = 0.94;
    }

    if (weather === "rain" || weather === "overcast") {
      const amt = weather === "rain" ? 0.68 : 0.4;
      palette.tmpZ.lerp(palette.rainZ, amt);
      palette.tmpH.lerp(palette.rainH, amt);
      sunIntensity *= weather === "rain" ? 0.45 : 0.72;
      starOpacity *= 0.2;
    }

    skyMat.uniforms.uZenith.value.copy(palette.tmpZ);
    skyMat.uniforms.uHorizon.value.copy(palette.tmpH);

    if (sunRef.current) {
      sunRef.current.position.set(sunX, Math.max(2.5, sunY), sunZ);
      sunRef.current.intensity = sunIntensity;
      sunRef.current.color.copy(palette.tmpS);
    }
    if (moonRef.current) {
      moonRef.current.intensity = moonIntensity;
    }
    if (hemiRef.current) {
      hemiRef.current.intensity = hemiIntensity;
      hemiRef.current.color.copy(palette.tmpH);
    }
    if (fogRef.current) {
      fogRef.current.color.copy(palette.tmpH);
    }
    if (starsRef.current) {
      const mat = starsRef.current.material as THREE.PointsMaterial;
      mat.opacity = starOpacity;
      starsRef.current.visible = starOpacity > 0.02;
    }
    if (cloudsRef.current) {
      cloudsRef.current.position.x = Math.sin(performance.now() * 0.00004) * 10;
    }

    if (rainRef.current && weather === "rain") {
      const arr = (rainRef.current.geometry.attributes.position as THREE.BufferAttribute).array as Float32Array;
      const fall = delta * 30;
      const drift = delta * 3.0;
      for (let i = 0; i < arr.length; i += 6) {
        arr[i] -= drift;
        arr[i + 1] -= fall;
        arr[i + 3] -= drift;
        arr[i + 4] -= fall;
        if (arr[i + 1] < 0) {
          const rx = (Math.random() - 0.5) * 60;
          const ry = 22 + Math.random() * 6;
          const rz = (Math.random() - 0.5) * 60;
          arr[i] = rx;
          arr[i + 1] = ry;
          arr[i + 2] = rz;
          arr[i + 3] = rx - 0.14;
          arr[i + 4] = ry - 1.35;
          arr[i + 5] = rz;
        }
      }
      rainRef.current.geometry.attributes.position.needsUpdate = true;
    }
  });

  const isNight = minuteOfDay < 340 || minuteOfDay > 1210;

  return (
    <group>
      <fog ref={fogRef} attach="fog" args={["#d9c3a5", 46, 118]} />

      {/* Sky dome */}
      <mesh material={skyMat} scale={[120, 120, 120]}>
        <sphereGeometry args={[1, 28, 18]} />
      </mesh>

      {/* Sun directional light with soft PCF shadow frustum covering Echovale */}
      <directionalLight
        ref={sunRef}
        castShadow
        position={[24, 22, 18]}
        intensity={2.4}
        color="#ffdfb4"
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-28}
        shadow-camera-right={28}
        shadow-camera-top={28}
        shadow-camera-bottom={-28}
        shadow-camera-near={2}
        shadow-camera-far={90}
        shadow-bias={-0.0005}
        shadow-normalBias={0.035}
      />

      {/* Cool moonlight for night readability */}
      <directionalLight
        ref={moonRef}
        position={[-22, 24, -18]}
        intensity={0}
        color="#89b0e8"
      />

      <hemisphereLight ref={hemiRef} args={["#e8d5bb", "#3a4630", 0.75]} />

      {/* Stars */}
      <points ref={starsRef} geometry={starGeo}>
        <pointsMaterial
          color="#eef4ff"
          size={0.7}
          sizeAttenuation
          transparent
          opacity={0}
          depthWrite={false}
        />
      </points>

      {/* Stylized drifting clouds */}
      <group ref={cloudsRef}>
        {clouds.map((cl, i) => (
          <group key={i} position={[cl.x, cl.y, cl.z]} scale={cl.s}>
            <mesh position={[0, 0, 0]}>
              <sphereGeometry args={[2.2, 12, 10]} />
              <meshStandardMaterial
                color={weather === "rain" ? "#5d6773" : isNight ? "#2a354d" : "#f5efe6"}
                roughness={1}
                transparent
                opacity={0.78}
              />
            </mesh>
            <mesh position={[1.9, -0.3, 0.2]}>
              <sphereGeometry args={[1.6, 10, 8]} />
              <meshStandardMaterial
                color={weather === "rain" ? "#535d68" : isNight ? "#253046" : "#efe8dc"}
                roughness={1}
                transparent
                opacity={0.75}
              />
            </mesh>
            <mesh position={[-1.8, -0.4, -0.2]}>
              <sphereGeometry args={[1.5, 10, 8]} />
              <meshStandardMaterial
                color={weather === "rain" ? "#535d68" : isNight ? "#253046" : "#efe8dc"}
                roughness={1}
                transparent
                opacity={0.75}
              />
            </mesh>
          </group>
        ))}
      </group>

      {/* Live rainfall streak curtain */}
      {weather === "rain" && (
        <lineSegments ref={rainRef} geometry={rainGeo}>
          <lineBasicMaterial color="#b4d5f5" transparent opacity={0.48} depthWrite={false} />
        </lineSegments>
      )}
    </group>
  );
}
