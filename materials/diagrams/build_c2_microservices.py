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
WIDTH, HEIGHT, SCALE = 3740, 2230, 2
REGULAR = '/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
canvas = Image.new('RGB', (WIDTH * SCALE, HEIGHT * SCALE), 'white')
draw = ImageDraw.Draw(canvas)
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
    '<title>C2: микросервисы, запись по ДМС, HLT-06</title>',
    '<desc>Основной сервис управляет заявкой. Сервисы клиник и страховых взаимодействуют с партнёрами. У каждого сервиса своя база; задания и результаты передаются через брокер, быстрые операции и доступ к документам — через API.</desc>',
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



text(60,45,'C2. Микросервисы',size=48,bold=True,align='left')
text(60,112,'HLT-06 · Запись по ДМС · Несколько клиник и страховых · Вариант 2',size=28,align='left')
system_boundary=(490,190,3110,1880)
rectangle(system_boundary,dashed=True)
text(530,220,'МЕДИЦИНСКОЕ ПРИЛОЖЕНИЕ — ГРАНИЦА СИСТЕМЫ',size=24,bold=True,align='left')

rectangle((40,690,300,850),'patient')
text(170,725,'Пациент',size=34,bold=True,owner='patient')
text(170,790,'Пользователь',size=24,owner='patient')
rectangle((40,960,300,1140),'support')
text(170,990,'Поддержка\nприложения',size=30,bold=True,owner='support')
text(170,1085,'Сотрудник',size=24,owner='support')
rectangle((40,260,310,460),'notifications')
text(175,285,'Сервис\nуведомлений',size=29,bold=True,owner='notifications')
text(175,378,'Внешняя система\nSMS / push пациенту',size=23,owner='notifications')

rectangle((520,650,900,1140),'ui')
text(710,680,'КЛИЕНТСКИЙ КОНТЕЙНЕР',size=21,owner='ui')
text(710,729,'Веб-интерфейс',size=33,bold=True,owner='ui')
text(710,800,'Для пациента',size=26,bold=True,owner='ui')
text(710,843,'Выбор приёма, документы,\nсогласия и ход заявки',size=25,owner='ui')
line([(550,937),(870,937)],width=1.4)
text(710,965,'Для поддержки',size=26,bold=True,owner='ui')
text(710,1010,'Этапы заявки и ошибки;\nдоступ по правам',size=25,owner='ui')

rectangle((1200,590,1750,1250),'main')
text(1475,620,'СЕРВИС · API',size=23,owner='main')
text(1475,672,'Основной сервис',size=37,bold=True,owner='main')
text(1475,733,'Управляет всей заявкой',size=27,owner='main')
line([(1230,790),(1720,790)],width=1.4)
for y,s in [(827,'Действия пациента и поддержки'),(884,'Права, согласия и документы'),(941,'Состояния записи и оплаты'),(998,'Порядок обработки заявки'),(1055,'Уведомления и журнал')]:
    text(1230,y,'• '+s,size=27,align='left',owner='main')
line([(1230,1120),(1720,1120)],width=1.4)
text(1475,1154,'Владелец заявки\nи хранилища документов',size=27,owner='main')

rectangle((2010,760,2320,1160),'broker')
text(2165,791,'БРОКЕР СООБЩЕНИЙ',size=21,owner='broker')
text(2165,845,'Очереди',size=35,bold=True,owner='broker')
text(2165,907,'Задания партнёрам\nи результаты',size=27,owner='broker')
line([(2040,1000),(2290,1000)],width=1.4)
text(2165,1038,'Хранит сообщения\nдо обработки',size=25,owner='broker')

rectangle((2610,400,3070,770),'clinic_service')
text(2840,428,'СЕРВИС · API',size=23,owner='clinic_service')
text(2840,481,'Сервис клиник',size=34,bold=True,owner='clinic_service')
text(2840,550,'Расписание, резерв и запись\nПеренос и отмена\nФорматы каждой клиники\nПовторы и журнал',size=27,owner='clinic_service')
rectangle((2610,1190,3070,1560),'insurer_service')
text(2840,1218,'СЕРВИС · API',size=23,owner='insurer_service')
text(2840,1271,'Сервис страховых',size=33,bold=True,owner='insurer_service')
text(2840,1340,'Проверка полиса и покрытия\nСогласование и документы\nФорматы каждой страховой\nПовторы и журнал',size=27,owner='insurer_service')

rectangle((1200,1510,1750,1740),'main_db')
text(1475,1540,'БД основного сервиса',size=30,bold=True,owner='main_db')
text(1475,1595,'Заявки, права, согласия;\nсостояния записи и оплаты;\nжурнал и исходящие задания',size=27,owner='main_db')
rectangle((520,1510,1000,1740),'files')
text(760,1540,'Хранилище документов',size=29,bold=True,owner='files')
text(760,1595,'Медицинские документы\nи гарантийные письма.\nДоступ через основной сервис.',size=25,owner='files')
rectangle((2610,890,3070,1060),'clinic_db')
text(2840,914,'БД сервиса клиник',size=29,bold=True,owner='clinic_db')
text(2840,961,'Записи у партнёров, задания,\nрезультаты, ключи операций\nи журнал',size=25,owner='clinic_db')
rectangle((2610,1680,3070,1850),'insurer_db')
text(2840,1704,'БД сервиса страховых',size=28,bold=True,owner='insurer_db')
text(2840,1751,'Запросы к страховым, решения,\nключи операций, ссылки\nна документы и журнал',size=25,owner='insurer_db')

