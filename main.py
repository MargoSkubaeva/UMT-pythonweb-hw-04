import argparse
import asyncio
import logging
from pathlib import Path
import shutil


# Налаштування логування
logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


async def copy_file(file_path: Path, output_folder: Path) -> None:
    """
    Асинхронно копіює файл у підпапку output_folder
    відповідно до його розширення.
    """
    try:
        # Отримуємо розширення файлу
        if file_path.suffix:
            extension = file_path.suffix.lower().lstrip(".")
        else:
            extension = "no_extension"

        # Створюємо папку для цього розширення
        target_folder = output_folder / extension
        target_folder.mkdir(parents=True, exist_ok=True)

        # Формуємо шлях призначення
        target_file = target_folder / file_path.name

        # Асинхронне копіювання через окремий потік
        await asyncio.to_thread(shutil.copy2, file_path, target_file)

    except Exception as error:
        logging.error(f"Помилка копіювання файлу {file_path}: {error}")


async def read_folder(source_folder: Path, output_folder: Path) -> None:
    """
    Асинхронно рекурсивно читає всі файли у source_folder
    та її підпапках і створює задачі на копіювання.
    """
    tasks = []

    try:
        for item in source_folder.iterdir():
            if item.is_dir():
                # Рекурсивно обходимо підпапки
                tasks.append(read_folder(item, output_folder))
            elif item.is_file():
                # Створюємо задачу на копіювання файлу
                tasks.append(copy_file(item, output_folder))

        if tasks:
            await asyncio.gather(*tasks)

    except Exception as error:
        logging.error(f"Помилка читання папки {source_folder}: {error}")


def parse_args():
    """
    Обробка аргументів командного рядка.
    """
    parser = argparse.ArgumentParser(
        description="Асинхронне сортування файлів за розширенням."
    )
    parser.add_argument(
        "source",
        type=str,
        help="Шлях до вихідної папки (source folder)"
    )
    parser.add_argument(
        "output",
        type=str,
        help="Шлях до папки призначення (output folder)"
    )
    return parser.parse_args()


async def main():
    """
    Головна асинхронна функція.
    """
    args = parse_args()

    source_folder = Path(args.source)
    output_folder = Path(args.output)

    # Перевірка source
    if not source_folder.exists():
        logging.error(f"Вихідна папка не існує: {source_folder}")
        print(f"Помилка: вихідна папка не існує: {source_folder}")
        return

    if not source_folder.is_dir():
        logging.error(f"Вказаний source не є папкою: {source_folder}")
        print(f"Помилка: source не є папкою: {source_folder}")
        return

    output_folder.mkdir(parents=True, exist_ok=True)

    await read_folder(source_folder, output_folder)
    print("Сортування файлів завершено успішно!")


if __name__ == "__main__":
    asyncio.run(main())