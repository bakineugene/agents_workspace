# Источники и лицензии

Оригиналы статей из Metals сохранены без изменений по [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Русские материалы тетради написаны отдельно. Контрольные суммы находятся в pdf.sha256.

- [Wang Y., Karasev A., Jönsson P. G. (2019). An Investigation of Non-Metallic Inclusions in Different Ferroalloys using Electrolytic Extraction](https://doi.org/10.3390/met9060687).
- [Liu J., Tang H., Guo L., Zhang J. (2022). Effect of Deoxidizing and Alloying Routes on the Evolution of Non-Metallic Inclusions in 55SiCr Spring Steel](https://doi.org/10.3390/met12091531).
- [Zhai J., Shi C., Lang W., Zhao Y., Wang S. (2022). Effect of FeSi Alloy Additions and Calcium Treatment on Non-Metallic Inclusions in 304 Stainless Steel during AOD and LF Refining Process](https://doi.org/10.3390/met12081338).

## Каталоги навыков

При установке восемь выбранных папок дополняются файлами LICENSE-source по правилам skills.lock. Подробные привязки указаны в Zim/.agents/science-index.tsv.

- [K-Dense, Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb) — MIT. Включены scientific-critical-thinking, literature-review, citation-management, statistical-analysis, pymatgen.
- [BaratiLab, Materials Skills](https://github.com/BaratiLab/materials-skills/tree/fe9f6e22f9bb3726676ce71fe911acaf620bb060) — MIT. Включён materials-skills-guide.
- [MatSci AI Skills](https://github.com/hongyu-yu/matsci-ai-skills/tree/57d2fa9d9e68b939fd54798f7e18bb35f9096365) — MIT. Включены design-of-experiments и causal-inference-root-cause.

Загружаемые программы и библиотеки распространяются на условиях их правообладателей. Доступность инструкций не предоставляет лицензий на коммерческие инструменты.

## Электроника

Собственные навыки лежат в `profiles/electronics/.agents/skills`. Загрузчик собирает сторонние навыки с текстами лицензий по skills.lock. Локальные изменения Boardex хранятся в boardex.patch.

- [KiCad Happy, Andrew Klofas](https://github.com/aklofas/kicad-happy/tree/84dd153ff6bb4f9489d8d2d1876bdc94b338bda1/skills) · MIT. Включены 11 каталогов skills со скриптами и справочниками. Копии лицензии названы LICENSE-source.
- [KiCad Schematic Review, settchan2003](https://github.com/settchan2003-design/kicad-schematic-review-skill/tree/a25c34fe55bd9ce5f2218f833430b58f32b0d082) · MIT. Каталог kicad-schematic-review включает скрипты, требования, agents и references.
- [Boardex](https://github.com/ankayca/boardex/tree/ca12fea6bbd3b286a178142dfa9db4b9bc83cfc9/.cursor/skills/mcp-bench-session) · Apache-2.0. Адаптирован mcp-bench-session. Изменены предположения о настройке Cursor, порядок выбора устройства, границы действий и интерпретация диагностики.
- stm32-review, avr-simavr и logic-analyzer написаны для тетради. Внешние зависимости по выбору пользователя — [simavr](https://github.com/buserror/simavr), [Logic Analyzer MCP](https://github.com/sandraschi/logic-analyzer-mcp/tree/290dedf6c49a3ad1d3a18e1046f2383224dc2970) и серверы Boardex. Их исходники и двоичные файлы не входят в пакет.
