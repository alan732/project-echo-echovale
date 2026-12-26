import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import type { ProceduralTextures } from "./textures";

interface Props {
  textures: ProceduralTextures;
  isNight: boolean;
  gatheringActive: boolean;
  onSelectLocation: (locId: string) => void;
}

function WindowGlow({
  position,
  rotation = [0, 0, 0],
  size = [0.75, 0.9],
  isNight,
}: {
  position: [number, number, number];
  rotation?: [number, number, number];
  size?: [number, number];
  isNight: boolean;
}) {
  return (
    <group position={position} rotation={rotation}>
      <mesh>
        <boxGeometry args={[size[0] + 0.16, size[1] + 0.16, 0.1]} />
        <meshStandardMaterial color="#422c1d" roughness={0.85} />
      </mesh>
      <mesh position={[0, 0, 0.03]}>
        <planeGeometry args={size} />
        <meshStandardMaterial
          color={isNight ? "#ffd27a" : "#87a3b3"}
          emissive={isNight ? "#ff9f38" : "#ffbb66"}
          emissiveIntensity={isNight ? 2.1 : 0.25}
          roughness={0.25}
        />
      </mesh>
      {/* Mullions */}
      <mesh position={[0, 0, 0.05]}>
        <boxGeometry args={[size[0], 0.06, 0.04]} />
        <meshStandardMaterial color="#422c1d" />
      </mesh>
      <mesh position={[0, 0, 0.05]}>
        <boxGeometry args={[0.06, size[1], 0.04]} />
        <meshStandardMaterial color="#422c1d" />
      </mesh>
    </group>
  );
}

function PitchedRoof({
  width,
  depth,
  height,
  texture,
  position,
}: {
  width: number;
  depth: number;
  height: number;
  texture: THREE.Texture;
  position: [number, number, number];
}) {
  return (
    <group position={position}>
      {/* Two crisp pitched eaves panels forming a cozy storybook gable */}
      <mesh
        position={[0, height * 0.42, depth * 0.28]}
        rotation={[Math.atan2(height, depth * 0.56), 0, 0]}
        castShadow
        receiveShadow
      >
        <boxGeometry args={[width + 0.7, 0.22, Math.hypot(depth * 0.56, height) + 0.35]} />
        <meshStandardMaterial map={texture} roughness={0.82} />
      </mesh>
      <mesh
        position={[0, height * 0.42, -depth * 0.28]}
        rotation={[-Math.atan2(height, depth * 0.56), 0, 0]}
        castShadow
        receiveShadow
      >
        <boxGeometry args={[width + 0.7, 0.22, Math.hypot(depth * 0.56, height) + 0.35]} />
        <meshStandardMaterial map={texture} roughness={0.82} />
      </mesh>
      {/* Ridge beam */}
      <mesh position={[0, height * 0.85, 0]} castShadow>
        <boxGeometry args={[width + 0.85, 0.26, 0.32]} />
        <meshStandardMaterial color="#3c281a" roughness={0.9} />
      </mesh>
    </group>
  );
}

