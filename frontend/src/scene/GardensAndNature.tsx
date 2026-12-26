import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import type { ProceduralTextures } from "./textures";

interface Props {
  textures: ProceduralTextures;
}

function RaisedBed({
  position,
  cropType,
  textures,
}: {
  position: [number, number, number];
  cropType: "pumpkin" | "cabbage" | "corn" | "berries";
  textures: ProceduralTextures;
}) {
  return (
    <group position={position}>
      {/* Timber frame */}
      <mesh position={[0, 0.22, 0]} castShadow receiveShadow>
        <boxGeometry args={[2.5, 0.44, 1.45]} />
        <meshStandardMaterial map={textures.woodPlank} roughness={0.9} />
      </mesh>
      {/* Rich soil */}
      <mesh position={[0, 0.42, 0]} receiveShadow>
        <boxGeometry args={[2.22, 0.08, 1.2]} />
        <meshStandardMaterial map={textures.soil} roughness={0.98} />
      </mesh>
      {/* Colorful crops inspired by Echovale garden reference */}
      {cropType === "pumpkin" &&
        [-0.65, 0.15, 0.72].map((cx, i) => (
          <group key={i} position={[cx, 0.58, i === 1 ? 0.2 : -0.15]}>
            <mesh castShadow>
              <sphereGeometry args={[0.24, 10, 8]} />
              <meshStandardMaterial color={i === 1 ? "#e87e24" : "#d96a1c"} roughness={0.7} />
            </mesh>
            <mesh position={[0, 0.22, 0]}>
              <cylinderGeometry args={[0.03, 0.05, 0.12, 6]} />
              <meshStandardMaterial color="#3c612a" />
            </mesh>
          </group>
        ))}
      {cropType === "cabbage" &&
        [-0.75, -0.25, 0.25, 0.75].map((cx, i) => (
          <mesh key={i} position={[cx, 0.58, i % 2 === 0 ? -0.25 : 0.25]} castShadow>
            <dodecahedronGeometry args={[0.22, 0]} />
            <meshStandardMaterial color={i % 2 === 0 ? "#5a9a47" : "#74b05b"} roughness={0.78} />
          </mesh>
        ))}
      {cropType === "corn" &&
        [-0.75, -0.25, 0.25, 0.75].map((cx, i) => (
          <group key={i} position={[cx, 0.45, i % 2 === 0 ? -0.22 : 0.22]}>
            <mesh position={[0, 0.42, 0]} castShadow>
              <cylinderGeometry args={[0.04, 0.06, 0.85, 6]} />
              <meshStandardMaterial color="#4e8034" />
            </mesh>
            <mesh position={[0.08, 0.52, 0]}>
              <capsuleGeometry args={[0.07, 0.2, 4, 6]} />
              <meshStandardMaterial color="#edc240" roughness={0.7} />
            </mesh>
          </group>
        ))}
      {cropType === "berries" &&
        [-0.65, 0, 0.65].map((cx, i) => (
          <group key={i} position={[cx, 0.64, i === 1 ? -0.15 : 0.18]}>
            <mesh castShadow>
              <dodecahedronGeometry args={[0.26, 0]} />
              <meshStandardMaterial color="#3c733a" roughness={0.85} />
            </mesh>
            <mesh position={[0.14, 0.12, 0.1]}>
              <sphereGeometry args={[0.08, 6, 6]} />
              <meshStandardMaterial color={i % 2 === 0 ? "#9c52b5" : "#d94f5c"} />
            </mesh>
          </group>
        ))}
    </group>
  );
}

