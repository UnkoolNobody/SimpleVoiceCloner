import os
import sys
import warnings
import torch
import numpy as np
from TTS.api import TTS
import time
import argparse
from typing import List, Optional
import wave
import sounddevice as sd
from scipy.io import wavfile

warnings.filterwarnings('ignore')

class VoiceCloningSystem:
    """Основная система для клонирования голоса и синтеза речи"""
    
    def __init__(self, model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        """
        Инициализация системы TTS
        
        Args:
            model_name: название модели (по умолчанию XTTS v2)
        """
        # Проверяем наличие FFmpeg
        self._check_ffmpeg()
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Используется устройство: {self.device}")
        
        # Проверка и создание необходимых директорий
        os.makedirs("reference_samples", exist_ok=True)
        os.makedirs("output", exist_ok=True)
        
        # Путь к референсному аудио по умолчанию
        self.default_reference = "reference_samples/my_voice.wav"
        
        # Инициализация модели
        print("Загрузка модели TTS...")
        try:
            # Попробуем альтернативный способ инициализации
            self.tts = TTS(
                model_name=model_name,
                progress_bar=True
            ).to(self.device)
            print("Модель успешно загружена!")
        except Exception as e:
            print(f"Ошибка загрузки модели: {e}")
            print("Попытка простой загрузки...")
            try:
                self.tts = TTS(model_name=model_name).to(self.device)
                print("Модель загружена альтернативным способом!")
            except Exception as e2:
                print(f"Критическая ошибка загрузки модели: {e2}")
                self._suggest_solution()
                sys.exit(1)
    
    def _check_ffmpeg(self):
        """Проверка наличия FFmpeg в системе"""
        try:
            # Проверяем через subprocess
            import subprocess
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, 
                                  text=True)
            if result.returncode == 0:
                print("FFmpeg найден в системе")
                return True
            else:
                print("FFmpeg не найден или не работает")
                return False
        except Exception:
            print("FFmpeg не найден в системе")
            self._suggest_solution()
            return False

    def _suggest_solution(self):
        """Предложить решение для установки FFmpeg"""
        print("\n" + "="*60)
        print("РЕШЕНИЕ ПРОБЛЕМЫ С FFMPEG:")
        print("="*60)
        print("1. Скачайте FFmpeg (FULL SHARED версии!) с: https://www.gyan.dev/ffmpeg/builds/")
        print("2. Распакуйте архив в C:\\ffmpeg")
        print("3. Добавьте C:\\ffmpeg\\bin в переменную среды PATH")
        print("4. Перезапустите командную строку или IDE")
        print("Или установите через conda: conda install ffmpeg")
        print("Или через chocolatey на Windows: choco install ffmpeg")
        print("Если нет chocolatey, тогда через powershell с правами адимнистратора:")
        print('$ffmpegUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-full-shared.7z"')
        print('$downloadPath = "$env:TEMP\ffmpeg.7z"')
        print('$installPath = "C:\ffmpeg"')
        print("Invoke-WebRequest -Uri $ffmpegUrl -OutFile $downloadPath")
        print("Expand-Archive -Path $downloadPath -DestinationPath $installPath")
        print('$binPath = Get-ChildItem -Path $installPath -Filter "*-essentials_build" -Directory | Select-Object -First 1')
        print('$binPath = Join-Path $binPath.FullName "bin"')
        print("""[Environment]::SetEnvironmentVariable("Path", "$([Environment]::GetEnvironmentVariable('Path', 'Machine'));$binPath", 'Machine')""")
        print("="*60 + "\n")
    
    def record_voice_sample(self, filename: str = None, duration: int = 10, sr: int = 16000) -> str:
        """
        Запись образца голоса для клонирования
        
        Args:
            filename: имя файла для сохранения
            duration: длительность записи в секундах
            sr: частота дискретизации
            
        Returns:
            Путь к сохранённому файлу
        """
        if filename is None:
            filename = self.default_reference
        
        print("\n" + "="*50)
        print("ЗАПИСЬ ОБРАЗЦА ГОЛОСА")
        print("="*50)
        print(f"Запись начнется через 3 секунды...")
        print("Говорите четко и естественно.")
        print("="*50)
        
        time.sleep(3)
        
        print("\nЗАПИСЬ... (говорите сейчас)")
        print(f"Длительность: {duration} секунд")
        
        try:
            # Запись аудио
            recording = sd.rec(int(duration * sr), 
                             samplerate=sr, 
                             channels=1, 
                             dtype='float32')
            
            # Отображение прогресса
            for i in range(duration):
                time.sleep(1)
                print(f"Записано: {i+1}/{duration} сек.")
            
            sd.wait()  # Ожидание окончания записи
            
            # Сохранение записи в WAV формате напрямую
            recording = recording.flatten()
            
            # Масштабирование до 16-bit PCM
            recording_int16 = np.int16(recording * 32767)
            
            # Сохранение с помощью wave модуля (не требует FFmpeg)
            with wave.open(filename, 'w') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)  # 2 байта для 16-bit
                wav_file.setframerate(sr)
                wav_file.writeframes(recording_int16.tobytes())
            
            print(f"\nЗапись сохранена в: {filename}")
            print(f"Размер файла: {os.path.getsize(filename) / 1024:.1f} КБ")
            
            # Простая предобработка
            processed_file = self._simple_preprocess_wav(filename)
            
            return processed_file or filename
            
        except Exception as e:
            print(f"Ошибка при записи: {e}")
            return None
    
    def _simple_preprocess_wav(self, input_path: str) -> str:
        """
        Простая предобработка WAV файла без внешних зависимостей
        
        Args:
            input_path: путь к WAV файлу
            
        Returns:
            Путь к обработанному файлу
        """
        try:
            # Чтение WAV файла
            with wave.open(input_path, 'r') as wav_file:
                params = wav_file.getparams()
                frames = wav_file.readframes(params.nframes)
                audio_data = np.frombuffer(frames, dtype=np.int16)
            
            # Конвертация в float32
            audio_float = audio_data.astype(np.float32) / 32768.0
            
            # Обрезка тишины в начале и конце
            threshold = 0.01
            abs_audio = np.abs(audio_float)
            
            # Найти начало
            start = 0
            for i in range(0, len(audio_float), 160):  # 10 ms шаг
                if np.max(abs_audio[i:i+160]) > threshold:
                    start = max(0, i - 320)  # 20 ms запас
                    break
            
            # Найти конец
            end = len(audio_float)
            for i in range(len(audio_float)-1, 0, -160):
                if np.max(abs_audio[i-160:i]) > threshold:
                    end = min(len(audio_float), i + 320)
                    break
            
            # Обрезать
            if end - start > 16000:  # минимум 1 секунда
                audio_float = audio_float[start:end]
            
            # Ограничить до 15 секунд
            max_samples = 15 * 16000
            if len(audio_float) > max_samples:
                audio_float = audio_float[:max_samples]
            
            # Нормализация
            max_val = np.max(np.abs(audio_float))
            if max_val > 0:
                audio_float = audio_float / max_val
            
            # Конвертация обратно в int16
            audio_int16 = np.int16(audio_float * 32767)
            
            # Создание имени выходного файла
            base_name = os.path.splitext(input_path)[0]
            output_path = f"{base_name}_processed.wav"
            
            # Сохранение обработанного файла
            with wave.open(output_path, 'w') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(16000)
                wav_file.writeframes(audio_int16.tobytes())
            
            print(f"Аудио обработано: {output_path}")
            print(f"Длительность: {len(audio_float)/16000:.2f} сек.")
            
            return output_path
            
        except Exception as e:
            print(f"Не удалось обработать аудио: {e}")
            return input_path
    
    def clone_voice(self, text: str, reference_audio_path: str, 
                   output_path: str = "output.wav", language: str = "ru") -> Optional[str]:
        """
        Преобразование текста в речь с клонированием голоса
        
        Args:
            text: текст для преобразования
            reference_audio_path: путь к аудиофайлу для клонирования голоса
            output_path: путь для сохранения результата
            language: язык текста
            
        Returns:
            Путь к сохранённому аудиофайлу
        """
        try:
            # Проверка существования файла с образцом голоса
            if not os.path.exists(reference_audio_path):
                raise FileNotFoundError(f"Файл {reference_audio_path} не найден")
            
            print("\n" + "="*50)
            print("СИНТЕЗ РЕЧИ")
            print("="*50)
            print(f"Текст: {text[:100]}..." if len(text) > 100 else f"Текст: {text}")
            print(f"Референсный голос: {reference_audio_path}")
            print(f"Язык: {language}")
            print("="*50 + "\n")
            
            # Преобразование текста в речь
            print("Начинаю синтез...")
            
            # Попробуем разные подходы
            try:
                # Способ 1: Стандартный вызов
                self.tts.tts_to_file(
                    text=text,
                    speaker_wav=reference_audio_path,
                    language=language,
                    file_path=output_path
                )
            except Exception as e1:
                print(f"Способ 1 не сработал: {e1}")
                print("Попытка способа 2...")
                try:
                    # Способ 2: С дополнительными параметрами
                    self.tts.tts_to_file(
                        text=text,
                        speaker_wav=reference_audio_path,
                        language=language,
                        file_path=output_path,
                        split_sentences=True
                    )
                except Exception as e2:
                    print(f"Способ 2 не сработал: {e2}")
                    print("Попытка способа 3...")
                    # Способ 3: Альтернативный вызов
                    audio = self.tts.tts(
                        text=text,
                        speaker_wav=reference_audio_path,
                        language=language,
                        split_sentences=True
                    )
                    # Сохраняем вручную
                    import soundfile as sf
                    sf.write(output_path, audio, 24000)
            
            # Проверка результата
            if os.path.exists(output_path):
                try:
                    # Чтение WAV файла для получения информации
                    with wave.open(output_path, 'r') as wav_file:
                        frames = wav_file.getnframes()
                        rate = wav_file.getframerate()
                        duration = frames / float(rate)
                    
                    print(f"\nАудио сохранено: {output_path}")
                    print(f"Длительность: {duration:.2f} секунд")
                    print(f"Размер файла: {os.path.getsize(output_path) / 1024:.1f} КБ")
                    
                    return output_path
                except:
                    print(f"\nАудио сохранено: {output_path}")
                    return output_path
            else:
                print("Ошибка: файл не был создан")
                return None
            
        except Exception as e:
            print(f"Ошибка при клонировании голоса: {e}")
            
            # Если ошибка связана с FFmpeg, предлагаем решение
            if "libtorchcodec" in str(e) or "FFmpeg" in str(e):
                self._suggest_solution()
            
            return None
    
    def process_text_file(self, text_file_path: str, reference_audio_path: str = None) -> Optional[str]:
        """
        Обработка одного текстового файла
        
        Args:
            text_file_path: путь к текстовому файлу
            reference_audio_path: путь к референсному аудио
            
        Returns:
            Путь к сохранённому аудиофайлу
        """
        if reference_audio_path is None:
            reference_audio_path = self.default_reference
        
        # Проверка существования файлов
        if not os.path.exists(text_file_path):
            print(f"Текстовый файл не найден: {text_file_path}")
            return None
        
        if not os.path.exists(reference_audio_path):
            print(f"Референсный аудиофайл не найден: {reference_audio_path}")
            print("Сначала запишите образец голоса!")
            return None
        
        try:
            # Чтение текста из файла
            with open(text_file_path, 'r', encoding='utf-8') as f:
                text = f.read().strip()
            
            if not text:
                print("Текстовый файл пуст")
                return None
            
            # Определение имени выходного файла
            base_name = os.path.splitext(os.path.basename(text_file_path))[0]
            output_path = f"output/{base_name}_synthesized.wav"
            
            # Создаем директорию output если ее нет
            os.makedirs("output", exist_ok=True)
            
            # Синтез речи
            return self.clone_voice(text, reference_audio_path, output_path)
            
        except Exception as e:
            print(f"Ошибка обработки файла: {e}")
            return None
    
    def batch_processing(self, text_files: List[str], reference_audio_path: str = None):
        """
        Пакетная обработка нескольких текстовых файлов
        
        Args:
            text_files: список путей к текстовым файлам
            reference_audio_path: путь к референсному аудио
        """
        if reference_audio_path is None:
            reference_audio_path = self.default_reference
        
        # Проверка существования референсного аудио
        if not os.path.exists(reference_audio_path):
            print(f"Референсный аудиофайл не найден: {reference_audio_path}")
            print("Сначала запишите образец голоса!")
            return
        
        print("\n" + "="*50)
        print("ПАКЕТНАЯ ОБРАБОТКА")
        print("="*50)
        print(f"Количество файлов: {len(text_files)}")
        print(f"Референсный голос: {reference_audio_path}")
        print("="*50 + "\n")
        
        successful = 0
        failed = 0
        
        for i, text_file in enumerate(text_files, 1):
            print(f"\nОбработка файла {i}/{len(text_files)}: {os.path.basename(text_file)}")
            
            if not os.path.exists(text_file):
                print(f"   Файл не найден, пропускаю...")
                failed += 1
                continue
            
            result = self.process_text_file(text_file, reference_audio_path)
            
            if result:
                successful += 1
                print(f"   Успешно: {os.path.basename(result)}")
            else:
                failed += 1
        
        print(f"\n{'='*50}")
        print("РЕЗУЛЬТАТЫ ПАКЕТНОЙ ОБРАБОТКИ:")
        print(f"Успешно: {successful}")
        print(f"Неудачно: {failed}")
        print(f"{'='*50}")
    
    def interactive_mode(self):
        """Интерактивный режим работы"""
        while True:
            print("\n" + "="*50)
            print("СИНТЕЗ РЕЧИ С КЛОНИРОВАНИЕМ ГОЛОСА")
            print("="*50)
            print("1. Записать новый образец голоса")
            print("2. Использовать существующий образец голоса")
            print("3. Обработать текстовый файл")
            print("4. Выход")
            print("="*50)
            
            choice = input("Выберите действие (1-4): ").strip()
            
            if choice == "1":
                # Запись нового образца
                print("\nЗАПИСЬ НОВОГО ОБРАЗЦА ГОЛОСА")
                print("="*50)
                
                filename = input(f"Имя файла (по умолчанию: {self.default_reference}): ").strip()
                if not filename:
                    filename = self.default_reference
                
                duration_input = input("Длительность записи в секундах (по умолчанию: 10): ").strip()
                duration = int(duration_input) if duration_input else 10
                
                result = self.record_voice_sample(filename, duration)
                
                if result:
                    print(f"\nОбразец голоса сохранен: {result}")
            
            elif choice == "2":
                # Использование существующего образца
                print("\nИСПОЛЬЗОВАНИЕ СУЩЕСТВУЮЩЕГО ОБРАЗЦА")
                print("="*50)
                
                # Показать доступные образцы
                if os.path.exists("reference_samples"):
                    samples = [f for f in os.listdir("reference_samples") 
                              if f.endswith('.wav')]
                    
                    if samples:
                        print("Доступные образцы голоса:")
                        for i, sample in enumerate(samples, 1):
                            print(f"  {i}. {sample}")
                        
                        sample_choice = input(f"\nВыберите образец (1-{len(samples)}) или введите путь: ").strip()
                        
                        if sample_choice.isdigit() and 1 <= int(sample_choice) <= len(samples):
                            reference_audio = f"reference_samples/{samples[int(sample_choice)-1]}"
                        else:
                            reference_audio = sample_choice
                        
                        # Проверка существования файла
                        if os.path.exists(reference_audio):
                            text = input("\nВведите текст для синтеза: ").strip()
                            if text:
                                output_path = f"output/interactive_{int(time.time())}.wav"
                                result = self.clone_voice(text, reference_audio, output_path)
                                if result:
                                    print(f"\n✅ Результат сохранен: {result}")
                        else:
                            print(f"Файл не найден: {reference_audio}")
                    else:
                        print("В папке reference_samples нет образцов голоса")
                        print("Сначала запишите образец голоса!")
            
            elif choice == "3":
                # Обработка текстового файла
                print("\nОБРАБОТКА ТЕКСТОВОГО ФАЙЛА")
                print("="*50)
                
                text_file = input("Введите путь к текстовому файлу: ").strip()
                
                if os.path.exists(text_file):
                    # Спросить о референсном аудио
                    use_default = input(f"Использовать стандартный образец голоса ({self.default_reference})? (y/n): ").lower()
                    
                    if use_default == 'y':
                        reference_audio = self.default_reference
                    else:
                        reference_audio = input("Введите путь к референсному аудиофайлу: ").strip()
                    
                    result = self.process_text_file(text_file, reference_audio)
                    
                    if result:
                        print(f"\nРезультат сохранен: {result}")
                else:
                    print(f"Файл не найден: {text_file}")
            
            elif choice == "4":
                print("\nВыход из программы...")
                break
            
            else:
                print("Неверный выбор. Попробуйте снова.")


