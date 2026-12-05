import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from 'remotion';
import {sampleNodes} from '../animation.mjs';
import {ThreeScene} from '../threejs/Scene.jsx';

function VideoIR({scene, animations, sourceInFrame, canvas}) {
  const frame = useCurrentFrame() + sourceInFrame;
  const overrides = sampleNodes(animations, frame);
  if (scene.backend === 'threejs') {
    return <ThreeScene scene={scene} canvas={canvas} overrides={overrides} />;
  }
  return (
    <AbsoluteFill style={{backgroundColor: scene.background, overflow: 'hidden'}}>
      {scene.nodes.map((base) => {
        const node = {...base, ...overrides.get(base.id)};
        const position = {position: 'absolute', left: node.x, top: node.y, opacity: node.opacity ?? 1};
        return node.kind === 'text'
          ? <div key={node.id} style={{...position, color: node.color, fontSize: node.fontSize,
            fontFamily: 'sans-serif', lineHeight: 1.2, whiteSpace: 'pre'}}>{node.text}</div>
          : <div key={node.id} style={{...position, backgroundColor: node.color,
            width: node.width, height: node.height}} />;
      })}
    </AbsoluteFill>
  );
}

const defaultProps = {
  canvas: {width: 640, height: 360},
  timebase: {numerator: 24, denominator: 1},
  scene: {
    backend: 'remotion', background: '#111E2D',
    nodes: [{id: 'title', kind: 'text', x: 40, y: 130, text: 'Video IR', fontSize: 48, color: '#FFFFFF'}],
  },
  sourceInFrame: 0,
  durationFrames: 24,
  animations: [],
};

function Root() {
  return <Composition id="VideoIR" component={VideoIR} defaultProps={defaultProps}
    calculateMetadata={({props}) => ({
      ...props.canvas,
      fps: props.timebase.numerator / props.timebase.denominator,
      durationInFrames: props.durationFrames,
    })} />;
}

registerRoot(Root);
