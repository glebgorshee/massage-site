#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генератор сайта «Студия массажа Андрея Булатного».
Контент страниц: content/*.html  →  сборка: python3 build.py  →  site/"""

import os, re, urllib.parse, hashlib
from html import escape
from pathlib import Path

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'docs')
CONTENT = os.path.join(ROOT, 'content')

def _v(rel):
    p = os.path.join(OUT, rel)
    return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8] if os.path.exists(p) else '0'

PHONE_RAW = '79152438842'
PHONE_PRETTY = '+7 (915) 243-88-42'
BRAND = 'Андрей Булатный'
BRAND_FULL = 'Клуб восстановления Андрея Булатного'
BRAND_SUB = 'клуб восстановления'
TG = 'https://t.me/MassageTaganka'
SITE = 'https://bulatny.ru'          # основной адрес, для canonical и Success URL кассы
INN = '505601883579'
OGRNIP = '323508100135643'
FIO = 'Шмаров Андрей Владимирович'

# Файлы выдачи после оплаты: slug → (имя файла на сервере, подпись на кнопке)
FILES = {
    'pitanie':  ('pitanie-bbd950b19a.pdf',  'Рацион питания.pdf'),
    'limfa':    ('limfa-1ccde28a31.pdf',    'Лимфодренажный протокол.pdf'),
    'tubazh':   ('tubazh-453dce99c7.pdf',   'Тюбажная система очищения.pdf'),
    'parazity': ('parazity-273857cc4f.pdf', 'Антипаразитарная чистка.pdf'),
    'kurs':     ('kurs-4a807ab6af.pdf',     'Курс по восстановлению ЖКТ.pdf'),
}
# Видео-уроки (самомассаж): список файлов на сервере
BALL_VIDEO = 'zhivot-ball-751625ac88.mp4'
VIDEO = {
    'zhivot': ['zhivot-d7c9b54e7d-1.mp4', 'zhivot-d7c9b54e7d-2.mp4', 'zhivot-d7c9b54e7d-3.mp4', BALL_VIDEO],
}

# Ссылки оплаты (Робокасса). Пока пусто — кнопки ведут в мессенджеры.
# Как появятся: вписать сюда slug → ссылка, и весь сайт переключится на приём оплаты.
PAY = {
    # ВНИМАНИЕ: ссылка меняется при любом сохранении виджета в Робокассе.
    # После правок в кабинете нужно взять новые ссылки и обновить здесь.
    # 18.12.2026: старые 4 ссылки (pitanie/zhivot/tubazh/parazity) отдали ошибку 51 после того,
    # как в Робокассе сохранили новые цены (1990/2990/3490/3990 ₽), а Андрей попросил цены пока не менять.
    # Временно переключены на фолбэк в WhatsApp/Telegram со старыми ценами.
    # Новые живые ссылки из кабинета (на случай если Андрей решит включить повышенные цены):
    #   pitanie  1 990 ₽: https://auth.robokassa.ru/merchant/Invoice/wK4cZ4-vN0mv56XIBFswvQ
    #   zhivot   2 990 ₽: https://auth.robokassa.ru/merchant/Invoice/Ug-WbWyv1kW5NPdeprDzQA
    #   tubazh   3 490 ₽: https://auth.robokassa.ru/merchant/Invoice/t6kpyxKN_Um4eJWoLhVFYw
    #   parazity 3 990 ₽: https://auth.robokassa.ru/merchant/Invoice/xq038p8vKkqT3fxIxIW_MA
    'pitanie':  None,  # старая DVQtw5iSyU6ljz0gCXb44Q (1 490 ₽) -> error 51
    'zhivot':   None,  # старая r9kIGoekzUuaJsz3BYOS4w (1 990 ₽) -> error 51
    'limfa':    'https://auth.robokassa.ru/merchant/Invoice/4kdYuGB9LE-wvMjgvOXggw',   # 990 ₽ (живая)
    'tubazh':   None,  # старая cw9UuLQa-k625fWDwOz2Fg (2 490 ₽) -> error 51
    'parazity': None,  # старая 0TUEqNhxhUOyET23I6acJA (2 990 ₽) -> error 51
    'kurs':     'https://auth.robokassa.ru/merchant/Invoice/b89cZaaTBkiDRNgC5Fs1Iw',   # 14 990 ₽ (живая)
    'osoznannoe-utro': 'https://auth.robokassa.ru/merchant/Invoice/FBncRWElVku9_S-q0h6hgw',  # 990 ₽ (живая)
    'lopatka': 'https://auth.robokassa.ru/merchant/Invoice/6tpCNibJT0mSBFpckMapkg',  # 1 490 ₽ (живая)
}

MORNING_SLUG = 'osoznannoe-utro'
MORNING_TITLE = 'Осознанное утро'
MORNING_POSTER = 'osoznannoe-utro-poster.jpg'
MORNING_PRICE = 990

def wa(text):
    return 'https://wa.me/%s?text=%s' % (PHONE_RAW, urllib.parse.quote(text))

WA_BOOK = wa('Здравствуйте, Андрей! Хочу записаться на приём.')
WA_ONLINE = wa('Здравствуйте, Андрей! Хочу записаться на онлайн-консультацию (60 минут, 5000 ₽).')

# ---------------------------------------------------------------- продукты
GUIDES = [
    dict(slug='pitanie', word='ПИТАНИЕ', step=1,
         title='Рацион питания',
         card='Коррекция рациона питания. Основные принципы и методы приёма пищи. Совместимость продуктов. Рекомендации по БАДам и оздоровлению слизистых.',
         lead='10 золотых правил питания, которые снимают нагрузку с ЖКТ и запускают восстановление — без жёстких диет и голодовок.',
         price=1490, img='work-1.jpg',
         meta='Программа «Рацион питания» — 10 правил, которые разгружают ЖКТ и возвращают лёгкость. Автор — висцеральный терапевт Андрей Булатный.'),
    dict(slug='zhivot', word='ЖИВОТ', step=2,
         title='Самомассаж живота',
         card='Уникальные техники самомассажа живота руками, а также с помощью лопатки и мяча.',
         lead='Освойте техники самомассажа живота руками, лопаткой и мячом. Четыре видеоурока для домашней практики с учётом противопоказаний.',
         price=1990, img='belly-1.jpg',
         meta='Самомассаж живота от Андрея Булатного: четыре видеоурока, включая технику с мячом для домашней практики. Описание и противопоказания.'),
    dict(slug='limfa', word='ЛИМФА', step=3,
         title='Лимфодренажный протокол',
         card='30-дневная система против отёков и вздутия: нутрицевтики, ферменты, сорбенты и упражнения.',
         lead='30-дневная подготовительная система: мягкое очищение ЖКТ, восстановление оттока лимфы и снятие отёчности.',
         price=990, img='work-3.jpg',
         meta='Лимфодренажный протокол — 30-дневная система против отёков, вздутия и застоя лимфы. Пошаговая программа.'),
    dict(slug='tubazh', word='ТЮБАЖ', step=4,
         title='Тюбажная система очищения',
         card='Тюбажная система очищения печени, жёлчного пузыря и кишечника. Уникальные методики + работа с блуждающим нервом.',
         lead='Проверенная десятилетиями методика: мягко сбросить застойную жёлчь и запустить самоочищение организма — в домашних условиях.',
         price=2490, img='belly-2.jpg',
         meta='Тюбажная система очищения печени и жёлчного пузыря: три вида тюбажей, дыхание и работа с вагусом. Программа.'),
    dict(slug='parazity', word='ЧИСТКА', step=5,
         title='Антипаразитарная чистка',
         card='Антипаразитарная программа. Поэтапная методика: работа с биоплёнками, грибами, гельминтами, бактериями и вирусами.',
         lead='Безопасная, физиологичная и полностью безмедикаментозная программа, построенная на природных механизмах самоочищения.',
         price=2990, img='belly-3.jpg',
         meta='Антипаразитарная чистка без химии: полный протокол на 2,5–3 месяца от висцерального терапевта Андрея Булатного.'),
]

KURS = dict(slug='kurs', word='КУРС', title='Курс по восстановлению ЖКТ',
            subtitle='«Курс Булатного»',
            card='Все пять программ в одной системе + личное сопровождение в закрытом чате на все 3 месяца.',
            lead='Ваше практическое руководство к здоровью: все пять программ, выстроенные в трёхмесячную систему, плюс моё личное сопровождение.',
            price=14990, img='neck.jpg',
            meta='«Курс Булатного» — трёхмесячная программа восстановления ЖКТ: питание, самомассаж, лимфа, тюбажи, антипаразитарная чистка + личное ведение.')

ONLINE = dict(slug='online', title='Онлайн-приём',
              lead='Полноценная 60-минутная консультация, которая даст вам столько же внимания и пользы, как очная встреча.',
              price=5000, img='portrait.jpg',
              meta='Онлайн-консультация висцерального терапевта Андрея Булатного: 60 минут, разбор состояния, персональный план восстановления. 5000 ₽.')

# ---------------------------------------------------------------- иконки
ICONS = {
 'arrow':   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>',
 'check':   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>',
 'phone':   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
 'pin':     '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
 'chat':    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/></svg>',
 'star':    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11.5 1.9 14.4 8l6.6.8-4.9 4.5 1.3 6.5-5.9-3.3-5.9 3.3 1.3-6.5L2 8.8 8.6 8z"/></svg>',
 'gift':    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg>',
 'clock':   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>',
 'leaf':    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>',
 'hands':   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 12.5V10a2 2 0 0 0-2-2 2 2 0 0 0-2 2v1.4"/><path d="M14 11V9a2 2 0 1 0-4 0v2"/><path d="M10 10.5V5a2 2 0 1 0-4 0v9"/><path d="m7 15-1.76-1.76a2 2 0 0 0-2.83 2.82l3.6 3.6C7.5 21.14 9.2 22 12 22h2a8 8 0 0 0 8-8V7a2 2 0 1 0-4 0v5"/></svg>',
 'drop':    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/></svg>',
 'activity':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/></svg>',
 'flame':   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>',
 'sun':     '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>',
 'moon':    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>',
 'tg':      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.5 21.5 11 14l-7.5-3.5L21.5 3.5z"/><path d="M11 14 21.5 3.5"/></svg>',
 'card':    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg>',
 'download':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/></svg>',
}

# favicon: docs/img/favicon.png (знак на шоколадном фоне)

# ---------------------------------------------------------------- каркас
def nav_links(root):
    return [
        ('%s#guides' % root, 'Программы'),
        ('%skurs/' % root, 'Курс'),
        ('%sonline/' % root, 'Онлайн-приём'),
        ('%s#about' % root, 'Обо мне'),
        ('%s#price' % root, 'Прайс'),
        ('%s#contacts' % root, 'Контакты'),
    ]

def header(root):
    links = ''.join('<a href="%s">%s</a>' % (h, t) for h, t in nav_links(root))
    mob = ''.join('<a href="%s">%s</a>' % (h, t) for h, t in nav_links(root))
    mob_guides = ''.join('<a href="%s%s/">%s · %s ₽</a>' % (root, g['slug'], g['title'], fmt(g['price'])) for g in GUIDES)
    return f'''
<header class="site-header">
  <div class="bar">
    <a class="brand" href="{root}">
      <img class="b-mark" src="{root}img/logo-mark.png" alt="" width="416" height="512">
      <span class="b-text">
        <span class="b-name">Клуб восстановления</span>
        <span class="b-sub">Андрея Булатного</span>
      </span>
    </a>
    <nav class="nav-desktop" aria-label="Основное меню">
      {links}
      <a class="nav-cta" href="{WA_BOOK}" target="_blank" rel="noopener">Записаться</a>
    </nav>
    <button class="theme-btn" aria-label="Переключить тему">
      <span class="ic-moon">{ICONS['moon']}</span>
      <span class="ic-sun">{ICONS['sun']}</span>
    </button>
    <button class="burger" aria-label="Открыть меню" aria-expanded="false">
      <svg class="ic-burger" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/></svg>
      <svg class="ic-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="m6 6 12 12"/><path d="m18 6-12 12"/></svg>
    </button>
  </div>
</header>
<div class="mobile-menu">
  <nav aria-label="Мобильное меню">
    <p class="mm-label">Навигация</p>
    {mob}
    <p class="mm-label">Программы</p>
    {mob_guides}
  </nav>
  <div class="mm-contact">
    <a class="btn btn-gold" href="{WA_BOOK}" target="_blank" rel="noopener">{ICONS['chat']} Записаться в WhatsApp</a>
    <a class="btn btn-dark-outline" href="{TG}" target="_blank" rel="noopener">{ICONS['tg']} Написать в Telegram</a>
    <a class="btn btn-dark-outline" href="tel:+{PHONE_RAW}">{ICONS['phone']} {PHONE_PRETTY}</a>
  </div>
</div>'''

def footer(root):
    guides = ''.join('<li><a href="%s%s/">%s</a></li>' % (root, g['slug'], g['title']) for g in GUIDES)
    return f'''
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <p class="b-name">Андрей Булатный</p>
      </div>
      <div>
        <h4>Программы</h4>
        <ul>
          {guides}
          <li><a href="{root}kurs/">Курс по восстановлению ЖКТ</a></li>
        </ul>
      </div>
      <div>
        <h4>Контакты</h4>
        <ul>
          <li><a href="tel:+{PHONE_RAW}">{PHONE_PRETTY}</a></li>
          <li><a href="{WA_BOOK}" target="_blank" rel="noopener">WhatsApp</a></li>
          <li><a href="{TG}" target="_blank" rel="noopener">Telegram</a></li>
          <li>Москва, м.&nbsp;Таганская,<br>ул.&nbsp;Б.&nbsp;Каменщики,&nbsp;д.&nbsp;1</li>
          <li>г.&nbsp;Дзержинский,<br>ул.&nbsp;Лесная,&nbsp;д.&nbsp;11</li>
        </ul>
      </div>
    </div>
    <div class="footer-legal">
      <p>ИП {FIO} · ИНН {INN} · ОГРНИП {OGRNIP} · <a href="{root}oferta/">Публичная оферта</a> · <a href="{root}privacy/">Политика обработки персональных данных</a></p>
      <p>Информация на сайте носит ознакомительный характер. Описанные практики имеют противопоказания.</p>
    </div>
  </div>
</footer>
<script src="{root}js/main.js?v={_v('js/main.js')}" defer></script>'''

def version_images(html):
    """К каждой картинке дописываем хеш файла: браузер сразу видит замену, а не старую из кэша."""
    def sub(m):
        path, name = m.group(1), m.group(2)
        full = os.path.join(OUT, 'img', name)
        if not os.path.exists(full):
            return m.group(0)
        h = hashlib.md5(open(full, 'rb').read()).hexdigest()[:8]
        return 'src="%s?v=%s"' % (path, h)
    return re.sub(r'src="((?:\.\./)*img/([\w.-]+))"', sub, html)

def page(root, title, meta, body, og_img=None, lenis=False, canon='', unlisted=False, style=None):
    lenis_tag = ''
    og = ''
    if og_img:
        image_path = og_img if og_img.startswith('/') else f'/{canon}img/{og_img}'
        og = f'<meta property="og:image" content="{SITE}{image_path}">'
    canonical = f'<link rel="canonical" href="{SITE}/{canon}">'
    privacy = '\n<meta name="robots" content="noindex, nofollow">\n<meta name="referrer" content="no-referrer">' if unlisted else ''
    extra_css = f'\n<link rel="stylesheet" href="{root}css/{style}?v={_v(f"css/{style}")}">' if style else ''
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{meta}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{meta}">
<meta name="theme-color" content="#241812">
{canonical}{privacy}
<meta property="og:url" content="{SITE}/{canon}">
{og}
<link rel="icon" type="image/png" href="{root}img/favicon.png">
<script>(function(){{try{{if(localStorage.getItem('theme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}}})()</script>
<link rel="stylesheet" href="{root}css/fonts.css?v={_v('css/fonts.css')}">
<link rel="stylesheet" href="{root}css/base.css?v={_v('css/base.css')}">{extra_css}
{lenis_tag}
</head>
<body>
{header(root)}
{body}
{footer(root)}
</body>
</html>'''

def fmt(n):
    return '{:,}'.format(n).replace(',', ' ')

def read(name):
    with open(os.path.join(CONTENT, name), encoding='utf-8') as f:
        return f.read()

def render_tokens(html, root):
    if '{ZHIVOT_BALL}' in html:
        html = html.replace('{ZHIVOT_BALL}', read('zhivot-ball.html'))
    html = html.replace('{ROOT}', root).replace('{PHONE_PRETTY}', PHONE_PRETTY).replace('{PHONE_RAW}', PHONE_RAW)
    html = html.replace('{WA_BOOK}', WA_BOOK).replace('{WA_ONLINE}', WA_ONLINE).replace('{TG}', TG)
    html = html.replace('{PAY_SPATULA}', escape(PAY['lopatka'], quote=True))
    _pk = PAY.get('kurs')
    html = html.replace('{PAY_KURS}', _pk or wa('Здравствуйте, Андрей! Хочу приобрести «Курс по восстановлению ЖКТ» (14 990 ₽).'))
    html = html.replace('{PAY_KURS_LABEL}', 'Оплатить 14 990 ₽' if _pk else 'Купить в WhatsApp')
    html = html.replace('{PAY_KURS_LABEL2}', 'Оплатить курс' if _pk else 'Написать в WhatsApp')
    for k, svg in ICONS.items():
        html = html.replace('{icon:%s}' % k, svg)
    return html

# ---------------------------------------------------------------- сборка
def buy_buttons(g, dark=True):
    """Одна кнопка оплаты, если подключена касса; иначе — мессенджеры."""
    pay = PAY.get(g['slug'])
    wa_url = wa('Здравствуйте, Андрей! Хочу приобрести программу «%s» (%s ₽).' % (g['title'], fmt(g['price'])))
    alt = 'btn-dark-outline' if dark else 'btn-outline'
    if pay:
        return f'''<div class="g-buy-btns">
              <a class="btn btn-gold" href="{pay}" target="_blank" rel="noopener">{ICONS['card']} Оплатить {fmt(g['price'])} ₽</a>
              <a class="btn {alt}" href="{TG}" target="_blank" rel="noopener">{ICONS['tg']} Задать вопрос</a>
            </div>'''
    return f'''<div class="g-buy-btns">
              <a class="btn btn-gold" href="{wa_url}" target="_blank" rel="noopener">{ICONS['chat']} Купить в WhatsApp</a>
              <a class="btn {alt}" href="{TG}" target="_blank" rel="noopener">{ICONS['tg']} Купить в Telegram</a>
            </div>'''

def buy_note(g):
    if PAY.get(g['slug']):
        return 'Оплата картой или через СБП. Сразу после оплаты файл придёт вам на почту, чек — автоматически.'
    return 'Напишете в удобный мессенджер — я отвечу лично, пришлю реквизиты и сразу после оплаты отправлю материал.'

def also_read(g):
    """Перелинковка: три соседние темы под статьёй."""
    others = [x for x in GUIDES if x['slug'] != g['slug']][:3]
    cards = ''.join(f'''
      <article class="guide-card reveal">
        <div class="g-img"><span class="g-step">Шаг {o['step']}</span><img src="../img/{o['img']}" alt="{o['title']}" loading="lazy"></div>
        <div class="g-body">
          <h3><a href="../{o['slug']}/">{o['title']}</a></h3>
          <p class="g-desc">{o['card']}</p>
          <div class="g-foot"><span class="g-price">{fmt(o['price'])} ₽</span><span class="g-more">Читать {ICONS['arrow']}</span></div>
        </div>
      </article>''' for o in others)
    return f'''
<section class="section section-soft">
  <div class="wrap">
    <div class="s-head reveal">
      <p class="eyebrow">Другие темы</p>
      <h2>Читайте дальше</h2>
      <p class="s-sub">Все программы собраны в одну систему — начните с той темы, которая ближе.</p>
    </div>
    <div class="guides-grid">{cards}</div>
    <div style="margin-top:26px" class="reveal">
      <a class="btn btn-outline" href="../kurs/">Смотреть полный курс {ICONS['arrow']}</a>
    </div>
  </div>
</section>'''

def guide_page(g, extra_result_html='', article_html=''):
    root = '../'
    wa_url = wa('Здравствуйте, Андрей! Хочу приобрести программу «%s» (%s ₽).' % (g['title'], fmt(g['price'])))
    body = f'''
<main>
  <section class="g-hero">
    <div class="wrap">
      <nav class="crumbs" aria-label="Хлебные крошки"><a href="../">Главная</a><span>/</span><a href="../#guides">Программы</a><span>/</span>{g['title']}</nav>
      <div class="g-hero-grid">
        <div>
          <p class="eyebrow">Практическая программа · шаг {g['step']} из 5</p>
          <h1>{g['title']}</h1>
          <p class="lead">{g['lead']}</p>
          <div class="g-buy">
            <p class="g-price-big">{fmt(g['price'])} ₽ <small>единоразово, материал остаётся у вас</small></p>
            {buy_buttons(g)}
          </div>
          <p class="btn-note" style="color:rgba(240,231,212,.55)">{buy_note(g)}</p>
        </div>
        <div class="g-hero-photo"><img src="../img/{g['img']}" alt="{g['title']} — Андрей Булатный" width="1200" height="1600"></div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="article">
      {article_html}
      </div>
      {extra_result_html}
      <div class="buy-block reveal">
        <div>
          <h2>Готовы забрать «{g['title']}»?</h2>
          <p>Напишите мне в WhatsApp — отвечу лично и после оплаты сразу пришлю программу. Останетесь с вопросами — помогу разобраться.</p>
        </div>
        <div class="bb-side">
          <p class="bb-price">{fmt(g['price'])} ₽</p>
          {buy_buttons(g)}
        </div>
      </div>
    </div>
  </section>
  {also_read(g)}
</main>
<div class="sticky-buy">
  <p class="sb-price">{fmt(g['price'])} ₽</p>
  <a class="sb-tg" href="{TG}" target="_blank" rel="noopener" aria-label="Написать в Telegram">{ICONS['tg']}</a>
  <a class="btn btn-gold" href="{PAY.get(g['slug']) or wa_url}" target="_blank" rel="noopener">Купить</a>
</div>'''
    return page(root, '%s — %s ₽ · %s' % (g['title'], fmt(g['price']), BRAND), g['meta'], body,
                og_img=g['img'], canon='%s/' % g['slug'])


def ball_lesson(root):
    """Дополнительный урок входит в самомассаж и в полный курс."""
    return f'''
      <div class="article" style="margin:0 auto 44px">
        {render_tokens(read('zhivot-ball.html'), root)}
        <p><b>Урок 4 · 11 минут 47 секунд</b></p>
        <video class="lesson-video" controls playsinline preload="none" width="704" height="1280"
               poster="{root}img/zhivot-ball-poster.jpg" aria-label="Урок 4. Самомассаж живота с мячом">
          <source src="{root}files/{BALL_VIDEO}" type="video/mp4">
          Ваш браузер не поддерживает встроенное видео. <a href="{root}files/{BALL_VIDEO}">Открыть урок с мячом</a>.
        </video>
        <p><a class="btn btn-gold" href="{root}files/{BALL_VIDEO}" download>{ICONS['download']} Скачать урок с мячом</a></p>
      </div>'''


def morning_pages():
    pay = PAY.get(MORNING_SLUG)
    status = 'Скоро в продаже'
    cta = '<a class="btn btn-dark-outline" href="#practice">О комплексе {icon:arrow}</a>'
    payment_note = ''
    card_action = '<span class="g-more">Подробнее {icon:arrow}</span>'
    if pay:
        url = urllib.parse.urlsplit(pay)
        if not isinstance(MORNING_PRICE, int) or MORNING_PRICE <= 0:
            raise ValueError('Укажите утверждённую цену «Осознанного утра»')
        if url.scheme != 'https' or url.netloc != 'auth.robokassa.ru' or not re.fullmatch(r'/merchant/Invoice/[\w-]+/?', url.path, re.I):
            raise ValueError('Нужна многоразовая ссылка на оплату из Робокассы')
        status = f'{fmt(MORNING_PRICE)} ₽'
        cta = f'<a class="btn btn-gold" href="{escape(pay, quote=True)}">{{icon:card}} Купить видео</a>'
        payment_note = '\n          <p class="btn-note">После оплаты ссылка на видео придёт на вашу почту. <a href="../oferta/">Условия покупки</a></p>'
        card_action = f'<a class="btn btn-gold" href="{escape(pay, quote=True)}" aria-label="Купить видеокомплекс «{MORNING_TITLE}» за {status}">Купить</a>'

    card = f'''<article class="guide-card reveal">
        <div class="g-img morning-thumb"><span class="g-step">Видеоурок</span><img src="img/{MORNING_POSTER}" alt="" loading="lazy" width="720" height="1280"></div>
        <div class="g-body">
          <h3><a href="{MORNING_SLUG}/">{MORNING_TITLE}</a></h3>
          <p class="g-desc">Осознанное утро. Комплекс уникальных упражнений для запуска моторики и перистальтики кишечника.</p>
          <div class="g-foot"><span class="g-price">{status}</span>{card_action}</div>
        </div>
      </article>'''
    product = (read('osoznannoe-utro.html').replace('{MORNING_STATUS}', status)
               .replace('{MORNING_CTA}', cta).replace('{MORNING_PAYMENT_NOTE}', payment_note)
               .replace('{MORNING_POSTER}', MORNING_POSTER))
    return card, {
        f'{MORNING_SLUG}/index.html': page('../', f'{MORNING_TITLE} · {BRAND}',
            'Видеокомплекс Андрея Булатного для мягкой утренней практики. Дыхание и простые упражнения стоя и сидя.',
            render_tokens(product, '../'), og_img=f'/img/{MORNING_POSTER}', canon=f'{MORNING_SLUG}/',
            style='morning.css'),
        f'spasibo/{MORNING_SLUG}/index.html': page('../../', f'Доступ к уроку · {MORNING_TITLE}',
            'Как открыть видео «Осознанное утро» после покупки.',
            render_tokens(read('osoznannoe-utro-success.html'), '../../'),
            canon=f'spasibo/{MORNING_SLUG}/', unlisted=True),
    }


def build_morning_lesson(key):
    """Собирает выдачу по непубличной ссылке. Ключ и видео хранятся вне Git."""
    if not re.fullmatch(r'[a-f0-9]{48}', key):
        raise ValueError('Ключ доступа должен быть сгенерирован через secrets.token_hex(24)')
    root = '../../../'
    folder = Path(OUT, 'spasibo', MORNING_SLUG, key)
    folder.mkdir(parents=True, exist_ok=True)
    body = render_tokens(read('osoznannoe-utro-lesson.html').replace('{MORNING_POSTER}', MORNING_POSTER), root)
    html = page(root, f'{MORNING_TITLE} · Видеоурок', 'Видеокомплекс Андрея Булатного.', body,
                canon=f'{MORNING_SLUG}/', unlisted=True, style='morning.css')
    (folder / 'index.html').write_text(version_images(html), encoding='utf-8')


def thanks_page(item):
    """Страница выдачи после оплаты — своя на каждый товар."""
    slug, title, price = item['slug'], item['title'], fmt(item['price'])
    root = '../../'
    extra = ''
    if slug == 'kurs':
        # Курс — это комплект: методичка плюс все пять программ.
        # Внутри методички автор ссылается на «урок №2 Антипаразитарная чистка»,
        # а лимфы и видео самомассажа в ней нет вовсе — поэтому отдаём всё сразу.
        kfile, khuman = FILES['kurs']
        parts = []
        for g in GUIDES:
            if g['slug'] in VIDEO:
                links = ' · '.join(
                    f'<a href="{root}files/{v}" download>урок {i}{" — с мячом" if v == BALL_VIDEO else ""}</a>'
                    for i, v in enumerate(VIDEO[g['slug']], 1))
                parts.append(f'<li><b>{g["title"]}</b> — видео: {links}</li>')
            else:
                fn, hm = FILES[g['slug']]
                parts.append(f'<li><a href="{root}files/{fn}" download="{hm}"><b>{g["title"]}</b></a> — PDF</li>')
        block = f'''<div class="g-buy-btns" style="justify-content:center">
            <a class="btn btn-gold" href="{root}files/{kfile}" download="{khuman}">{ICONS['download']} Скачать методичку курса</a>
          </div>
          <p class="btn-note" style="color:rgba(240,231,212,.55);text-align:center">83 страницы: теория, питание и тюбажная система.</p>'''
        extra = f'''
      <div class="article" style="margin:0 auto 34px">
        <h2>Все пять программ — отдельными файлами</h2>
        <p>Они входят в вашу покупку. Скачайте сразу все: методичка курса ведёт по системе, а программы — это подробные протоколы к каждому этапу.</p>
        <ul>
          {''.join(parts)}
        </ul>
        <div class="note">Антипаразитарная чистка — это <b>второй урок</b>, к нему переходят не сразу. Сначала около пяти недель работаем с питанием и тюбажами: пока не восстановлен отток жёлчи, чистка не даст результата. Порядок ниже.</div>
      </div>'''
    elif slug in VIDEO:
        vids = ''.join(f'''
            <a class="btn btn-gold" href="{root}files/{v}" download style="margin:0 0 12px">
              {ICONS['download']} Скачать урок {i}{" — с мячом" if v == BALL_VIDEO else ""}
            </a>''' for i, v in enumerate(VIDEO[slug], 1))
        block = f'''<div class="g-buy-btns" style="flex-direction:column;align-items:stretch;max-width:420px;margin:0 auto">{vids}</div>
          <p class="btn-note" style="color:rgba(240,231,212,.55);text-align:center">Четыре видеоурока: руками, лопаткой и мячом. Можно смотреть онлайн или сохранить на телефон.</p>'''
    else:
        fname, human = FILES[slug]
        block = f'''<div class="g-buy-btns" style="justify-content:center">
            <a class="btn btn-gold" href="{root}files/{fname}" download="{human}">{ICONS['download']} Скачать программу</a>
          </div>
          <p class="btn-note" style="color:rgba(240,231,212,.55);text-align:center">Файл PDF — откроется на телефоне и на компьютере. Сохраните его себе.</p>'''

    if slug in ('zhivot', 'kurs'):
        extra += ball_lesson(root)

    body = f'''
<main>
  <section class="g-hero">
    <div class="wrap">
      <div style="max-width:640px;margin:0 auto;text-align:center">
        <p class="eyebrow" style="justify-content:center">Оплата прошла</p>
        <h1 style="margin:16px 0 14px">Спасибо! Материал ваш</h1>
        <p class="lead" style="margin:0 auto 26px">«{title}» — {price} ₽. {'Забирайте материалы, они остаются у вас навсегда.' if slug == 'kurs' or slug in VIDEO else 'Забирайте файл, он остаётся у вас навсегда.'}</p>
        {block}
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      {extra}
      <div class="article" style="margin:0 auto">
        <h2>{'Порядок прохождения' if slug == 'kurs' else 'С чего начать'}</h2>
        <ol>
          {'''<li><b>Прочитайте методичку курса целиком</b>, ещё ничего не меняя — сначала общая картина.</li>
          <li><b>Рацион питания</b> — с него начинается всё остальное.</li>
          <li><b>Лимфодренажный протокол</b> — 30 дней подготовки, снимаем отёчную нагрузку.</li>
          <li><b>Тюбажная система</b> — 5–10 недель, восстанавливаем отток жёлчи. Параллельно осваиваем самомассаж живота.</li>
          <li><b>Антипаразитарная чистка</b> — только после тюбажей, 2,5–3 месяца.</li>
          <li><b>Пишите мне в чат сопровождения</b> на каждом этапе — скорректирую под ваше состояние.</li>''' if slug == 'kurs' else '''<li><b>Прочитайте целиком</b>, не начиная действовать — сначала общая картина, потом практика.</li>
          <li><b>Подготовьте всё необходимое</b> по списку из материала.</li>
          <li><b>Выберите дату старта</b> и освободите этот день от лишних дел.</li>
          <li><b>Задавайте вопросы</b> — я на связи и помогу разобраться.</li>'''}
        </ol>
        <div class="note">Файл не скачался или открылся с ошибкой? Напишите мне в <a href="{TG}">Telegram</a> или <a href="{WA_BOOK}">WhatsApp</a> — отправлю лично.</div>
      </div>
      <div class="buy-block reveal">
        <div>
          <h2>Нужен разбор вашего случая?</h2>
          <p>60 минут онлайн: разберём состояние, найдём первопричину и составим персональный план.</p>
        </div>
        <div class="bb-side">
          <p class="bb-price">5 000 ₽</p>
          <a class="btn btn-gold" href="{root}online/">{ICONS['arrow']} Об онлайн-приёме</a>
        </div>
      </div>
    </div>
  </section>
</main>'''
    return page(root, 'Спасибо за покупку — %s · %s' % (title, BRAND),
                'Материал «%s» готов к скачиванию.' % title, body,
                lenis=False, canon='spasibo/%s/' % slug)

def build():
    morning_card, pages = morning_pages()

    # главная
    pages['index.html'] = page('', '%s — программы восстановления, массаж и программы' % BRAND_FULL,
        'Восстановительный массаж, висцеральная терапия, гирудотерапия и авторские программы по восстановлению ЖКТ. Москва, м. Таганская. Онлайн-приёмы.',
        render_tokens(read('index.html').replace('{MORNING_CARD}', morning_card), ''), og_img='hero.jpg',
        canon='', style='morning.css')

    # программы
    for g in GUIDES:
        raw = read('%s.html' % g['slug'])
        parts = raw.split('<!--RESULTS-->')
        article = render_tokens(parts[0], '../')
        results = render_tokens(parts[1], '../') if len(parts) > 1 else ''
        pages['%s/index.html' % g['slug']] = guide_page(g, results, article)

    # курс и онлайн — свои фрагменты целиком
    pages['kurs/index.html'] = page('../',
        '%s — %s ₽ · %s' % (KURS['title'], fmt(KURS['price']), BRAND), KURS['meta'],
        render_tokens(read('kurs.html'), '../'), og_img=KURS['img'], canon='kurs/')
    pages['online/index.html'] = page('../',
        'Онлайн-приём — 60 минут, %s ₽ · %s' % (fmt(ONLINE['price']), BRAND), ONLINE['meta'],
        render_tokens(read('online.html'), '../'), og_img=ONLINE['img'], canon='online/')

    # персональные страницы выдачи: /spasibo/<товар>/
    for g in GUIDES + [KURS]:
        pages['spasibo/%s/index.html' % g['slug']] = thanks_page(g)

    # страница после оплаты (Success URL кассы)
    pages['spasibo/index.html'] = page('../', 'Спасибо за покупку · %s' % BRAND,
        'Оплата прошла успешно. Материал отправлен на вашу почту.',
        render_tokens(read('spasibo.html'), '../'), lenis=False, canon='spasibo/')
    pages['spasibo/lopatka/index.html'] = page('../../', f'Спасибо за покупку · {BRAND}',
        'Как согласовать получение лопатки для самомассажа живота.',
        render_tokens(read('lopatka-success.html'), '../../'), canon='spasibo/lopatka/', unlisted=True)

    # юридические
    pages['oferta/index.html'] = page('../', 'Публичная оферта · %s' % BRAND,
        'Условия приобретения информационных материалов.', render_tokens(read('oferta.html'), '../'), lenis=False, canon='oferta/')
    pages['privacy/index.html'] = page('../', 'Политика обработки персональных данных · %s' % BRAND,
        'Как обрабатываются персональные данные покупателей.', render_tokens(read('privacy.html'), '../'), lenis=False, canon='privacy/')

    for rel, html in pages.items():
        path = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(version_images(html))
        print('built', rel)

    if key := os.environ.get('MORNING_ACCESS_KEY'):
        build_morning_lesson(key)

if __name__ == '__main__':
    build()
