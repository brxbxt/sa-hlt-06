from pathlib import Path
from math import hypot

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parent
SCALE = 2
WIDTH, HEIGHT = 2000, 1230
image = Image.new('RGB', (WIDTH * SCALE, HEIGHT * SCALE), 'white')
draw = ImageDraw.Draw(image)
REGULAR = '/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
node_boxes = []
label_boxes = []


def xy(point):
    return tuple(round(v * SCALE) for v in point)


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REGULAR, round(size * SCALE))


def text(cx, top, lines, size=28, bold=False, spacing=1.25, record=False):
    lines = lines.split('\n')
    f = font(size, bold)
    line_height = size * spacing
    widest = 0
    bottom = top
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=f)
        line_width = (bbox[2] - bbox[0]) / SCALE
        line_height_ink = (bbox[3] - bbox[1]) / SCALE
        y = top + i * line_height
        draw.text(
            (round((cx - line_width / 2) * SCALE) - bbox[0],
             round(y * SCALE) - bbox[1]),
            line, font=f, fill='black',
        )
        widest = max(widest, line_width)
        bottom = max(bottom, y + line_height_ink)
    box = (cx - widest / 2, top, cx + widest / 2, bottom)
    if record:
        label_boxes.append(box)
    return box


def node(box, title, subtitle=None, title_size=35):
    node_boxes.append(box)
    draw.rectangle(xy(box), outline='black', width=round(2.1 * SCALE))
    left, top, right, bottom = box
    cx = (left + right) / 2
    title_lines = title.count('\n') + 1
    title_height = title_size * 1.25 * title_lines
    subtitle_height = 0 if subtitle is None else 25 + 29 * 1.25 * (subtitle.count('\n') + 1)
    content_top = (top + bottom - title_height - subtitle_height) / 2 + 4
    title_box = text(cx, content_top, title, size=title_size, bold=True)
    assert left + 15 <= title_box[0] and title_box[2] <= right - 15
    if subtitle:
        sub_box = text(cx, content_top + title_height + 15, subtitle, size=29)
        assert left + 15 <= sub_box[0] and sub_box[2] <= right - 15


def arrow(points):
    draw.line([xy(p) for p in points], fill='black', width=round(2.1 * SCALE))
    a, b = points[-2:]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    head_length, half_width = 12, 5.5
    base = (b[0] - ux * head_length, b[1] - uy * head_length)
    polygon = [
        b,
        (base[0] - uy * half_width, base[1] + ux * half_width),
        (base[0] + uy * half_width, base[1] - ux * half_width),
    ]
    draw.polygon([xy(p) for p in polygon], fill='black')


text(1000, 58, 'Контекстная схема', size=44, bold=True)
text(1000, 122, 'Запись к врачу через страховую — HLT-06', size=28)

node((100, 330, 470, 530), 'Пациент', title_size=39)
node((100, 760, 470, 950), 'Поддержка\nприложения', title_size=35)
node((820, 300, 1180, 980), 'Медицинское\nприложение', 'Запись по ДМС', title_size=37)
node((1530, 260, 1900, 490), 'Система клиники', 'Расписание и записи', title_size=33)
node((1530, 560, 1900, 790), 'Система страховой', 'Полисы и согласование\nоплаты', title_size=32)
node((1530, 870, 1900, 1020), 'Сервис\nуведомлений', title_size=34)

# Patient: documents and consent in, application progress out.
arrow([(470, 385), (820, 385)])
text(645, 316, 'Заявка, документы,\nсогласия', record=True)
arrow([(820, 475), (470, 475)])
text(645, 493, 'Состояние заявки,\nусловия оплаты', record=True)

# Support receives only information needed for technical assistance.
arrow([(470, 815), (820, 815)])
text(645, 746, 'Запрос сведений\nпо заявке', record=True)
arrow([(820, 905), (470, 905)])
text(645, 924, 'Ход заявки,\nтехнические ошибки', record=True)

# Existing clinic system continues to own the timetable and appointments.
arrow([(1180, 335), (1530, 335)])
text(1355, 264, 'Запись и её изменения;\nрешение страховой', size=26, record=True)
arrow([(1530, 435), (1180, 435)])
text(1355, 452, 'Свободное время;\nподтверждение записи', size=26, record=True)

# The insurer checks coverage and supplies the payment approval.
arrow([(1180, 620), (1530, 620)])
text(1355, 520, 'Проверка полиса\nи покрытия;\nдокументы', size=26, record=True)
arrow([(1530, 720), (1180, 720)])
text(1355, 740, 'Решение и\nгарантийное письмо', size=27, record=True)

# Notifications are delivered by an external service.
arrow([(1180, 915), (1530, 915)])
text(1355, 845, 'Сообщение\nдля пациента', record=True)
arrow([(1715, 1020), (1715, 1140), (45, 1140), (45, 430), (100, 430)])
text(1000, 1092, 'Уведомление пациенту', size=28, record=True)


def intersects(a, b, gap=0):
    return a[0] < b[2] + gap and a[2] > b[0] - gap and a[1] < b[3] + gap and a[3] > b[1] - gap


for label in label_boxes:
    assert all(not intersects(label, box, gap=8) for box in node_boxes), ('Label overlaps a block', label)
for i, label in enumerate(label_boxes):
    assert all(not intersects(label, other, gap=5) for other in label_boxes[i + 1:]), ('Labels overlap', label)

final_path = OUT / 'контекстная_схема_HLT-06.png'
image.save(final_path, dpi=(300, 300), optimize=True)
preview = image.resize((1600, 984), Image.Resampling.LANCZOS)
preview.save(OUT / 'context_preview.png', optimize=True)
print(final_path)
print('Verified: 6 blocks; 10 directed connections; black and white; no label overlaps.')
