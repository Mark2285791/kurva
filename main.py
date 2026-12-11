import sys
from datetime import datetime
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QTimer
import bd
import serial_comm

app = QApplication(sys.argv)

loader = QUiLoader()
file = QFile("untitled.ui")
file.open(QFile.ReadOnly)
window = loader.load(file)
file.close()

bd.create()

window.groupBox_4.setTitle("Хранение лекарств")
window.sbTempNorm.setValue(25)
window.sbHumNorm.setValue(60)

arduino = serial_comm.ArduinoConnection(port='COM4', baudrate=9600)

temp = 22.0
hum = 55.0
cooling = False
bad = 0
bad_id = None
reason = ""
test = 0


def now():
    return datetime.now().strftime("%d.%m.%Y %H:%M:%S")


def set_cooling(on, mode):
    global cooling
    cooling = on
    bd.add_cooling("вкл" if on else "выкл", mode, now())
    arduino.send_command("COOL_ON" if on else "COOL_OFF")
    window.statusBar().showMessage("Охлаждение " + ("включено" if on else "выключено") + " (" + mode + ")")


def tick():
    global temp, hum, bad, bad_id, reason, test

    new_temp, new_hum = arduino.read_data()
    if new_temp is not None and new_hum is not None:
        temp = new_temp
        hum = new_hum

    rid = bd.add_reading(round(temp, 1), hum, now())
    window.lcdTemp.display(round(temp, 1))
    window.lcdHum.display(hum)

    t_max = window.sbTempNorm.value()
    h_max = window.sbHumNorm.value()

    if temp > t_max and not cooling:
        set_cooling(True, "авто")
    elif temp < t_max - 2 and cooling:
        set_cooling(False, "авто")

    if temp > t_max or hum > h_max:
        if bad == 0:
            bad_id = rid
            reason = "температура" if temp > t_max else "влажность"
            arduino.send_command("ALARM")
        bad += 1
        status = "Статус: НАРУШЕНИЕ (" + reason + ")"
        color = "color: red; font-weight: bold;"
    else:
        if bad > 0:
            bd.add_violation(bad_id, reason, bad, now())
        bad = 0
        arduino.send_command("OK")
        status = "Статус: норма"
        color = "color: green; font-weight: bold;"

    if test > 0:
        test -= 1
    else:
        window.lblStatus_2.setText(status)
        window.lblStatus_2.setStyleSheet(color)

    window.lblTime.setText(f"Нарушение: {bad // 3600:02}:{bad % 3600 // 60:02}:{bad % 60:02}")


def check_alarm():
    global test
    test = 3
    QApplication.beep()
    arduino.send_command("TEST")
    window.lblStatus_2.setText("Статус: проверка сигнализации")
    window.lblStatus_2.setStyleSheet("color: orange; font-weight: bold;")


def mute_buzzer():
    if bad > 0:
        arduino.send_command("MUTE")
        window.statusBar().showMessage("Зуммер выключен, нарушение продолжается")
    else:
        window.statusBar().showMessage("Нарушений нет, зуммер не работает")


def history():
    text = f"Всего нарушений: {bd.count_violations()}\n"
    text += f"Общее время: {bd.violations_time() // 60} мин\n\n"
    for time, why, sec, t, h in bd.last_violations():
        text += f"{time}  {why}  {sec} сек  ({t}°C, {h}%)\n"
    QMessageBox.information(window, "Нарушения", text)


window.btnTest.clicked.connect(check_alarm)
window.btnMute.clicked.connect(mute_buzzer)
window.txtHistory.clicked.connect(history)

timer = QTimer()
timer.timeout.connect(tick)
timer.start(2000)

window.show()
app.aboutToQuit.connect(arduino.close)
sys.exit(app.exec())
