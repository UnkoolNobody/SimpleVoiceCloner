VoiceCloner – портативная система клонирования голоса / Portable Voice Cloning System

🇷🇺 Русский

Описание

VoiceCloner – это программа для синтеза речи с возможностью клонирования голоса на основе модели XTTS v2. Она позволяет преобразовать текст в речь, используя эталонную аудиозапись голоса, и не требует подключения к интернету после установки зависимостей. Программа полностью портативна: включает собственную версию Python 3.10 и все необходимые библиотеки, не требует установки в систему и может быть запущена с USB-накопителя.



Возможности

Запись эталонного голоса через микрофон.



Клонирование голоса и синтез речи из текста (поддерживается русский и другие языки).



Обработка одиночных текстовых файлов и пакетный режим (несколько файлов).



Интерактивный режим с меню.



Портативность – все компоненты находятся в одной папке.



Системные требования

Windows 10/11 (64-bit)



8 ГБ ОЗУ (рекомендуется 16 ГБ)



10 ГБ свободного места на диске



Микрофон (для записи эталонного голоса)



Колонки или наушники (для прослушивания результата)



Зависимости

Все зависимости уже включены в портативную сборку. Основные компоненты:



Python 3.10.11 (портативная версия)



PyTorch 2.0.1 (CPU)



TTS (XTTS v2)



NumPy, SciPy, sounddevice, soundfile



Для работы требуется FFmpeg (проверяется при запуске, инструкция по установке приведена ниже).



Установка и настройка

Способ 1: автоматическая установка (рекомендуется)

Скачайте и распакуйте архив с портативной версией в любую папку (например, C:\\VoiceCloner).



Запустите install.bat и следуйте инструкциям. Скрипт скачает Python 3.10 (если его нет), установит все зависимости и создаст необходимые папки.



После завершения установки скопируйте файл VoiceCloner.py в папку app.



Для запуска используйте run.bat (интерактивный режим) или process\_txt.bat (обработка текстовых файлов).



Способ 2: ручная установка

Если вы предпочитаете установить зависимости самостоятельно:



Установите Python 3.10 (не забудьте добавить в PATH).



Установите пакеты:



bash

pip install torch torchaudio torchvision --index-url https://download.python.org/whl/cpu

pip install TTS numpy scipy sounddevice soundfile

Поместите VoiceCloner.py в рабочую папку.



Создайте папки reference\_samples и output.



Использование

Интерактивный режим

Запустите run.bat. Появится меню:



Записать новый образец голоса.



Использовать существующий образец.



Обработать текстовый файл.



Выход.



Обработка текстового файла (командная строка)

Перетащите .txt файл на process\_txt.bat – программа использует эталонный голос по умолчанию (reference\_samples/my\_voice.wav).



Или выполните в командной строке:



bash

process\_txt.bat путь\\к\\файлу.txt \[--reference путь\\к\\голосу.wav]

Для пакетной обработки нескольких файлов перечислите их через пробел:



bash

run.bat файл1.txt файл2.txt файл3.txt --reference голос.wav

Структура папок

text

VoiceCloner\_Portable/

├── python/               # Портативный Python

├── app/                   # Основной скрипт VoiceCloner.py

├── data/                  # Данные

│   ├── reference\_samples/ # Образцы голоса

│   └── output/            # Результаты синтеза

├── run.bat                # Запуск интерактивного режима

├── process\_txt.bat        # Обработка текстовых файлов

└── install.bat            # Установщик (для первого запуска)

Установка FFmpeg

Программа требует FFmpeg для корректной работы TTS. Если FFmpeg не найден, при запуске будет показана подробная инструкция.

Кратко:



Скачайте FFmpeg (полную сборку) с официального сайта.



Распакуйте архив, например, в C:\\ffmpeg.



Добавьте путь C:\\ffmpeg\\bin в переменную среды PATH (системную или пользовательскую).



Перезапустите программу.



Устранение неполадок

Ошибка "No module named 'encodings'" – портативный Python должен быть полной версией, не embeddable. Используйте автоматический установщик install.bat, он загрузит правильную версию.



