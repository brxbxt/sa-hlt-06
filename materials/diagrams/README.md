# Диаграммы HLT-06

| Схема | Открыть | Исходники |
| --- | --- | --- |
| C1. Контекст системы | [PNG](контекстная_схема_HLT-06.png) | [Python](build_context_diagram.py) |
| C2. Монолит | [SVG](C2_монолит_HLT-06.svg) · [PNG](C2_монолит_HLT-06.png) | [Python](build_c2_monolith.py) |
| C2. Микросервисы | [SVG](C2_микросервисы_HLT-06.svg) · [PNG](C2_микросервисы_HLT-06.png) | [Python](build_c2_microservices.py) |
| Запись по ДМС | [PNG](sequence.png) | [PlantUML](sequence.puml) |
| ERD. Модель данных | [SVG](ERD_модель_данных_HLT-06.svg) · [PNG](ERD_модель_данных_HLT-06.png) | [PlantUML](ERD_модель_данных_HLT-06.puml) · [JSON](ERD_модель_данных_HLT-06.json) · [Python](build_erd.py) |

В SVG можно увеличить схему без потери качества. В полной ERD есть легенда и правила связи заявки с бронями.

Диаграмма последовательности взята из Word. Код PlantUML приведен к версии из ОМ2 с 19 шагами.

Для повторного построения C1, C2 и ERD нужны Python 3, Pillow и шрифты Arial и Arial Bold. В скриптах указаны пути к шрифтам для macOS. Запускать скрипты лучше в отдельной папке: результат сохраняется рядом со скриптом.
