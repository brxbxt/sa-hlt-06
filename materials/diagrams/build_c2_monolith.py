"""Render the HLT-06 C2 proposal as a monochrome PNG and editable SVG.

Run with the bundled Python runtime. All geometry is in logical pixels.
This diagram describes multiple partners and supersedes the pilot assumption
only for the second project part. It does not modify the first-part document.
"""

from html import escape
from math import hypot
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parent
WIDTH, HEIGHT, SCALE = 2520, 1810, 2
REGULAR = '/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
canvas = Image.new('RGB', (WIDTH * SCALE, HEIGHT * SCALE), 'white')
draw = ImageDraw.Draw(canvas)
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
    '<title>C2: модульный монолит, запись по ДМС, HLT-06</title>',
    '<desc>Пациент и поддержка используют веб-интерфейс. Единое серверное приложение обращается к базе данных, хранилищу документов, системам клиник, страховых и сервису уведомлений.</desc>',
    f'<rect width="{WIDTH}" height="{HEIGHT}" fill="white"/>',
]
nodes = {}
texts = []
connections = []


def xy(point):
    return tuple(round(v * SCALE) for v in point)


def line(points, width=2.2, dashed=False):
    if dashed:
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            length = hypot(x2-x1, y2-y1)
            for start in range(0, round(length), 22):
                stop = min(start+12, length)
                a = (x1+(x2-x1)*start/length, y1+(y2-y1)*start/length)
                b = (x1+(x2-x1)*stop/length, y1+(y2-y1)*stop/length)
                draw.line([xy(a), xy(b)], fill='black', width=round(width*SCALE))
    else:
        draw.line([xy(p) for p in points], fill='black', width=round(width*SCALE))
    pts = ' '.join(f'{x},{y}' for x, y in points)
    dash = ' stroke-dasharray="12 10"' if dashed else ''
    svg.append(f'<polyline points="{pts}" fill="none" stroke="black" stroke-width="{width}"{dash}/>')


def rectangle(box, name=None, dashed=False):
    x1, y1, x2, y2 = box
    line([(x1,y1),(x2,y1),(x2,y2),(x1,y2),(x1,y1)], dashed=dashed)
    if name:
        nodes[name] = box


def text(x, top, content, size=26, bold=False, align='center', owner=None):
    f = ImageFont.truetype(BOLD if bold else REGULAR, round(size*SCALE))
    box = None
    for i, s in enumerate(content.split('\n')):
        y = top + i*size*1.3
        bb = draw.textbbox((0,0), s, font=f)
        w, h = (bb[2]-bb[0])/SCALE, (bb[3]-bb[1])/SCALE
        left = x-w/2 if align == 'center' else x
        draw.text((round(left*SCALE)-bb[0], round(y*SCALE)-bb[1]), s, font=f, fill='black')
        # Match the raster font's top bearing while keeping the SVG text editable.
        baseline = y + (f.getmetrics()[0]-bb[1])/SCALE
        svg.append(f'<text x="{left:.3f}" y="{baseline:.3f}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{"700" if bold else "400"}" fill="black">{escape(s)}</text>')
        row = (left,y,left+w,y+h)
        box = row if box is None else (min(box[0],row[0]),box[1],max(box[2],row[2]),max(box[3],row[3]))
    texts.append((content,box,owner))
    return box