function StylizedTree({
  position,
  scale = 1,
  variant = "oak",
}: {
  position: [number, number, number];
  scale?: number;
  variant?: "oak" | "pine" | "autumn";
}) {
  const crownRef = useRef<THREE.Group>(null);
  const phase = position[0] * 0.37 + position[2] * 0.21;

  useFrame((state) => {
    if (crownRef.current) {
      crownRef.current.rotation.z = Math.sin(state.clock.elapsedTime * 0.9 + phase) * 0.025;
    }
  });

  if (variant === "pine") {
    return (
      <group position={position} scale={scale}>
        <mesh position={[0, 1.0, 0]} castShadow>
          <cylinderGeometry args={[0.2, 0.3, 2.0, 7]} />
          <meshStandardMaterial color="#593c28" roughness={0.95} />
        </mesh>
        <group ref={crownRef}>
          <mesh position={[0, 2.3, 0]} castShadow>
            <coneGeometry args={[1.55, 2.3, 8]} />
            <meshStandardMaterial color="#305937" roughness={0.9} />
          </mesh>
          <mesh position={[0, 3.6, 0]} castShadow>
            <coneGeometry args={[1.2, 2.0, 8]} />
            <meshStandardMaterial color="#3b6b41" roughness={0.9} />
          </mesh>
          <mesh position={[0, 4.7, 0]} castShadow>
            <coneGeometry args={[0.8, 1.5, 8]} />
            <meshStandardMaterial color="#4a804d" roughness={0.9} />
          </mesh>
        </group>
      </group>
    );
  }

  const leafMain = variant === "autumn" ? "#c27a34" : "#4b7f3e";
  const leafTop = variant === "autumn" ? "#de9d45" : "#629b4a";

  return (
    <group position={position} scale={scale}>
      <mesh position={[0, 1.2, 0]} castShadow>
        <cylinderGeometry args={[0.24, 0.38, 2.4, 8]} />
        <meshStandardMaterial color="#5a3c26" roughness={0.94} />
      </mesh>
      <group ref={crownRef}>
        <mesh position={[0, 2.9, 0]} castShadow>
          <dodecahedronGeometry args={[1.45, 0]} />
          <meshStandardMaterial color={leafMain} roughness={0.86} />
        </mesh>
        <mesh position={[0.75, 3.25, 0.3]} castShadow>
          <dodecahedronGeometry args={[0.95, 0]} />
          <meshStandardMaterial color={leafTop} roughness={0.85} />
        </mesh>
        <mesh position={[-0.7, 3.1, -0.3]} castShadow>
          <dodecahedronGeometry args={[1.0, 0]} />
          <meshStandardMaterial color={leafMain} roughness={0.86} />
        </mesh>
        <mesh position={[0, 4.0, -0.1]} castShadow>
          <dodecahedronGeometry args={[0.95, 0]} />
          <meshStandardMaterial color={leafTop} roughness={0.84} />
        </mesh>
      </group>
    </group>
  );
}

function GardenChicken({ position, color = "#f3efe6" }: { position: [number, number, number]; color?: string }) {
  const ref = useRef<THREE.Group>(null);
  const phase = position[0] + position[2];
  useFrame((state) => {
    if (ref.current) {
      const t = state.clock.elapsedTime + phase;
      ref.current.rotation.y = Math.sin(t * 0.6) * 0.8;
      ref.current.position.y = Math.abs(Math.sin(t * 2.5)) * 0.04;
    }
  });
  return (
    <group ref={ref} position={position}>
      <mesh position={[0, 0.24, 0]} castShadow>
        <sphereGeometry args={[0.2, 8, 8]} />
        <meshStandardMaterial color={color} roughness={0.8} />
      </mesh>
      <mesh position={[0.14, 0.38, 0]}>
        <sphereGeometry args={[0.11, 8, 8]} />
        <meshStandardMaterial color={color} />
      </mesh>
      <mesh position={[0.25, 0.37, 0]} rotation={[0, 0, -Math.PI / 2]}>
        <coneGeometry args={[0.04, 0.09, 5]} />
        <meshStandardMaterial color="#e8a434" />
      </mesh>
      <mesh position={[0.14, 0.5, 0]}>
        <sphereGeometry args={[0.045, 6, 6]} />
        <meshStandardMaterial color="#cc3a2e" />
      </mesh>
    </group>
  );
}

