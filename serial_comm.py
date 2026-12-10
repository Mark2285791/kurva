import serial
import json
import time


class ArduinoConnection:
    def __init__(self, port='COM3', baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.ser = None
        self.connect()

    def connect(self):
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2)
            print(f"Подключено к {self.port}")
        except Exception as e:
            print(f"Ошибка подключения к {self.port}: {e}")

    def read_data(self):
        if self.ser and self.ser.in_waiting > 0:
            try:
                line = self.ser.readline().decode('utf-8').strip()
                if line:
                    data = json.loads(line)
                    if "error" not in data:
                        return data.get("temp"), data.get("hum")
            except Exception:
                pass
        return None, None

    def send_command(self, cmd):
        if self.ser:
            self.ser.write((cmd + '\n').encode('utf-8'))

    def close(self):
        if self.ser:
            self.ser.close()
