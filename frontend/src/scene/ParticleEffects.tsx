import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import type { Vec3 } from "../types/simulation";

interface Props {
  isNight: boolean;
  lostObjectPos: Vec3 | null;
  lostObjectFound: boolean;
}

function SmokeColumn({ origin }: { origin: [number, number, number] }) {
  const refs = useRef<(THREE.Mesh | null)[]>([]);
  const count = 6;

  useFrame((state) => {
    const t = state.clock.elapsedTime;
    for (let i = 0; i < count; i++) {
      const m = refs.current[i];
      if (!m) continue;
      const cycle = (t * 0.28 + i / count) % 1;
      m.position.set(
        origin[0] + Math.sin(cycle * 3.5 + i) * 0.28 + cycle * 0.7,
        origin[1] + cycle * 3.8,
        origin[2] + Math.cos(cycle * 2.5) * 0.2
      );
      const s = 0.22 + cycle * 0.65;
      m.scale.setScalar(s);
      (m.material as THREE.MeshStandardMaterial).opacity = (1 - cycle) * 0.42;
    }
  });

  return (
    <group>
      {Array.from({ length: count }).map((_, i) => (
        <mesh
          key={i}
          ref={(el) => {
            refs.current[i] = el;
          }}
        >
          <sphereGeometry args={[0.5, 8, 8]} />
          <meshStandardMaterial color="#d8d4cc" transparent opacity={0.35} depthWrite={false} />
        </mesh>
      ))}
    </group>
  );
}

export function ParticleEffects({ isNight, lostObjectPos, lostObjectFound }: Props) {
  const fireflyRef = useRef<THREE.Points>(null);
  const beaconRef = useRef<THREE.Group>(null);

  const fireflyGeo = useMemo(() => {
    const count = 46;
    const pos = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 34;
      pos[i * 3 + 1] = 0.8 + Math.random() * 2.8;
      pos[i * 3 + 2] = (Math.random() - 0.5) * 30;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    return g;
  }, []);

  useFrame((state) => {
    const t = state.clock.elapsedTime;
    if (fireflyRef.current && isNight) {
      fireflyRef.current.position.y = Math.sin(t * 0.8) * 0.25;
      fireflyRef.current.rotation.y = Math.sin(t * 0.08) * 0.05;
    }
    if (beaconRef.current) {
      beaconRef.current.rotation.y = t * 1.8;
      beaconRef.current.position.y = 0.8 + Math.sin(t * 3.0) * 0.22;
    }
  });

  return (
    <group>
      {/* Chimney smoke plumes */}
      <SmokeColumn origin={[13.6, 7.6, -8.5]} />
      <SmokeColumn origin={[-11.6, 7.9, -9.8]} />
      <SmokeColumn origin={[3.6, 7.3, 13.5]} />

      {/* Warm fireflies floating around Echovale at night */}
      {isNight && (
        <points ref={fireflyRef} geometry={fireflyGeo}>
          <pointsMaterial
            color="#ffd966"
            size={0.22}
            transparent
            opacity={0.85}
            depthWrite={false}
          />
        </points>
      )}

      {/* Lost heirloom beacon marker when lost_object world event is active */}
      {lostObjectPos && !lostObjectFound && (
        <group position={[lostObjectPos.x, lostObjectPos.y, lostObjectPos.z]}>
          <group ref={beaconRef}>
            <mesh>
              <octahedronGeometry args={[0.38, 0]} />
              <meshStandardMaterial
                color="#f7c948"
                emissive="#f59e0b"
                emissiveIntensity={2.2}
                roughness={0.2}
                metalness={0.6}
              />
            </mesh>
          </group>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.08, 0]}>
            <ringGeometry args={[0.55, 0.82, 24]} />
            <meshStandardMaterial
              color="#f59e0b"
              emissive="#f59e0b"
              emissiveIntensity={1.6}
              transparent
              opacity={0.8}
            />
          </mesh>
        </group>
      )}
    </group>
  );
}
