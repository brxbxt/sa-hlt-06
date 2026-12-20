"""Business ERD for HLT-06. Local rendering; no network or user data."""
from pathlib import Path
from html import escape
from math import hypot
from PIL import Image, ImageDraw, ImageFont
import json

OUT=Path(__file__).resolve().parent
WIDTH,HEIGHT,SCALE=2740,2800,2
REG='/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
# name, Russian title, owner, x, y, width, fields(mark, name, SQL type)
entities=[
 ('patient','Пациент','main',90,300,600,[
  ('PK','id','UUID'),('','full_name','VARCHAR(150)'),('','birth_date','DATE'),('','phone','VARCHAR(32)')]),
 ('policy','Полис ДМС','main',90,800,600,[
  ('PK','id','UUID'),('FK','patient_id','UUID'),('REF','insurer_ref','UUID'),('','number','VARCHAR(80)'),('','valid_from','DATE'),('','valid_to','DATE'),('','verified_at','TIMESTAMPTZ?')]),
 ('request','Заявка','main',870,700,630,[
  ('PK','id','UUID'),('FK','policy_id','UUID'),('REF','clinic_ref','UUID'),('','slot_ref','VARCHAR(100)'),('','service_ref','VARCHAR(80)'),('','visit_at','TIMESTAMPTZ'),('REF,UQ','active_booking_ref','UUID?'),('','booking_status','VARCHAR(24)'),('','coverage_status','VARCHAR(24)'),('UQ','request_key','UUID'),('','created_at','TIMESTAMPTZ')]),
 ('document','Документ','main',90,1530,600,[
  ('PK','id','UUID'),('FK','patient_id','UUID'),('','kind','VARCHAR(32)'),('','storage_key','VARCHAR(255)'),('','uploaded_at','TIMESTAMPTZ')]),
 ('consent','Согласие','main',870,1530,630,[
  ('PK','id','UUID'),('FK','request_id','UUID'),('','recipient','VARCHAR(10)'),('','purpose','VARCHAR(100)'),('','given_at','TIMESTAMPTZ'),('','revoked_at','TIMESTAMPTZ?')]),
 ('request_document','Документы заявки','main',870,2000,630,[
  ('PK,FK','request_id','UUID'),('PK,FK','document_id','UUID')]),
 ('clinic','Клиника','clinic',1850,300,690,[
  ('PK','id','UUID'),('','name','VARCHAR(150)'),('','address','VARCHAR(255)')]),
 ('booking','Бронь / запись','clinic',1850,680,690,[
  ('PK','id','UUID'),('REF','request_ref','UUID'),('FK','clinic_id','UUID'),('','slot_ref','VARCHAR(100)'),('','service_ref','VARCHAR(80)'),('','visit_at','TIMESTAMPTZ'),('','expires_at','TIMESTAMPTZ?'),('','external_reserve_id','VARCHAR(100)?'),('','external_visit_id','VARCHAR(100)?'),('','status','VARCHAR(24)'),('UQ','reservation_key','UUID')]),
 ('insurer','Страховая','insurance',1850,1360,690,[
  ('PK','id','UUID'),('','name','VARCHAR(150)'),('UQ','code','VARCHAR(32)')]),
 ('approval','Согласование оплаты','insurance',1850,1740,690,[
  ('PK','id','UUID'),('REF,UQ','booking_ref','UUID'),('FK','insurer_id','UUID'),('','status','VARCHAR(24)'),('','conditions','TEXT?'),('','valid_until','TIMESTAMPTZ?'),('','external_request_id','VARCHAR(100)?'),('UQ','operation_key','UUID'),('','created_at','TIMESTAMPTZ')])
]
model={e[0]:dict(title=e[1],owner=e[2],x=e[3],y=e[4],width=e[5],fields=e[6]) for e in entities}
for d in model.values(): d['height']=104+34*len(d['fields'])
for d in model.values(): d['primary_key']=[field for mark,field,typ in d['fields'] if 'PK' in mark.split(',')]
boxes={n:(d['x'],d['y'],d['x']+d['width'],d['y']+d['height']) for n,d in model.items()}
# Parent, child, child column, kind, parent end / child end, geometry, cardinal label positions.
relations=[
 ('patient','policy','patient_id','FK','1','0..N',[(390,540),(390,800)],[(430,560),(440,755)],None),
 ('policy','request','policy_id','FK','1','0..N',[(690,930),(870,930)],[(715,898),(825,898)],None),
 ('patient','document','patient_id','FK','1','0..N',[(690,420),(740,420),(740,1450),(390,1450),(390,1530)],[(715,385),(430,1484)],None),
 ('request','request_document','request_id','FK','1','0..N',[(870,1080),(780,1080),(780,2080),(870,2080)],[(840,1045),(825,2045)],None),
 ('document','request_document','document_id','FK','1','0..N',[(690,1700),(740,1700),(740,2120),(870,2120)],[(715,1665),(825,2133)],None),
 ('request','consent','request_id','FK','1','0..N',[(1185,1178),(1185,1530)],[(1220,1202),(1230,1484)],None),
 ('clinic','booking','clinic_id','FK','1','0..N',[(2195,506),(2195,680)],[(2230,531),(2240,635)],None),
 ('insurer','approval','insurer_id','FK','1','0..N',[(2195,1566),(2195,1740)],[(2230,1591),(2240,1695)],None),
 ('clinic','request','clinic_ref','REF','1','0..N',[(1850,400),(1700,400),(1700,760),(1500,760)],[(1815,365),(1570,774)],None),
 ('request','booking','request_ref','REF','1','0..N',[(1500,940),(1850,940)],[(1545,953),(1790,953)],(1675,899,'брони заявки')),
 ('booking','request','active_booking_ref','REF','0..1','0..1',[(1850,1080),(1500,1080)],[(1790,1093),(1555,1093)],(1675,1037,'текущая')),
 ('booking','approval','booking_ref','REF','1','0..1',[(2540,950),(2670,950),(2670,1950),(2540,1950)],[(2570,915),(2580,1915)],None),
 ('insurer','policy','insurer_ref','REF','1','0..N',[(1850,1450),(1760,1450),(1760,1260),(35,1260),(35,970),(90,970)],[(1815,1415),(60,932)],None)
]
# Keep the current-booking reference in the schema, but draw ownership only once.
# Its target is one of the bookings already linked through booking.request_ref.
hidden_links={('request','active_booking_ref')}
visible_relations=[r for r in relations if (r[1],r[2]) not in hidden_links]
booking_rules=[
 'У заявки — 0..N броней, из них текущая — 0..1. Каждая бронь принадлежит ровно одной заявке.',
 'active_booking_ref — ID текущей брони этой заявки; если текущей брони нет, поле пустое.'
]

