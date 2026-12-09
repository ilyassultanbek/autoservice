# CI/CD және Registry

Жауапты: Өтепбай Самандар (Saman1011)

## CI pipeline (.github/workflows/ci.yml)

Әр push және pull request кезінде GitHub Actions екі жұмысты орындайды:

1. **test**: Python 3.12 орнатылады, тәуелділіктер жүктеледі, 13 pytest тесті іске қосылады
   (CRUD, валидация, 409/422/400 қателері, аутентификация, DB өшкенде 503, /metrics).
2. **build-scan-push** (тек test өтсе ғана басталады, `needs: test`):
   - **Build**: multi-stage Dockerfile бойынша кескін жиналады;
   - **Trivy scan**: кескін HIGH және CRITICAL осалдықтарға тексеріледі;
   - **Docker Hub login + Push**: тек `v*` тегінде орындалады (мысалы `v1.1.0`).

Push неге тек тегте орындалады: main-ге түскен әр commit Docker Hub-қа жіберілсе,
registry-де мағынасыз кескіндер көбейіп кетеді. Ал нұсқа тегі жасалғанда кескін
нақты нұсқа нөмірімен жарияланады (`autoservice-api:1.1.0`).

Docker Hub логині мен токені кодта сақталмайды. Олар репоның GitHub Secrets бөлімінде
тұрады (`DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`).

## CI қатені қалай ұстап алды (нақты мысал)

Бірінші іске қосуда (CI #1) `test_stats` тесті құлады: `assert 0 == 2`.
Себебі тест тапсырыстарды бір әріптік сипаттамамен ("А", "Б") қосқан,
ал API валидациясы description үшін кемінде 3 таңба талап етеді. Сондықтан тапсырыстар
422 қатесін алып, статистикаға түспеді. Тест түзетілгеннен кейін (CI #2) 13 тесттің бәрі өтті.
Қате production-ға жетпей, CI деңгейінде ұсталды.

## Нұсқалар (Registry)

| Нұсқа | Не бар |
|---|---|
| 1.0.0 | MVP: cars және orders CRUD, MinIO-ға файл жүктеу, /health, /metrics |
| 1.1.0 | /stats эндпоинті, API кілт, admin және viewer рөлдері |
| 1.2.0 | Әдейі «сынық» нұсқа: rollback сценарийін көрсету үшін |

## Rollback (4-сценарий)

1. `scripts/broken-release.ps1` 1.2.0 нұсқасын шығарады. Бұл нұсқа
   `--build-arg APP_MODULE=app.main:does_not_exist` параметрімен жиналады, яғни uvicorn
   жоқ модульді іздейді. Контейнер іске қосылмай, Restarting күйінде тұрады,
   ал Nginx 502 Bad Gateway қайтарады.
2. `scripts/rollback.ps1 -Version 1.1.0` қосымшаны алдыңғы тұрақты нұсқаға қайтарады.
3. Тексеру: /health 200 қайтарады және `"version": "1.1.0"` көрсетеді.

Registry-де ескі нұсқалар тегімен сақталатындықтан, rollback дегеніміз
жай ғана ескі тегке қайта ауысу.


## Дәлелдер (скриншоттар)

| Не көрсетеді | Файл |
|---|---|
| CI жасыл: test және build-scan-push | ![](ci-green.png) |
| build-scan-push қадамдары (Build, Trivy) | ![](ci-steps.png) |
| CI тарихы: #1 қызыл, түзетілгеннен кейін жасыл | ![](ci-runs.png) |
| v1.1.0 тегінде Docker Hub login мен Push орындалды | ![](ci-push-v1.1.0.png) |
| v1.1.0 релизі | ![](release-v1.1.0.png) |
| Docker Hub: 1.0.0 және 1.1.0 қатар тұр | ![](dockerhub-tags.png) |
