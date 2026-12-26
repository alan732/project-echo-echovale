import { useEffect, useMemo, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import * as THREE from "three";
import { useEchoStore } from "../stores/useEchoStore";
import { buildProceduralTextures } from "../scene/textures";
import { SkyAndWeather } from "../scene/SkyAndWeather";
import { TerrainAndWater } from "../scene/TerrainAndWater";
import { Buildings } from "../scene/Buildings";
import { GardensAndNature } from "../scene/GardensAndNature";
import { ParticleEffects } from "../scene/ParticleEffects";
import { Residents3D } from "../scene/Residents3D";
import type { ResidentState } from "../types/simulation";

function CameraController() {
  const { camera } = useThree();
  const controlsRef = useRef<OrbitControlsImpl>(null);
  const cameraFocus = useEchoStore((s) => s.cameraFocus);
  const desiredPos = useRef<THREE.Vector3 | null>(null);
  const desiredTarget = useRef<THREE.Vector3 | null>(null);
  const lastNonce = useRef(0);

  useEffect(() => {
    if (cameraFocus && cameraFocus.nonce !== lastNonce.current) {
      lastNonce.current = cameraFocus.nonce;
      desiredPos.current = new THREE.Vector3(cameraFocus.position.x, cameraFocus.position.y, cameraFocus.position.z);
      desiredTarget.current = new THREE.Vector3(cameraFocus.target.x, cameraFocus.target.y, cameraFocus.target.z);
    }
  }, [cameraFocus]);

  useFrame((_, delta) => {
    const c = controlsRef.current;
    if (!c) return;
    if (desiredPos.current && desiredTarget.current) {
      const a = 1 - Math.exp(-5.5 * Math.min(delta, 0.1));
      camera.position.lerp(desiredPos.current, a);
      c.target.lerp(desiredTarget.current, a);
      if (camera.position.distanceTo(desiredPos.current) < 0.2) {
        desiredPos.current = null;
        desiredTarget.current = null;
      }
    }
    c.update();
  });

  return (
    <OrbitControls
      ref={controlsRef}
      makeDefault
      enableDamping
      dampingFactor={0.07}
      minDistance={5.5}
      maxDistance={46}
      maxPolarAngle={Math.PI / 2.18}
      onStart={() => {
        desiredPos.current = null;
        desiredTarget.current = null;
      }}
    />
  );
}

function DynamicConstructedBuildings({ buildings }: { buildings: { id: string; type: string; pos_x: number; pos_z: number }[] }) {
  const coreTypes = new Set(["civic", "workshop", "shop"]);
  const extra = buildings.filter((b) => !coreTypes.has(b.type) && b.pos_x !== 15.8);
  return (
    <group>
      {extra.map((b) => (
        <group key={b.id} position={[b.pos_x, 0, b.pos_z]}>
          <mesh position={[0, 1.1, 0]} castShadow receiveShadow>
            <boxGeometry args={[3.4, 2.2, 2.8]} />
            <meshStandardMaterial color="#c9baa0" roughness={0.88} />
          </mesh>
          <mesh position={[0, 2.8, 0]} castShadow>
            <coneGeometry args={[2.7, 1.6, 4]} />
            <meshStandardMaterial color={b.type === "granary" ? "#b56a38" : "#44627e"} roughness={0.82} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

function SceneRoot() {
  const world = useEchoStore((s) => s.world);
  const locations = useEchoStore((s) => s.locations);
  const selectedId = useEchoStore((s) => s.selectedResidentId);
  const showLabels = useEchoStore((s) => s.showLabels);
  const selectResident = useEchoStore((s) => s.selectResident);
  const focusLocation = useEchoStore((s) => s.focusLocation);

  const textures = useMemo(() => buildProceduralTextures(), []);
  useEffect(() => () => textures.dispose(), [textures]);

  const minuteOfDay = world?.minute_of_day ?? 510;
  const rawWeather = world?.weather ?? "golden";
  const mappedWeather: "clear" | "rain" | "overcast" | "golden" =
    rawWeather === "storm" || rawWeather === "rain" ? "rain" : rawWeather === "drought" || rawWeather === "overcast" ? "overcast" : rawWeather === "golden" ? "golden" : "clear";
  const isNight = minuteOfDay < 360 || minuteOfDay > 1170;

  // Adapt v1 resident summaries to Residents3D renderer interface
  const renderResidents = useMemo<ResidentState[]>(() => {
    if (!world) return [];
    return world.residents
      .filter((r) => r.is_alive)
      .map((r) => ({
        id: r.id,
        name: r.name,
        profession: r.profession,
        bio: r.bio,
        home_location: r.home_location,
        work_location: r.work_location,
        personality: r.traits as any,
        motivations: [],
        short_term_goal: r.short_term_goal,
        long_term_goal: r.long_term_goal,
        needs: r.needs as any,
        mood: r.mood,
        appearance: r.appearance as any,
        position: r.position,
        target_position: null,
        facing_angle: r.facing_angle,
        current_location: r.current_location,
        current_activity: r.current_activity,
        activity_label: r.activity_label,
        activity_target_resident: null,
        activity_target_location: null,
        action_remaining_min: 0,
        is_moving: r.is_moving,
        path_waypoints: [],
        speech_bubble: r.speech_bubble,
        speech_expires_sim_min: 0,
        last_decision_source: r.last_decision_source,
        intent_summary: r.intent_summary,
        inventory: {},
      }));
  }, [world]);

  return (
    <>
      <color attach="background" args={[isNight ? "#0b1224" : "#89b2d8"]} />
      <SkyAndWeather minuteOfDay={minuteOfDay} weather={mappedWeather} />
      <TerrainAndWater textures={textures} isNight={isNight} isRaining={mappedWeather === "rain"} />
      <Buildings
        textures={textures}
        isNight={isNight}
        gatheringActive={false}
        onSelectLocation={(locKey) => {
          const found = locations.find((l) => l.key === locKey);
          if (found) focusLocation(found);
        }}
      />
      <GardensAndNature textures={textures} />
      {world && <DynamicConstructedBuildings buildings={world.buildings} />}
      <ParticleEffects isNight={isNight} lostObjectPos={null} lostObjectFound={true} />
      <Residents3D
        residents={renderResidents}
        selectedId={selectedId}
        showLabels={showLabels}
        onSelect={(id) => selectResident(id, false)}
      />
      <CameraController />
    </>
  );
}

export function EchovaleCanvas() {
  return (
    <div className="fixed inset-0 w-full h-full z-0">
      <Canvas
        shadows="percentage"
        dpr={[1, 1.5]}
        camera={{ position: [24, 19, 26], fov: 44, near: 0.2, far: 180 }}
        gl={{
          antialias: true,
          powerPreference: "high-performance",
          toneMapping: THREE.ACESFilmicToneMapping,
          toneMappingExposure: 1.05,
        }}
      >
        <SceneRoot />
      </Canvas>
    </div>
  );
}
