// Puts each slide's loop-exact sound on its video: renders/slide-<name>.mp4 → renders/final/slide-<name>.mp4
// Sound source per slide: audio/out/<name>.wav if it exists, else src/assets/audio/<name>.webm. node tools/mux.mjs [slides=all]
import { execFileSync } from 'child_process';
import fs from 'fs';
import { pickSlides, NAMES, LOOP } from './chrome.mjs';

fs.mkdirSync('renders/final', { recursive: true });
for (const s of pickSlides(process.argv[2])) {
  const n = NAMES[s - 1], v = `renders/slide-${n}.mp4`;
  if (!fs.existsSync(v)) { console.log('skip (not rendered):', v); continue; }
  const a = [`audio/out/${n}.wav`, `src/assets/audio/${n}.webm`].find(f => fs.existsSync(f));
  const out = `renders/final/slide-${n}.mp4`;
  const args = ['-y', '-loglevel', 'error', '-i', v];
  if (a) args.push('-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', String(LOOP));
  else args.push('-c', 'copy');
  execFileSync('ffmpeg', [...args, '-movflags', '+faststart', out]);
  console.log(out, a ? `(sound: ${a})` : '(NO SOUND: make audio/out/' + n + '.wav first)');
}
