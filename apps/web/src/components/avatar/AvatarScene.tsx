"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import {
  OrbitControls,
  Grid,
  Environment,
  Float,
  MeshTransmissionMaterial,
  Text,
} from "@react-three/drei";
import * as THREE from "three";

// Animated floating particles around the avatar
function Particles({ count = 50 }: { count?: number }) {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const dummy = useRef(new THREE.Object3D());

  const particles = useRef(
    Array.from({ length: count }, () => ({
      x: (Math.random() - 0.5) * 6,
      y: Math.random() * 4,
      z: (Math.random() - 0.5) * 6,
      speed: 0.002 + Math.random() * 0.004,
      offset: Math.random() * Math.PI * 2,
    }))
  );

  useFrame((state) => {
    if (!meshRef.current) return;
    const time = state.clock.elapsedTime;
    particles.current.forEach((p, i) => {
      dummy.current.position.set(
        p.x + Math.sin(time * 0.5 + p.offset) * 0.3,
        p.y + Math.sin(time * p.speed * 100 + p.offset) * 0.2,
        p.z + Math.cos(time * 0.3 + p.offset) * 0.3
      );
      dummy.current.scale.setScalar(0.02 + Math.sin(time + p.offset) * 0.01);
      dummy.current.updateMatrix();
      meshRef.current!.setMatrixAt(i, dummy.current.matrix);
    });
    meshRef.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={meshRef} args={[undefined, undefined, count]}>
      <sphereGeometry args={[1, 8, 8]} />
      <meshStandardMaterial color="#3b82f6" emissive="#1d4ed8" emissiveIntensity={2} transparent opacity={0.6} />
    </instancedMesh>
  );
}

// Holographic ring that pulses
function HolographicRing({ active }: { active: boolean }) {
  const meshRef = useRef<THREE.Mesh>(null);

  useFrame((state) => {
    if (!meshRef.current) return;
    const time = state.clock.elapsedTime;
    meshRef.current.rotation.z = time * 0.1;
    meshRef.current.rotation.x = Math.sin(time * 0.2) * 0.1;
    const scale = active ? 1 + Math.sin(time * 2) * 0.05 : 1;
    meshRef.current.scale.setScalar(scale);
  });

  return (
    <mesh ref={meshRef} rotation={[Math.PI / 2, 0, 0]} position={[0, 0.05, 0]}>
      <torusGeometry args={[1.4, 0.015, 16, 100]} />
      <meshStandardMaterial
        color="#3b82f6"
        emissive="#3b82f6"
        emissiveIntensity={active ? 3 : 1}
        transparent
        opacity={0.5}
      />
    </mesh>
  );
}

// Main avatar body with idle animation
function AvatarMesh({ expression, isSpeaking }: { expression: string; isSpeaking: boolean }) {
  const groupRef = useRef<THREE.Group>(null);
  const headRef = useRef<THREE.Mesh>(null);

  useFrame((state) => {
    if (!groupRef.current) return;
    const time = state.clock.elapsedTime;
    // Gentle breathing/floating idle
    groupRef.current.position.y = Math.sin(time * 0.8) * 0.05;

    // Subtle head movement
    if (headRef.current) {
      headRef.current.rotation.y = Math.sin(time * 0.3) * 0.05;
    }
  });

  const eyeColor = expression === "alert" ? "#f59e0b" : expression === "focused" ? "#3b82f6" : "#10b981";
  const emissiveIntensity = isSpeaking ? 4 : 2;

  return (
    <group ref={groupRef}>
      {/* Body — sleek tech figure */}
      <Float speed={2} rotationIntensity={0.1} floatIntensity={0.2}>
        <mesh position={[0, 1.1, 0]} castShadow>
          <capsuleGeometry args={[0.4, 1.4, 4, 16]} />
          <meshStandardMaterial color="#1e293b" metalness={0.8} roughness={0.2} />
        </mesh>
      </Float>

      {/* Head */}
      <mesh ref={headRef} position={[0, 2.3, 0]} castShadow>
        <sphereGeometry args={[0.4, 32, 32]} />
        <meshStandardMaterial color="#334155" metalness={0.7} roughness={0.15} />
      </mesh>

      {/* Face / Visor */}
      <mesh position={[0, 2.35, 0.28]}>
        <sphereGeometry args={[0.28, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.35]} />
        <meshStandardMaterial color="#0f172a" metalness={0.9} roughness={0.1} />
      </mesh>

      {/* Eyes */}
      <mesh position={[-0.12, 2.4, 0.35]}>
        <sphereGeometry args={[0.05, 16, 16]} />
        <meshStandardMaterial color={eyeColor} emissive={eyeColor} emissiveIntensity={emissiveIntensity} />
      </mesh>
      <mesh position={[0.12, 2.4, 0.35]}>
        <sphereGeometry args={[0.05, 16, 16]} />
        <meshStandardMaterial color={eyeColor} emissive={eyeColor} emissiveIntensity={emissiveIntensity} />
      </mesh>

      {/* Chest emblem */}
      <mesh position={[0, 1.4, 0.32]}>
        <circleGeometry args={[0.08, 32]} />
        <meshStandardMaterial color="#3b82f6" emissive="#3b82f6" emissiveIntensity={2} />
      </mesh>
    </group>
  );
}

// Ground reflection plane
function GroundReflection() {
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow>
      <planeGeometry args={[20, 20]} />
      <meshStandardMaterial color="#0a0a0f" metalness={0.9} roughness={0.1} />
    </mesh>
  );
}

interface AvatarSceneProps {
  expression?: "neutral" | "happy" | "focused" | "alert";
  isSpeaking?: boolean;
  isThinking?: boolean;
}

export function AvatarScene({
  expression = "neutral",
  isSpeaking = false,
  isThinking = false,
}: AvatarSceneProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="flex h-full items-center justify-center text-sm text-slate-500">
        Initializing neural interface...
      </div>
    );
  }

  return (
    <div className="absolute inset-0 bg-[#050508]">
      <Canvas
        shadows
        camera={{ position: [2.5, 2.5, 4], fov: 40 }}
        gl={{ antialias: true, alpha: false, powerPreference: "high-performance" }}
        dpr={[1, 2]}
      >
        <color attach="background" args={["#050508"]} />
        <fog attach="fog" args={["#050508", 6, 16]} />

        <ambientLight intensity={0.3} />
        <directionalLight
          position={[4, 8, 5]}
          intensity={1}
          castShadow
          shadow-mapSize={[1024, 1024]}
          shadow-bias={-0.001}
        />
        <pointLight position={[-2, 3, -2]} intensity={0.5} color="#3b82f6" />
        <pointLight position={[2, 1, 2]} intensity={0.3} color="#10b981" />

        <AvatarMesh expression={expression} isSpeaking={isSpeaking} />
        <HolographicRing active={isThinking || isSpeaking} />
        <Particles count={40} />
        <GroundReflection />

        <Grid
          position={[0, 0, 0]}
          args={[20, 20]}
          cellSize={0.5}
          cellThickness={0.3}
          cellColor="#1e293b"
          sectionSize={2}
          sectionThickness={0.8}
          sectionColor="#27272a"
          fadeDistance={12}
          fadeStrength={1.5}
          infiniteGrid
        />

        <OrbitControls
          autoRotate={!isSpeaking}
          autoRotateSpeed={0.5}
          enablePan={false}
          minDistance={2.5}
          maxDistance={8}
          maxPolarAngle={Math.PI / 2 - 0.02}
          minPolarAngle={Math.PI / 6}
          target={[0, 1.5, 0]}
        />

        <Environment preset="night" />
      </Canvas>
    </div>
  );
}
