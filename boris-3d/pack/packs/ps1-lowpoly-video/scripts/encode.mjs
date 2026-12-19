#!/usr/bin/env node
// Encode rendered frames + narration into a high-bitrate 1080p MP4.
//   node encode.mjs <projectDir> [out.mp4] [fps]
// Tries GPU encoders first (NVENC, VideoToolbox, QSV, AMF), falls back to libx264 CRF 14.
import path from 'node:path';
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';
const [dir = '.', outName = 'final.mp4', fps = '30'] = process.argv.slice(2);
const frames = path.join(dir, 'frames', 'f%05d.png'), audio = path.join(dir, 'audio.wav'), out = path.join(dir, outName);
const hasAudio = fs.existsSync(audio);
const encoders = [
  ['h264_nvenc', ['-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '16', '-b:v', '40M', '-maxrate', '60M', '-bufsize', '80M', '-profile:v', 'high']],
  ['h264_videotoolbox', ['-b:v', '40M', '-profile:v', 'high']],
  ['h264_qsv', ['-global_quality', '18', '-b:v', '40M']],
  ['h264_amf', ['-quality', 'quality', '-rc', 'vbr_peak', '-b:v', '40M', '-maxrate', '60M']],
  ['libx264', ['-preset', 'slow', '-crf', '14', '-profile:v', 'high']],
];
for (const [enc, opts] of encoders) {
  const args = ['-v', 'error', '-y', '-framerate', fps, '-i', frames, ...(hasAudio ? ['-i', audio] : []), '-c:v', enc, ...opts, '-pix_fmt', 'yuv420p', ...(hasAudio ? ['-c:a', 'aac', '-b:a', '320k', '-shortest'] : []), '-movflags', '+faststart', out];
  const r = spawnSync('ffmpeg', args, { stdio: 'inherit' });
  if (r.status === 0) { console.log(`encoded with ${enc} -> ${out}`); process.exit(0); }
  console.log(`${enc} unavailable, trying next...`);
}
console.error('all encoders failed'); process.exit(1);
