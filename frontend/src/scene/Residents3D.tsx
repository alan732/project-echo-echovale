import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { Html } from "@react-three/drei";
import * as THREE from "three";
import type { ResidentState } from "../types/simulation";

interface Residents3DProps {
  residents: ResidentState[];
  selectedId: string | null;
  showLabels: boolean;
  onSelect: (id: string) => void;
}

function ResidentHat({ style, accent, hair }: { style: string; accent: string; hair: string }) {
  switch (style) {
    case "tophat_goggles":
      return (
        <group position={[0, 0.25, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.34, 0.34, 0.05, 12]} />
            <meshStandardMaterial color="#3b261b" roughness={0.7} />
          </mesh>
          <mesh position={[0, 0.22, 0]} castShadow>
            <cylinderGeometry args={[0.21, 0.23, 0.42, 12]} />
            <meshStandardMaterial color="#4a3021" roughness={0.7} />
          </mesh>
          {/* Brass steampunk goggles on brim */}
          <mesh position={[-0.1, 0.14, 0.2]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[0.065, 0.02, 8, 12]} />
            <meshStandardMaterial color={accent} metalness={0.8} roughness={0.25} />
          </mesh>
          <mesh position={[0.1, 0.14, 0.2]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[0.065, 0.02, 8, 12]} />
            <meshStandardMaterial color={accent} metalness={0.8} roughness={0.25} />
          </mesh>
        </group>
      );
    case "wide_brim":
      return (
        <group position={[0, 0.22, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.52, 0.56, 0.06, 14]} />
            <meshStandardMaterial color="#6e563b" roughness={0.92} />
          </mesh>
          <mesh position={[0, 0.22, 0]} castShadow>
            <coneGeometry args={[0.28, 0.42, 12]} />
            <meshStandardMaterial color="#5e4830" roughness={0.92} />
          </mesh>
        </group>
      );
    case "chef_cap":
      return (
        <group position={[0, 0.26, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.24, 0.22, 0.22, 10]} />
            <meshStandardMaterial color="#f5efe6" roughness={0.9} />
          </mesh>
          <mesh position={[0, 0.16, 0]}>
            <sphereGeometry args={[0.27, 10, 8]} />
            <meshStandardMaterial color="#f9f5ee" roughness={0.9} />
          </mesh>
        </group>
      );
    case "headband":
      return (
        <mesh position={[0, 0.12, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.245, 0.036, 6, 14]} />
          <meshStandardMaterial color={accent} roughness={0.5} />
        </mesh>
      );
    case "hood":
      return (
        <mesh position={[0, 0.06, -0.05]} castShadow>
          <sphereGeometry args={[0.3, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.65]} />
          <meshStandardMaterial color="#1b5456" roughness={0.85} />
        </mesh>
      );
    case "bandana":
      return (
        <mesh position={[0, 0.14, 0]} castShadow>
          <cylinderGeometry args={[0.255, 0.25, 0.13, 12]} />
          <meshStandardMaterial color={accent} roughness={0.82} />
        </mesh>
      );
    case "flat_cap":
      return (
        <mesh position={[0, 0.22, 0.05]} rotation={[0.14, 0, 0]} castShadow>
          <cylinderGeometry args={[0.28, 0.25, 0.12, 10]} />
          <meshStandardMaterial color="#594a3c" roughness={0.88} />
        </mesh>
      );
    case "scholar_beret":
      return (
        <mesh position={[-0.04, 0.24, 0]} rotation={[0, 0, 0.2]} castShadow>
          <cylinderGeometry args={[0.29, 0.23, 0.14, 12]} />
          <meshStandardMaterial color="#3c4663" roughness={0.86} />
        </mesh>
      );
    default:
      return (
        <mesh position={[0, 0.1, 0]}>
          <sphereGeometry args={[0.24, 10, 8]} />
          <meshStandardMaterial color={hair} />
        </mesh>
      );
  }
}

function ResidentProp({ style, accent }: { style: string; accent: string }) {
  switch (style) {
    case "staff":
      return (
        <mesh position={[0, -0.08, 0.12]} rotation={[0.12, 0, 0]} castShadow>
          <cylinderGeometry args={[0.032, 0.04, 1.65, 6]} />
          <meshStandardMaterial color="#5a3f26" roughness={0.9} />
        </mesh>
      );
    case "hammer":
    case "mallet":
      return (
        <group position={[0, -0.1, 0.15]} rotation={[0.8, 0, 0]}>
          <mesh>
            <cylinderGeometry args={[0.025, 0.025, 0.55, 6]} />
            <meshStandardMaterial color="#6e4b2e" />
          </mesh>
          <mesh position={[0, 0.28, 0]}>
            <boxGeometry args={[0.2, 0.14, 0.14]} />
            <meshStandardMaterial color={style === "hammer" ? "#3b4047" : "#966b3f"} metalness={style === "hammer" ? 0.7 : 0.1} />
          </mesh>
        </group>
      );
    case "wrench":
      return (
        <mesh position={[0, -0.05, 0.16]} rotation={[0.65, 0, 0]}>
          <boxGeometry args={[0.06, 0.45, 0.05]} />
          <meshStandardMaterial color={accent} metalness={0.8} roughness={0.3} />
        </mesh>
      );
    case "basket":
      return (
        <mesh position={[0, -0.22, 0.18]} castShadow>
          <cylinderGeometry args={[0.18, 0.14, 0.2, 8]} />
          <meshStandardMaterial color="#b07c48" roughness={0.9} />
        </mesh>
      );
    case "scroll":
      return (
        <mesh position={[0, -0.06, 0.16]} rotation={[0, 0, Math.PI / 2.2]}>
          <cylinderGeometry args={[0.055, 0.055, 0.34, 8]} />
          <meshStandardMaterial color="#f0e4c8" roughness={0.8} />
        </mesh>
      );
    default:
      return null;
  }
}

