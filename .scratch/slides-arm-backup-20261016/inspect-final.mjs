import fs from 'node:fs/promises';
import { GlobalFonts } from '@napi-rs/canvas';
import { FileBlob, PresentationFile } from '@oai/artifact-tool';
GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Tahoma.ttf','Tahoma');
GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Tahoma Bold.ttf','Tahoma');
const base='/Users/daiyazwaehama/Documents/vacuum_project';
const p=await PresentationFile.importPptx(await FileBlob.load(base+'/08_การคำนวณ/slides/backup_camera_arm_2slides_2026-10-16_v2.pptx'));
for(let i=0;i<p.slides.items.length;i++){
 const blob=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(base+`/.scratch/slides-arm-backup-20261016/final-slide-${i+1}.png`,new Uint8Array(await blob.arrayBuffer()));
}
console.log(JSON.stringify({slides:p.slides.items.length}));
