#!/usr/bin/env python3
"""
init_mod.py - интерактивная инициализация НОВОГО мода из шаблона aistudio-mdk.

Спрашивает название мода, mod_id и описание, после чего автоматически:
  * обновляет mod_id / mod_name / mod_description в gradle.properties;
  * переименовывает последний сегмент пакета (dev/aistudioproj/<старый id> -> dev/aistudioproj/<новый id>),
    правит package/import во всех .java файлах и переименовывает главный класс (ModTemplate -> SuperMagic);
  * переименовывает папки ресурсов assets/<id> и data/<id> (в src/main/resources и src/generated/resources)
    и правит ключи/названия в json-файлах;
  * обновляет rootProject.name в settings.gradle, README.md и SYSTEM_PROMPT.md.

Запуск:
    python tools/init_mod.py                      # Windows: py tools/init_mod.py

Для автоматического запуска без вопросов:
    python tools/init_mod.py --name "Super Magic" --id supermagic --desc "Описание" --yes

Только стандартная библиотека Python 3.8+. Запускать один раз сразу после клонирования шаблона
(повторный запуск тоже безопасен: старые значения определяются из текущего состояния проекта).
"""

import argparse
import re
import shutil
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAVA_DIR = ROOT / "src" / "main" / "java"
RESOURCE_ROOTS = [ROOT / "src" / "main" / "resources", ROOT / "src" / "generated" / "resources"]
RESOURCE_TEXT_EXT = {".json", ".mcmeta", ".toml", ".cfg"}

JAVA_KEYWORDS = {
    "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class", "const",
    "continue", "default", "do", "double", "else", "enum", "extends", "final", "finally", "float",
    "for", "goto", "if", "implements", "import", "instanceof", "int", "interface", "long", "native",
    "new", "package", "private", "protected", "public", "return", "short", "static", "strictfp",
    "super", "switch", "synchronized", "this", "throw", "throws", "transient", "try", "void",
    "volatile", "while", "true", "false", "null", "var", "record", "yield", "_",
}
RESERVED_MOD_IDS = {"minecraft", "forge", "fml", "neoforge", "java", "mod"}
# Имена, которые нельзя использовать для главного класса (конфликт с соседними классами/импортами)
RESERVED_CLASS_NAMES = {
    "Config", "ModItems", "ModBlocks", "ModCreativeTabs", "DataGenerators", "Mod", "Item", "Block",
    "Logger", "Dist", "IEventBus", "MinecraftForge", "ModConfig", "LogUtils", "SubscribeEvent",
}
MOD_ID_RE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")


# ----------------------------------------------------------------------------------------------
# Вспомогательные функции
# ----------------------------------------------------------------------------------------------

def setup_console():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


def read_text(path):
    """Читает UTF-8 без изменения переводов строк."""
    return path.read_bytes().decode("utf-8")


def write_text(path, text):
    path.write_bytes(text.encode("utf-8"))


def ascii_fold(text):
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def suggest_mod_id(name):
    candidate = re.sub(r"[^a-z0-9]", "", ascii_fold(name).lower())
    candidate = re.sub(r"^[0-9]+", "", candidate)
    return candidate[:64]


def suggest_class_name(name, mod_id):
    parts = [p for p in re.split(r"[^A-Za-z0-9]+", ascii_fold(name)) if p]
    cls = "".join(p[0].upper() + p[1:] for p in parts)
    cls = re.sub(r"^[0-9]+", "", cls)
    if not cls:
        cls = "".join(p.capitalize() for p in mod_id.split("_") if p)
    if cls in RESERVED_CLASS_NAMES or cls.lower() in JAVA_KEYWORDS:
        cls += "Mod"
    return cls


def validate_mod_id(mod_id):
    if not MOD_ID_RE.match(mod_id):
        return "mod_id должен соответствовать [a-z][a-z0-9_]{1,63}: строчные латинские буквы, цифры, '_', начинается с буквы."
    if mod_id in JAVA_KEYWORDS:
        return "'%s' - зарезервированное слово Java, оно не подойдёт для имени пакета." % mod_id
    if mod_id in RESERVED_MOD_IDS:
        return "'%s' - зарезервированный идентификатор." % mod_id
    return None


