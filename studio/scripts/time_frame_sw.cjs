// Time one still with Chrome on software GL (swangle), to mimic a CPU-only 2D canvas like the Colab render.
// Usage (from studio/): node scripts/time_frame_sw.cjs <bundleDir> <frame> <props.json> <out.png>
// Why (DC-02, 2026-12-17): Colab froze for minutes on the first frame of a shot whose canvas texture blurred 4,200 shapes
// one by one; it rendered in 4 s on the owner's GPU. Software GL shows the same freeze locally (158 s vs 12 s after the fix).
// Run it on the first frame of every shot with a new canvas texture before sending a job to Colab; over about 20 s is a red flag.
const path = require('path');
const fs = require('fs');
const { renderStill, selectComposition, openBrowser } = require(path.join(process.cwd(), 'node_modules', '@remotion', 'renderer'));

(async () => {
  const [bundle, frameS, propsP, out] = process.argv.slice(2);
  const serveUrl = path.resolve(bundle);
  const inputProps = JSON.parse(fs.readFileSync(propsP, 'utf8'));
  const opts = { gl: 'swangle' };
  const browser = await openBrowser('chrome', { chromiumOptions: opts });
  const composition = await selectComposition({ serveUrl, id: 'DC-Episode', inputProps, puppeteerInstance: browser, chromiumOptions: opts });
  const t0 = Date.now();
  try {
    await renderStill({ composition, serveUrl, frame: Number(frameS), output: path.resolve(out), scale: 0.5, inputProps,
      puppeteerInstance: browser, chromiumOptions: opts, overwrite: true, timeoutInMilliseconds: 150000 });
    console.log(`frame ${frameS}: ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  } catch (e) {
    console.log(`frame ${frameS}: FAILED after ${((Date.now() - t0) / 1000).toFixed(1)} s: ${String(e.message).slice(0, 160)}`);
  }
  await browser.close({ silent: true });
})();
