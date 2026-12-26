# Assets Directory

Echovale uses **procedural Three.js geometry and canvas-generated PBR textures** (`frontend/src/scene/textures.ts`) so the simulation runs immediately with zero external asset blockers.

To upgrade buildings, props, or residents to custom `.glb`/`.gltf` models in the future:
1. Place optimized Draco/meshopt-compressed `.glb` assets under `assets/models/`.
2. Copy or symlink them to `frontend/public/models/`.
3. Swap the procedural JSX meshes in `Buildings.tsx`, `GardensAndNature.tsx`, or `Residents3D.tsx` using `useGLTF` from `@react-three/drei`.
