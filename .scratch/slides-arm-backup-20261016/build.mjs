import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { GlobalFonts } from '@napi-rs/canvas';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const root = '/Users/daiyazwaehama/Documents/vacuum_project';
const build = path.join(root, '.scratch/slides-arm-backup-20261016');
const skill = '/Users/daiyazwaehama/.codex/plugins/cache/openai-primary-runtime/presentations/26.1011.11113/skills/presentations';
const python = '/Users/daiyazwaehama/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
const out = path.join(root, '08_การคำนวณ/slides/backup_camera_arm_2slides_2026-10-16_v2.pptx');
const { finalizePresentation, resolvePresentationFont } = await import(pathToFileURL(path.join(skill, 'container_tools/artifact_tool_utils.mjs')).href);

GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Tahoma.ttf', 'Tahoma');
GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Tahoma Bold.ttf', 'Tahoma');
const font = resolvePresentationFont({fontFamily:'Tahoma'});
const color = {ink:'#152C45', text:'#24394D', teal:'#007D85', dim:'#586C7D', amber:'#925713', line:'#DCE4E9'};
const p = Presentation.create({slideSize:{width:1920,height:1080}});
const checks = JSON.parse(await fs.readFile(path.join(root, '08_การคำนวณ/scripts_40/values.json'),'utf8'));

function text(s, name, val, x,y,w,h, size=28, bold=false, fill=color.text, align='left'){
  const t=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  t.text=val;
  t.text.style={typeface:font,fontSize:size,bold,color:fill,alignment:align,verticalAlignment:'top',wrap:'square',autoFit:'none',insets:0,lineSpacing:1.08};
  return t;
}
function header(s,title,sub,n){
  s.background.fill='#FFFFFF';
  text(s,'slide-title',title,64,32,1740,78,52,true,color.ink);
  text(s,'subtitle',sub,64,118,1740,47,27,false,color.dim);
  text(s,'slide-number',String(n).padStart(2,'0'),1814,47,70,42,28,true,color.teal,'right');
}
function heading(s,name,label,x,y,w){return text(s,name,label,x,y,w,47,33,true,color.teal);}
function table(s,name,data,x,y,w,h,widths,size=27){
  const tb=s.tables.add({rows:data.length,columns:data[0].length,left:x,top:y,width:w,height:h,columnWidths:widths,values:data});
  tb.styleOptions={headerRow:true,bandedRows:false};
  tb.borders.assign({fill:color.line,width:.6,style:'solid'});
  for(let r=0;r<data.length;r++){
    tb.rows[r].height=h/data.length;
    for(let c=0;c<data[0].length;c++){
      const cell=tb.getCell(r,c);
      cell.fill=r===0?color.ink:'#FFFFFF';
      cell.text.style={typeface:font,fontSize:size,color:r===0?'#FFFFFF':color.text,bold:r===0||c===data[0].length-1,verticalAlignment:'middle',alignment:c===0?'left':'center',wrap:'square',autoFit:'none',insets:{left:12,right:10,top:5,bottom:5}};
    }
  }
  return tb;
}