export function GardensAndNature({ textures }: Props) {
  const trees = useMemo(
    () => [
      // Village framing oaks & autumn accents
      { pos: [-8.5, 0, -16.8], s: 1.25, v: "oak" as const },
      { pos: [10.5, 0, -15.5], s: 1.35, v: "autumn" as const },
      { pos: [19.8, 0, -11.5], s: 1.15, v: "oak" as const },
      { pos: [21.5, 0, 2.0], s: 1.25, v: "pine" as const },
      { pos: [19.5, 0, 17.5], s: 1.3, v: "oak" as const },
      { pos: [9.2, 0, 19.2], s: 1.2, v: "autumn" as const },
      { pos: [-12.5, 0, 16.5], s: 1.35, v: "oak" as const },
      { pos: [-22.8, 0, 10.0], s: 1.4, v: "pine" as const },
      { pos: [-23.4, 0, -4.0], s: 1.25, v: "pine" as const },
      { pos: [-22.0, 0, -14.2], s: 1.35, v: "oak" as const },
      // Outer forest ring
      { pos: [-16, 0, -24], s: 1.6, v: "pine" as const },
      { pos: [-4, 0, -27], s: 1.5, v: "oak" as const },
      { pos: [16, 0, -24], s: 1.65, v: "pine" as const },
      { pos: [26, 0, -4], s: 1.55, v: "pine" as const },
      { pos: [25, 0, 10], s: 1.4, v: "oak" as const },
      { pos: [-27, 0, 1.5], s: 1.7, v: "pine" as const },
      { pos: [-26, 0, 18], s: 1.5, v: "pine" as const },
      { pos: [-3, 0, 24], s: 1.3, v: "oak" as const },
    ],
    []
  );

  const boulders = useMemo(
    () => [
      { pos: [-13.2, 0.25, 8.2], s: 0.7 },
      { pos: [-19.4, 0.3, -2.5], s: 0.85 },
      { pos: [-19.2, 0.22, 8.5], s: 0.6 },
      { pos: [16.5, 0.25, 0.5], s: 0.72 },
      { pos: [6.8, 0.22, -12.0], s: 0.65 },
    ],
    []
  );

  const flowers = useMemo(() => {
    const spots: { x: number; z: number; c: string }[] = [];
    const colors = ["#e87d5e", "#f2ca52", "#9e85d9", "#f5f0e1"];
    for (let i = 0; i < 48; i++) {
      const a = (i / 48) * Math.PI * 2;
      const r = 7.4 + (i % 4) * 1.45;
      spots.push({
        x: Math.cos(a) * r + Math.sin(i * 3.1) * 1.1,
        z: Math.sin(a) * r + Math.cos(i * 2.7) * 1.1,
        c: colors[i % colors.length],
      });
    }
    return spots;
  }, []);

  return (
    <group>
      {/* ---------- Echovale Raised Garden Beds ---------- */}
      <RaisedBed position={[9.4, 0, 7.6]} cropType="pumpkin" textures={textures} />
      <RaisedBed position={[12.8, 0, 7.6]} cropType="cabbage" textures={textures} />
      <RaisedBed position={[9.4, 0, 11.4]} cropType="corn" textures={textures} />
      <RaisedBed position={[12.8, 0, 11.4]} cropType="berries" textures={textures} />
      <RaisedBed position={[9.4, 0, 14.0]} cropType="cabbage" textures={textures} />
      <RaisedBed position={[12.8, 0, 14.0]} cropType="pumpkin" textures={textures} />

      {/* Low wooden picket border framing garden compound */}
      <group>
        {[7.4, 8.8, 10.2, 11.6, 13.0, 14.4].map((x, i) => (
          <mesh key={i} position={[x, 0.35, 15.6]} castShadow>
            <boxGeometry args={[0.14, 0.7, 0.14]} />
            <meshStandardMaterial color="#7b5638" />
          </mesh>
        ))}
        <mesh position={[10.9, 0.48, 15.6]} castShadow>
          <boxGeometry args={[7.4, 0.1, 0.08]} />
          <meshStandardMaterial color="#876040" />
        </mesh>
        <mesh position={[10.9, 0.25, 15.6]} castShadow>
          <boxGeometry args={[7.4, 0.1, 0.08]} />
          <meshStandardMaterial color="#876040" />
        </mesh>
      </group>

      {/* Garden chickens pecking around beds */}
      <GardenChicken position={[11.1, 0, 6.2]} color="#f5f0e6" />
      <GardenChicken position={[11.5, 0, 12.8]} color="#c4783b" />

      {/* Trees */}
      {trees.map((tr, i) => (
        <StylizedTree key={i} position={tr.pos as [number, number, number]} scale={tr.s} variant={tr.v} />
      ))}

      {/* Mossy Boulders */}
      {boulders.map((b, i) => (
        <mesh key={i} position={b.pos as [number, number, number]} scale={b.s} castShadow receiveShadow>
          <dodecahedronGeometry args={[1, 0]} />
          <meshStandardMaterial color="#78786f" roughness={0.92} />
        </mesh>
      ))}

      {/* Wildflowers along green belts */}
      {flowers.map((f, i) => (
        <group key={i} position={[f.x, 0.08, f.z]}>
          <mesh>
            <sphereGeometry args={[0.09, 5, 5]} />
            <meshStandardMaterial color={f.c} />
          </mesh>
        </group>
      ))}
    </group>
  );
}
