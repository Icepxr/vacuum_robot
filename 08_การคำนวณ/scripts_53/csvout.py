import json,csv
D=json.load(open('data.json',encoding='utf8')); R=dict(bat='แบต',v12='12 V',v6='6 V',v5='5 V',sig='สัญญาณ',usb='USB')
w=csv.writer(open('ARIA_R7_Wire_List.csv','w',encoding='utf-8-sig',newline='')); w.writerow('รหัส,ราง,ชื่อ,จาก,ถึง,ตัวนำ,AWG,ความยาวแนวในแบบ มม.,ตัดยาว มม.,กระแสปกติ A,กระแสพีค A,รับได้หลังเผื่อ 50% A,แรงดันตกที่พีค mV,หัวต้น,หัวปลาย,หมายเหตุ'.split(','))
for c in D['cables']: w.writerow([c['id'],R[c['g']],c['n'],c['f'],c['t'],' / '.join(x[0] for x in c['w']),' / '.join(str(x[1] or 'USB') for x in c['w']),c['L'],'สายเซอร์โว 300' if c['id'] in('P24','P25') else c['cut'],c['I']['run'],c['ipk'],c['cap'] or '',c['dv'] or '',c['c'][0],c['c'][1],c['note']])