Не работает микрофон – проверьте разрешения в Windows и подключение устройства.



Синтез занимает много времени – первый запуск модели загружает её в память, последующие будут быстрее.



Проблемы с FFmpeg – следуйте инструкции, выводимой программой.



Лицензия

Данный проект использует модель TTS (XTTS v2) с открытой лицензией. Код распространяется под лицензией MIT. Перед коммерческим использованием ознакомьтесь с условиями лицензий используемых компонентов.



🇬🇧 English

Description

VoiceCloner is a speech synthesis program with voice cloning capabilities based on the XTTS v2 model. It converts text to speech using a reference voice recording and works offline after initial dependency setup. The program is fully portable: it includes its own Python 3.10 interpreter and all required libraries, requires no system installation, and can be run from a USB drive.



Features

Record a reference voice via microphone.



Clone voice and synthesize speech from text (supports Russian and other languages).



Process single text files or batch mode (multiple files).



Interactive menu mode.



Portable – all components reside in one folder.



System Requirements

Windows 10/11 (64-bit)



8 GB RAM (16 GB recommended)



10 GB free disk space



Microphone (for recording reference voice)



Speakers or headphones (to listen to results)



Dependencies

All dependencies are included in the portable build. Main components:



Python 3.10.11 (portable version)



PyTorch 2.0.1 (CPU)



TTS (XTTS v2)



NumPy, SciPy, sounddevice, soundfile



FFmpeg is required (checked at startup; installation instructions provided below).



Installation \& Setup

Method 1: Automatic installation (recommended)

Download and extract the portable archive into any folder (e.g., C:\\VoiceCloner).



Run install.bat and follow the prompts. The script will download Python 3.10 (if missing), install all dependencies, and create necessary folders.



After installation, copy VoiceCloner.py into the app folder.



Use run.bat for interactive mode or process\_txt.bat for text file processing.



Method 2: Manual installation

If you prefer to install dependencies yourself:



Install Python 3.10 (ensure it's added to PATH).



Install packages:



bash

pip install torch torchaudio torchvision --index-url https://download.python.org/whl/cpu

pip install TTS numpy scipy sounddevice soundfile

Place VoiceCloner.py in your working directory.



Create reference\_samples and output folders.



Usage

Interactive Mode

Run run.bat. The menu appears:



Record a new voice sample.



Use an existing voice sample.



Process a text file.



Exit.



Text File Processing (command line)

Drag \& drop a .txt file onto process\_txt.bat – the program uses the default reference voice (reference\_samples/my\_voice.wav).



Or run in command prompt:



bash

process\_txt.bat path\\to\\file.txt \[--reference path\\to\\voice.wav]

For batch processing, list multiple files separated by space:



bash

run.bat file1.txt file2.txt file3.txt --reference voice.wav

Folder Structure

text

VoiceCloner\_Portable/

├── python/               # Portable Python

├── app/                   # Main script VoiceCloner.py

├── data/                  # Data

│   ├── reference\_samples/ # Voice samples

│   └── output/            # Synthesized audio

├── run.bat                # Launch interactive mode

├── process\_txt.bat        # Process text files

└── install.bat            # Installer (first run)

FFmpeg Installation

The program requires FFmpeg for TTS to work correctly. If FFmpeg is not found, detailed instructions appear at startup.

Briefly:



Download FFmpeg (full build) from the official site.



Extract the archive, e.g., to C:\\ffmpeg.



Add the path C:\\ffmpeg\\bin to your system or user PATH environment variable.



Restart the program.



Troubleshooting

Error "No module named 'encodings'" – The portable Python must be the full installer version, not the embeddable package. Use the automatic installer install.bat, which downloads the correct version.



Microphone not working – Check Windows permissions and device connections.



Synthesis takes a long time – The first run loads the model into memory; subsequent runs are faster.



FFmpeg issues – Follow the on-screen instructions.



License

This project uses the TTS (XTTS v2) model, which is open-source. The code is distributed under the MIT license. For commercial use, please review the licenses of the included components.

