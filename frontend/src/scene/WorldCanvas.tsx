import { useEffect, useMemo, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import * as THREE from "three";
import { useWorldStore } from "../store/useWorldStore";
import { buildProceduralTextures } from "./textures";
import { SkyAndWeather } from "./SkyAndWeather";
import { TerrainAndWater } from "./TerrainAndWater";
import { Buildings } from "./Buildings";
import { GardensAndNature } from "./GardensAndNature";
import { ParticleEffects } from "./ParticleEffects";
import { Residents3D } from "./Residents3D";

function CameraRig() {
  const { camera } = useThree();
  const controlsRef = useRef<OrbitControlsImpl>(null);
  const cameraFocus = useWorldStore((s) => s.cameraFocus);
  const followSelected = useWorldStore((s) => s.followSelected);
  const selectedId = useWorldStore((s) => s.selectedResidentId);
  const world = useWorldStore((s) => s.world);

  const desiredPos = useRef<THREE.Vector3 | null>(null);
  const desiredTarget = useRef<THREE.Vector3 | null>(null);
  const lastNonce = useRef<number>(0);

  useEffect(() => {
    if (cameraFocus && cameraFocus.nonce !== lastNonce.current) {
      lastNonce.current = cameraFocus.nonce;
      desiredPos.current = new THREE.Vector3(
        cameraFocus.position.x,
        cameraFocus.position.y,
        cameraFocus.position.z
      );
      desiredTarget.current = new THREE.Vector3(
        cameraFocus.target.x,
        cameraFocus.target.y,
        cameraFocus.target.z
      );
    }
  }, [cameraFocus]);

  useFrame((_, delta) => {
    const controls = controlsRef.current;
    if (!controls) return;
    const dt = Math.min(delta, 0.1);

    if (followSelected && selectedId && world) {
      const r = world.residents.find((x) => x.id === selectedId);
      if (r) {
        const tgt = new THREE.Vector3(r.position.x, 1.0, r.position.z);
        controls.target.lerp(tgt, 1 - Math.exp(-5 * dt));
      }
    } else if (desiredPos.current && desiredTarget.current) {
      const a = 1 - Math.exp(-5.5 * dt);
      camera.position.lerp(desiredPos.current, a);
      controls.target.lerp(desiredTarget.current, a);
      if (
        camera.position.distanceTo(desiredPos.current) < 0.15 &&
        controls.target.distanceTo(desiredTarget.current) < 0.15
      ) {
        desiredPos.current = null;
        desiredTarget.current = null;
      }
    }
    controls.update();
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

function EchovaleScene() {
  const world = useWorldStore((s) => s.world);
  const locations = useWorldStore((s) => s.locations);
  const selectedId = useWorldStore((s) => s.selectedResidentId);
  const showLabels = useWorldStore((s) => s.showLabels);
  const selectResident = useWorldStore((s) => s.selectResident);
  const focusLocation = useWorldStore((s) => s.focusLocation);

  const textures = useMemo(() => buildProceduralTextures(), []);
  useEffect(() => () => textures.dispose(), [textures]);

  const minuteOfDay = world?.minute_of_day ?? 510;
  const weather = world?.weather ?? "golden";
  const isNight = minuteOfDay < 360 || minuteOfDay > 1170;
  const isRaining = weather === "rain";

  return (
    <>
      <color attach="background" args={[isNight ? "#0b1224" : "#89b2d8"]} />
      <SkyAndWeather minuteOfDay={minuteOfDay} weather={weather} />
      <TerrainAndWater textures={textures} isNight={isNight} isRaining={isRaining} />
      <Buildings
        textures={textures}
        isNight={isNight}
        gatheringActive={world?.gathering_active ?? false}
        onSelectLocation={(locId) => {
          const found = locations.find((l) => l.id === locId);
          if (found) focusLocation(found);
        }}
      />
      <GardensAndNature textures={textures} />
      <ParticleEffects
        isNight={isNight}
        lostObjectPos={world?.lost_object_position ?? null}
        lostObjectFound={world?.lost_object_found ?? false}
      />
      {world && (
        <Residents3D
          residents={world.residents}
          selectedId={selectedId}
          showLabels={showLabels}
          onSelect={(id) => selectResident(id, false)}
        />
      )}
      <CameraRig />
    </>
  );
}

export function WorldCanvas() {
  return (
    <div className="absolute inset-0 w-full h-full">
      <Canvas
        shadows="percentage"
        dpr={[1, 2]}
        camera={{ position: [24, 19, 26], fov: 44, near: 0.2, far: 180 }}
        gl={{
          antialias: true,
          powerPreference: "high-performance",
          toneMapping: THREE.ACESFilmicToneMapping,
          toneMappingExposure: 1.05,
        }}
      >
        <EchovaleScene />
      </Canvas>
    </div>
  );
}
