NEON SALVAGER — Android / Python edition

Це мобільна версія гри з сенсорним керуванням.

Що всередині:
- main.py — код гри на Python + Kivy
- buildozer.spec — налаштування для складання APK
- Гра працює горизонтально на Android.

Керування:
- Торкайся лівої частини екрана й тягни палець — рух.
- Утримуй FIRE — автоматична стрільба.
- DASH — ривок із коротким захистом.
- Кнопка Ⅱ — пауза.
- Після набору очок з'являється вибір покращення.

ВАЖЛИВО:
Це вихідний проєкт, а не готовий APK. Для створення APK потрібен комп'ютер з Linux.
На Ubuntu/Debian встанови:
  sudo apt update
  sudo apt install -y python3-pip git zip unzip openjdk-17-jdk
  pip install --user buildozer cython
У папці проєкту виконай:
  buildozer android debug
Перший запуск завантажить Android build tools і може тривати довго.
Готовий APK буде в папці bin/. Перенеси його на телефон і встанови.
Для встановлення APK Android може попросити дозволити встановлення з цього джерела.

Для швидкого тесту на комп'ютері:
  pip install kivy
  python main.py