function GableCottage({
  position,
  rotation = 0,
  width,
  depth,
  height,
  roofTexture,
  textures,
  isNight,
  hasChimney = true,
  chimneyOffset = [1.2, 0],
  onClick,
}: {
  position: [number, number, number];
  rotation?: number;
  width: number;
  depth: number;
  height: number;
  roofTexture: THREE.Texture;
  textures: ProceduralTextures;
  isNight: boolean;
  hasChimney?: boolean;
  chimneyOffset?: [number, number];
  onClick?: () => void;
}) {
  return (
    <group
      position={position}
      rotation={[0, rotation, 0]}
      onClick={(e) => {
        if (onClick) {
          e.stopPropagation();
          onClick();
        }
      }}
    >
      {/* Stone foundation plinth */}
      <mesh position={[0, 0.45, 0]} castShadow receiveShadow>
        <boxGeometry args={[width + 0.35, 0.9, depth + 0.35]} />
        <meshStandardMaterial map={textures.stoneWall} roughness={0.9} />
      </mesh>
      {/* Timber-framed plaster body */}
      <mesh position={[0, 0.9 + height / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={[width, height, depth]} />
        <meshStandardMaterial map={textures.timberWall} roughness={0.86} />
      </mesh>
      {/* Pitched shingle roof */}
      <PitchedRoof
        width={width}
        depth={depth}
        height={2.2}
        texture={roofTexture}
        position={[0, 0.9 + height, 0]}
      />
      {/* Front wooden arched door */}
      <mesh position={[0, 1.0, depth / 2 + 0.04]} castShadow>
        <boxGeometry args={[1.05, 1.85, 0.14]} />
        <meshStandardMaterial color="#593622" roughness={0.88} />
      </mesh>
      {/* Door step */}
      <mesh position={[0, 0.12, depth / 2 + 0.45]} receiveShadow>
        <boxGeometry args={[1.6, 0.24, 0.7]} />
        <meshStandardMaterial color="#8f8676" roughness={0.9} />
      </mesh>
      {/* Windows */}
      <WindowGlow position={[-width * 0.28, 2.0, depth / 2 + 0.03]} isNight={isNight} />
      <WindowGlow position={[width * 0.28, 2.0, depth / 2 + 0.03]} isNight={isNight} />
      <WindowGlow position={[width / 2 + 0.03, 2.0, 0]} rotation={[0, Math.PI / 2, 0]} isNight={isNight} />
      <WindowGlow position={[-width / 2 - 0.03, 2.0, 0]} rotation={[0, -Math.PI / 2, 0]} isNight={isNight} />
      {/* Flower window box */}
      <mesh position={[width * 0.28, 1.42, depth / 2 + 0.22]} castShadow>
        <boxGeometry args={[0.92, 0.22, 0.28]} />
        <meshStandardMaterial color="#5e3b24" roughness={0.9} />
      </mesh>
      <mesh position={[width * 0.28, 1.6, depth / 2 + 0.22]}>
        <sphereGeometry args={[0.2, 8, 6]} />
        <meshStandardMaterial color="#d8684e" />
      </mesh>
      <mesh position={[width * 0.28 - 0.24, 1.58, depth / 2 + 0.22]}>
        <sphereGeometry args={[0.16, 8, 6]} />
        <meshStandardMaterial color="#4e8040" />
      </mesh>
      {/* Stone Chimney */}
      {hasChimney && (
        <mesh
          position={[chimneyOffset[0], 0.9 + height + 1.7, chimneyOffset[1]]}
          castShadow
        >
          <boxGeometry args={[0.78, 2.6, 0.78]} />
          <meshStandardMaterial map={textures.stoneWall} roughness={0.9} />
        </mesh>
      )}
    </group>
  );
}

function StreetLamp({
  position,
  isNight,
}: {
  position: [number, number, number];
  isNight: boolean;
}) {
  return (
    <group position={position}>
      <mesh position={[0, 0.2, 0]} castShadow>
        <cylinderGeometry args={[0.16, 0.24, 0.4, 8]} />
        <meshStandardMaterial color="#2f3237" metalness={0.5} roughness={0.5} />
      </mesh>
      <mesh position={[0, 1.65, 0]} castShadow>
        <cylinderGeometry args={[0.06, 0.09, 2.7, 8]} />
        <meshStandardMaterial color="#25282e" metalness={0.65} roughness={0.4} />
      </mesh>
      <mesh position={[0.22, 2.85, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.035, 0.035, 0.5, 6]} />
        <meshStandardMaterial color="#25282e" metalness={0.65} roughness={0.4} />
      </mesh>
      <mesh position={[0.42, 2.66, 0]}>
        <boxGeometry args={[0.26, 0.34, 0.26]} />
        <meshStandardMaterial
          color="#ffe6a8"
          emissive="#ffaa38"
          emissiveIntensity={isNight ? 3.5 : 0.7}
        />
      </mesh>
      {isNight && (
        <pointLight
          position={[0.42, 2.6, 0]}
          color="#ffba63"
          intensity={26}
          distance={15}
          decay={2}
        />
      )}
    </group>
  );
}

function Bench({ position, rotation }: { position: [number, number, number]; rotation: number }) {
  return (
    <group position={position} rotation={[0, rotation, 0]}>
      <mesh position={[0, 0.42, 0]} castShadow receiveShadow>
        <boxGeometry args={[1.65, 0.1, 0.52]} />
        <meshStandardMaterial color="#704b2d" roughness={0.88} />
      </mesh>
      <mesh position={[0, 0.78, -0.22]} rotation={[-0.14, 0, 0]} castShadow>
        <boxGeometry args={[1.65, 0.42, 0.08]} />
        <meshStandardMaterial color="#614026" roughness={0.9} />
      </mesh>
      {[-0.65, 0.65].map((lx, i) => (
        <mesh key={i} position={[lx, 0.22, 0]} castShadow>
          <boxGeometry args={[0.12, 0.44, 0.48]} />
          <meshStandardMaterial color="#2d2b2b" metalness={0.4} roughness={0.6} />
        </mesh>
      ))}
    </group>
  );
}

export function Buildings({ textures, isNight, gatheringActive, onSelectLocation }: Props) {
  const forgeLightRef = useRef<THREE.PointLight>(null);
  const fireRef = useRef<THREE.Mesh>(null);

  useFrame((state) => {
    const t = state.clock.elapsedTime;
    const flick = 1 + Math.sin(t * 9.3) * 0.18 + Math.cos(t * 14.1) * 0.1;
    if (forgeLightRef.current) {
      forgeLightRef.current.intensity = (isNight ? 28 : 16) * flick;
    }
    if (fireRef.current) {
      fireRef.current.scale.set(1, 0.85 + Math.sin(t * 11) * 0.2, 1);
    }
  });

  return (
    <group>
      {/* ---------- 1. Clock & Guild Hall (North Landmark) ---------- */}
      <group
        position={[0, 0, -14.2]}
        onClick={(e) => {
          e.stopPropagation();
          onSelectLocation("guild_hall");
        }}
      >
        {/* Main Hall */}
        <mesh position={[0, 0.55, 0]} castShadow receiveShadow>
          <boxGeometry args={[9.2, 1.1, 5.4]} />
          <meshStandardMaterial map={textures.stoneWall} roughness={0.9} />
        </mesh>
        <mesh position={[0, 3.0, 0]} castShadow receiveShadow>
          <boxGeometry args={[8.6, 3.8, 4.9]} />
          <meshStandardMaterial map={textures.timberWall} roughness={0.85} />
        </mesh>
        <PitchedRoof
          width={8.6}
          depth={4.9}
          height={2.6}
          texture={textures.roofSlate}
          position={[0, 4.9, 0]}
        />
        {/* Tall Central Clock Tower */}
        <mesh position={[0, 6.2, 0.35]} castShadow receiveShadow>
          <boxGeometry args={[2.9, 6.4, 2.9]} />
          <meshStandardMaterial map={textures.timberWall} roughness={0.85} />
        </mesh>
        <mesh position={[0, 10.6, 0.35]} castShadow>
          <coneGeometry args={[2.35, 3.2, 4]} />
          <meshStandardMaterial map={textures.roofSlate} roughness={0.78} />
        </mesh>
        {/* Spire gold ball */}
        <mesh position={[0, 12.35, 0.35]}>
          <sphereGeometry args={[0.24, 12, 12]} />
          <meshStandardMaterial color="#e0b24b" metalness={0.75} roughness={0.25} />
        </mesh>
        {/* Glowing Clock Dial */}
        <mesh position={[0, 7.6, 1.84]}>
          <circleGeometry args={[0.92, 24]} />
          <meshStandardMaterial
            map={textures.clockDial}
            emissive="#ffdd94"
            emissiveIntensity={isNight ? 1.1 : 0.15}
          />
        </mesh>
        {/* Arched Guild Entrance */}
        <mesh position={[0, 1.25, 2.52]} castShadow>
          <boxGeometry args={[1.65, 2.35, 0.25]} />
          <meshStandardMaterial color="#4e301d" roughness={0.88} />
        </mesh>
        <WindowGlow position={[-2.6, 2.8, 2.48]} isNight={isNight} size={[0.9, 1.1]} />
        <WindowGlow position={[2.6, 2.8, 2.48]} isNight={isNight} size={[0.9, 1.1]} />
      </group>

      {/* ---------- 2. Tinker & Forge Workshop (East) ---------- */}
      <group>
        <GableCottage
          position={[13.2, 0, -7.2]}
          rotation={-Math.PI / 2.6}
          width={5.8}
          depth={4.6}
          height={2.9}
          roofTexture={textures.roofChestnut}
          textures={textures}
          isNight={isNight}
          chimneyOffset={[1.6, -0.4]}
          onClick={() => onSelectLocation("workshop")}
        />
        {/* Outdoor Forge Hearth & Anvil Yard */}
        <group position={[10.4, 0, -3.7]}>
          <mesh position={[0, 0.65, 0]} castShadow receiveShadow>
            <boxGeometry args={[1.4, 1.3, 1.3]} />
            <meshStandardMaterial map={textures.stoneWall} roughness={0.92} />
          </mesh>
          {/* Glowing Forge Coals */}
          <mesh ref={fireRef} position={[0, 1.4, 0.15]}>
            <dodecahedronGeometry args={[0.38, 0]} />
            <meshStandardMaterial
              color="#ffae42"
              emissive="#ff5e1a"
              emissiveIntensity={2.8}
            />
          </mesh>
          <pointLight
            ref={forgeLightRef}
            position={[0, 1.8, 0.5]}
            color="#ff8c38"
            intensity={18}
            distance={11}
            decay={2}
          />
          {/* Iron Anvil */}
          <mesh position={[-1.4, 0.45, 0.9]} castShadow>
            <boxGeometry args={[0.7, 0.35, 0.36]} />
            <meshStandardMaterial color="#34383d" metalness={0.82} roughness={0.35} />
          </mesh>
          <mesh position={[-1.4, 0.2, 0.9]} castShadow>
            <cylinderGeometry args={[0.28, 0.34, 0.4, 8]} />
            <meshStandardMaterial color="#614229" roughness={0.9} />
          </mesh>
          {/* Stacked timber rack */}
          <mesh position={[1.4, 0.28, 1.3]} rotation={[0, 0.3, Math.PI / 2]} castShadow>
            <cylinderGeometry args={[0.22, 0.22, 1.5, 8]} />
            <meshStandardMaterial color="#6d482a" roughness={0.92} />
          </mesh>
          <mesh position={[1.4, 0.58, 1.25]} rotation={[0, 0.3, Math.PI / 2]} castShadow>
            <cylinderGeometry args={[0.2, 0.2, 1.4, 8]} />
            <meshStandardMaterial color="#7d5432" roughness={0.92} />
          </mesh>
        </group>
      </group>

      {/* ---------- 3. Bakery & Marketplace (Northwest) ---------- */}
      <group>
        <GableCottage
          position={[-10.4, 0, -9.0]}
          rotation={Math.PI / 4.2}
          width={5.8}
          depth={4.8}
          height={3.1}
          roofTexture={textures.roofTerracotta}
          textures={textures}
          isNight={isNight}
          chimneyOffset={[-1.4, -0.5]}
          onClick={() => onSelectLocation("marketplace")}
        />
        {/* Striped Red & Cream Market Awning & Bread Stall */}
        <group position={[-7.6, 0, -5.8]} rotation={[0, Math.PI / 4.2, 0]}>
          <mesh position={[0, 2.35, 0]} rotation={[0.35, 0, 0]} castShadow>
            <boxGeometry args={[3.6, 0.1, 1.85]} />
            <meshStandardMaterial map={textures.awningStripe} roughness={0.85} />
          </mesh>
          {[-1.5, 1.5].map((px, i) => (
            <mesh key={i} position={[px, 1.15, 0.72]} castShadow>
              <cylinderGeometry args={[0.06, 0.06, 2.3, 6]} />
              <meshStandardMaterial color="#52331f" />
            </mesh>
          ))}
          {/* Stall counter */}
          <mesh position={[0, 0.55, 0.3]} castShadow receiveShadow>
            <boxGeometry args={[2.9, 1.0, 0.9]} />
            <meshStandardMaterial map={textures.woodPlank} roughness={0.88} />
          </mesh>
          {/* Bread loaves & fruit crates */}
          {[-0.8, -0.1, 0.65].map((lx, i) => (
            <mesh key={i} position={[lx, 1.16, 0.3]} castShadow>
              <boxGeometry args={[0.52, 0.24, 0.36]} />
              <meshStandardMaterial color={i === 2 ? "#c96f32" : "#d49b54"} roughness={0.8} />
            </mesh>
          ))}
          {/* Wooden barrels */}
          <mesh position={[2.2, 0.45, 0.35]} castShadow>
            <cylinderGeometry args={[0.34, 0.38, 0.9, 12]} />
            <meshStandardMaterial color="#6e482b" roughness={0.88} />
          </mesh>
          <mesh position={[-2.1, 0.35, 0.55]} castShadow>
            <boxGeometry args={[0.68, 0.6, 0.68]} />
            <meshStandardMaterial color="#966c41" roughness={0.9} />
          </mesh>
        </group>
      </group>

      {/* ---------- 4. Botanist Moss-Roof House (Gardens Southeast) ---------- */}
      <GableCottage
        position={[15.8, 0, 11.4]}
        rotation={-Math.PI / 1.45}
        width={4.9}
        depth={4.1}
        height={2.6}
        roofTexture={textures.roofMoss}
        textures={textures}
        isNight={isNight}
        chimneyOffset={[1.0, 0.2]}
        onClick={() => onSelectLocation("gardens")}
      />

      {/* ---------- 5. Residential Lane Cottages (South) ---------- */}
      <GableCottage
        position={[-7.6, 0, 12.6]}
        rotation={Math.PI * 0.88}
        width={4.8}
        depth={4.1}
        height={2.7}
        roofTexture={textures.roofSlate}
        textures={textures}
        isNight={isNight}
        chimneyOffset={[-1.2, 0.0]}
        onClick={() => onSelectLocation("residential")}
      />
      <GableCottage
        position={[2.4, 0, 13.8]}
        rotation={Math.PI}
        width={5.1}
        depth={4.2}
        height={2.8}
        roofTexture={textures.roofChestnut}
        textures={textures}
        isNight={isNight}
        chimneyOffset={[1.2, -0.3]}
        onClick={() => onSelectLocation("residential")}
      />

      {/* ---------- Town Square Benches & Streetlamps ---------- */}
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const a = (i / 6) * Math.PI * 2 + 0.32;
        return (
          <Bench
            key={i}
            position={[Math.cos(a) * 4.5, 0, Math.sin(a) * 4.5]}
            rotation={-a + Math.PI / 2}
          />
        );
      })}

      <StreetLamp position={[5.6, 0, -2.5]} isNight={isNight} />
      <StreetLamp position={[-5.6, 0, -2.5]} isNight={isNight} />
      <StreetLamp position={[4.2, 0, 5.2]} isNight={isNight} />
      <StreetLamp position={[-4.2, 0, 5.2]} isNight={isNight} />
      <StreetLamp position={[8.6, 0, 4.4]} isNight={isNight} />
      <StreetLamp position={[-2.2, 0, 9.2]} isNight={isNight} />

      {/* Notice Board near Town Square / Guild Hall path */}
      <group position={[2.8, 0, -6.8]} rotation={[0, -0.35, 0]}>
        <mesh position={[-0.55, 0.9, 0]} castShadow>
          <boxGeometry args={[0.14, 1.8, 0.14]} />
          <meshStandardMaterial color="#4e3422" />
        </mesh>
        <mesh position={[0.55, 0.9, 0]} castShadow>
          <boxGeometry args={[0.14, 1.8, 0.14]} />
          <meshStandardMaterial color="#4e3422" />
        </mesh>
        <mesh position={[0, 1.32, 0]} castShadow>
          <boxGeometry args={[1.45, 0.95, 0.12]} />
          <meshStandardMaterial color="#b39266" roughness={0.92} />
        </mesh>
        <mesh position={[-0.3, 1.4, 0.08]}>
          <planeGeometry args={[0.35, 0.42]} />
          <meshStandardMaterial color="#f2ead6" />
        </mesh>
        <mesh position={[0.25, 1.25, 0.08]}>
          <planeGeometry args={[0.38, 0.36]} />
          <meshStandardMaterial color="#eadbb5" />
        </mesh>
      </group>

      {/* Community Gathering Festival Lantern Ring when active! */}
      {gatheringActive && (
        <group position={[0, 3.3, 0]}>
          {Array.from({ length: 12 }).map((_, i) => {
            const a = (i / 12) * Math.PI * 2;
            const col = i % 3 === 0 ? "#ffb347" : i % 3 === 1 ? "#ff7b54" : "#ffe082";
            return (
              <mesh key={i} position={[Math.cos(a) * 5.8, Math.sin(a * 2) * 0.18, Math.sin(a) * 5.8]}>
                <sphereGeometry args={[0.22, 10, 10]} />
                <meshStandardMaterial
                  color={col}
                  emissive={col}
                  emissiveIntensity={2.6}
                />
              </mesh>
            );
          })}
        </group>
      )}
    </group>
  );
}
