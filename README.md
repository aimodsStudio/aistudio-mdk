<!-- MOD_HEADER_START -->
# aistudio-mdk

Шаблон разработки модов для Minecraft Forge от студии **aimodsstudio** ([github.com/aimodsstudio/aistudio-mdk](https://github.com/aimodsstudio/aistudio-mdk)).

| | |
|---|---|
| Mod ID | `modtemplate` |
| Пакет | `dev.aistudioproj.modtemplate` |
| Главный класс | `ModTemplate` |
| Minecraft | 1.20.1 |
| Forge | 47.4.32 |
| Java | 17 |
<!-- MOD_HEADER_END -->

## Что нужно установить

- **JDK 17** (например, Temurin 17)
- **IntelliJ IDEA** (Community подойдёт)
- **Git**
- **Python 3.8+** (для скриптов из папки `tools/`; в Windows команда может называться `py` вместо `python`)

<!-- TEMPLATE_ONLY_START -->
## Создать новый мод из шаблона

1. На GitHub в репозитории `aistudio-mdk` нажмите **Use this template → Create a new repository**
   (в настройках репозитория шаблона должна быть включена галочка *Template repository*).
   Либо просто склонируйте шаблон:
   ```
   git clone https://github.com/aimodsstudio/aistudio-mdk.git my-mod
   cd my-mod
   ```
2. Запустите инициализацию:
   ```
   python tools/init_mod.py
   ```
3. Ответьте на вопросы:
   - `Mod Name` — человекочитаемое название, например `Super Magic`;
   - `mod_id` — предложится вариант в нижнем регистре без пробелов (`supermagic`), можно нажать Enter;
   - описание мода.
4. Скрипт покажет план изменений — подтвердите (`Y`). Он обновит `gradle.properties`, переименует пакет
   (`dev/aistudioproj/modtemplate` → `dev/aistudioproj/<mod_id>`), главный класс, папку `assets/<mod_id>`,
   `settings.gradle`, `SYSTEM_PROMPT.md` и этот README.
5. Закоммитьте результат: `git add -A && git commit -m "Init Super Magic"`.

> `mod_group_id` (Maven-координаты) скрипт не меняет — при необходимости поправьте его в `gradle.properties` вручную.

<!-- TEMPLATE_ONLY_END -->
## Открыть проект в IntelliJ IDEA

1. **File → Open** и выберите папку проекта (где лежит `build.gradle`). Если IDEA спросит — доверьте проект (*Trust Project*).
2. Убедитесь, что Gradle работает на JDK 17: **File → Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JVM**
   — выберите 17. То же в **File → Project Structure → Project SDK**.
3. Дождитесь синхронизации Gradle. Первый раз это долго (скачиваются Minecraft и Forge) — нужен интернет.
4. Запуск игры: в панели **Gradle** (справа) найдите задачу **runClient** и запустите её двойным кликом.
   Из консоли то же самое: `./gradlew runClient` (в Windows — `gradlew.bat runClient`).
   Рабочая папка игры — `run/` (в git не попадает).

## Генерация ресурсов (runData)

Модели, blockstates, рецепты и лут-таблицы мы **не пишем руками** — их создают генераторы из пакета `datagen`.

1. Запустите задачу **runData** (Gradle-панель или `./gradlew runData`).
2. Результат появится в `src/generated/resources/` — эту папку **коммитьте** в git.
3. После любого изменения реестров или генераторов запускайте `runData` заново, затем `runClient`.

Вручную по-прежнему правятся: `assets/<mod_id>/lang/en_us.json` и `ru_ru.json`, текстуры (`textures/item`, `textures/block`),
звуки, `mods.toml`, `pack.mcmeta`.

## Передать контекст Claude

1. Из корня проекта выполните:
   ```
   python tools/pack_for_claude.py
   ```
   Скрипт соберёт `build.gradle`, `gradle.properties` и все текстовые файлы из `src/main/java` и `src/main/resources`
   в один файл `claude_context.txt` и покажет число файлов и примерный размер в токенах.
2. На claude.ai создайте чат (или проект), вставьте в первое сообщение содержимое `SYSTEM_PROMPT.md`
   (часть ниже горизонтальной линии) и прикрепите `claude_context.txt`.
3. Опишите задачу. Claude ответит полными файлами с путями — копируйте их в проект целиком, заменяя старые.
4. Если Claude добавил контент (предметы, блоки) — запустите `runData`, положите нужные текстуры и проверьте игру через `runClient`.
5. Перед новым чатом или после больших изменений пересоберите `claude_context.txt` — файл в git не попадает (он в `.gitignore`).

## Работа вдвоём (git)

- Перед работой: `git pull`. Перед пушем: `runData`, затем коммит вместе с `src/generated/`.
- Разные задачи — в разных ветках (`feature/<название>`), слияние через pull request.
- Сгенерированные файлы при конфликтах не правьте вручную: решите конфликт в коде и перезапустите `runData`.

## Структура

```
src/main/java/dev/aistudioproj/modtemplate/
├── ModTemplate.java        главный класс (реестры, шины событий)
├── Config.java             конфиг
├── registry/               ModItems, ModBlocks, ModCreativeTabs
└── datagen/                DataGenerators + провайдеры моделей, рецептов, лута
src/main/resources/         mods.toml, pack.mcmeta, assets/<mod_id>/lang
src/generated/resources/    результат runData (не править вручную)
tools/                      init_mod.py, pack_for_claude.py
```

## Лицензия

Файлы MDK (`LICENSE.txt`, Gradle-обёртка) принадлежат Minecraft Forge и распространяются на условиях их лицензии.
Лицензия самого мода задаётся параметром `mod_license` в `gradle.properties` (по умолчанию — All Rights Reserved).
