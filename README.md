# Motion Monitor

Система мониторинга движения на базе Raspberry Pi 5.

---

## Установка

```bash
pip install BMI160-i2c flask
```

Включить I2C:
```bash
sudo raspi-config
# Interface Options -> I2C -> Enable
```

---

## Проверка

Проверить датчик на шине:
```bash
sudo i2cdetect -y 1
# Должен появиться адрес 0x69 или 0x68
```

Проверить камеру:
```bash
rpicam-still --nopreview -o test.jpg -t 500 --tuning-file /usr/share/libcamera/ipa/rpi/vc4/imx477_noir.json
```

---

## Структура проекта

```
motion_camera/
├── motion_camera.py   # мониторинг движения + съемка
├── database.py        # работа с SQLite
├── app.py             # Flask веб-сервер
├── templates/
│   └── index.html     # дашборд
├── photos/            # снимки
└── motion.db          # база данных
```

---

## Настройки (motion_camera.py)

```python
MOTION_THRESHOLD = 0.15   # порог срабатывания в g
COOLDOWN = 3.0            # пауза между снимками (сек)
TUNING_FILE = "/usr/share/libcamera/ipa/rpi/vc4/imx477_noir.json"
```

---

## Запуск

Терминал 1 — мониторинг движения:
```bash
cd ~/python_projects/motion_camera
python motion_camera.py
```

Терминал 2 — веб-сервер:
```bash
cd ~/python_projects/motion_camera
python app.py
```

Открыть в браузере:
```
http://<IP_RPi>:5000
```

Узнать IP:
```bash
hostname -I
```
