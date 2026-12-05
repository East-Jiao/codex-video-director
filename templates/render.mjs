import {readFile, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderFrames, selectComposition} from '@remotion/renderer';

const [propsPath, outputDir] = process.argv.slice(2);
if (!propsPath || !outputDir) throw new Error('Usage: node render.mjs props.json frames-directory');
const inputProps = JSON.parse(await readFile(propsPath, 'utf8'));
const browserExecutable = process.env.VIDEO_DIRECTOR_BROWSER || undefined;
const chromiumOptions = inputProps.scene.backend === 'threejs' ? {gl: 'swangle'} : {};
const serveUrl = await bundle({
  entryPoint: fileURLToPath(new URL('./remotion/index.jsx', import.meta.url)),
  outDir: join(outputDir, '..', 'browser-bundle'),
});
const puppeteerInstance = await openBrowser('chrome', {browserExecutable, chromiumOptions});
try {
  const composition = await selectComposition({serveUrl, id: 'VideoIR', inputProps, puppeteerInstance});
  await renderFrames({
    composition,
    serveUrl,
    inputProps,
    puppeteerInstance,
    outputDir: null,
    concurrency: 1,
    imageFormat: 'png',
    muted: true,
    onStart: () => {},
    onFrameUpdate: () => {},
    onFrameBuffer: (buffer, frame) =>
      writeFile(join(outputDir, `frame-${String(frame).padStart(8, '0')}.png`), buffer),
  });
} finally {
  await puppeteerInstance.close({silent: true});
}