rectangle((3410,430,3700,720),'clinics')
text(3555,462,'Системы\nклиник',size=34,bold=True,owner='clinics')
text(3555,570,'Внешние системы\nРасписание,\nрезервы и записи',size=26,owner='clinics')
rectangle((3410,1220,3700,1510),'insurers')
text(3555,1252,'Системы\nстраховых',size=33,bold=True,owner='insurers')
text(3555,1360,'Внешние системы\nПолисы, решения,\nгарантийные письма',size=25,owner='insurers')

arrow([(300,785),(520,785)],'patient','ui',both=True)
text(410,700,'Ручной ввод /\nпросмотр',size=23)
arrow([(300,1050),(520,1050)],'support','ui',both=True)
text(410,965,'Ручной ввод /\nпросмотр',size=23)
arrow([(900,910),(1200,910)],'ui','main',both=True)
text(1050,778,'HTTPS · синхронно\nДействия, документы /\nсостояние заявки',size=24)

arrow([(1750,930),(2010,930)],'main','broker',both=True)
text(1880,788,'AMQP · асинхронно\nЗадания →\n← Результаты',size=24)
arrow([(2320,820),(2460,820),(2460,650),(2610,650)],'broker','clinic_service',both=True)
text(2450,456,'AMQP\nасинхронно\nЗадания →\n← Результаты',size=25)
arrow([(2320,1080),(2440,1080),(2440,1300),(2610,1300)],'broker','insurer_service',both=True)
text(2300,1195,'AMQP · асинхронно\nЗадания →\n← Результаты',size=24)

# Direct APIs cover fast reads and current access checks before document transfer.
arrow([(1500,590),(1500,340),(2840,340),(2840,400)],'main','clinic_service',both=True)
text(2200,219,'HTTPS · синхронно\nОсновной → клиники: расписание\nКлиники → основной: права и документы',size=27)
arrow([(2610,1420),(2530,1420),(2530,1350),(1730,1350),(1730,1250)],'insurer_service','main',both=True)
text(2150,1392,'HTTPS · синхронно\nСтраховые → основной:\nправа, документы / результат',size=27)

arrow([(1420,1250),(1420,1510)],'main','main_db',both=True)
text(1565,1392,'SQL\nсинхронно',size=26)
arrow([(1270,1250),(1270,1400),(760,1400),(760,1510)],'main','files',both=True)
text(1010,1292,'HTTPS · синхронно\nФайлы / результат',size=25)
arrow([(2840,770),(2840,890)],'clinic_service','clinic_db',both=True)
text(2990,802,'SQL\nсинхронно',size=24)
arrow([(2840,1560),(2840,1680)],'insurer_service','insurer_db',both=True)
text(2990,1592,'SQL\nсинхронно',size=24)

arrow([(3070,580),(3410,580)],'clinic_service','clinics',both=True)
text(3260,442,'HTTPS · синхронно\nРасписание, резерв,\nзапись / результат',size=25)
arrow([(3070,1290),(3410,1290)],'insurer_service','insurers',both=True)
text(3260,1145,'HTTPS · синхронно\nПолис, документы /\nподтверждение\nполучения запроса',size=25)
arrow([(3410,1460),(3070,1460)],'insurers','insurer_service')
text(3260,1505,'HTTPS · асинхронно\nРешение и письмо\n(callback)',size=25)
arrow([(1200,620),(1080,620),(1080,410),(310,410)],'main','notifications',both=True)
text(700,463,'HTTPS · синхронно\nСообщение / приём на отправку\nДоставка пациенту — позже',size=26)

line([(60,1940),(3680,1940)],width=1.4)
text(530,1785,'Сервисы обновляются и масштабируются независимо. Каждый проверяет вызывающего и права.',size=26,align='left')
text(530,1828,'Перед передачей документов проверяем актуальное согласие. При сбое уведомлений статус доступен в приложении.',size=26,align='left')
text(60,1973,'ПРАВИЛА РАБОТЫ И СБОЕВ',size=28,bold=True,align='left')
text(60,2025,'У каждого сервиса своя БД. Задания и результаты сохраняем вместе с изменением данных; при сбое связи отправляем после восстановления.',size=28,align='left')
text(60,2074,'Повторы распознаём по ключу операции. Неясный результат уточняем у партнёра; если не удалось — передаём сотруднику без повторной записи.',size=28,align='left')
text(60,2123,'Основной сервис сверяет запись, срок резерва и решение страховой. При задержке показывает ожидание; платный приём — только по выбору пациента.',size=28,align='left')
text(60,2172,'Допущение: у партнёров есть API; без callback запрашиваем решение сами. Через брокер передаём задания и ID; файлы — через API с проверкой доступа.',size=27,align='left')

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
stem='C2_микросервисы_HLT-06'
canvas.save(OUT/f'{stem}.png',dpi=(300,300),optimize=True)
(OUT/f'{stem}.svg').write_text('\n'.join(svg),encoding='utf-8')
canvas.resize((2244,1338),Image.Resampling.LANCZOS).save(OUT/'c2_microservices_preview.png',optimize=True)
print(OUT/f'{stem}.png')
print(OUT/f'{stem}.svg')
print(f'Checked: {len(nodes)} nodes, {len(connections)} connections, no text/node/connection overlaps.')
