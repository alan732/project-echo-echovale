import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import type { ProceduralTextures } from "./textures";

interface Props {
  textures: ProceduralTextures;
  isNight: boolean;
  isRaining: boolean;
}

function PathSegment({
  from,
  to,
  width,
  textures,
}: {
  from: [number, number];
  to: [number, number];
  width: number;
  textures: ProceduralTextures;
}) {
  const dx = to[0] - from[0];
  const dz = to[1] - from[1];
  const len = Math.hypot(dx, dz);
  const angle = Math.atan2(dx, dz);
  const mx = (from[0] + to[0]) / 2;
  const mz = (from[1] + to[1]) / 2;
  return (
    <group position={[mx, 0.025, mz]} rotation={[0, angle, 0]}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[width + 0.45, len + 0.4]} />
        <meshStandardMaterial color="#6e5a3e" roughness={1} />
      </mesh>
      <mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[width, len + 0.2]} />
        <meshStandardMaterial
          map={textures.cobblestone}
          bumpMap={textures.cobblestoneBump}
          bumpScale={0.04}
          roughness={0.86}
        />
      </mesh>
    </group>
  );
}

export function TerrainAndWater({ textures, isNight, isRaining }: Props) {
  const brookMatRef = useRef<THREE.MeshPhysicalMaterial>(null);
  const fountainWaterRef = useRef<THREE.Mesh>(null);
  const jetRef = useRef<THREE.Mesh>(null);

  const surroundingHills = useMemo(
    () => [
      { pos: [-38, -2.5, -24], scale: [18, 8.5, 16], color: "#3d5a32" },
      { pos: [0, -2.0, -40], scale: [26, 10, 14], color: "#436336" },
      { pos: [36, -2.5, -20], scale: [19, 9, 17], color: "#3a5730" },
      { pos: [40, -3.0, 18], scale: [18, 7.5, 20], color: "#466838" },
      { pos: [-38, -3.0, 22], scale: [18, 7.0, 18], color: "#3c5831" },
      { pos: [2, -3.2, 42], scale: [28, 6.2, 14], color: "#486b3a" },
    ],
    []
  );

  useFrame((state) => {
    const t = state.clock.elapsedTime;
    if (fountainWaterRef.current) {
      fountainWaterRef.current.position.y = 0.66 + Math.sin(t * 2.5) * 0.015;
    }
    if (jetRef.current) {
      const s = 1 + Math.sin(t * 6.5) * 0.08;
      jetRef.current.scale.set(1, s, 1);
    }
    if (brookMatRef.current) {
      brookMatRef.current.roughness = isRaining ? 0.24 : 0.1;
    }
  });

  return (
    <group>
      {/* Main rolling village ground */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
        <circleGeometry args={[62, 48]} />
        <meshStandardMaterial
          map={textures.grass}
          bumpMap={textures.grassBump}
          bumpScale={0.05}
          roughness={0.94}
        />
      </mesh>

      {/* Distant valley hills framing Echovale */}
      {surroundingHills.map((h, i) => (
        <mesh
          key={i}
          position={h.pos as [number, number, number]}
          scale={h.scale as [number, number, number]}
          receiveShadow
        >
          <sphereGeometry args={[1, 20, 14]} />
          <meshStandardMaterial color={h.color} roughness={0.98} />
        </mesh>
      ))}

      {/* ---------- Central Town Square Cobblestone Plaza ---------- */}
      <mesh position={[0, 0.03, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <circleGeometry args={[6.9, 40]} />
        <meshStandardMaterial color="#6e5a3e" roughness={1} />
      </mesh>
      <mesh position={[0, 0.045, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <circleGeometry args={[6.35, 40]} />
        <meshStandardMaterial
          map={textures.cobblestone}
          bumpMap={textures.cobblestoneBump}
          bumpScale={0.06}
          roughness={isRaining ? 0.45 : 0.85}
        />
      </mesh>

      {/* Stone decorative ring around plaza */}
      <mesh position={[0, 0.055, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <ringGeometry args={[3.4, 3.65, 36]} />
        <meshStandardMaterial color="#9c9384" roughness={0.85} />
      </mesh>

      {/* ---------- Radiating Cobblestone Walking Paths ---------- */}
      <PathSegment from={[0, -5.8]} to={[0, -10.0]} width={2.7} textures={textures} />
      <PathSegment from={[4.0, -3.9]} to={[9.2, -5.0]} width={2.1} textures={textures} />
      <PathSegment from={[-4.0, -3.9]} to={[-8.8, -5.6]} width={2.2} textures={textures} />
      <PathSegment from={[4.0, 4.0]} to={[8.6, 6.2]} width={2.0} textures={textures} />
      <PathSegment from={[8.4, 6.0]} to={[12.8, 9.2]} width={1.8} textures={textures} />
      <PathSegment from={[0, 5.8]} to={[-1.8, 9.4]} width={2.1} textures={textures} />
      <PathSegment from={[-1.8, 9.2]} to={[-6.0, 9.6]} width={1.7} textures={textures} />
      <PathSegment from={[-1.8, 9.2]} to={[2.8, 10.6]} width={1.7} textures={textures} />
      <PathSegment from={[-5.4, 0.8]} to={[-12.2, 3.2]} width={2.0} textures={textures} />
      <PathSegment from={[-19.2, 3.2]} to={[-25.5, 3.2]} width={1.8} textures={textures} />
      <PathSegment from={[-5.2, -0.5]} to={[-13.0, -1.0]} width={1.6} textures={textures} />
      <PathSegment from={[9.2, -4.4]} to={[11.6, 5.8]} width={1.6} textures={textures} />

      {/* ---------- Town Square Singing Fountain ---------- */}
      <group position={[0, 0, 0]}>
        {/* Outer basin curb */}
        <mesh position={[0, 0.36, 0]} castShadow receiveShadow>
          <cylinderGeometry args={[2.55, 2.75, 0.72, 24]} />
          <meshStandardMaterial map={textures.stoneWall} roughness={0.82} />
        </mesh>
        {/* Top carved rim */}
        <mesh position={[0, 0.72, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <torusGeometry args={[2.46, 0.19, 10, 28]} />
          <meshStandardMaterial color="#b9b09f" roughness={0.72} />
        </mesh>
        {/* Basin water surface */}
        <mesh ref={fountainWaterRef} position={[0, 0.66, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[2.32, 28]} />
          <meshPhysicalMaterial
            color="#3da4c4"
            roughness={0.08}
            metalness={0.08}
            transmission={0.55}
            transparent
            opacity={0.88}
          />
        </mesh>
        {/* Inner stone pillar */}
        <mesh position={[0, 1.35, 0]} castShadow>
          <cylinderGeometry args={[0.38, 0.56, 1.8, 12]} />
          <meshStandardMaterial color="#9e9687" roughness={0.78} />
        </mesh>
        {/* Mid tier bowl */}
        <mesh position={[0, 1.78, 0]} castShadow>
          <cylinderGeometry args={[1.05, 0.36, 0.38, 16]} />
          <meshStandardMaterial color="#b2aa9a" roughness={0.76} />
        </mesh>
        <mesh position={[0, 1.98, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[0.92, 18]} />
          <meshStandardMaterial color="#58c0df" roughness={0.1} metalness={0.15} />
        </mesh>
        {/* Spire finial */}
        <mesh position={[0, 2.55, 0]} castShadow>
          <coneGeometry args={[0.26, 0.9, 10]} />
          <meshStandardMaterial color="#c99b49" metalness={0.62} roughness={0.32} />
        </mesh>
        {/* Animated water jet */}
        <mesh ref={jetRef} position={[0, 2.35, 0]}>
          <cylinderGeometry args={[0.1, 0.42, 0.72, 12]} />
          <meshStandardMaterial
            color="#bfefff"
            transparent
            opacity={0.58}
            emissive="#5cc6e8"
            emissiveIntensity={0.25}
          />
        </mesh>
        {/* Small planter pots framing fountain */}
        {[0, 1, 2, 3].map((idx) => {
          const a = (idx / 4) * Math.PI * 2 + Math.PI / 4;
          return (
            <group key={idx} position={[Math.cos(a) * 2.85, 0, Math.sin(a) * 2.85]}>
              <mesh position={[0, 0.25, 0]} castShadow>
                <cylinderGeometry args={[0.32, 0.26, 0.5, 10]} />
                <meshStandardMaterial color="#96563b" roughness={0.9} />
              </mesh>
              <mesh position={[0, 0.56, 0]} castShadow>
                <dodecahedronGeometry args={[0.34, 0]} />
                <meshStandardMaterial color="#4a7b3b" roughness={0.85} />
              </mesh>
              <mesh position={[0.1, 0.78, 0.05]}>
                <sphereGeometry args={[0.11, 8, 8]} />
                <meshStandardMaterial color={idx % 2 === 0 ? "#e67e51" : "#f0cb5c"} />
              </mesh>
            </group>
          );
        })}
      </group>

      {/* ---------- Winding Brook & Riverbed (West edge) ---------- */}
      <group position={[-16.2, 0, 0]}>
        {/* Sandy rocky bank border */}
        <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[6.4, 58]} />
          <meshStandardMaterial color="#73664f" roughness={0.96} />
        </mesh>
        {/* Clear dark-teal stream water */}
        <mesh position={[0, 0.06, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[4.6, 58]} />
          <meshPhysicalMaterial
            ref={brookMatRef}
            color="#2b8fa6"
            roughness={0.12}
            metalness={0.1}
            clearcoat={0.9}
            transparent
            opacity={0.88}
          />
        </mesh>
        {/* Foam ripples */}
        {[-12, -5, 1, 7, 13].map((rz, idx) => (
          <mesh key={idx} position={[Math.sin(idx) * 0.7, 0.09, rz]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[1.6, 0.25]} />
            <meshStandardMaterial color="#d2f2fa" transparent opacity={0.45} />
          </mesh>
        ))}
        {/* Lily pads */}
        {[-8.2, -3.5, 9.2, 10.6].map((lz, idx) => (
          <mesh key={idx} position={[(idx % 2 === 0 ? -1 : 1) * 1.1, 0.09, lz]} rotation={[-Math.PI / 2, 0, idx]}>
            <circleGeometry args={[0.42, 12, 0, Math.PI * 1.85]} />
            <meshStandardMaterial color="#4c7a3e" roughness={0.8} />
          </mesh>
        ))}
      </group>

      {/* ---------- Arched Stone Bridge across the Brook ---------- */}
      <group position={[-15.9, 0, 3.2]}>
        {/* Bridge arch deck segments */}
        {[-2.4, -1.2, 0, 1.2, 2.4].map((ox, i) => {
          const h = 0.85 * Math.cos((ox / 3.4) * (Math.PI / 2));
          return (
            <group key={i} position={[ox, h, 0]}>
              <mesh position={[0, -0.18, 0]} castShadow receiveShadow>
                <boxGeometry args={[1.38, 0.36, 3.2]} />
                <meshStandardMaterial map={textures.stoneWall} roughness={0.85} />
              </mesh>
              {/* Low parapet walls */}
              <mesh position={[0, 0.35, 1.48]} castShadow>
                <boxGeometry args={[1.38, 0.72, 0.28]} />
                <meshStandardMaterial color="#9e9585" roughness={0.86} />
              </mesh>
              <mesh position={[0, 0.35, -1.48]} castShadow>
                <boxGeometry args={[1.38, 0.72, 0.28]} />
                <meshStandardMaterial color="#9e9585" roughness={0.86} />
              </mesh>
            </group>
          );
        })}
        {/* Bridge corner stone posts with warm lanterns */}
        {[
          [-3.1, 1.48],
          [3.1, 1.48],
          [-3.1, -1.48],
          [3.1, -1.48],
        ].map(([px, pz], idx) => (
          <group key={idx} position={[px, 0, pz]}>
            <mesh position={[0, 0.65, 0]} castShadow>
              <boxGeometry args={[0.45, 1.3, 0.45]} />
              <meshStandardMaterial color="#8f8678" roughness={0.85} />
            </mesh>
            <mesh position={[0, 1.48, 0]}>
              <boxGeometry args={[0.26, 0.32, 0.26]} />
              <meshStandardMaterial
                color="#ffdf94"
                emissive="#ffaa38"
                emissiveIntensity={isNight ? 2.8 : 0.6}
              />
            </mesh>
          </group>
        ))}
      </group>

      {/* ---------- Wooden Riverside Dock ---------- */}
      <group position={[-13.9, 0.25, -1.0]}>
        <mesh position={[0, 0, 0]} castShadow receiveShadow>
          <boxGeometry args={[3.4, 0.2, 2.4]} />
          <meshStandardMaterial map={textures.woodPlank} roughness={0.9} />
        </mesh>
        {[
          [-1.5, -1.0],
          [-1.5, 1.0],
          [1.4, -1.0],
          [1.4, 1.0],
        ].map(([px, pz], idx) => (
          <mesh key={idx} position={[px, -0.35, pz]} castShadow>
            <cylinderGeometry args={[0.14, 0.16, 1.25, 8]} />
            <meshStandardMaterial color="#4a3320" roughness={0.95} />
          </mesh>
        ))}
        {/* Small wooden moored crate & lantern post */}
        <mesh position={[-1.0, 0.35, -0.7]} castShadow>
          <boxGeometry args={[0.6, 0.5, 0.6]} />
          <meshStandardMaterial color="#87613f" roughness={0.88} />
        </mesh>
        <mesh position={[1.35, 1.1, 0.9]} castShadow>
          <cylinderGeometry args={[0.06, 0.08, 2.2, 8]} />
          <meshStandardMaterial color="#3b2818" roughness={0.9} />
        </mesh>
        <mesh position={[1.35, 2.1, 0.9]}>
          <boxGeometry args={[0.24, 0.28, 0.24]} />
          <meshStandardMaterial
            color="#ffdf94"
            emissive="#ffaa38"
            emissiveIntensity={isNight ? 3.2 : 0.7}
          />
        </mesh>
      </group>
    </group>
  );
}
