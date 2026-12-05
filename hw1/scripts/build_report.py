#!/usr/bin/env python3
"""Build the self-contained PDF report, including SQL text and CSV attachments."""
import csv
import html
import io
import json
from pathlib import Path

from PIL import Image as PILImage
from pypdf import PdfReader, PdfWriter
from reportlab.graphics.shapes import Drawing, Rect, Line, String
from reportlab.graphics import renderSVG
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, PageBreak, Preformatted, Image, KeepTogether)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Скакалин Андрей Александрович_HW_01.pdf'
FONTDIR = Path('/System/Library/Fonts/Supplemental')
pdfmetrics.registerFont(TTFont('Body', str(FONTDIR / 'Arial.ttf')))
pdfmetrics.registerFont(TTFont('BodyBold', str(FONTDIR / 'Arial Bold.ttf')))
pdfmetrics.registerFont(TTFont('Mono', '/System/Library/Fonts/Menlo.ttc', subfontIndex=0))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold')

WIDTH = A4[0] - 88
styles = {
    'title': ParagraphStyle('Title', fontName='BodyBold', fontSize=27, leading=33,
                            textColor=colors.black, spaceAfter=23),
    'h1': ParagraphStyle('Heading1', fontName='BodyBold', fontSize=19, leading=24,
                         spaceAfter=15, keepWithNext=True),
    'h2': ParagraphStyle('Heading2', fontName='BodyBold', fontSize=12, leading=17,
                         spaceBefore=13, spaceAfter=7, keepWithNext=True),
    'body': ParagraphStyle('Body', fontName='Body', fontSize=10.2, leading=15,
                           spaceAfter=9),
    'small': ParagraphStyle('Small', fontName='Body', fontSize=8.6, leading=12,
                            textColor=colors.HexColor('#475569'), spaceAfter=8),
    'cell': ParagraphStyle('Cell', fontName='Body', fontSize=8.5, leading=12),
    'cellhead': ParagraphStyle('CellHead', fontName='BodyBold', fontSize=8.5,
                               leading=12, textColor=colors.white),
    'code': ParagraphStyle('Code', fontName='Mono', fontSize=7.3, leading=9.6,
                           spaceAfter=8),
    'appendix': ParagraphStyle('AppendixCode', fontName='Mono', fontSize=7.3,
                               leading=9.0, spaceAfter=8),
}


def para(text, style='body'):
    return Paragraph(text, styles[style])