def validate_name(name):
    if not name.strip():
        return "Название не может быть пустым."
    if '"' in name or "\\" in name or "'''" in name or any(ord(c) < 32 for c in name):
        return 'Название не должно содержать кавычки ("), обратный слеш и управляющие символы.'
    return None


def validate_description(desc):
    if "'''" in desc or any(ord(c) < 32 for c in desc):
        return "Описание не должно содержать ''' и управляющие символы."
    return None


def validate_class_name(cls):
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", cls) or cls in JAVA_KEYWORDS:
        return "Некорректное имя класса: %s" % cls
    if cls in RESERVED_CLASS_NAMES:
        return "Имя класса %s конфликтует с другими классами шаблона." % cls
    return None


def encode_properties_value(value):
    """gradle.properties читается как ISO-8859-1, поэтому не-ASCII символы пишем как \\uXXXX."""
    out = []
    for ch in value.replace("\\", "\\\\"):
        code = ord(ch)
        if code > 126:
            if code > 0xFFFF:
                code -= 0x10000
                out.append("\\u%04x\\u%04x" % (0xD800 + (code >> 10), 0xDC00 + (code & 0x3FF)))
            else:
                out.append("\\u%04x" % code)
        else:
            out.append(ch)
    return "".join(out)


def decode_properties_value(value):
    value = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), value)
    value = value.replace("\\n", "\n")
    return value.replace("\\\\", "\\")


def get_property(text, key):
    match = re.search(r"^%s=(.*)$" % re.escape(key), text, flags=re.M)
    return decode_properties_value(match.group(1).rstrip("\r")) if match else None


def set_property(text, key, value):
    pattern = re.compile(r"^%s=.*?(\r?)$" % re.escape(key), flags=re.M)
    if not pattern.search(text):
        raise RuntimeError("В gradle.properties не найдена строка %s=" % key)
    return pattern.sub(lambda m: "%s=%s%s" % (key, encode_properties_value(value), m.group(1)), text, count=1)


def bounded(word):
    """Регулярка: слово целиком (не часть другого идентификатора)."""
    return re.compile(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(word))


def find_main_class():
    """Находит класс с @Mod(...) -> (пакет, имя класса, путь к файлу)."""
    found = []
    for path in sorted(JAVA_DIR.rglob("*.java")):
        text = read_text(path)
        if re.search(r"^\s*@Mod\(", text, flags=re.M):
            pkg = re.search(r"^\s*package\s+([\w.]+)\s*;", text, flags=re.M)
            if pkg:
                found.append((pkg.group(1), path.stem, path))
    if len(found) != 1:
        raise RuntimeError("Ожидался ровно один главный класс с @Mod(...), найдено: %d" % len(found))
    return found[0]


def prune_empty_dirs(start, stop):
    current = start
    while current != stop and current.is_dir() and not any(current.iterdir()):
        current.rmdir()
        current = current.parent


def ask(prompt, default=None, validator=None):
    while True:
        suffix = " [%s]" % default if default else ""
        try:
            value = input("%s%s: " % (prompt, suffix)).strip()
        except EOFError:
            print("\nВвод прерван.")
            sys.exit(1)
        if not value and default is not None:
            value = default
        error = validator(value) if validator else None
        if not value and not error:
            error = "Значение обязательно."
        if error:
            print("  ! %s" % error)
            continue
        return value


# ----------------------------------------------------------------------------------------------
# Основная логика
# ----------------------------------------------------------------------------------------------

def collect_text_files():
    """Все текстовые файлы, где нужны замены: (путь, вид) где вид = java | resource | doc."""
    files = []
    if JAVA_DIR.is_dir():
        files += [(p, "java") for p in JAVA_DIR.rglob("*.java")]
    for base in RESOURCE_ROOTS:
        if base.is_dir():
            files += [(p, "resource") for p in base.rglob("*")
                      if p.is_file() and p.suffix.lower() in RESOURCE_TEXT_EXT]
    for doc in ("SYSTEM_PROMPT.md", "README.md"):
        if (ROOT / doc).is_file():
            files.append((ROOT / doc, "doc"))
    return files


