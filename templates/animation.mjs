export function sampleTrack(keys, frame) {
  if (frame <= keys[0].frame) return keys[0].value;
  const nextIndex = keys.findIndex((key) => key.frame > frame);
  if (nextIndex < 0) return keys.at(-1).value;
  const left = keys[nextIndex - 1];
  const right = keys[nextIndex];
  if (left.easing === 'hold') return left.value;
  const t = (frame - left.frame) / (right.frame - left.frame);
  const mix = left.easing === 'smoothstep' ? t * t * (3 - 2 * t) : t;
  return left.value + (right.value - left.value) * mix;
}

export function sampleNodes(animations, frame) {
  const values = new Map();
  for (const {nodeId, property, keys} of animations) {
    if (!values.has(nodeId)) values.set(nodeId, {});
    values.get(nodeId)[property] = sampleTrack(keys, frame);
  }
  return values;
}
