import os
from functools import wraps
from flask import Flask, session, redirect, url_for, render_template_string, request, abort
from authlib.integrations.flask_client import OAuth
app = Flask(__name__)
app.secret_key = os.environ['SESSION_SECRET']
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', PERMANENT_SESSION_LIFETIME=1800)
oauth = OAuth(app)
base = 'http://10.77.0.1:8080/realms/lab/protocol/openid-connect/'
provider = oauth.register('keycloak', client_id='lab-web', client_secret=os.environ['CLIENT_SECRET'],
    authorize_url='http://127.0.0.1:18780/realms/lab/protocol/openid-connect/auth',
    access_token_url=base+'token', jwks_uri=base+'certs',
    issuer='http://127.0.0.1:18780/realms/lab',
    client_kwargs={'scope':'openid profile email','code_challenge_method':'S256'})
TEMPLATE = """<!doctype html><html lang="ru"><meta charset="utf-8"><title>{{ title }} | ИБ</title>
<style>body{font:18px system-ui;max-width:820px;margin:70px auto;background:#f4f7fb;color:#14243b}main{background:white;padding:40px;border-radius:12px;border:1px solid #d5deeb}nav{margin:24px 0}a{color:#155dc4;margin-right:24px}button{padding:10px 20px;font-size:16px}small{color:#52657e}</style>
<main><small>УЧЕБНЫЙ ПРОЕКТ · ИНФОРМАЦИОННАЯ БЕЗОПАСНОСТЬ</small><h1>{{ title }}</h1><p>{{ text }}</p>
{% if user %}<p>Пользователь: <b>{{ user }}</b></p><nav><a href="/">Главная</a><a href="/about">О проекте</a><a href="/profile">Профиль</a></nav>
<form method="post" action="/logout"><input type="hidden" name="csrf" value="{{ csrf }}"><button>Выйти из приложения</button></form>
{% else %}<a href="/login">Войти через Keycloak</a>{% endif %}</main></html>"""
def page(title,text):
    return render_template_string(TEMPLATE,title=title,text=text,user=session.get('user'),csrf=session.get('csrf'))
def protected(fn):
    @wraps(fn)
    def wrapped(*a,**kw):
        if 'user' not in session: return redirect(url_for('login'))
        return fn(*a,**kw)
    return wrapped
@app.get('/')
def home():
    return page('Главная страница','Веб-приложение доступно через туннель WireGuard. Для просмотра защищённых страниц выполните вход.')
@app.get('/about')
@protected
def about(): return page('О проекте','Вторая страница: Flask + WireGuard + OAuth 2.0 / OpenID Connect. VPN ограничивает сетевой доступ, а Keycloak проверяет пользователя.')
@app.get('/profile')
@protected
def profile(): return page('Профиль','Третья страница: вход подтверждён сервером Keycloak. Пароль пользователя веб-приложение не получает.')
@app.get('/login')
def login():
    return provider.authorize_redirect('http://127.0.0.1:18700/callback')
@app.get('/callback')
def callback():
    try:
        token=provider.authorize_access_token()
        user=token['userinfo']
    except Exception:
        return 'Ошибка проверки OAuth/OIDC. Повторите вход.',400
    session.clear()
    session.permanent=True
    session['user']=user.get('preferred_username',user['sub'])
    import secrets
    session['csrf']=secrets.token_urlsafe(24)
    return redirect(url_for('profile'))
@app.post('/logout')
def logout():
    import secrets
    if not secrets.compare_digest(request.form.get('csrf',''),session.get('csrf','invalid')): abort(400)
    session.clear()
    return redirect(url_for('home'))
@app.after_request
def headers(response):
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    return response
