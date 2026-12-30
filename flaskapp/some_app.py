"""
Лабораторная работа № 1, вариант 14.

Веб-приложение делит картинку на четыре части, сдвигает их по часовой
стрелке и строит график распределения цветов исходной картинки.
"""
import hashlib
import os
import re
from datetime import date

from dotenv import load_dotenv
from flask import Flask, make_response, render_template, send_file, session
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired

import captcha
import picture

# Секретный ключ хранится не в программе, а в переменной окружения.
# На своем компьютере она читается из файла .env.
load_dotenv()
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    raise RuntimeError('Не задана переменная окружения SECRET_KEY. '
                       'Укажите ее в файле .env или в настройках сервера.')

# токен, по которому проверяется размещенное приложение
VERIFY_TOKEN = 'TUSUR-LEDIN-20261229-F744F2E9'

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
# файлы больше 10 Мбайт сервер не принимает
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024


class PictureForm(FlaskForm):
    """Форма: файл с картинкой, цифры капчи и кнопка."""
    upload = FileField('Картинка (jpg или png)', validators=[
        FileRequired('Выберите файл'),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Подходят только jpg и png')])
    answer = StringField('Цифры с рисунка', validators=[
        DataRequired('Введите цифры')])
    submit = SubmitField('Сдвинуть части')


def captcha_hash(digits):
    """Хеш цифр капчи вместе с секретным ключом."""
    text = app.config['SECRET_KEY'] + digits
    return hashlib.sha256(text.encode()).hexdigest()


@app.route('/captcha.png')
def captcha_image():
    """Нарисовать новую капчу и запомнить ответ."""
    digits, file = captcha.create()
    # Данные сессии хранятся в браузере, и их можно прочитать.
    # Поэтому туда записываются не сами цифры, а их хеш.
    session['captcha'] = captcha_hash(digits)
    response = send_file(file, mimetype='image/png')
    # браузер не должен показывать старую капчу
    response.headers['Cache-Control'] = 'no-store'
    return response


@app.route('/', methods=['GET', 'POST'])
def index():
    """Главная страница: форма и результат обработки."""
    form = PictureForm()
    result = None
    # условие выполнено, если нажата кнопка и все поля заполнены верно
    if form.validate_on_submit():
        # ответ удаляется из сессии, второй раз его использовать нельзя
        right = session.pop('captcha', None)
        if captcha_hash(form.answer.data.strip()) != right:
            form.answer.errors.append('Цифры введены неверно')
        else:
            try:
                source = picture.load(form.upload.data)
                result = {
                    'source': picture.to_text(source),
                    'shifted': picture.to_text(picture.shift_parts(source)),
                    'plot': picture.color_plot(source)}
            except picture.ERRORS:
                form.upload.errors.append('Не удалось прочитать картинку')
    # на странице будет новая капча, поэтому старые цифры стираются
    form.answer.data = ''
    return render_template('index.html', form=form, result=result)


def normalize_html(html):
    """Привести HTML к одному виду, чтобы хеш не зависел от отступов."""
    # пробелы по краям строк и пустые строки убираются
    lines = [line.strip() for line in html.split('\n')]
    lines = [line for line in lines if line]
    # несколько пробелов подряд заменяются одним
    lines = [re.sub(r'\s+', ' ', line) for line in lines]
    return '\n'.join(lines)


@app.route('/verify')
def verify():
    """Страница с токеном и датой, ее хеш передается в заголовке."""
    html = render_template('verify.html', token=VERIFY_TOKEN,
                           date=date.today().isoformat())
    text = normalize_html(html)
    response = make_response(html)
    response.headers['X-Verify-Hash'] = hashlib.sha256(
        text.encode('utf-8')).hexdigest()
    return response


@app.errorhandler(413)
def too_large(error):
    """Сообщение о слишком большом файле."""
    return render_template('error.html', text='Файл больше 10 Мбайт'), 413


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
