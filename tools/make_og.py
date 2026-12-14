from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
F = "/workspace/fonts/"
navy = (27, 79, 138)
deep = (16, 52, 94)
soft = (206, 224, 244)
cream = (247, 250, 253)
amber = (180, 83, 9)
ink = (17, 24, 38)


def font(size, weight=700):
    return ImageFont.truetype(F + "NotoSansKR-%s.ttf" % weight, size)


img = Image.new("RGB", (W, H), navy)
d = ImageDraw.Draw(img)

for y in range(H):
    t = y / H
    r = int(27 + (16 - 27) * t)
    g = int(79 + (52 - 79) * t)
    b = int(138 + (94 - 138) * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))

d.text((82, 96), "1차로 정속주행부터 이중주차까지", font=font(32, 500), fill=soft)
d.text((78, 146), "운전·주차 논쟁", font=font(88, 700), fill=(255, 255, 255))
d.text((84, 284), "1차로 비우기 vs 규정속도면 그만", font=font(32, 500), fill=(226, 237, 249))
d.text((84, 330), "지퍼 합류 · 여성전용주차장 · 이중주차", font=font(32, 500), fill=(226, 237, 249))
d.text((84, 376), "조수석 잔소리 · 황색불 · 좁은 골목", font=font(32, 500), fill=(226, 237, 249))
d.text((84, 466), "질문 105개 · 찬반 투표 · 폰 하나로", font=font(38, 700), fill=(255, 255, 255))
d.text((84, 528), "driving-debate.pages.dev", font=font(28, 500), fill=(184, 208, 236))

# 오른쪽 카드
x0, y0, x1, y1 = 800, 84, 1140, 600
d.rounded_rectangle([x0 + 6, y0 + 10, x1 + 6, y1 + 10], radius=26, fill=(11, 38, 72))
d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=cream)

pad = 24
d.text((x0 + pad, y0 + 24), "오늘의 장면", font=font(21, 500), fill=(107, 114, 128))
d.text((x0 + pad, y0 + 54), "편도 3차로", font=font(34, 700), fill=ink)
d.text((x0 + pad, y0 + 96), "1차로 시속 100km", font=font(30, 500), fill=(75, 85, 99))

# 도로 그림
ry = y0 + 150
d.rounded_rectangle([x0 + pad, ry, x1 - pad, ry + 78], radius=10, fill=(216, 222, 231))
for i in range(4):
    d.rectangle([x0 + pad + 12 + i * 74, ry + 36, x0 + pad + 12 + i * 74 + 40, ry + 42], fill=(255, 255, 255))
# 자동차(1차로)
d.rounded_rectangle([x0 + pad + 6, ry + 8, x0 + pad + 62, ry + 30], radius=8, fill=navy)

py = ry + 104
d.rounded_rectangle([x0 + pad, py, x1 - pad, py + 52], radius=999, fill=navy)
d.text((x0 + pad + 18, py + 12), "A  비워야 한다", font=font(21, 700), fill=(255, 255, 255))
py2 = py + 62
d.rounded_rectangle([x0 + pad, py2, x1 - pad, py2 + 52], radius=999, fill=amber)
d.text((x0 + pad + 18, py2 + 12), "B  규정속도면 OK", font=font(21, 700), fill=(255, 255, 255))

rects = [ry + 130, py2 + 76]
d.text((x0 + pad, rects[1] - 4), "정답은 없습니다", font=font(19, 500), fill=(107, 114, 128))

img.save("/workspace/apps/driving-debate/og.png", "PNG", optimize=True)
print("saved", img.size)