img=Image.new('RGB',(WIDTH*SCALE,HEIGHT*SCALE),'white')
draw=ImageDraw.Draw(img)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">','<title>ERD HLT-06: запись по ДМС</title>',f'<desc>{len(model)} сущностей в трёх базах данных; связь заявок и документов многие ко многим через request_document. Заявка 1 — 0..N броней, не более одной текущей. Сплошные связи FK, пунктирные ссылки REF между сервисами.</desc>',f'<rect width="{WIDTH}" height="{HEIGHT}" fill="white"/>']
text_boxes=[]
def xy(p): return tuple(round(v*SCALE) for v in p)
def poly(points,dashed=False,width=2.2,color='black'):
    if dashed:
        for a,b in zip(points,points[1:]):
            length=hypot(b[0]-a[0],b[1]-a[1])
            for start in range(0,round(length),19):
                end=min(start+11,length)
                q1=(a[0]+(b[0]-a[0])*start/length,a[1]+(b[1]-a[1])*start/length)
                q2=(a[0]+(b[0]-a[0])*end/length,a[1]+(b[1]-a[1])*end/length)
                draw.line([xy(q1),xy(q2)],fill=color,width=round(width*SCALE))
    else: draw.line([xy(p) for p in points],fill=color,width=round(width*SCALE))
    dash=' stroke-dasharray="11 8"' if dashed else ''
    svg.append(f'<polyline points="'+ ' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="{width}"{dash}/>')
def rect(box,dashed=False,width=2.2,fill=None):
    x1,y1,x2,y2=box
    if fill:
        draw.rectangle([xy((x1,y1)),xy((x2,y2))],fill=fill)
        svg.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" fill="{fill}"/>')
    poly([(x1,y1),(x2,y1),(x2,y2),(x1,y2),(x1,y1)],dashed,width)
def text(x,y,s,size=26,bold=False,align='left',owner=None):
    f=ImageFont.truetype(BOLD if bold else REG,round(size*SCALE))
    for i,row in enumerate(s.split('\n')):
        top=y+i*size*1.3
        bb=draw.textbbox((0,0),row,font=f)
        w,h=(bb[2]-bb[0])/SCALE,(bb[3]-bb[1])/SCALE
        left=x-w/2 if align=='center' else (x-w if align=='right' else x)
        draw.text((round(left*SCALE)-bb[0],round(top*SCALE)-bb[1]),row,font=f,fill='black')
        baseline=top+(f.getmetrics()[0]-bb[1])/SCALE
        svg.append(f'<text x="{left:.2f}" y="{baseline:.2f}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}">{escape(row)}</text>')
        text_boxes.append((row,(left,top,left+w,top+h),owner))