def transform(text, kind, old, new):
    """Применяет замены к содержимому файла."""
    if kind in ("java", "resource"):
        if old["pkg"] != new["pkg"]:
            text = re.sub(r"(?<![\w.])%s(?!\w)" % re.escape(old["pkg"]), new["pkg"].replace("\\", "\\\\"), text)
    if old["class"] != new["class"]:
        text = bounded(old["class"]).sub(new["class"], text)
    if old["id"] != new["id"]:
        text = bounded(old["id"]).sub(new["id"], text)
    if old["name"] != new["name"] and kind in ("resource", "doc"):
        text = text.replace(old["name"], new["name"])
    return text


def update_readme(new, props):
    path = ROOT / "README.md"
    if not path.is_file():
        return False
    text = read_text(path)
    header = (
        "<!-- MOD_HEADER_START -->\n"
        "# {name}\n\n"
        "{desc}\n\n"
        "| | |\n|---|---|\n"
        "| Mod ID | `{id}` |\n"
        "| Пакет | `{pkg}` |\n"
        "| Главный класс | `{cls}` |\n"
        "| Minecraft | {mc} |\n"
        "| Forge | {forge} |\n"
        "| Java | 17 |\n"
        "<!-- MOD_HEADER_END -->"
    ).format(name=new["name"], desc=new["desc"].replace("\n", "  \n"), id=new["id"], pkg=new["pkg"],
             cls=new["class"], mc=props.get("minecraft_version", "?"), forge=props.get("forge_version", "?"))
    text = re.sub(r"<!-- MOD_HEADER_START -->.*?<!-- MOD_HEADER_END -->", lambda m: header, text, flags=re.S)
    text = re.sub(r"<!-- TEMPLATE_ONLY_START -->.*?<!-- TEMPLATE_ONLY_END -->\n*", "", text, flags=re.S)
    write_text(path, text)
    return True


