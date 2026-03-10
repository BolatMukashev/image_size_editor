#!/usr/bin/env python3
"""
Image Resizer TUI Application
Изменение размера изображений с помощью текстового интерфейса
"""

from pathlib import Path
from typing import Dict, Tuple
from PIL import Image
from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Input, RadioButton, RadioSet, Button, Static, Label
from textual.binding import Binding


class ImageResizerApp(App):
    """Приложение для изменения размера изображений"""

    CSS = """
    Screen {
        background: $surface;
    }

    #main-container {
        padding: 0 1;
        height: 100%;
        overflow-y: auto;
    }

    .section {
        margin: 0 0 1 0;
        padding: 0 1;
        border: solid $primary;
        height: auto;
    }

    .section-title {
        text-style: bold;
        color: $accent;
    }

    Input {
        margin: 0;
    }

    RadioSet {
        padding: 0 1;
        height: auto;
    }

    RadioButton {
        height: 1;
        margin: 0;
    }

    .controls-row {
        height: auto;
    }

    .control-column {
        width: 1fr;
        height: auto;
    }

    Button {
        margin: 1 0 0 0;
        width: 100%;
    }

    #status {
        margin: 1 0 0 0;
        padding: 0 1;
        background: $panel;
        color: $text;
        height: 3;
    }

    .success {
        color: $success;
    }

    .error {
        color: $error;
    }

    .warning {
        color: $warning;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Выход"),
        Binding("ctrl+c", "quit", "Выход"),
    ]

    # Таблица разрешений: (формат, ориентация, dpi) -> (ширина, высота)
    RESOLUTIONS: Dict[Tuple[str, str, str], Tuple[int, int]] = {
        ("10х15", "вертикально", "300"): (1181, 1772),
        ("10х15", "горизонтально", "300"): (1772, 1181),
        ("10х15", "вертикально", "600"): (2362, 3544),
        ("10х15", "горизонтально", "600"): (3544, 2362),
        ("13х18", "вертикально", "300"): (1535, 2126),
        ("13х18", "горизонтально", "300"): (2126, 1535),
        ("13х18", "вертикально", "600"): (3070, 4252),
        ("13х18", "горизонтально", "600"): (4252, 3070),
        ("А5", "вертикально", "300"): (1772, 2480),
        ("А5", "горизонтально", "300"): (2480, 1772),
        ("А5", "вертикально", "600"): (3544, 4960),
        ("А5", "горизонтально", "600"): (4960, 3544),
        ("А4", "вертикально", "300"): (2480, 3508),
        ("А4", "горизонтально", "300"): (3508, 2480),
        ("А4", "вертикально", "600"): (4960, 7016),
        ("А4", "горизонтально", "600"): (7016, 4960),
        ("А3", "вертикально", "300"): (3508, 4961),
        ("А3", "горизонтально", "300"): (4961, 3508),
        ("А3", "вертикально", "600"): (7016, 9922),
        ("А3", "горизонтально", "600"): (9922, 7016),
        # Бейджик 8.5х5.4 см
        ("8,5х5,4 (бейджик)", "вертикально", "300"): (638, 1004),
        ("8,5х5,4 (бейджик)", "горизонтально", "300"): (1004, 638),
        ("8,5х5,4 (бейджик)", "вертикально", "600"): (1276, 2008),
        ("8,5х5,4 (бейджик)", "горизонтально", "600"): (2008, 1276),
        # Визитка 9х5 см
        ("9х5 (визитка)", "вертикально", "300"): (591, 1063),
        ("9х5 (визитка)", "горизонтально", "300"): (1063, 591),
        ("9х5 (визитка)", "вертикально", "600"): (1181, 2126),
        ("9х5 (визитка)", "горизонтально", "600"): (2126, 1181),
    }

    def compose(self) -> ComposeResult:
        """Создание интерфейса"""
        yield Header()
        
        with Container(id="main-container"):
            with Vertical(classes="section"):
                yield Label("Путь к изображению или папке:", classes="section-title")
                yield Input(placeholder="Введите путь...", id="path-input")

            with Horizontal(classes="controls-row"):
                with Vertical(classes="section control-column"):
                    yield Label("Формат:", classes="section-title")
                    with RadioSet(id="format-radio"):
                        yield RadioButton("8,5х5,4 (бейджик)")
                        yield RadioButton("9х5 (визитка)")
                        yield RadioButton("10х15")
                        yield RadioButton("13х18")
                        yield RadioButton("А5")
                        yield RadioButton("А4", value=True)
                        yield RadioButton("А3")

                with Vertical(classes="section control-column"):
                    yield Label("Ориентация:", classes="section-title")
                    with RadioSet(id="orientation-radio"):
                        yield RadioButton("Вертикально", value=True)
                        yield RadioButton("Горизонтально")

                with Vertical(classes="section control-column"):
                    yield Label("Разрешение:", classes="section-title")
                    with RadioSet(id="dpi-radio"):
                        yield RadioButton("DPI 300", value=True)
                        yield RadioButton("DPI 600")

            yield Button("Обработать", variant="primary", id="process-btn")
            yield Static("Готов к работе", id="status")

        yield Footer()

    def get_selected_format(self) -> str:
        """Получить выбранный формат"""
        format_radio = self.query_one("#format-radio", RadioSet)
        pressed = format_radio.pressed_button
        if pressed:
            label = pressed.label.plain
            return label
        return "А4"

    def get_selected_orientation(self) -> str:
        """Получить выбранную ориентацию"""
        orient_radio = self.query_one("#orientation-radio", RadioSet)
        pressed = orient_radio.pressed_button
        if pressed:
            label = pressed.label.plain.lower()
            return "вертикально" if "верт" in label else "горизонтально"
        return "вертикально"

    def get_selected_dpi(self) -> str:
        """Получить выбранное DPI"""
        dpi_radio = self.query_one("#dpi-radio", RadioSet)
        pressed = dpi_radio.pressed_button
        if pressed:
            label = pressed.label.plain
            return "600" if "600" in label else "300"
        return "300"

    def get_target_resolution(self) -> Tuple[int, int]:
        """Получить целевое разрешение на основе выбранных параметров"""
        format_val = self.get_selected_format()
        orientation = self.get_selected_orientation()
        dpi = self.get_selected_dpi()
        
        key = (format_val, orientation, dpi)
        return self.RESOLUTIONS.get(key, (2480, 3508))

    def update_status(self, message: str, status_type: str = "info"):
        """Обновить статус-бар"""
        status = self.query_one("#status", Static)
        status.update(message)
        status.remove_class("success", "error", "warning")
        if status_type in ["success", "error", "warning"]:
            status.add_class(status_type)

    def resize_image(self, image_path: Path, output_path: Path, target_size: Tuple[int, int], dpi: int) -> bool:
        """Изменить размер одного изображения"""
        try:
            with Image.open(image_path) as img:
                # Конвертируем в RGB если необходимо
                if img.mode in ('RGBA', 'LA', 'P'):
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = rgb_img
                elif img.mode != 'RGB':
                    img = img.convert('RGB')

                # Растягиваем изображение до точных размеров (без сохранения пропорций)
                resized_img = img.resize(target_size, Image.Resampling.LANCZOS)
                
                # Сохраняем с указанным DPI
                resized_img.save(output_path, 'JPEG', quality=95, dpi=(dpi, dpi))
                return True
                
        except Exception as e:
            self.update_status(f"Ошибка при обработке {image_path.name}: {str(e)}", "error")
            return False

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Обработка нажатия кнопки"""
        if event.button.id == "process-btn":
            self.process_images()

    def process_images(self) -> None:
        """Обработать изображения"""
        path_input = self.query_one("#path-input", Input)
        input_path = path_input.value.strip()

        if not input_path:
            self.update_status("Ошибка: укажите путь к файлу или директории", "error")
            return

        # Удаляем кавычки из пути (если есть)
        input_path = input_path.strip('"').strip("'")
        
        path = Path(input_path).expanduser()

        if not path.exists():
            self.update_status(f"Ошибка: путь {input_path} не существует", "error")
            return

        target_size = self.get_target_resolution()
        dpi_value = int(self.get_selected_dpi())
        
        self.update_status(f"Целевое разрешение: {target_size[0]}x{target_size[1]} px, DPI: {dpi_value}", "info")

        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
        processed = 0
        failed = 0

        if path.is_file():
            # Обработка одного файла
            if path.suffix.lower() not in image_extensions:
                self.update_status(f"Ошибка: {path.name} не является изображением", "error")
                return

            # Перезаписываем оригинал
            if self.resize_image(path, path, target_size, dpi_value):
                processed += 1
                self.update_status(
                    f"✓ Готово! Обработано: 1 файл",
                    "success"
                )
            else:
                failed += 1

        elif path.is_dir():
            # Обработка всех изображений в директории
            image_files = [f for f in path.iterdir() 
                          if f.is_file() and f.suffix.lower() in image_extensions]

            if not image_files:
                self.update_status(f"Ошибка: в директории {path} не найдено изображений", "warning")
                return

            for image_file in image_files:
                # Перезаписываем оригинал
                if self.resize_image(image_file, image_file, target_size, dpi_value):
                    processed += 1
                else:
                    failed += 1

            if processed > 0:
                status_msg = f"✓ Готово! Обработано: {processed} файл(ов)"
                if failed > 0:
                    status_msg += f", ошибок: {failed}"
                self.update_status(status_msg, "success" if failed == 0 else "warning")
            else:
                self.update_status("Ошибка: не удалось обработать ни одного файла", "error")


def main():
    """Запуск приложения"""
    app = ImageResizerApp()
    app.run()


if __name__ == "__main__":
    main()