function ResidentFigure({
  resident,
  selected,
  showLabel,
  onSelect,
}: {
  resident: ResidentState;
  selected: boolean;
  showLabel: boolean;
  onSelect: () => void;
}) {
  const groupRef = useRef<THREE.Group>(null);
  const bodyRef = useRef<THREE.Group>(null);
  const leftLegRef = useRef<THREE.Mesh>(null);
  const rightLegRef = useRef<THREE.Mesh>(null);
  const leftArmRef = useRef<THREE.Mesh>(null);
  const rightArmRef = useRef<THREE.Group>(null);
  const ringRef = useRef<THREE.Mesh>(null);

  const smoothPos = useRef(new THREE.Vector3(resident.position.x, resident.position.y, resident.position.z));
  const smoothYaw = useRef(resident.facing_angle);

  useFrame((state, delta) => {
    const dt = Math.min(delta, 0.1);
    const t = state.clock.elapsedTime;
    // Smooth interpolation between 5Hz backend snapshots
    const lerpAlpha = 1 - Math.exp(-8.5 * dt);
    smoothPos.current.lerp(
      new THREE.Vector3(resident.position.x, resident.position.y, resident.position.z),
      lerpAlpha
    );

    let diff = resident.facing_angle - smoothYaw.current;
    while (diff > Math.PI) diff -= Math.PI * 2;
    while (diff < -Math.PI) diff += Math.PI * 2;
    smoothYaw.current += diff * (1 - Math.exp(-10 * dt));

    if (groupRef.current) {
      groupRef.current.position.copy(smoothPos.current);
      groupRef.current.rotation.y = smoothYaw.current;
    }

    // Walk cycle vs cozy idle breathing
    if (resident.is_moving) {
      const freq = 9.5;
      const swing = Math.sin(t * freq + resident.name.length) * 0.55;
      if (leftLegRef.current) leftLegRef.current.rotation.x = swing;
      if (rightLegRef.current) rightLegRef.current.rotation.x = -swing;
      if (leftArmRef.current) leftArmRef.current.rotation.x = -swing * 0.7;
      if (rightArmRef.current) rightArmRef.current.rotation.x = swing * 0.7;
      if (bodyRef.current) bodyRef.current.position.y = Math.abs(Math.sin(t * freq)) * 0.09;
    } else {
      const idle = Math.sin(t * 2.2 + resident.name.length);
      if (leftLegRef.current) leftLegRef.current.rotation.x = 0;
      if (rightLegRef.current) rightLegRef.current.rotation.x = 0;
      if (leftArmRef.current) leftArmRef.current.rotation.x = idle * 0.06;
      if (rightArmRef.current) {
        const busy = resident.current_activity === "work" || resident.current_activity === "gather_resource";
        rightArmRef.current.rotation.x = busy ? -0.55 + Math.sin(t * 6.0) * 0.35 : idle * 0.06;
      }
      if (bodyRef.current) bodyRef.current.position.y = idle * 0.025;
    }

    if (ringRef.current && selected) {
      ringRef.current.rotation.z = t * 1.1;
    }
  });

  const ap = resident.appearance;

  return (
    <group
      ref={groupRef}
      scale={ap.height_scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelect();
      }}
    >
      {/* Selection halo ring on cobblestone/grass */}
      {selected && (
        <mesh ref={ringRef} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.08, 0]}>
          <ringGeometry args={[0.62, 0.82, 24]} />
          <meshStandardMaterial
            color="#e8a849"
            emissive="#e8a849"
            emissiveIntensity={1.8}
            side={THREE.DoubleSide}
          />
        </mesh>
      )}

      {/* Subtle contact ring shadow */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.04, 0]}>
        <circleGeometry args={[0.45, 16]} />
        <meshBasicMaterial color="#000000" transparent opacity={0.28} />
      </mesh>

      <group ref={bodyRef}>
        {/* Legs / Boots */}
        <mesh ref={leftLegRef} position={[-0.14, 0.34, 0]} castShadow>
          <capsuleGeometry args={[0.1, 0.36, 4, 8]} />
          <meshStandardMaterial color={ap.secondary_color} roughness={0.85} />
        </mesh>
        <mesh ref={rightLegRef} position={[0.14, 0.34, 0]} castShadow>
          <capsuleGeometry args={[0.1, 0.36, 4, 8]} />
          <meshStandardMaterial color={ap.secondary_color} roughness={0.85} />
        </mesh>

        {/* Torso / Coat */}
        <mesh position={[0, 0.92, 0]} castShadow>
          <capsuleGeometry args={[0.25, 0.42, 6, 12]} />
          <meshStandardMaterial color={ap.primary_color} roughness={0.78} />
        </mesh>
        {/* Belt / Accent sash */}
        <mesh position={[0, 0.72, 0]}>
          <cylinderGeometry args={[0.265, 0.27, 0.12, 12]} />
          <meshStandardMaterial color={ap.accent_color} roughness={0.5} metalness={0.25} />
        </mesh>

        {/* Arms */}
        <mesh ref={leftArmRef} position={[-0.32, 0.95, 0]} castShadow>
          <capsuleGeometry args={[0.085, 0.36, 4, 8]} />
          <meshStandardMaterial color={ap.primary_color} roughness={0.8} />
        </mesh>
        <group ref={rightArmRef} position={[0.32, 0.95, 0]}>
          <mesh castShadow>
            <capsuleGeometry args={[0.085, 0.36, 4, 8]} />
            <meshStandardMaterial color={ap.primary_color} roughness={0.8} />
          </mesh>
          <ResidentProp style={ap.prop_style} accent={ap.accent_color} />
        </group>

        {/* Head */}
        <group position={[0, 1.48, 0]}>
          <mesh castShadow>
            <sphereGeometry args={[0.25, 14, 12]} />
            <meshStandardMaterial color={ap.skin} roughness={0.62} />
          </mesh>
          {/* Eyes */}
          <mesh position={[-0.08, 0.03, 0.215]}>
            <sphereGeometry args={[0.028, 6, 6]} />
            <meshStandardMaterial color="#1f1a17" />
          </mesh>
          <mesh position={[0.08, 0.03, 0.215]}>
            <sphereGeometry args={[0.028, 6, 6]} />
            <meshStandardMaterial color="#1f1a17" />
          </mesh>
          {/* Hair back cap */}
          <mesh position={[0, 0.05, -0.05]}>
            <sphereGeometry args={[0.245, 12, 10]} />
            <meshStandardMaterial color={ap.hair} roughness={0.85} />
          </mesh>
          {/* Elder silver beard */}
          {ap.has_beard && (
            <mesh position={[0, -0.18, 0.14]} castShadow>
              <coneGeometry args={[0.17, 0.36, 8]} />
              <meshStandardMaterial color={ap.hair} roughness={0.9} />
            </mesh>
          )}
          <ResidentHat style={ap.hat_style} accent={ap.accent_color} hair={ap.hair} />
        </group>
      </group>

      {/* Projected crisp screen-space name tag & speech bubble (no narrow wrapping!) */}
      {(showLabel || selected || resident.speech_bubble) && (
        <Html position={[0, 2.38, 0]} center zIndexRange={[20, 0]}>
          <div className="flex flex-col items-center gap-1.5 pointer-events-none select-none">
            {resident.speech_bubble && (selected || showLabel) && (
              <div
                className="w-[188px] px-2.5 py-1.5 rounded-xl text-[11px] leading-snug text-[#f5f3ee] text-center shadow-lg border border-white/15"
                style={{ backgroundColor: "rgba(24,24,24,0.92)", backdropFilter: "blur(8px)" }}
              >
                <span className="line-clamp-2">{resident.speech_bubble}</span>
              </div>
            )}
            {(showLabel || selected) && (
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  onSelect();
                }}
                className="pointer-events-auto flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-medium whitespace-nowrap shadow-md transition-colors"
                style={{
                  backgroundColor: selected ? "#e8a849" : "rgba(24,24,24,0.86)",
                  color: selected ? "#131209" : "#f5f3ee",
                  border: selected ? "1px solid #f7ca7c" : "1px solid rgba(255,255,255,0.16)",
                }}
              >
                <span
                  className="w-1.5 h-1.5 rounded-full"
                  style={{ backgroundColor: selected ? "#131209" : ap.accent_color }}
                />
                {resident.name.split(" ")[0]}
              </button>
            )}
          </div>
        </Html>
      )}
    </group>
  );
}

export function Residents3D({ residents, selectedId, showLabels, onSelect }: Residents3DProps) {
  return (
    <group>
      {residents.map((r) => (
        <ResidentFigure
          key={r.id}
          resident={r}
          selected={selectedId === r.id}
          showLabel={showLabels}
          onSelect={() => onSelect(r.id)}
        />
      ))}
    </group>
  );
}
