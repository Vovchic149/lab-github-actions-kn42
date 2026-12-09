# Звіт до роботи
## Тема: Автоматизація запуску тестів через GitHub Actions
### Мета роботи: навчитися створювати Workflow в GitHub Actions (з шаблону та вручну), запускати їх при push, вручну з параметрами і за розкладом, використовувати кілька завдань, умови `if` та бейджі статусу.

**Виконав:** студент групи КН-42 Бейгул Володимир

---
### Виконання роботи

#### 1. Перший Workflow з шаблону
1. У вкладці `Actions` вибрано шаблон **Python application** і натиснуто `Configure`.
2. Назву змінено на `Tests` (змінна `name`), файл закомічено як [`.github/workflows/python-app.yml`](../.github/workflows/python-app.yml).
3. ⭐ Що робить шаблон:
   - `on: push / pull_request` — запуск при кожному push і pull request у гілку `main`;
   - `permissions: contents: read` — workflow може лише читати репозиторій;
   - `runs-on: ubuntu-latest` — завдання виконується на віртуальній машині з Ubuntu;
   - `actions/checkout` завантажує код, `actions/setup-python` встановлює Python;
   - `pip install ...` встановлює залежності, `flake8` перевіряє синтаксис, `pytest` запускає тести.

Усі запуски: [вкладка Actions](https://github.com/Vovchic149/lab-github-actions-kn42/actions).

#### 2. Редагування Workflow
Додано крок, який запускає Python-файл лабораторної, і ⭐ крок, який запускає програму з попередніх занять ([`lab.py`](./lab.py), клас `Student` з ООП), та інтеграційні тести з попередньої роботи:
```yml
- name: Run Python
  run: |
    python ./08_github_actions/lab.py

- name: Test with pytest
  run: |
    cd 04_integration_testing
    pytest -v
```
Крок тестів запускає тести всіх чотирьох попередніх робіт (`01_general_and_unittest` … `04_integration_testing`). Також додано кроки покриття коду (`coverage run`, `coverage xml`), а окремий Workflow **Coverage** ([`coverage.yml`](../.github/workflows/coverage.yml)) перевіряє поріг покриття 90%. Звіт зберігається як артефакт `coverage-report`, а за наявності секрету `CODECOV_TOKEN` відсилається в Codecov.

Запуски: [Tests](https://github.com/Vovchic149/lab-github-actions-kn42/actions/workflows/python-app.yml) — усі завершились успішно ✅.

#### 3. Запуск вручну та за розкладом (cron)
Файл [`.github/workflows/manual.yml`](../.github/workflows/manual.yml):
```yml
on:
  workflow_dispatch:
    inputs:
      name:
        description: "Кого привітати"
        default: "Executer"
      run_tests:
        description: "Запустити тести?"
        type: boolean
        default: true
  schedule:
    - cron: '0 14 * * 3'
```
- ⭐ при ручному запуску передаються **два параметри**: `name` (рядок) і `run_tests` (галочка);
- параметр `name` передається в програму: `python lab.py "${{ github.event.inputs.name }}"`;
- ⭐ розклад `0 14 * * 3` означає **щосереди о 14:00 UTC** (перевірено на crontab.guru). Workflow виконано один раз, щоб не витрачати безкоштовні хвилини.

Запуски: [Manual workflow](https://github.com/Vovchic149/lab-github-actions-kn42/actions/workflows/manual.yml).

#### 4. Кілька Workflow та кілька завдань
- ⭐ У репозиторії чотири файли в `.github/workflows/`, тому у вкладці `Actions` видно чотири Workflow: **Tests**, **Coverage**, **Manual workflow**, **Multiple jobs**.
- ⭐ Файл [`.github/workflows/multi_jobs.yml`](../.github/workflows/multi_jobs.yml) містить кілька завдань:
  - `name_one` і `name_two` виконуються паралельно;
  - `summary` чекає на обидва (`needs: [name_one, name_two]`);
  - `python_versions` за допомогою `matrix` запускає програму на Python 3.11, 3.12 і 3.13.
```yml
jobs:
  name_one:
    name: Run first Job
    runs-on: ubuntu-latest
    steps:
      - name: First
        run: echo "First job ..."
  name_two:
    name: Run Second Job
    runs-on: ubuntu-latest
    steps:
      - name: Second
        run: echo "Second job ..."
```
Запуски: [Multiple jobs](https://github.com/Vovchic149/lab-github-actions-kn42/actions/workflows/multi_jobs.yml).

#### 5. Умови `if`
⭐ Власні умови:
```yml
# крок виконується лише коли ім'я змінено зі значення за замовчуванням
- name: Send greeting
  if: github.event.inputs.name != 'Executer' && github.event_name == 'workflow_dispatch'
  run: echo "Hello ${{ github.event.inputs.name }}"

# крок лише для запуску за розкладом
- name: Scheduled run
  if: github.event_name == 'schedule'

# ціле завдання пропускається, якщо зняти галочку run_tests
tests:
  if: github.event_name == 'schedule' || github.event.inputs.run_tests == 'true'

# завдання лише при ручному запуску (при push пропускається)
manual_only:
  if: github.event_name == 'workflow_dispatch'
```
Пропущені кроки й завдання позначаються у вкладці `Actions` сірим значком ⊘.


#### 6. Бейджі та статуси
Бейджі отримано через `Actions -> Workflow -> ... -> Create status badge` і вставлено в перший рядок [головного README](../README.md):

[![Tests](https://github.com/Vovchic149/lab-github-actions-kn42/actions/workflows/python-app.yml/badge.svg)](https://github.com/Vovchic149/lab-github-actions-kn42/actions/workflows/python-app.yml)
[![Coverage](https://github.com/Vovchic149/lab-github-actions-kn42/actions/workflows/coverage.yml/badge.svg)](https://github.com/Vovchic149/lab-github-actions-kn42/actions/workflows/coverage.yml)

---
### Висновок:
- **Що зроблено:** створено чотири Workflow: `Tests` (з шаблону, лінтер, програма, тести всіх робіт), `Coverage` (покриття з порогом 90%), `Manual workflow` (ручний запуск з параметрами та cron) і `Multiple jobs` (кілька завдань, залежності, matrix). Додано умови `if` і бейджі статусу.
- **Чи досягнуто мети:** так. Тести з роботи «Інтеграційне тестування» тепер запускаються автоматично при кожному push.
- **Нові знання:** синтаксис YAML для GitHub Actions, тригери `push`, `workflow_dispatch`, `schedule`, вхідні параметри, `needs`, `matrix`, умови `if`, артефакти, бейджі.
- **Чи виконано всі завдання:** так, основні та ⭐. Інтеграцію з Codecov підготовлено, вона вмикається після додавання секрету `CODECOV_TOKEN`.
- **Складності:** у прикладі з методички в завдань немає `runs-on`, без якого Workflow не запускається, тому його додано до кожного завдання.
- **Feedback:** робота цікава, бо одразу видно результат у вкладці `Actions`.
- **Suggestions:** додати приклад з `secrets` і деплоєм на GitHub Pages.