def main():
    """Точка входа в программу"""
    print("="*60)
    print("ПРОГРАММА СИНТЕЗА РЕЧИ С КЛОНИРОВАНИЕМ ГОЛОСА")
    print("="*60)
    print("Версия: 1.0")
    print("Требования: FFmpeg должен быть установлен и добавлен в PATH")
    print("="*60)
    
    # Проверяем аргументы командной строки
    if len(sys.argv) > 1:
        # Есть аргументы - обрабатываем файлы
        system = VoiceCloningSystem()
        
        # Проверяем, что первый аргумент не флаг
        if not sys.argv[1].startswith('-'):
            files = []
            i = 1
            while i < len(sys.argv) and not sys.argv[i].startswith('-'):
                files.append(sys.argv[i])
                i += 1
            
            # Ищем опцию --reference
            reference = None
            for j in range(i, len(sys.argv)):
                if sys.argv[j] == '--reference' and j + 1 < len(sys.argv):
                    reference = sys.argv[j + 1]
                    break
            
            if len(files) == 1:
                print(f"\nРежим: Один файл")
                print(f"Файл: {files[0]}")
                if reference:
                    print(f"Референс: {reference}")
                system.process_text_file(files[0], reference)
            elif len(files) > 1:
                print(f"\nРежим: Пакетная обработка")
                print(f"Файлы: {len(files)} шт.")
                if reference:
                    print(f"Референс: {reference}")
                system.batch_processing(files, reference)
        else:
            print("Использование:")
            print("  python voice_cloner.py [файл1.txt] [файл2.txt] ...")
            print("  python voice_cloner.py --reference my_voice.wav text.txt")
            print("  python voice_cloner.py (для интерактивного режима)")
    else:
        # Нет аргументов - запускаем интерактивный режим
        system = VoiceCloningSystem()
        system.interactive_mode()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем")
    except Exception as e:
        print(f"\nКритическая ошибка: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nНажмите Enter для выхода...")