def intersects(a,b,c,d):
    if a[0]==b[0] and c[1]==d[1]:
        x,y=a[0],c[1]
        if min(a[1],b[1])<y<max(a[1],b[1]) and min(c[0],d[0])<x<max(c[0],d[0]): return x,y
    if a[1]==b[1] and c[0]==d[0]: return intersects(c,d,a,b)
    return None

groups=[((50,190,1530,2210),'БД ОСНОВНОГО СЕРВИСА',(80,220)),((1810,190,2620,1220),'БД СЕРВИСА КЛИНИК',(1850,220)),((1810,1280,2620,2210),'БД СЕРВИСА СТРАХОВЫХ',(1850,1300))]
for box,title,pos in groups: rect(box,dashed=True,width=1.4)
# Edges first; white underpasses make crossings unambiguous.
previous=[]
for parent,child,col,kind,c1,c2,points,labels,label in visible_relations:
    for a,b in zip(points,points[1:]):
        for c,d in previous:
            hit=intersects(a,b,c,d)
            if hit:
                x,y=hit
                draw.ellipse([xy((x-8,y-8)),xy((x+8,y+8))],fill='white')
                svg.append(f'<circle cx="{x}" cy="{y}" r="8" fill="white"/>')
    poly(points,dashed=kind=='REF')
    previous.extend(zip(points,points[1:]))

for name,d in model.items():
    x,y,w=d['x'],d['y'],d['width']
    rect(boxes[name],fill='white')
    text(x+w/2,y+18,d['title'],size=31,bold=True,align='center',owner=name)
    text(x+w/2,y+58,name,size=22,align='center',owner=name)
    poly([(x,y+88),(x+w,y+88)],width=1.4)
    for i,(mark,field,typ) in enumerate(d['fields']):
        yy=y+102+i*34
        text(x+16,yy,mark,size=17,bold=True,owner=name)
        text(x+100,yy,field,size=23,owner=name)
        text(x+w-16,yy,typ,size=22,align='right',owner=name)

text(60,45,'ERD. Запись к врачу по ДМС',size=46,bold=True)
text(60,115,f'Ключевые данные сценария · Три базы данных · {len(model)} сущностей',size=28)
for box,title,pos in groups: text(*pos,title,size=25,bold=True)
for parent,child,col,kind,c1,c2,points,labels,label in visible_relations:
    text(*labels[0],c1,size=22,align='center')
    text(*labels[1],c2,size=22,align='center')
    if label: text(label[0],label[1],label[2],size=23,align='center')
text(1675,1020,'Текущая бронь:\nне более одной',size=23,align='center')
poly([(60,2260),(2680,2260)],width=1.4)
text(60,2290,'ОБОЗНАЧЕНИЯ И ПРАВИЛА',size=28,bold=True)
text(60,2340,'PK — первичный ключ; FK — внешний ключ в своей БД; REF — ID из другой БД; UQ — уникальное значение; ? — поле может быть пустым.',size=26)
text(60,2390,'Сплошная линия — FK. Пунктир — связь по ID между сервисами. 1 / 0..1 / 0..N — количество связанных записей.',size=26)
text(60,2440,'Статусы заявки — копии для интерфейса. При переносе создаются новая бронь и новое согласование; история сохраняется.',size=26)
text(60,2490,'Полис и клиника в заявке фиксированы. consent.recipient: clinic / insurer; согласие действует только для этой заявки.',size=26)
text(60,2540,'Файлы лежат в хранилище документов; storage_key — путь к файлу. Врачи, услуги и расписание остаются в системе клиники.',size=26)
text(60,2590,'UUID — идентификатор; VARCHAR / TEXT — текст; DATE — дата; TIMESTAMPTZ — дата и время с часовым поясом.',size=26)
text(60,2640,'Заявка ↔ документ — M:N через request_document; её PK — пара (request_id, document_id), без повторов одной пары.',size=26)
for i,rule in enumerate(booking_rules): text(60,2690+i*50,rule,size=26)

# Validate semantic ownership, complete FK/REF coverage, and layout.
covered=set()
for parent,child,col,kind,c1,c2,points,labels,label in relations:
    f=next(f for f in model[child]['fields'] if f[1]==col)
    assert kind in f[0],(child,col,kind)
    assert (model[parent]['owner']==model[child]['owner'])==(kind=='FK'),(parent,child,kind)
    covered.add((child,col))
for name,d in model.items():
    assert d['primary_key']==(['request_id','document_id'] if name=='request_document' else ['id'])
    for mark,field,typ in d['fields']:
        if 'PK' in mark.split(','): assert not typ.endswith('?'),('Nullable primary key',name,field)
        if 'FK' in mark or 'REF' in mark: assert (name,field) in covered

