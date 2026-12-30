"""Простая капча: пять цифр на рисунке с помехами."""
import random
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 200, 70


def create():
    """Нарисовать капчу. Возвращает цифры и файл PNG в памяти."""
    digits = ''.join(random.choice('0123456789') for i in range(5))
    image = Image.new('RGB', (WIDTH, HEIGHT), 'white')
    font = ImageFont.load_default(40)
    for i in range(5):
        # каждая цифра рисуется отдельно и немного поворачивается
        part = Image.new('L', (44, 56), 0)
        ImageDraw.Draw(part).text((10, 2), digits[i], font=font, fill=255)
        part = part.rotate(random.randint(-25, 25))
        image.paste((40, 40, 120), (2 + i * 38, random.randint(2, 12)), part)

    # помехи: линии и точки в случайных местах
    draw = ImageDraw.Draw(image)
    for i in range(5):
        draw.line((0, random.randint(0, HEIGHT),
                   WIDTH, random.randint(0, HEIGHT)), fill=(120, 120, 180))
    for i in range(400):
        draw.point((random.randint(0, WIDTH), random.randint(0, HEIGHT)),
                   fill=(90, 90, 150))

    file = BytesIO()
    image.save(file, 'PNG')
    file.seek(0)
    return digits, file
