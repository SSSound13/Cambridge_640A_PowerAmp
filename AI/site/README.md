# GitHub Pages / Сайт проекта

Сайт показывает русскую и английскую версии README, два PDF-руководства и BOM в Excel из `doc`. Кнопка на главной скачивает ZIP из `KiCad Project/production` по прежнему адресу. Исходные материалы руководств находятся в `AI/history/main-board-documents`.

Локальная сборка: установить `markdown2`, выполнить `python AI/scripts/build_site.py`. Результат — `_site/`. В GitHub Actions эта команда выполняется автоматически после изменений в main; готовый каталог публикуется через Pages artifact.

Для первого запуска в Settings → Pages выбрать Source: **GitHub Actions**. Настройка Pages требует административных прав и разрешения Pages write у используемого токена. После включения повторно запустить workflow **Publish project documentation**.

## English

The site publishes both README versions, the two PDF guides and the Excel BOM from `doc`. The home page button downloads the ZIP from `KiCad Project/production` at its existing URL. Guide sources are in `AI/history/main-board-documents`.

Install `markdown2` and run `python AI/scripts/build_site.py` to build `_site/`. The GitHub Actions workflow runs the same command on changes to main, uploads a Pages artifact and deploys it.

For the first deployment, select **GitHub Actions** as the source under Settings → Pages, then run **Publish project documentation**. Enabling Pages requires administrative access and Pages write permission on the token performing that operation.