// 1: geometry, mass/CG, virtual work and servo margin.
{
 const s=p.slides.add();
 header(s,'แขนยกกล้อง: จลนศาสตร์ CG และแรงบิด','B1–B4   กลไกกรรไกร 3 ชั้น ขับที่หมุดกลางชั้น 2',1);
 const bytes=await fs.readFile(path.join(root,'.scratch/review-camera-arm-20261016/image1.png'));
 s.images.add({blob:bytes,contentType:'image/png',alt:'ภาพชุดประกอบแขนยกกล้องมุมด้านหน้า จากรูปที่ 1 ในรายงานผู้ใช้',position:{left:64,top:203,width:220,height:650},fit:'contain',crop:{left:.15,top:.08,right:.59,bottom:.10}});
 text(s,'image-caption','ชุดประกอบตามรายงาน\nภาพด้านหน้า',64,878,225,90,24,false,color.dim,'center');
 const x=340,w=710,r=1138,rw=718;
 heading(s,'B1-heading','B1  มุมและความสูง',x,194,w);
 text(s,'geometry-input','L = 93 mm,  A = 36.5 mm,  x₀ = 10 mm,  n = 3',x,246,w,42,27);
 text(s,'angle-definitions','θ: มุมก้าน X กับแนวนอน   φ: มุมแขนเฟือง',x,290,w,42,26,false,color.dim);
 text(s,'closure','x₀ + A cosφ = (L/2)cosθ',x,334,w,44,30);
 text(s,'phi','φ = acos[((L/2)cosθ − x₀)/A]',x,379,w,44,30);
 text(s,'height','H = 2A sinφ + 3L sinθ + 22.1 + 111.5 mm',x,424,w,44,28);
 text(s,'servo-geometry','ψ = 2(θ − 6.32°)   มุมเพลาตามแบบจำลอง',x,469,w,44,28);
 const rows=checks.geometry;
 table(s,'height-table',[
  ['ψ (°)','θ (°)','H (mm)'],
  ...[0,6,10].map(i=>[rows[i].travel.toFixed(i===10?1:0),rows[i].theta.toFixed(2),rows[i].H.toFixed(2)])
 ],x,523,w,164,[220,220,270]);
 heading(s,'B2-heading','B2  มวลและจุดศูนย์ถ่วง',x,728,w);
 text(s,'CG-equation','yG = Σ(mᵢyᵢ) / Σmᵢ',x,778,w,46,33);
 text(s,'mass-CG','M = 695.9 g,  yG ≈ 63–213 mm',x,827,w,45,30,true,color.ink);
 text(s,'CG-assumptions','ใช้พิกัดรายชิ้นในกรอบอ้างอิงเดียวกัน\nมวลและ CG เป็นค่าประมาณจากรายงาน',x,877,w,87,26,false,color.dim);

 heading(s,'B3-heading','B3  แรงบิดจากงานเสมือน',r,194,rw);
 text(s,'potential-energy','U = Σmᵢgyᵢ',r,246,rw,45,33);
 text(s,'virtual-work','τ = dU/dψ = ½Σmᵢg(dyᵢ/dθ)',r,294,rw,47,32);
 text(s,'top-height-derivative','dy_top/dψ = ½[L sinθ cotφ + 3L cosθ]',r,345,rw,45,28);
 text(s,'derivative-example','ที่ θ = 6.32°:  dy_top/dψ = 0.179548 m/rad',r,391,rw,48,27);
 text(s,'static-label','แรงบิดสถิตสูงสุดตามรายงาน',r,447,rw,41,27,false,color.dim);
 text(s,'static-result','709.3 N·mm = 7.23 kgf·cm',r,490,rw,61,40,true,color.ink);
 text(s,'static-assumptions','ยกช้า ไม่รวมความฝืดและแรงเฉื่อย\nใช้ kg, m และ rad ในสมการแรงบิด',r,555,rw,82,26,false,color.dim);
 heading(s,'B4-heading','B4  แรงบิดสำรองของ MG996R',r,650,rw);
 text(s,'friction-sum','τ_req = 709.3 + 141 = 850.3 N·mm',r,700,rw,45,30);
 text(s,'friction-result','รวมความฝืดประมาณ 8.67 kgf·cm',r,748,rw,51,34,true,color.ink);
 table(s,'stall-comparison',[
  ['กรณี','เทียบ stall ที่ 6 V','อัตราส่วน'],
  ['สถิต','11 / 7.23','1.52'],
  ['รวมความฝืด','11 / 8.67','1.27']
 ],r,807,rw,153,[239,295,184],26);
 text(s,'stall-caveat','อัตราส่วนเทียบ stall ยังไม่ใช่ SF ต่อเนื่อง',r,978,rw,41,25,true,color.amber);
 text(s,'slide-1-footnote','H วัดจากใต้ฐานเสาถึงยอดฐานกล้อง   ψ ยังไม่ใช่องศาคำสั่ง UI ที่สอบเทียบแล้ว',64,1028,1792,33,21,false,color.dim);
 s.speakerNotes.text=`แหล่งข้อมูล: /Users/daiyazwaehama/Downloads/รายการคำนวณแขนยกกล้อง.docx, ตารางเรขาคณิต มวล และแรงบิด ผู้ใช้ยืนยันค่าคงที่ของแขน แต่ไม่มี STEP หรือสคริปต์ต้นทาง\nบันทึกตรวจซ้ำ: 08_การคำนวณ/40_ตรวจทานรายการคำนวณแขนยกกล้อง_2026-10-16.md และ scripts_40/values.json\nB1: theta เป็นมุมก้านกับแนวราบ phi เป็นมุมแขนเฟือง สูตรปิดวง x0+A cos(phi)=L cos(theta)/2 ขอบสูงต่ำเป็นช่วงจำลอง การหมุนเพลาเชิงบวกทิศยก psi=2(theta−theta_min) ขณะที่มุมสัมพัทธ์ beta=pi−2theta ลดลงเมื่อยก H จากใต้ฐานเสาถึงยอดฐานกล้อง ไม่ใช่เลนส์จากพื้นหุ่น\nB2: มวลรวมตามรายงาน 695.9g รวมแถวปัดแล้ว 695.8g ไม่ใช้แทนมวล Model Filament ชุดเก่าอัตโนมัติ CG63–213mm เป็นผลรายงานในกรอบเสา ไม่ใช่ CG ทั้งคัน ยังไม่มีพิกัดรายชิ้นให้สร้างซ้ำ ชิ้น infill15% ต้องคำนึงผนังกับการกระจายมวล ไม่คูณปริมาตร CAD ตันด้วย15%ตรงๆ\nB3: งานเสมือน tau dpsi=dU ให้ tau=Σm g dy/dpsi และ dtheta/dpsi=1/2 ฐานคงที่มีอนุพันธ์ศูนย์ ชุดบนคงแนวและ offset CG คงที่จึงใช้อนุพันธ์ความสูงได้ ค่า0.179548m/radที่theta6.32°ตรวจจากเรขาคณิตได้ ส่วนยอด709.3Nmmรับจากรายงาน ยังไม่ได้สร้างซ้ำจากCGรายชิ้น 1kgfcm=98.0665Nmm\nB4: ความฝืด141Nmm เป็นค่าประมาณ ยังไม่มีแรงกด รัศมี และการหมุนสัมพัทธ์ทุกหมุดให้ตรวจซ้ำ tau_fric=Σmu_j N_j r_j |dalpha_j/dpsi| ค่า stall ผู้ผลิตที่6V11kgfcmและ4.8V9.4kgfcm ต้องทดสอบยก ถือท่า กระแส และอุณหภูมิเพื่อยืนยันความสามารถใช้งาน ไม่ใช้คำว่า SF ต่อเนื่อง\nแหล่งภายนอก: https://towerpro.com.tw/product/mg996r/ และ https://www.mechref.org/sta/virtual_work/\nภาพ: รูปที่1 จาก DOCX ผู้ใช้ ภาพประกอบตามรายงาน ไม่ใช่หลักฐานว่าได้ตรวจ CAD ต้นทางใหม่`;
}

