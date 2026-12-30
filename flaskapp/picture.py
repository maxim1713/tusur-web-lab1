"""Обработка картинки: сдвиг четырех частей и график цветов."""
import base64
from io import BytesIO

import numpy as np
from matplotlib.figure import Figure
from PIL import Image, ImageOps

# ошибки, которые возникают, если файл не является картинкой
ERRORS = (OSError, ValueError, SyntaxError, Image.DecompressionBombError)


def load(file):
    """Прочитать картинку из файла."""
    image = Image.open(file)
    # телефон хранит поворот снимка отдельно, здесь он применяется
    image = ImageOps.exif_transpose(image)
    # большая картинка уменьшается, чтобы страница открывалась быстро
    image.thumbnail((1000, 1000))
    if min(image.size) < 2:
        raise ValueError('картинку нельзя разделить на четыре части')
    # остаются три цвета: красный, зеленый и синий
    return image.convert('RGB')


def shift_parts(image):
    """Разделить картинку на 4 части и сдвинуть их по часовой стрелке."""
    # массив numpy: высота, ширина, три цвета
    data = np.array(image)
    # Размер одной части. Если высота или ширина нечетная,
    # последняя строка или столбец отбрасывается.
    h = data.shape[0] // 2
    w = data.shape[1] // 2

    left_top = data[:h, :w]
    right_top = data[:h, w:2 * w]
    left_bottom = data[h:2 * h, :w]
    right_bottom = data[h:2 * h, w:2 * w]

    new = np.zeros((2 * h, 2 * w, 3), dtype=np.uint8)
    new[:h, w:] = left_top          # левая верхняя - направо
    new[h:, w:] = right_top         # правая верхняя - вниз
    new[h:, :w] = right_bottom      # правая нижняя - налево
    new[:h, :w] = left_bottom       # левая нижняя - вверх
    return Image.fromarray(new)


def color_plot(image):
    """График: сколько точек картинки имеют каждую яркость цвета."""
    data = np.array(image)
    figure = Figure(figsize=(7, 3.6))
    axes = figure.subplots()
    colors = [('красный', 'red', '-'), ('зеленый', 'green', '--'),
              ('синий', 'blue', ':')]
    for i in range(3):
        name, color, line = colors[i]
        # количество точек для каждой яркости от 0 до 255
        counts = np.bincount(data[:, :, i].ravel(), minlength=256)
        axes.plot(counts, color=color, linestyle=line, label=name)
    axes.set_xlabel('Яркость цвета')
    axes.set_ylabel('Количество точек')
    axes.set_xlim(0, 255)
    axes.set_ylim(bottom=0)
    axes.legend()
    axes.grid(alpha=0.3)
    figure.tight_layout()
    file = BytesIO()
    figure.savefig(file, format='png', dpi=110)
    return encode(file)


def to_text(image):
    """Превратить картинку в строку для страницы."""
    file = BytesIO()
    image.save(file, 'PNG')
    return encode(file)


def encode(file):
    """Записать файл из памяти строкой base64.

    Такая строка вставляется прямо в страницу, поэтому картинки
    не сохраняются на сервере и не накапливаются там.
    """
    text = base64.b64encode(file.getvalue()).decode()
    return 'data:image/png;base64,' + text
