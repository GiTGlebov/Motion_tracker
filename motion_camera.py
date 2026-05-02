import BMI160_i2c
import time
import math
import os
import subprocess
from database import init_db, save_event

MOTION_THRESHOLD = 0.15
COOLDOWN = 3.0
PHOTO_DIR = os.path.expanduser("~/python_projects/motion_camera/photos")
# TUNING_FILE = "/usr/share/libcamera/ipa/rpi/vc4/imx477_noir.json"

os.makedirs(PHOTO_DIR, exist_ok=True)

def take_photo(filename):
    cmd = [
        "rpicam-still",
        "--nopreview",
        "-o", filename,
        "-t", "500",
#        "--tuning-file", TUNING_FILE
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        return True
    else:
        print(f"Ошибка камеры: {result.stderr}")
        return False

init_db()
print("База данных готова!")

print("Инициализация BMI160")
sensor = BMI160_i2c.Driver(0x69)

print("Калибровка, не трогай датчик 3 секунды")
samples = 100
gx_off = gy_off = gz_off = 0
ax_off = ay_off = az_off = 0

for _ in range(samples):
    data = sensor.getMotion6()
    gx_off += data[0]; gy_off += data[1]; gz_off += data[2]
    ax_off += data[3]; ay_off += data[4]; az_off += data[5]
    time.sleep(0.03)

gx_off /= samples; gy_off /= samples; gz_off /= samples
ax_off /= samples; ay_off /= samples; az_off /= samples

ACCEL_SCALE = 16384.0
GYRO_SCALE  = 16.4

print("Система запущена! Мониторинг движения\n")

motion_detected = False
last_photo_time = 0

while True:
    data = sensor.getMotion6()

    ax = (data[3] - ax_off) / ACCEL_SCALE
    ay = (data[4] - ay_off) / ACCEL_SCALE
    az = (data[5] - az_off) / ACCEL_SCALE

    gx = (data[0] - gx_off) / GYRO_SCALE
    gy = (data[1] - gy_off) / GYRO_SCALE
    gz = (data[2] - gz_off) / GYRO_SCALE

    total_accel = math.sqrt(ax**2 + ay**2 + az**2)
    now = time.time()

    if total_accel > MOTION_THRESHOLD:
        if not motion_detected:
            motion_detected = True
            print(f"ДВИЖЕНИЕ! Ускорение: {total_accel:.3f}g | {time.strftime('%H:%M:%S')}")

        if (now - last_photo_time) >= COOLDOWN:
            timestamp_str = time.strftime("%Y%m%d_%H%M%S")
            filename = f"{PHOTO_DIR}/motion_{timestamp_str}.jpg"

            print(f"Делаю снимок")
            if take_photo(filename):
                last_photo_time = now
                save_event(
                    timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
                    ax=ax, ay=ay, az=az,
                    gx=gx, gy=gy, gz=gz,
                    accel_total=total_accel,
                    photo_path=filename
                )
                print(f"Сохранено: motion_{timestamp_str}.jpg")
                print(f"Акселерометр | X:{ax:6.3f}g  Y:{ay:6.3f}g  Z:{az:6.3f}g")
                print(f"Гироскоп     | X:{gx:5.2f}°/s  Y:{gy:5.2f}°/s  Z:{gz:5.2f}°/s\n")

    else:
        if motion_detected:
            print("Покой восстановлен\n")
        motion_detected = False

    time.sleep(0.05)