def main():
    setup_console()
    parser = argparse.ArgumentParser(description="Инициализация нового мода из шаблона aistudio-mdk")
    parser.add_argument("--name", help="название мода (Mod Name)")
    parser.add_argument("--id", dest="mod_id", help="mod_id")
    parser.add_argument("--desc", help="описание мода")
    parser.add_argument("--class", dest="cls", help="имя главного класса (по умолчанию из названия)")
    parser.add_argument("-y", "--yes", action="store_true", help="не спрашивать подтверждение")
    args = parser.parse_args()

    props_path = ROOT / "gradle.properties"
    if not props_path.is_file() or not JAVA_DIR.is_dir():
        print("Ошибка: запускайте скрипт из проекта aistudio-mdk (нет gradle.properties или src/main/java).")
        return 1
    props_text = read_text(props_path)

    old_pkg, old_class, main_file = find_main_class()
    old = {
        "id": get_property(props_text, "mod_id"),
        "name": get_property(props_text, "mod_name"),
        "pkg": old_pkg,
        "class": old_class,
    }
    if not old["id"] or not old["name"]:
        print("Ошибка: в gradle.properties не найдены mod_id / mod_name.")
        return 1
    current_desc = get_property(props_text, "mod_description") or ""

    print("=== Инициализация нового мода из aistudio-mdk ===")
    print("Сейчас: %s (mod_id=%s, пакет %s)\n" % (old["name"], old["id"], old["pkg"]))

    # --- ввод данных ---
    name = args.name if args.name is not None else ask("Mod Name (например, Super Magic)", validator=validate_name)
    error = validate_name(name)
    if error:
        print("Ошибка: " + error)
        return 1
    name = name.strip()

    suggested_id = suggest_mod_id(name)
    if args.mod_id is not None:
        mod_id = args.mod_id.strip()
    else:
        mod_id = ask("mod_id", default=suggested_id or None, validator=lambda v: validate_mod_id(v) if v else None)
    error = validate_mod_id(mod_id)
    if error:
        print("Ошибка: " + error)
        return 1

    if args.desc is not None:
        desc = args.desc.strip()
    else:
        desc = ask("Описание", default=current_desc or "Created by aimodsstudio/Itry", validator=validate_description)
    error = validate_description(desc)
    if error:
        print("Ошибка: " + error)
        return 1

    cls = args.cls.strip() if args.cls else suggest_class_name(name, mod_id)
    error = validate_class_name(cls)
    if error:
        print("Ошибка: " + error)
        return 1

    pkg_parts = old["pkg"].split(".")
    new_pkg = ".".join(pkg_parts[:-1] + [mod_id]) if len(pkg_parts) > 1 else mod_id
    new = {"id": mod_id, "name": name, "desc": desc, "pkg": new_pkg, "class": cls}

    # --- проверка конфликтов ---
    old_pkg_dir = JAVA_DIR.joinpath(*old["pkg"].split("."))
    new_pkg_dir = JAVA_DIR.joinpath(*new_pkg.split("."))
    if new_pkg != old["pkg"] and new_pkg_dir.exists():
        print("Ошибка: папка %s уже существует." % new_pkg_dir.relative_to(ROOT).as_posix())
        return 1
    moves = []
    for base in RESOURCE_ROOTS:
        for sub in ("assets", "data"):
            src = base / sub / old["id"]
            dst = base / sub / mod_id
            if src.is_dir() and old["id"] != mod_id:
                if dst.exists():
                    print("Ошибка: папка %s уже существует." % dst.relative_to(ROOT).as_posix())
                    return 1
                moves.append((src, dst))

    # --- план ---
    print("\nПлан изменений:")
    print("  Mod Name:       %s -> %s" % (old["name"], name))
    print("  mod_id:         %s -> %s" % (old["id"], mod_id))
    print("  Пакет:          %s -> %s" % (old["pkg"], new_pkg))
    print("  Главный класс:  %s -> %s" % (old["class"], cls))
    print("  Описание:       %s" % desc)
    for src, dst in moves:
        print("  Папка:          %s -> %s" % (src.relative_to(ROOT).as_posix(), dst.relative_to(ROOT).as_posix()))
    if not args.yes:
        answer = input("\nПрименить? [Y/n]: ").strip().lower()
        if answer not in ("", "y", "yes", "д", "да"):
            print("Отменено, ничего не изменено.")
            return 0

    # --- 1. gradle.properties ---
    props_text = set_property(props_text, "mod_id", mod_id)
    props_text = set_property(props_text, "mod_name", name)
    props_text = set_property(props_text, "mod_description", desc)
    write_text(props_path, props_text)

    # --- 2. содержимое файлов (до переноса папок) ---
    changed = 0
    for path, kind in collect_text_files():
        original = read_text(path)
        updated = transform(original, kind, old, new)
        if updated != original:
            write_text(path, updated)
            changed += 1

    # --- 3. пакет и главный класс ---
    if new_pkg != old["pkg"]:
        new_pkg_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(old_pkg_dir), str(new_pkg_dir))
        prune_empty_dirs(old_pkg_dir.parent, JAVA_DIR)
    if cls != old["class"]:
        old_file = new_pkg_dir / (old["class"] + ".java")
        if old_file.is_file():
            old_file.rename(new_pkg_dir / (cls + ".java"))

    # --- 4. ресурсы ---
    for src, dst in moves:
        shutil.move(str(src), str(dst))

    # --- 5. settings.gradle ---
    settings = ROOT / "settings.gradle"
    if settings.is_file():
        text = read_text(settings)
        text = re.sub(r"(rootProject\.name\s*=\s*)(['\"]).*?\2", lambda m: "%s'%s'" % (m.group(1), mod_id), text)
        write_text(settings, text)

    # --- 6. README.md ---
    props_for_readme = {k: get_property(props_text, k) for k in ("minecraft_version", "forge_version")}
    readme_updated = update_readme(new, props_for_readme)

    print("\nГотово! Обновлено файлов с кодом/ресурсами/документацией: %d%s." %
          (changed, ", README.md обновлён" if readme_updated else ""))
    print("Дальше:")
    print("  1. Откройте проект в IntelliJ IDEA и дождитесь синхронизации Gradle.")
    print("  2. Запустите задачу runData, затем runClient.")
    print("  3. Закоммитьте изменения: git add -A && git commit -m \"Init %s\"" % name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