def overlap(a,b,pad=0): return a[0]<b[2]+pad and a[2]>b[0]-pad and a[1]<b[3]+pad and a[3]>b[1]-pad
def hits(a,b,box,pad=0):
    x1,y1,x2,y2=box; x1+=pad; y1+=pad; x2-=pad; y2-=pad
    if a[0]==b[0]: return x1<a[0]<x2 and max(min(a[1],b[1]),y1)<min(max(a[1],b[1]),y2)
    if a[1]==b[1]: return y1<a[1]<y2 and max(min(a[0],b[0]),x1)<min(max(a[0],b[0]),x2)
    raise AssertionError('Non-orthogonal edge')
for s,b,owner in text_boxes:
    assert 10<=b[0] and b[2]<=WIDTH-10 and 10<=b[1] and b[3]<=HEIGHT-10,('Outside canvas',s,b)
    if owner:
        n=boxes[owner]
        assert n[0]+8<=b[0] and b[2]<=n[2]-8 and n[1]+8<=b[1] and b[3]<=n[3]-8,('Outside table',owner,s,b)
    else:
        assert all(not overlap(b,n,3) for n in boxes.values()),('Text intersects table',s)
for i,(s,b,o) in enumerate(text_boxes):
    for ss,bb,oo in text_boxes[i+1:]: assert not overlap(b,bb,2),('Text overlap',s,ss)
for parent,child,col,kind,c1,c2,points,labels,label in visible_relations:
    for a,b in zip(points,points[1:]):
        for name,box in boxes.items():
            if name not in (parent,child): assert not hits(a,b,box),('Edge crosses table',parent,child,name)
        for s,box,owner in text_boxes:
            assert not hits(a,b,box,pad=-1),('Edge crosses label',parent,child,s)

svg.append('</svg>')
stem='ERD_модель_данных_HLT-06'
img.save(OUT/f'{stem}.png',dpi=(300,300),optimize=True)
img.resize((1918,round(HEIGHT*1918/WIDTH)),Image.Resampling.LANCZOS).save(OUT/'erd_preview.png',optimize=True)
(OUT/f'{stem}.svg').write_text('\n'.join(svg),encoding='utf-8')
# PlantUML source mirrors the same schema; REF links are logical, not cross-database FKs.
puml=['@startuml','title Модель данных: запись по ДМС','skinparam monochrome true','skinparam shadowing false','skinparam linetype ortho','hide circle','hide methods','']
for owner,title in [('main','БД основного сервиса'),('clinic','БД сервиса клиник'),('insurance','БД сервиса страховых')]:
    puml.append(f'package "{title}" {{')
    for name,d in model.items():
        if d['owner']!=owner: continue
        puml.append(f'  entity "{d["title"]}\\n({name})" as {name} {{')
        for mark,field,typ in d['fields']:
            puml.append(f'    {field} : {typ}'+(f' <<{mark}>>' if mark else ''))
        puml.extend(['  }',''])
    puml.extend(['}',''])
ends={'1':'||','0..1':'|o','0..N':'}o'}
right={'1':'||','0..1':'o|','0..N':'o{'}
for parent,child,col,kind,c1,c2,*rest in visible_relations:
    link='--' if kind=='FK' else '..'
    label='брони заявки (request_ref)' if col=='request_ref' else col
    puml.append(f'{parent} {ends[c1]}{link}{right[c2]} {child} : {label}')
puml.extend(['','legend left','  PK: первичный ключ; FK: внешний ключ внутри одной БД.','  REF: ссылка по ID на другую БД; UQ: уникальность; ?: NULL допустим.','  Сплошные связи — FK; пунктирные — логические REF.','  request_document: единый составной PK (request_id, document_id).','  Один документ можно прикрепить к нескольким заявкам своего пациента.','  При переносе создаются новые booking и approval; старая история сохраняется.','  Согласие относится к одной заявке и получателю clinic / insurer.',*[f'  {rule}' for rule in booking_rules],'endlegend','@enduml'])
(OUT/f'{stem}.puml').write_text('\n'.join(puml)+'\n',encoding='utf-8')
(OUT/f'{stem}.json').write_text(json.dumps({'entities':model,'relations':[{'parent':r[0],'child':r[1],'column':r[2],'kind':r[3],'parent_cardinality':r[4],'child_cardinality':r[5],'drawn':(r[1],r[2]) not in hidden_links} for r in relations],'booking_rules':booking_rules},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Validated:',len(model),'entities,',sum(len(d['fields']) for d in model.values()),'fields,',len(relations),'references,',len(visible_relations),'drawn links; no cross-DB FK or layout overlaps.')
print(OUT/f'{stem}.png')