// 2: internal loads and separate failure modes.
{
 const s=p.slides.add();
 header(s,'แขนยกกล้อง: แรงภายในและความแข็งแรง','B5–B8   คำนวณจากโหลดรายงาน ภายใต้สมมติฐานหน้าตัดและวัสดุ',2);
 const x=64,w=840,r=1014,rw=842;
 heading(s,'B5-heading','B5  แรงที่หมุดและก้าน',x,194,w);
 text(s,'equilibrium','ΣFx = 0      ΣFy = 0      ΣM = 0',x,247,w,48,33);
 text(s,'gear-forces','เฟือง: Fr = Ft tan20°     M = rxFy − ryFx',x,298,w,44,29);
 text(s,'pin-load','J5 รับแรงรวมสองฝั่ง 84.1 N',x,349,w,45,31,true,color.ink);
 text(s,'load-sharing','แรงต่อแผ่นหลัง = 0.561(84.1) = 47.2 N',x,400,w,46,30);
 text(s,'FBD-assumption','แยก FBD รายชิ้น และแบ่งโหลดตามสมมติฐาน 0.561',x,451,w,45,25,false,color.dim);
 heading(s,'B6-heading','B6  ความเค้นก้านชั้น 2',x,535,w);
 text(s,'link-loads','P = 35.1 N,  V = 5.2 N,  M = 241 N·mm',x,587,w,45,28);
 text(s,'net-area','A_net = 5.4(12 − 3.4) = 46.44 mm²',x,635,w,44,29);
 text(s,'section-inertia','I = 5.4(12³ − 3.4³)/12 = 759.913 mm⁴',x,683,w,44,28);
 text(s,'normal-stress','σ_max = P/A_net + Mc/I,   c = 6 mm',x,731,w,44,30);
 text(s,'normal-substitution','σ_max = 35.1/46.44 + 241(6)/759.913',x,779,w,44,28);
 text(s,'link-SF-result','σ_max = 2.66 MPa       SF_y = 17.7',x,830,w,56,37,true,color.ink);
 text(s,'link-SF-equation','SF_y = σ_y/σ_max = 47/2.659',x,890,w,44,28);
 text(s,'material-assumption','PETG อ้างอิง σ_y = 47 MPa\nความเค้น nominal ยังไม่รวมผลเฉพาะที่รอบรู',x,940,w,70,25,false,color.dim);

 heading(s,'B7-heading','B7  หมุด แกน M3 และ horn',r,194,rw);
 text(s,'pin-shear','J5: τ = 47.2/5.03 = 9.38 MPa,  SF ≈ 12.8',r,247,rw,45,27);
 text(s,'pin-bearing','กดรู: σ_b = 47.2/(5.4×3) = 2.91 MPa,  SF ≈ 16.1',r,295,rw,45,26);
 text(s,'shaft-equation','ดัด J3: σ = 32M/(πd³),   M = 243 N·mm',r,343,rw,45,28);
 table(s,'shaft-section-comparison',[
   ['หน้าตัดที่สมมติ','σ (MPa)','SF_y'],
   ['แกนเรียบ Ø3 mm','91.67','2.62'],
   ['แกนเนื้อเกลียว ≈2.39 mm','182.09','1.32']
 ],r,395,rw,149,[482,190,170],26);
 text(s,'steel-assumption','ใช้ σ_y,steel = 240 MPa และโมเมนต์ตามรายงาน',r,556,rw,43,25,false,color.dim);
 text(s,'horn-equation','Horn 2 สกรู: F = T/(2r) = 709/(2×15) = 23.63 N',r,606,rw,45,26);
 text(s,'hardware-caveat','ต้องยืนยันหน้าตัดที่รับแรงและรูปแบบรองรับแกน',r,653,rw,43,25,true,color.amber);
 heading(s,'B8-heading','B8  การโก่งเดาะของก้านรับแรงอัด',r,722,rw);
 text(s,'Euler','P_cr = π²EI_min/(Kℓ)²',r,774,rw,46,33);
 text(s,'Euler-inputs','E = 1500 N/mm²,  ℓ = 93 mm,  K = 1',r,825,rw,43,27);
 text(s,'weak-axis','I_min = 8(5.4³)/12 = 104.976 mm⁴',r,871,rw,43,28);
 text(s,'buckling-result','P_cr = 179.7 N     SF_b = 179.7/35.4 = 5.08',r,919,rw,49,31,true,color.ink);
 text(s,'buckling-assumption','หน้าตัดคงที่ 8×5.4 mm ปลายหมุนได้ ตาม Euler',r,972,rw,42,25,false,color.dim);
 text(s,'slide-2-footnote','ผลขึ้นกับ FBD ต้นทาง หน้าตัดแกน จุดรองรับและการค้ำจริง ค่าข้างต้นเป็นผลคำนวณภายใต้สมมติฐาน',64,1028,1792,34,21,false,color.dim);
 s.speakerNotes.text=`แหล่งข้อมูลหลัก: /Users/daiyazwaehama/Downloads/รายการคำนวณแขนยกกล้อง.docx ตารางแรงหมุด โหลดก้าน ความเค้น และสกรู\nตรวจซ้ำตัวเลข: 08_การคำนวณ/scripts_40/values.json และ 40_ตรวจทานรายการคำนวณแขนยกกล้อง_2026-10-16.md\nB5: แยกFBDแต่ละชิ้น 11ชิ้นเคลื่อน×3=33สมการ ตัวไม่ทราบค่า15หมุด×2+แรงสัมผัสเฟือง2+แรงบิด1=33 การนับไม่รับรองทิศและความอิสระสมการ ค่าJ5รวมสองฝั่ง84.1Nและสัดส่วน.561รับจากรายงาน ยังไม่มีFBDและCGต้นทางให้ตรวจอิสระ แรงที่นำไปคิดต่อแผ่น47.1801≈47.2N แรงเฟืองรัศมีต้องใส่ตามทิศในสมดุลพร้อมFt ไม่บวกหลังแก้สมการ\nB6: ใช้โหลดต่อแผ่นชั้น2ตามรายงาน P35.1,V5.2N,M241Nmm หน้าตัดกลางt5.4,w12,dh3.4mm A_net46.44,I759.9132,c6 ผลσ2.65866286MPaและSF17.678จากσy47 ค่าaxial1.413MPaในตารางเดิมเป็นหน้าตัดปลายA24.84 ไม่เอาไปบวกดัดกลางแล้วอ้างσ2.66 ความเค้นเฉือนgrossshaft1.5V/(5.4×8)=.18056MPa ค่าSFnominalนี้ยังไม่รวมstress concentration/แนวพิมพ์และตำหนิ PETG47MPaเป็นชิ้นทดสอบพิมพ์แนวนอนอ้างอิง ไม่ยืนยันทุกทิศหรือinfill15%\nB7: พื้นที่เฉือน5.03mm²เป็นพื้นที่แรงดึงสมมูลเกลียวที่รายงานใช้ ไม่ใช่แกนเนื้อขั้นต่ำ ต้องยืนยันแนวเฉือน ค่าSFเฉือนใช้τy=240/2=120MPa,σbearingอ้าง47MPa J3M243ให้แกนเรียบ3mmσ91.673,SF2.618 ถ้าคิดแกนเนื้อเกลียวพื้นฐานM3×.5 d3=3−1.22687×.5=2.386565mm σ182.090,SF1.318 นี่เป็นการเปรียบเทียบสมมติฐาน ไม่ใช่ผลวัดว่าตัวจริงไม่ผ่าน ไม่รวมรอยบากโคนเกลียว และเกรดเหล็กจริงยังไม่ยืนยัน\nM=FL/8ใช้เฉพาะแรงกระจายสม่ำเสมอเต็มช่วงคานรองรับง่าย F21N,l92.6mmให้243.075Nmm ถ้าโหลดจุดกลางช่วงFL/4ให้486.15Nmm จึงต้องแสดงFBDแกนยาวก่อนยืนยันM\nHorn:2สกรูรัศมี15mmแบ่งโหลดเท่ากัน T709Nmm→23.633Nต่อสกรู ถ้าก้านเรียบM2Aπ2²/4=3.14159mm²→τ7.5227MPa,SF15.95 ถ้าสมมติAs2.07mm²→11.417MPa,SF10.51 เลือกตามหน้าตัดจริง\nB8: Eulerสมมติก้านตรงอัดตามแกน ยืดหยุ่น หน้าตัดคงที่8×5.4mm ใช้แกนอ่อนI104.976mm4, E1500N/mm2,l93mm,K1→Pcr179.686N,SF5.0759เทียบP35.4N รายงาน270Nตรงกับwidth12mmตลอดช่วงI157.464→269.53N ก้านจริงwidth8/12เปลี่ยน มีรู และหมุดกลาง จึงยังไม่รับรอง179.7หรือ270เป็นของจริง ต้องตรวจEI(x),ทิศค้ำและK ห้ามใช้I759.913จากการดัดในระนาบแทนแกนอ่อน การมีหมุดกลางไม่ยืนยันว่าลดความยาวโก่งครึ่งหนึ่ง\nแหล่งวัสดุ: https://prusament.com/wp-content/uploads/2022/10/PETG_Prusament_TDS_2021_10_EN.pdf\nสกรูเหล็กอ้างอิง: https://media.bossard.com/ro-en/-/media/bossard-group/website/documents/technical-resources/en/f-004-en.pdf\nEuler: https://www.mechref.org/sol/buckling/\nสูตรแกนเนื้อเกลียวพื้นฐาน: https://www.centroviti.com/wp-content/uploads/2025/10/Catalogo-Prodotti-Centroviti-compresso_compressed.pdf\nเกณฑ์รายงานเลือกSFขั้นต่ำPETG3และเหล็ก2 ข้อสรุปยังต้องผูกสมมติฐาน ไม่ใช้ข้อความว่าผ่านทุกจุดหรือยกต่อเนื่องได้จากstall`;
}

await fs.writeFile(path.join(build,'source.json'),JSON.stringify(p.toProto()));
for(let i=0;i<p.slides.items.length;i++){
 const s=p.slides.items[i];
 const blob=await p.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await blob.arrayBuffer()));
 const layout=await s.export({format:'layout'});
 await fs.writeFile(path.join(build,`slide-${i+1}.layout.json`),await layout.text());
}
const candidatePath=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(p)).save(candidatePath);
const result=await finalizePresentation({
 workspaceDir:root,candidatePath,finalPath:out,explicitTotalSlideCount:2,
 pythonExecutable:python,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','18288000,10287000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','1','--require-native-table-slide','2'],
 requiredNativeTableOwnerSlides:[1,2],requiredNativeChartOwnerSlides:[],
 fontPolicy:{basis:'design',families:['Tahoma']},
 verifyArtifactToolImport:true,receiptPath:path.join(build,'validation-v2.json')
});
console.log(JSON.stringify({output:out,result}));
