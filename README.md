# Учебный проект: веб-приложение + VPN + OAuth 2.0

Требуется Docker Desktop (Linux containers) или Docker Engine с Compose на Linux.
Контейнеры VPN используют NET_ADMIN и WireGuard в Linux-ядре Docker.

## Запуск

```sh
python3 init.py
docker compose up -d --build
```

Первый запуск загружает образы, устанавливает зависимости и создаёт новые ключи и пароли.
Подождите запуска Keycloak (обычно до минуты). Откройте http://127.0.0.1:18700.
Логин и пароль находятся в LOGIN.txt. Вход: «Войти через Keycloak».
Адреса страниц: /, /about, /profile. Последние две требуют входа.

## Проверка VPN

```sh
docker compose exec vpn-server wg show
docker compose exec vpn-client curl -I http://10.77.0.1:8000/
docker compose exec vpn-client wg-quick down /config/client.conf
curl --max-time 5 http://127.0.0.1:18700/
docker compose exec vpn-client wg-quick up /config/client.conf
curl --max-time 5 http://127.0.0.1:18700/
```

При отключённом VPN запрос должен завершиться ошибкой, после включения возвращается HTML.
Прямой доступ к серверу в транспортной сети запрещён:

```sh
docker compose exec vpn-client curl --max-time 5 http://172.30.77.10:8000/
```

## Как это работает

Docker Desktop предоставляет Linux VM. Внутри неё два отдельных сетевых пространства:
сервер 172.30.77.10 и клиент 172.30.77.20. Между ними WireGuard UDP/51820.
VPN-адреса: сервер 10.77.0.1, клиент 10.77.0.2.
Flask и Keycloak разделяют сетевое пространство VPN-сервера и слушают только VPN-адрес.
iptables дополнительно отклоняет TCP/8000 и TCP/8080, пришедшие не через интерфейс server (WireGuard).
На хост опубликованы только порты VPN-клиента (18700 и 18780), строго на 127.0.0.1.
Два socat-прокси направляют браузерный трафик через клиентский туннель. Это позволяет
демонстрировать проект без изменения VPN и маршрутов самого Mac.
Серверные порты напрямую на хост не публикуются.

Keycloak realm lab, confidential client lab-web. Authorization Code + PKCE S256,
точный redirect URI http://127.0.0.1:18700/callback. Authlib проверяет state,
nonce, подпись и стандартные claims ID token; токены не сохраняются в cookie.
OIDC служит для входа пользователя поверх OAuth 2.0. Пароль вводится только в Keycloak.
Выход очищает сессию приложения; сессия SSO Keycloak сохраняется.

## Ограничения учебного стенда

Контейнеры моделируют две машины внутри одной Linux VM. Это не две отдельные VM.
HTTP используется только на loopback и внутри WireGuard; для реального развёртывания
нужны HTTPS, production-конфигурация Keycloak, постоянная БД и управление секретами.
Cookie Secure намеренно не установлен для локального HTTP. Пароль и ключи создаются init.py.
Не публикуйте .env, LOGIN.txt, config/ и keycloak/realm.json. Не переносите учебный образ
Keycloak в production без обновления и проверки актуальных рекомендаций.

## Остановка

```sh
docker compose down
```

При повторном `up` Keycloak импортирует пользователя из realm.json. Это одноразовый стенд:
изменения пользователей в работающем Keycloak между пересозданиями не сохраняются.
Повторно запускать init.py не нужно. Чтобы сделать новую копию, распакуйте исходный ZIP
в пустую папку и выполните команды запуска. Нельзя запускать две копии одновременно
на тех же портах и подсети.
