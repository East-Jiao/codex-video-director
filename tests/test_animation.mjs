import assert from 'node:assert/strict';
import {test} from 'node:test';
import {sampleNodes, sampleTrack} from '../templates/animation.mjs';

test('hold and smoothstep use the outgoing key at exact source frames', () => {
  const keys = [
    {frame: 2, value: 10, easing: 'hold'},
    {frame: 6, value: 20, easing: 'smoothstep'},
    {frame: 10, value: 36},
    {frame: 12, value: 40},
  ];
  assert.deepEqual([0, 5, 6, 7, 8, 9, 10, 11, 24].map((frame) => sampleTrack(keys, frame)),
    [10, 10, 20, 22.5, 28, 33.5, 36, 38, 40]);
  assert.deepEqual(sampleNodes([{nodeId: 'title', property: 'x', keys}], 7).get('title'), {x: 22.5});
});