def tip(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = hypot(dx,dy)
    ux, uy = dx/length, dy/length
    base = (b[0]-ux*12,b[1]-uy*12)
    pts = [b,(base[0]-uy*5,base[1]+ux*5),(base[0]+uy*5,base[1]-ux*5)]
    draw.polygon([xy(p) for p in pts], fill='black')
    svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="black"/>')


def arrow(points, source, target, both=False):
    line(points)
    tip(points[-2],points[-1])
    if both:
        tip(points[1],points[0])
    connections.append((points,source,target))


text(60,48,'C2. Модульный монолит',size=48,bold=True,align='left')
text(60,118,'HLT-06 · Запись по ДМС · Несколько клиник и страховых · Вариант 1',size=28,align='left')

system_boundary = (500,200,1860,1460)
rectangle(system_boundary,dashed=True)
text(535,222,'МЕДИЦИНСКОЕ ПРИЛОЖЕНИЕ — ГРАНИЦА СИСТЕМЫ',size=23,bold=True,align='left')

rectangle((40,355,310,505),'patient')
text(175,386,'Пациент',size=34,bold=True,owner='patient')
text(175,449,'Пользователь',size=23,owner='patient')
rectangle((40,675,310,855),'support')
text(175,708,'Поддержка\nприложения',size=31,bold=True,owner='support')
text(175,801,'Сотрудник',size=23,owner='support')

rectangle((530,345,880,855),'ui')
text(705,375,'КЛИЕНТСКИЙ КОНТЕЙНЕР',size=20,owner='ui')
text(705,428,'Веб-интерфейс',size=33,bold=True,owner='ui')
text(705,499,'Для пациента',size=25,bold=True,owner='ui')
text(705,542,'Выбор приёма, документы,\nсогласия и ход заявки',size=25,owner='ui')
line([(560,631),(850,631)],width=1.4)
text(705,665,'Для поддержки',size=25,bold=True,owner='ui')
text(705,708,'Этапы заявки и ошибки;\nбез медицинских\nдокументов по умолчанию',size=24,owner='ui')

rectangle((1190,285,1820,1100),'backend')
text(1505,320,'СЕРВЕРНЫЙ КОНТЕЙНЕР',size=22,owner='backend')
text(1505,372,'Единое приложение',size=38,bold=True,owner='backend')
text(1505,430,'Бизнес-логика в одном монолите',size=26,owner='backend')
line([(1225,482),(1785,482)],width=1.4)
for y,s in [
    (520,'Действия пациента и поддержки'),
    (574,'Права доступа и согласия'),
    (628,'Заявки, запись и согласование оплаты'),
    (682,'Обмен с клиниками и страховыми'),
    (736,'Уведомления и журнал действий'),
    (790,'Фоновая обработка и повторы'),
    (844,'Защита от повторной записи'),
]:
    text(1230,y,'• '+s,size=26,align='left',owner='backend')
line([(1225,906),(1785,906)],width=1.4)
text(1505,940,'Все модули обновляются вместе.\nФоновые задачи выполняются\nв этом же приложении.',size=25,owner='backend')

rectangle((640,1260,1140,1430),'db')
text(890,1283,'База данных приложения',size=29,bold=True,owner='db')
text(890,1330,'Заявки, права и согласия;\nсостояния записи и оплаты;\nжурнал, задания и ключи операций',size=24,owner='db')
rectangle((1300,1260,1800,1430),'files')
text(1550,1283,'Хранилище документов',size=29,bold=True,owner='files')
text(1550,1330,'Медицинские документы\nи гарантийные письма.\nДоступ только через сервер.',size=24,owner='files')

rectangle((2230,295,2480,540),'clinics')
text(2355,323,'Системы\nклиник',size=33,bold=True,owner='clinics')
text(2355,420,'Внешние системы\nРасписание,\nрезервы и записи',size=24,owner='clinics')
rectangle((2230,665,2480,925),'insurers')
text(2355,695,'Системы\nстраховых',size=32,bold=True,owner='insurers')
text(2355,790,'Внешние системы\nПолисы, решения,\nгарантийные письма',size=23,owner='insurers')
rectangle((2230,1010,2480,1245),'notifications')
text(2355,1039,'Сервис\nуведомлений',size=30,bold=True,owner='notifications')
text(2355,1134,'Внешняя система\nSMS / push пациенту\nасинхронно',size=23,owner='notifications')

# Manual interaction with the UI is separate from network integrations.
arrow([(310,450),(530,450)],'patient','ui',both=True)
text(420,370,'Ручной ввод /\nпросмотр',size=23)
arrow([(310,765),(530,765)],'support','ui',both=True)
text(420,685,'Ручной ввод /\nпросмотр',size=23)

arrow([(880,610),(1190,610)],'ui','backend',both=True)
text(1035,480,'HTTPS · синхронно\nДействия, документы /\nсостояние заявки',size=24)

arrow([(1820,450),(2230,450)],'backend','clinics',both=True)
text(2025,337,'HTTPS · синхронно\nРасписание, резерв,\nзапись / результат',size=25)

arrow([(1820,740),(2230,740)],'backend','insurers',both=True)
text(2025,599,'HTTPS · синхронно\nПолис, документы /\nподтверждение\nполучения запроса',size=25)
arrow([(2230,880),(1820,880)],'insurers','backend')
text(2025,903,'HTTPS · асинхронно\nРешение, гарантийное\nписьмо (callback)',size=25)

arrow([(1820,1050),(2230,1050)],'backend','notifications',both=True)
text(2025,1080,'HTTPS · синхронно\nСообщение /\nподтверждение приёма',size=25)

arrow([(1330,1100),(1330,1175),(890,1175),(890,1260)],'backend','db',both=True)
text(1000,1092,'SQL · синхронно\nДанные / результат',size=25)
arrow([(1550,1100),(1550,1260)],'backend','files',both=True)
text(1720,1140,'HTTPS · синхронно\nФайлы / результат',size=23)

line([(60,1510),(2460,1510)],width=1.4)
text(60,1540,'ПРИ СБОЯХ И ДЛИТЕЛЬНОМ ОЖИДАНИИ',size=25,bold=True,align='left')
text(60,1590,'Заявка остаётся в ожидании. Перед повтором запроса уточняем результат; если он неясен, подключаем сотрудника партнёра.',size=25,align='left')
text(60,1635,'Повторы — с тем же ключом операции. Проверяем срок резерва. Платный приём — только по выбору пациента.',size=25,align='left')
text(60,1698,'Допущение: у партнёров есть API. Без callback сервер запрашивает решение сам. При сбое уведомлений статус доступен в приложении.',size=24,align='left')
text(60,1740,'Двойная стрелка — запрос и ответ. Внутри серверного блока перечислены функции, а не отдельные сервисы.',size=24,align='left')


def overlap(a,b,pad=0):
    return a[0] < b[2]+pad and a[2] > b[0]-pad and a[1] < b[3]+pad and a[3] > b[1]-pad


def segment_hits_box(a,b,box,pad=3):
    x1,y1,x2,y2=box
    x1+=pad; y1+=pad; x2-=pad; y2-=pad
    if a[0]==b[0]:
        return x1 < a[0] < x2 and max(min(a[1],b[1]),y1) < min(max(a[1],b[1]),y2)
    if a[1]==b[1]:
        return y1 < a[1] < y2 and max(min(a[0],b[0]),x1) < min(max(a[0],b[0]),x2)
    raise AssertionError('Only orthogonal connections expected')


for content,box,owner in texts:
    assert 10 <= box[0] and box[2] <= WIDTH-10 and 10 <= box[1] and box[3] <= HEIGHT-10, ('Text outside canvas',content,box)
    if owner:
        n=nodes[owner]
        assert n[0]+12 <= box[0] and box[2] <= n[2]-12 and n[1]+12 <= box[1] and box[3] <= n[3]-12, ('Text outside node',owner,content,box)
    else:
        assert all(not overlap(box,n,8) for n in nodes.values()), ('Label intersects node',content,box)
for i,(content,box,owner) in enumerate(texts):
    for other,other_box,_ in texts[i+1:]:
        assert not overlap(box,other_box,4), ('Text overlap',content,other)
x1,y1,x2,y2 = system_boundary
border = [(x1,y1),(x2,y1),(x2,y2),(x1,y2),(x1,y1)]
for a,b in zip(border,border[1:]):
    for content,box,_ in texts:
        assert not segment_hits_box(a,b,box,pad=-2), ('System boundary crosses text',content)
for points,source,target in connections:
    for a,b in zip(points,points[1:]):
        for name,box in nodes.items():
            if name not in (source,target):
                assert not segment_hits_box(a,b,box), ('Connection crosses node',source,target,name)
        for content,box,_ in texts:
            assert not segment_hits_box(a,b,box,pad=-2), ('Connection crosses text',source,target,content)

svg.append('</svg>')
stem='C2_монолит_HLT-06'
canvas.save(OUT/f'{stem}.png',dpi=(300,300),optimize=True)
(OUT/f'{stem}.svg').write_text('\n'.join(svg),encoding='utf-8')
canvas.resize((2016,1448),Image.Resampling.LANCZOS).save(OUT/'c2_monolith_preview.png',optimize=True)
print(OUT/f'{stem}.png')
print(OUT/f'{stem}.svg')
print(f'Checked: {len(nodes)} nodes, {len(connections)} connections, no text/node/connection overlaps.')
