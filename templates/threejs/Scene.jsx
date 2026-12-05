import React, {useLayoutEffect, useRef} from 'react';
import * as THREE from 'three';

export function ThreeScene({scene, canvas, overrides}) {
  const element = useRef(null);
  const stage = useRef(null);
  const {width, height} = canvas;

  useLayoutEffect(() => {
    const renderer = new THREE.WebGLRenderer({canvas: element.current, antialias: true, preserveDrawingBuffer: true});
    renderer.setSize(width, height, false);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.NoToneMapping;
    const picture = new THREE.Scene();
    picture.background = new THREE.Color(scene.background);
    const camera = new THREE.PerspectiveCamera(scene.camera.fovY, width / height, 0.01, 1000);
    camera.position.set(...scene.camera.position);
    camera.lookAt(...scene.camera.target);
    const fill = new THREE.AmbientLight(0xffffff, 0.6);
    const key = new THREE.PointLight(0xffffff, scene.light.intensity * 8);
    key.position.set(...scene.light.position);
    picture.add(fill, key);
    const meshes = new Map();
    for (const node of scene.nodes) {
      const geometry = node.kind === 'box'
        ? new THREE.BoxGeometry(node.size, node.size, node.size)
        : new THREE.SphereGeometry(node.size / 2, 32, 24);
      const material = new THREE.MeshStandardMaterial({
        color: node.color, roughness: node.roughness ?? 0.5, metalness: node.metalness ?? 0,
      });
      const mesh = new THREE.Mesh(geometry, material);
      meshes.set(node.id, mesh);
      picture.add(mesh);
    }
    stage.current = {renderer, picture, camera, meshes};
    return () => {
      for (const mesh of meshes.values()) {
        mesh.geometry.dispose();
        mesh.material.dispose();
      }
      renderer.dispose();
      stage.current = null;
    };
  }, [scene, width, height]);

  useLayoutEffect(() => {
    const {renderer, picture, camera, meshes} = stage.current;
    for (const node of scene.nodes) {
      const [x, y, z] = node.position;
      const state = overrides.get(node.id) ?? {};
      const mesh = meshes.get(node.id);
      mesh.position.set(state.x ?? x, state.y ?? y, state.z ?? z);
      mesh.rotation.y = state.rotationY ?? node.rotationY ?? 0;
    }
    renderer.render(picture, camera);
  }, [scene, overrides]);

  return <canvas ref={element} width={width} height={height} style={{display: 'block'}} />;
}
