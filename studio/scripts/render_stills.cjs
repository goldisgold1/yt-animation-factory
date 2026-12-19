// Render several stills of one composition from one bundle in one browser (fast check before a full render).
// Usage, from the studio folder:
//   npx remotion bundle src/index.ts --out-dir=out/bundle_x
//   node scripts/render_stills.cjs out/bundle_x <CompositionId> <outDir> <frame,frame,...> [scale=0.5] [props.json]
// props.json: input props for the composition (DC-Episode needs a shot list, e.g. props/dc02_pilot.shots.json).
// Then tile them into one contact sheet: python scripts/compare_stills.py --sheet <outDir> (or ffmpeg tile).
// Made for the DC-02 pilot (2026-12-17); listed in skills/lam-video-dizzy-cosmos/references/GEMINI-RUNBOOK.md.
const path = require('path');
const fs = require('fs');
const { renderStill, selectComposition, openBrowser } = require('@remotion/renderer');

(async () => {
  const [bundleDir, compId, outDir, framesArg, scaleArg, propsArg] = process.argv.slice(2);
  if (!bundleDir || !compId || !outDir || !framesArg) {
    console.error('usage: node scripts/render_stills.cjs <bundleDir> <compId> <outDir> <frames,comma,separated> [scale] [props.json]');
    process.exit(2);
  }
  const frames = framesArg.split(',').map((x) => parseInt(x, 10));
  const scale = scaleArg ? parseFloat(scaleArg) : 0.5;
  const inputProps = propsArg ? JSON.parse(fs.readFileSync(propsArg, 'utf8')) : {};
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await openBrowser('chrome', { chromiumOptions: { gl: 'angle' } });
  const serveUrl = path.resolve(bundleDir);
  const composition = await selectComposition({ serveUrl, id: compId, inputProps, puppeteerInstance: browser, chromiumOptions: { gl: 'angle' } });
  for (const frame of frames) {
    if (frame >= composition.durationInFrames) {
      console.error(`frame ${frame} is past the end (${composition.durationInFrames} frames); skipped`);
      continue;
    }
    const out = path.join(outDir, `f${String(frame).padStart(5, '0')}.png`);
    const t0 = Date.now();
    await renderStill({ composition, serveUrl, frame, output: out, scale, inputProps, puppeteerInstance: browser, chromiumOptions: { gl: 'angle' }, overwrite: true });
    console.log(`frame ${frame} -> ${out} (${Date.now() - t0} ms)`);
  }
  await browser.close({ silent: true });
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