def table(headers, rows, widths):
    data = [[para(html.escape(str(c)), 'cellhead') for c in headers]]
    data += [[para(html.escape(str(c)), 'cell') for c in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#263b53')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f4f6f8')]),
        ('GRID', (0, 0), (-1, -1), .45, colors.HexColor('#d9d9d9')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    return t


def diagram():
    d = Drawing(WIDTH, 495)
    ink = colors.HexColor('#263b53')
    def box(x, y, w, h, title, fields):
        d.add(Rect(x, y, w, h, strokeColor=colors.HexColor('#aab5c0'),
                   fillColor=colors.white, strokeWidth=.7))
        d.add(Rect(x, y+h-25, w, 25, strokeColor=None, fillColor=ink))
        d.add(String(x+9, y+h-17, title, fontName='BodyBold', fontSize=10,
                     fillColor=colors.white))
        for i, field in enumerate(fields):
            d.add(String(x+8, y+h-40-i*12, field, fontName='Mono', fontSize=6.9))
    box(0, 240, 230, 245, 'customers', [
        'PK customer_id bigint', 'first_name text', 'last_name text', 'gender text',
        'dob date', 'job_title text', 'job_industry_category text', 'wealth_segment text',
        'deceased_indicator boolean', 'owns_car boolean', 'address text',
        'postcode text', 'state text', 'country text', 'property_valuation numeric(7,2)'])
    box(280, 350, 227, 135, 'orders', [
        'PK order_id bigint', 'FK customer_id bigint', 'order_date timestamp',
        'online_order boolean', 'order_status text'])
    box(0, 25, 230, 170, 'products', [
        'PK product_id bigint', 'brand text', 'product_line text', 'product_class text',
        'product_size text', 'list_price numeric(12,2)', 'standard_cost numeric(12,2)'])
    box(280, 25, 227, 170, 'order_items', [
        'PK order_item_id bigint', 'FK order_id bigint', 'FK product_id bigint',
        'quantity integer', 'item_list_price_at_sale numeric(12,2)',
        'item_standard_cost_at_sale', '    numeric(12,2)'])
    for coords in [(230,445,255,445),(255,445,255,433),(255,433,280,433),
                   (390,350,390,195),(230,145,280,145)]:
        d.add(Line(*coords, strokeColor=ink, strokeWidth=1))
    for x,y,text in [(237,455,'1'),(258,420,'0..N'),(397,334,'1'),
                     (397,205,'0..N'),(237,156,'1'),(249,132,'0..N')]:
        d.add(String(x,y,text,fontName='Body',fontSize=8,fillColor=ink))
    renderSVG.drawToFile(d, str(ROOT / 'schema.svg'))
    return d


def code(text):
    return Preformatted(text.rstrip(), styles['code'])


class ReportDoc(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == 'Heading1':
            text = flowable.getPlainText()
            key = f'h{self.page}_{text[:20]}'
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, 0, False)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Body', 8)
    canvas.setFillColor(colors.HexColor('#64748b'))
    canvas.drawString(44, 25, 'Скакалин Андрей Александрович · HW 01')
    canvas.drawRightString(A4[0]-44, 25, str(doc.page))
    canvas.restoreState()


def main():
    profile = json.loads((ROOT/'results/source_profile.json').read_text())
    verification = json.loads((ROOT/'results/verification.json').read_text())
    queries = json.loads((ROOT/'results/queries.json').read_text())
    story = []
    add = story.append
    add(para('База данных<br/>интернет магазина', 'title'))
    add(para('Домашняя работа 01', 'h2'))
    add(para('Скакалин Андрей Александрович<br/>22 ноября 2026 года'))
    add(Spacer(1, 15))
    add(para('По четырем CSV спроектирована и создана база PostgreSQL 16.13. '
             'Загружено 80 300 записей, назначены четыре первичных и три внешних ключа. '
             'Все 11 аналитических запросов выполнены и независимо сверены с исходными данными. '
             'Дубли ключей, пропуски и нарушения ссылочной целостности не обнаружены.'))
    add(table(['Показатель', 'Результат'], [
        ['Клиенты / продукты', '5 000 / 300'], ['Заказы / позиции', '25 000 / 50 000'],
        ['Период заказов', '01.01.2017–30.08.2026'],
        ['Общая стоимость позиций по всем статусам', '249 972 276,46'],
        ['Клиенты без заказов', '38'], ['Независимая проверка запросов', '11 из 11 совпали'],
    ], [290, WIDTH-290]))
    add(Spacer(1, 15))
    add(para('Состав отчета', 'h2'))
    add(para('Структура и связи; обоснование 1НФ–3НФ; проверка данных и ключей; '
             '11 SQL-запросов с результатами и скриншотами; рефлексия; '
             'полные SQL создания, загрузки и контроля в приложении.'))
    add(para('В PDF также вложены полные результаты q01.csv–q11.csv, SQL-файлы, '
             'схема DBML и протоколы проверок. Их можно извлечь через панель вложений PDF. '
             'Те же файлы находятся в репозитории.', 'small'))
    add(para('Репозиторий Public<br/>https://github.com/ProstatusMaximus/<br/>'
             'Data_storage_and_processing_systems/tree/main/hw1', 'small'))

    add(PageBreak())
    add(para('Структура базы данных', 'h1'))
    add(para('Основная схема hw01 содержит четыре таблицы из условия. '
             'Вспомогательная схема hw01_raw сохраняет исходный текст CSV и порядок строк. '
             'В диаграмме PK обозначает первичный, FK — внешний ключ.'))
    add(diagram())
    add(para('Связи один ко многим: клиент → заказы, заказ → позиции, продукт → позиции. '
             'Каждый заказ связан ровно с одним клиентом, каждая позиция — с одним заказом '
             'и одним продуктом благодаря NOT NULL и FK. Отсутствие позиций у заказа '
             'само по себе ограничениями схемы не запрещается.'))
    add(para('Редактируемые исходники диаграммы: schema.svg и schema.dbml. '
             'DBML можно импортировать в dbdiagram.io.', 'small'))

    add(PageBreak())
    add(para('Типы данных и правила', 'h1'))
    add(table(['Атрибуты', 'Тип и обоснование'], [
        ['Все ID', 'bigint: исходные идентификаторы сохраняются без перенумерации.'],
        ['Цены и себестоимость', 'numeric(12,2): точная десятичная арифметика денежных сумм.'],
        ['property_valuation', 'numeric(7,2): в CSV встречаются дробные оценки.'],
        ['quantity', 'integer и CHECK(quantity > 0).'],
        ['DOB', 'date; имя dob хранится без кавычек по правилам PostgreSQL.'],
        ['order_date', 'timestamp without time zone: CSV не содержит часового пояса.'],
        ['online_order, owns_car, deceased_indicator', 'boolean: исходные true/false преобразуются явно.'],
        ['postcode', 'text: индекс не используется в арифметике; сохраняются ведущие нули.'],
        ['Имена, категории, адрес', 'text: атомарные строки без произвольного ограничения длины.'],
    ], [170, WIDTH-170]))
    add(para('Исторические цены', 'h2'))
    add(para('list_price и standard_cost описывают текущий каталог. '
             'item_list_price_at_sale и item_standard_cost_at_sale — снимок условий '
             'конкретной продажи. Эти поля не заменяются каталожными значениями: '
             'изменение каталога не должно менять историю заказов.'))
    add(para('Ограничения и индексы', 'h2'))
    add(para('Первичные ключи проверяют уникальность и запрещают NULL. '
             'Три FK проверяют существование связанных записей. Цены, себестоимость '
             'и оценка имущества ограничены неотрицательными значениями. '
             'Дополнительные индексы созданы по customer_id с датой заказа и по FK позиций. '
             'Удаление связанных сущностей использует стандартное поведение NO ACTION.'))
    add(para('UNIQUE(order_id, product_id) не задан: один продукт может быть представлен '
             'несколькими позициями, например с разной ценой. Отсутствие таких повторов '
             'в текущем CSV не означает запрета в предметной области.'))

    add(PageBreak())
    add(para('Нормализация до третьей формы', 'h1'))
    add(para('Исходные CSV уже разделены по сущностям. Проверка нормализации '
             'выполнена по явно заданным функциональным зависимостям: ID каждой '
             'сущности определяет все ее остальные атрибуты. Повторение одинаковых '
             'названий брендов или профессий само по себе не нарушает нормальные формы.'))
    add(para('Первая нормальная форма', 'h2'))
    add(para('Каждая ячейка содержит одно значение своего домена. Нет списков товаров '
             'внутри заказа и колонок product_1, product_2: повторяющаяся группа вынесена '
             'в order_items. Заказ представлен заголовком и отдельными строками позиций. '
             'Если начинать с единой выгрузки интернет-магазина, именно это разделение '
             'устраняет повторяющиеся группы. Во всех четырех CSV выполняется 1НФ.'))
    add(para('Вторая нормальная форма', 'h2'))
    add(para('У каждой таблицы выбран простой ключ из одного ID, поэтому частичной '
             'зависимости от части этого ключа нет. В общей таблице продаж сведения '
             'о клиенте и каталожном продукте повторялись бы в каждой позиции. '
             'Здесь они хранятся в customers и products, заголовок заказа — в orders. '
             'Все четыре отношения удовлетворяют 2НФ относительно выбранных ключей.'))
    add(para('Третья нормальная форма', 'h2'))
    add(para('В принятой модели не заданы зависимости одного неключевого атрибута '
             'от другого. Например, профессия не определяет отрасль, а цена продажи '
             'не определяется одним product_id. Сведения о клиенте не копируются в '
             'orders, сведения о бренде не копируются в order_items. Таким образом, '
             'при заявленных зависимостях дополнительная декомпозиция не требуется.'))
    add(table(['Таблица', 'Функциональная зависимость', 'Итог'], [
        ['customers', 'customer_id → остальные атрибуты клиента', '3НФ'],
        ['products', 'product_id → свойства и цены каталога', '3НФ'],
        ['orders', 'order_id → customer_id, дата, канал, статус', '3НФ'],
        ['order_items', 'order_item_id → заказ, товар, количество, цены продажи', '3НФ'],
    ], [85, WIDTH-133, 48]))

    add(PageBreak())
    add(para('Проверка транзитивных зависимостей', 'h1'))
    add(para('Нормальная форма определяется правилами предметной области, '
             'а не только совпадениями в одной выборке. Поэтому зависимости, '
             'не указанные в условии, проверены отдельно и не введены автоматически.'))
    add(para('География', 'h2'))
    add(para('Зависимость postcode → state опровергается данными: 12 индексов '
             'встречаются в двух штатах. Например, индекс 2601 не позволяет '
             'однозначно восстановить state. Поэтому справочник с PK(postcode) '
             'привел бы к потере информации.'))
    add(para('Все записи имеют country = Australia. Это свойство выгрузки '
             'не доказывает глобальную зависимость state → country: коды регионов '
             'не объявлены уникальными между странами. В принятой международной '
             'модели state и country остаются атрибутами адреса клиента.'))
    add(para('Если преподаватель фиксирует другую бизнес-модель, в которой state '
             'глобально однозначно определяет country, появляется транзитивная '
             'зависимость customer_id → state → country. Тогда customers соответствует '
             '2НФ, а для 3НФ нужна декомпозиция:'))
    add(code('regions(state PRIMARY KEY, country)\n'
             'customers(customer_id PRIMARY KEY, ..., state REFERENCES regions)'))
    add(para('При такой декомпозиции country удаляется из customers и восстанавливается '
             'соединением по state. Таблица regions хранит каждую пару один раз, '
             'соединение не порождает лишних строк благодаря уникальности state. '
             'Этот вариант предложен условно и не применялся к рабочей базе, '
             'поскольку исходное условие указанную зависимость не устанавливает.'))
    add(para('Профессии и товары', 'h2'))
    add(para('Все 27 значений job_title встречаются более чем в одной отрасли, '
             'поэтому зависимость job_title → job_industry_category отсутствует. '
             'Справочники брендов, линеек, полов и статусов могут быть полезны '
             'для управления допустимыми значениями, но для достижения 3НФ '
             'при текущем наборе зависимостей не обязательны.'))

    add(PageBreak())
    add(para('Проверка и загрузка данных', 'h1'))
    add(para('CSV импортированы без изменения исходников в текстовые staging-таблицы. '
             'source_row — технический номер порядка загрузки. Затем выполнены '
             'проверка ключей, дедубликация, приведение типов и перенос в hw01. '
             'Ограничения PK/FK назначены после очистки в той же транзакции.'))
    add(table(['Таблица', 'Строк CSV', 'Уникальных ID', 'Пустых ячеек'], [
        [r['table'], f"{r['rows']:,}".replace(',', ' '),
         f"{r['unique_keys']:,}".replace(',', ' '), r['null_cells']] for r in profile
    ], [125, 115, 135, WIDTH-375]))
    add(Spacer(1, 12))
    add(para('Итоговый отчет по ключам', 'h2'))
    add(table(['Таблица', 'PK и исходящие FK', 'Дубли', 'Дедубликация', 'Строк после'], [
        ['customers', 'PK customer_id; FK нет', '0', 'DISTINCT ON по ID, первая source_row; удалено 0', '5 000'],
        ['products', 'PK product_id; FK нет', '0', 'DISTINCT ON по ID, первая source_row; удалено 0', '300'],
        ['orders', 'PK order_id; FK customer_id', '0', 'DISTINCT ON по ID, первая source_row; удалено 0', '25 000'],
        ['order_items', 'PK order_item_id; FK order_id, product_id', '0', 'DISTINCT ON по ID, первая source_row; удалено 0', '50 000'],
    ], [72, 120, 40, WIDTH-292, 60]))
    add(Spacer(1, 10))
    add(para('Поскольку дублей нет, фактическое число удаленных строк равно нулю. '
             'Алгоритм очистки предусмотрен для воспроизводимости: одинаковые копии '
             'сохраняют первую строку, а конфликтующие записи с одним ID и разными '
             'атрибутами останавливают загрузку. Исходные данные staging сохраняются.'))
    add(para('ID сравниваются после приведения к bigint. Приведение дат, чисел и '
             'булевых значений выполняет PostgreSQL; некорректное значение вызывает '
             'ошибку и откат транзакции, а не молчаливое исключение строки.'))

    add(PageBreak())
    add(para('Контроль качества результата', 'h1'))
    add(para('Каталог PostgreSQL подтверждает четыре ограничения PRIMARY KEY и '
             'три FOREIGN KEY. Все три проверки осиротевших ссылок вернули 0. '
             'Количество строк до и после загрузки совпало по каждой таблице.'))
    add(para('Дополнительная проверка ограничений', 'h2'))
    add(para('В транзакции проверены попытки вставки дубля в каждую таблицу, '
             'подстановки несуществующего ID в каждый FK и установки quantity = 0. '
             'Все восемь попыток отклонены ожидаемыми ограничениями. '
             'Транзакция завершена ROLLBACK; данные не изменились.'))
    add(code((ROOT/'results/constraint_tests.txt').read_text().replace(
        'psql:sql/06_constraint_tests.sql:34: NOTICE:  ', '')))
    add(para('Независимая сверка аналитики', 'h2'))
    add(para('Скрипт check_results.py заново рассчитывает ответы непосредственно '
             'из четырех CSV с помощью Decimal, множеств и календарных дат. '
             'Сравниваются все строки, все столбцы и порядок результатов каждого '
             'из 11 запросов. Все результаты совпали, включая 4 784 строки запроса 11.'))
    add(para('Дополнительно подтверждены равенства: сумма по брендам = сумма по '
             'статусам = сумма стоимости всех позиций = 249 972 276,46; '
             'число заказов по статусам = 25 000; сумма сегментов клиентов = 5 000.'))
    add(para('Общие правила аналитики', 'h2'))
    add(para('Статусы заказов не исключаются, если это прямо не требуется запросом. '
             'Поэтому рассчитанные суммы отражают стоимость позиций, а не подтвержденную '
             'выручку. Валюта в CSV не указана. При равенстве экстремумов '
             'выводятся все подходящие строки. Средняя цена в запросе 1 '
             'считается по позициям без взвешивания по quantity.'))
    add(para('Скриншоты далее показывают локальную браузерную консоль, которая '
             'на каждый запрос запускает настоящий psql в PostgreSQL. '
             'Это снимки отдельного браузера для отрисовки консольного вывода, '
             'а не скриншоты DBeaver. Для длинных результатов показаны первые 12 строк; '
             'полные результаты вложены в PDF и сохранены в results/qNN.csv.', 'small'))

    titles = [
        'Пять продуктов с высокой средней ценой', 'Стоимость заказов по брендам',
        'Число заказов по годам и месяцам', 'Дорогой продукт в каждой линейке',
        'Количество и стоимость по статусам', 'Клиенты без заказов',
        'Крайние оценки имущества по штатам', 'Покупки в одной продуктовой линейке',
        'Доля отмененных заказов по категориям', 'Сегменты клиентов по числу заказов',
        'Максимальный интервал между заказами',
    ]
    notes = [
        'Лидер — product_id 102, средняя цена 4 785,28. Сортировка выполняется по '
        'неокругленному среднему; округление применяется только к выводу.',
        'Для каждого бренда суммируется цена продажи, умноженная на количество. '
        'Итого по 18 брендам — 249 972 276,46.',
        'Результат содержит 116 комбинаций года и месяца. Заказы считаются по '
        'таблице orders, поэтому число позиций не увеличивает счетчик.',
        'Используется каталожная standard_cost. DENSE_RANK сохраняет все '
        'продукты с одинаковым максимумом. В текущих данных — по одному на линейку.',
        'Сначала позиции агрегируются до заказа, затем до статуса. '
        'LEFT JOIN сохраняет и заказы без позиций. Всего 25 000 заказов.',
        'Найдено 38 клиентов. NOT EXISTS проверяет отсутствие любых заказов '
        'независимо от статуса.',
        'В результате 21 строка для восьми штатов: совпадающие минимумы и '
        'максимумы сохраняются. Дополнительная сортировка по ID стабильна.',
        'Найдено 16 клиентов. Для каждого клиента множество product_line '
        'содержит ровно одно значение; количество заказов считается через DISTINCT.',
        'В качестве категории принят product_class, поскольку отдельного поля '
        'category нет. Знаменатель — число уникальных заказов с этой категорией; '
        'заказ с несколькими категориями входит в каждую из них один раз.',
        'High — 75 клиентов, Medium — 2 692, Low — 2 233. '
        'Клиенты без заказов входят в Low; выводятся все три сегмента.',
        'Включено 4 784 клиента с минимум двумя заказами. Исключены 38 клиентов '
        'без заказов и 178 с одним заказом. Интервал измерен в дробных сутках, '
        'поскольку в исходнике есть время; округление — до шести знаков.',
    ]
    for index, q in enumerate(queries):
        n = q['query']
        add(PageBreak())
        add(para(f"Запрос {int(n)}<br/>{titles[index]}", 'h1'))
        add(para(notes[index]))
        text = (ROOT/f'sql/queries/q{n}.sql').read_text()
        text = '\n'.join(line for line in text.splitlines() if not line.startswith('--')).strip()
        add(code(text))
        add(Spacer(1, 5))
        path = ROOT / f'screenshots/q{n}.png'
        with PILImage.open(path) as im:
            w, h = im.size
        add(Image(str(path), width=WIDTH, height=WIDTH*h/w))
        add(Spacer(1, 7))
        add(para(f"Строк результата: {q['rows']}. Скриншот вывода psql; "
                 f"полные данные — вложение q{n}.csv.", 'small'))

    add(PageBreak())
    add(para('Рефлексия по выполненной работе', 'h1'))
    add(para('Зачем нужно это задание и что получилось', 'h2'))
    add(para('Задание связывает проектирование схемы с проверкой реальных данных. '
             'Недостаточно получить правдоподобную сумму: нужно понимать уровень '
             'детализации, сохранять историю цен и предотвращать некорректные связи. '
             'Результат — воспроизводимая база PostgreSQL, объяснение выбранных '
             'зависимостей и 11 проверенных аналитических запросов.'))
    add(para('Как проходило выполнение', 'h2'))
    add(para('Проверка CSV сразу показала отсутствие дублей и пропусков. '
             'Сложность на уровне среды состояла в запрете запуска PostgreSQL: '
             'песочница блокировала разделяемую память. После изменения разрешений '
             'удалось запустить отдельный учебный кластер и загрузить данные. '
             'При анализе потребовалось явно решить, что считать категорией и '
             'как учитывать заказы с несколькими позициями. Помогли раздельная '
             'агрегация заказов, DISTINCT, оконные функции и независимая сверка по CSV.'))
    add(para('Вопросы для консультации', 'h2'))
    add(para('В условии остаются неоднозначными значение слова «категория», '
             'округление интервалов до целых или дробных дней и бизнес-ограничения '
             'географических кодов. Принятые решения зафиксированы в отчете. '
             'Личную оценку того, какие темы пока непонятны, автору полезно '
             'дополнить после самостоятельного повторного запуска запросов.'))
    add(para('Обратная связь по заданию', 'h2'))
    add(para('Ценность задания — полный цикл от CSV до проверяемого результата. '
             'Наиболее содержательная сложность — не синтаксис SQL, а различие '
             'между заказом и позицией и между текущей ценой и ценой продажи. '
             'Условие стало бы точнее, если бы заранее определяло категорию, '
             'правило обработки равных экстремумов, денежную валюту и правила статусов.'))

    add(PageBreak())
    add(para('Самооценка результата', 'h1'))
    add(para('Качественная оценка по явным требованиям задания; балльная шкала '
             'в условии не приведена. Личная рефлексия требует проверки автором.'))
    add(table(['Критерий', 'Оценка и подтверждение'], [
        ['Структура и диаграмма', 'Выполнено: четыре сущности, типы, связи, PDF-диаграмма, SVG и DBML.'],
        ['Нормализация', 'Выполнено с оговоркой о бизнес-зависимостях: 1НФ–3НФ обоснованы, предложена условная географическая декомпозиция.'],
        ['Загрузка и очистка', 'Выполнено: 80 300 строк, исходники сохранены, алгоритм дедубликации подготовлен; удалено 0 строк.'],
        ['PK и FK', 'Выполнено: 4 PK, 3 FK, проверка каталогом и восемь тестов ограничений.'],
        ['Аналитика', 'Выполнено: 11 запросов, независимая сверка всех результатов.'],
        ['Подтверждения результатов', 'Выполнено: снимки браузерной консоли psql, полный текстовый вывод и CSV.'],
        ['Оформление', 'Выполнено: единый PDF, SQL текстом и вложенные исходники; ФИО в имени.'],
        ['Публикация', 'Репозиторий Public. Отчет, SQL, CSV, схема и подтверждения включены в состав решения.'],
    ], [140, WIDTH-140]))
    add(para('Как воспроизвести работу', 'h2'))
    add(para('В новой пустой базе PostgreSQL запустите команды из папки hw1:'))
    add(code('createdb hw01\npsql -X -v ON_ERROR_STOP=1 -d hw01 -f sql/run_all.psql'))
    add(para('Если сервер использует другой порт или пользователя, задайте PGHOST, '
             'PGPORT и PGUSER либо соответствующие параметры psql. '
             'run_all.psql использует клиентскую команду \\copy; ее следует выполнять '
             'в psql, а не в обычном SQL-редакторе DBeaver.'))
    add(para('В DBeaver выполните 01_create_tables.sql, импортируйте CSV в hw01_raw '
             '(с заголовком, UTF-8 и сопоставлением полей; source_row не импортировать), '
             'затем выполните 02–05. Формат DOB — YYYY-MM-DD, order_date — '
             'YYYY-MM-DD HH:MM:SS. Сами SQL-файлы 01–06 не зависят от клиента.'))

    appendix_titles = [
        ('01_create_tables.sql', 'Создание таблиц'),
        ('02_profile.sql', 'Профилирование CSV'),
        ('03_load_and_keys.sql', 'Загрузка и назначение ключей'),
        ('04_validate.sql', 'Проверка результата загрузки'),
        ('06_constraint_tests.sql', 'Тестирование ограничений'),
    ]
    for name, title in appendix_titles:
        add(PageBreak())
        add(para('SQL ' + name[:2] + '<br/>' + title, 'h1'))
        add(para('Исполняемый текст из sql/' + name + '.', 'small'))
        source_lines = (ROOT/'sql'/name).read_text().splitlines()
        compact = '\n'.join(line for line in source_lines
                            if line.strip() and not line.lstrip().startswith('--'))
        add(Preformatted(compact, styles['appendix']))

    raw = ROOT / 'results/report_without_attachments.pdf'
    doc = ReportDoc(str(raw), pagesize=A4, leftMargin=44, rightMargin=44,
                    topMargin=43, bottomMargin=43,
                    title='База данных интернет-магазина — HW 01',
                    author='Скакалин Андрей Александрович')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    writer = PdfWriter(clone_from=str(raw))
    attachments = list((ROOT/'sql').glob('*.sql')) + [ROOT/'sql/run_all.psql', ROOT/'schema.dbml']
    attachments += [ROOT/f'results/q{i:02d}.csv' for i in range(1, 12)]
    attachments += [ROOT/'results/audit.txt', ROOT/'results/verification.json',
                    ROOT/'results/constraint_tests.txt', ROOT/'results/source_profile.json']
    for path in attachments:
        writer.add_attachment(path.name, path.read_bytes())
    with OUT.open('wb') as f:
        writer.write(f)
    raw.unlink()
    print(f'{OUT.name}: {len(PdfReader(str(OUT)).pages)} pages; {len(attachments)} attachments')


if __name__ == '__main__':
    main()
