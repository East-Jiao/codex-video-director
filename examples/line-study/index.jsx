import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from 'remotion';

// A fan of lines opens from a single shared silhouette and folds back into it.
function LineStudy() {
  const frame = useCurrentFrame();
  const spread = Math.sin((Math.PI * frame) / 72) ** 2;
  const middle = 270;
  return (
    <AbsoluteFill style={{backgroundColor: '#11191c'}}>
      <svg viewBox="0 0 960 540" width="960" height="540">
        {Array.from({length: 37}, (_, i) => {
          const height = (i - 18) * 14 * spread;
          const bend = 90 * Math.sin((i / 36) * Math.PI) * spread;
          return <path key={i} d={`M 92 ${middle} C ${315 + bend} ${middle - height}, ${645 - bend} ${middle + height}, 868 ${middle}`}
            fill="none" stroke={i === 18 ? '#f6b88c' : '#9ddbd4'}
            strokeOpacity={i === 18 ? 1 : 0.68} strokeWidth={i === 18 ? 2.2 : 1.4} />;
        })}
      </svg>
    </AbsoluteFill>
  );
}

function Root() {
  return <Composition id="LineStudy" component={LineStudy} durationInFrames={72}
    fps={24} width={960} height={540} />;
}

registerRoot(Root);
