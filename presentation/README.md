# Рабочая тетрадь технолога

[Готовые 15 слайдов](../Zim/Главная/Тетрадь-технолога.pdf) · [Заметки для показа](NOTES.md)

В просмотрщике PDF можно перейти по синим ссылкам в оглавлении и памятке. Для показа используй полноэкранный режим и стрелки. Номера страниц статьи и презентации различаются.

## Сборка

В корне репозитория запусти `make -C presentation`. Понадобятся Make, XeLaTeX, Beamer, polyglossia, fontspec, anyfontsize, TikZ и шрифты DejaVu Sans. Два прохода XeLaTeX формируют нумерацию и внутренние переходы. Результат копируется из build/main.pdf в Zim/Главная/Тетрадь-технолога.pdf. Пользователю готовой тетради TeX не требуется.

Оформление основано на локальном проекте background_agents_show. Содержание разбито по файлам slides/start.tex, slides/paper.tex и slides/practice.tex.

## Источники

- Страницы тетради «С чего начать», «Perplexity», «Codex», «Навыки», «Промпты» и «Статьи → Последовательность».
- [Liu J., Tang H., Guo L., Zhang J. (2022). Effect of Deoxidizing and Alloying Routes on the Evolution of Non-Metallic Inclusions in 55SiCr Spring Steel](https://doi.org/10.3390/met12091531). Взяты увеличенные фрагменты первого ряда рисунков 3 и 6 со страниц 5 и 9 оригинала. Схемы приведены на с. 3, выводы на с. 13. Лицензия [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Оригинальный PDF берётся из тетради при сборке.
- [Описание поиска Perplexity](https://www.perplexity.ai/hub) и [Codex CLI](https://developers.openai.com/codex/cli/).
