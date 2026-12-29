import random
import sys
from collections import deque
from datetime import datetime, timedelta
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5 import QtCore, QtWidgets
from ui_device_control import Ui_MainWindow

FAN_BTN_INACTIVE = (
    "QPushButton { background-color: #FFFFFF; color: #374151; border: 1px solid #CBD5E1; }"
    "QPushButton:hover { background-color: #F3F4F6; }"
)
FAN_BTN_OFF_ACTIVE = (
    "QPushButton { background-color: #DC2626; color: #FFFFFF; border: none; }"
    "QPushButton:hover { background-color: #B91C1C; }"
)
FAN_BTN_ON_ACTIVE = (
    "QPushButton { background-color: #2563EB; color: #FFFFFF; border: none; }"
    "QPushButton:hover { background-color: #1D4ED8; }"
)


class DeviceControlApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.devices = {
            1: {
                "name": "Đèn phòng khách",
                "img": self.ui.lbl_img_1,
                "status": self.ui.lbl_status_1,
                "img_on": ":/myimage/images/lamp_on.png",
                "img_off": ":/myimage/images/lamp_off.png",
                "state": False,
            },
            2: {
                "name": "Quạt máy",
                "img": self.ui.lbl_img_2,
                "status": self.ui.lbl_status_2,
                "img_on": ":/myimage/images/fan_on.png",
                "img_off": ":/myimage/images/fan_off.png",
                "state": False,
            },
            3: {
                "name": "Máy lạnh",
                "img": self.ui.lbl_img_3,
                "status": self.ui.lbl_status_3,
                "img_on": ":/myimage/images/ac_on.png",
                "img_off": ":/myimage/images/ac_off.png",
                "state": False,
            },
            4: {
                "name": "Tivi phòng khách",
                "img": self.ui.lbl_img_4,
                "status": self.ui.lbl_status_4,
                "img_on": ":/myimage/images/tv_on.png",
                "img_off": ":/myimage/images/tv_off.png",
                "state": False,
            },
        }

        self.fan_level = 0
        self.fan_buttons = {
            0: self.ui.btn_fan_0,
            1: self.ui.btn_fan_1,
            2: self.ui.btn_fan_2,
            3: self.ui.btn_fan_3,
        }
        self.ac_set_temp = self.ui.slider_ac_temp.value()

        self.ui.btn_on_1.clicked.connect(lambda: self.set_device_state(1, True))
        self.ui.btn_off_1.clicked.connect(lambda: self.set_device_state(1, False))

        self.ui.btn_fan_0.clicked.connect(lambda: self.set_fan_level(0))
        self.ui.btn_fan_1.clicked.connect(lambda: self.set_fan_level(1))
        self.ui.btn_fan_2.clicked.connect(lambda: self.set_fan_level(2))
        self.ui.btn_fan_3.clicked.connect(lambda: self.set_fan_level(3))

        self.ui.btn_on_3.clicked.connect(lambda: self.set_device_state(3, True))
        self.ui.btn_off_3.clicked.connect(lambda: self.set_device_state(3, False))
        self.ui.slider_ac_temp.valueChanged.connect(self.on_ac_temp_changed)

        self.ui.btn_on_4.clicked.connect(lambda: self.set_device_state(4, True))
        self.ui.btn_off_4.clicked.connect(lambda: self.set_device_state(4, False))

        self.ui.btn_all_on.clicked.connect(self.turn_all_on)
        self.ui.btn_all_off.clicked.connect(self.turn_all_off)

        self.current_temp = 31.0
        self.max_points = 15
        self.time_history = deque(maxlen=self.max_points)
        self.temp_history = deque(maxlen=self.max_points)

        now = datetime.now()
        temp_val = 31.0
        for i in range(self.max_points - 1, -1, -1):
            t = now - timedelta(seconds=i)
            temp_val = max(16.0, min(38.0, round(temp_val + random.uniform(-0.2, 0.2), 1)))
            self.time_history.append(t.strftime("%H:%M:%S"))
            self.temp_history.append(temp_val)
        self.current_temp = self.temp_history[-1]

        self.figure = Figure(figsize=(3.6, 3.0), dpi=100)
        self.figure.patch.set_facecolor("#FFFFFF")
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.ui.layout_chart.addWidget(self.canvas)

        self.update_temp_display()
        self.draw_temp_chart()

        self.temp_timer = QtCore.QTimer(self)
        self.temp_timer.timeout.connect(self.update_temperature)
        self.temp_timer.start(1000)

        self.update_summary()
        self.ui.statusbar.showMessage("Sẵn sàng điều khiển 4 thiết bị.")

    def set_fan_level(self, level: int, update_temp_now: bool = True) -> None:
        self.fan_level = level
        is_on = level > 0
        dev = self.devices[2]
        dev["state"] = is_on

        if is_on:
            dev["img"].setStyleSheet(f"image: url({dev['img_on']});")
            dev["status"].setText("Trạng thái: BẬT")
            dev["status"].setStyleSheet("color: #16A34A;")
        else:
            dev["img"].setStyleSheet(f"image: url({dev['img_off']});")
            dev["status"].setText("Trạng thái: TẮT")
            dev["status"].setStyleSheet("color: #DC2626;")

        self.ui.lbl_fan_level.setText(f"Mức gió: {level}")

        for lvl, btn in self.fan_buttons.items():
            if lvl == level:
                btn.setStyleSheet(FAN_BTN_OFF_ACTIVE if lvl == 0 else FAN_BTN_ON_ACTIVE)
            else:
                btn.setStyleSheet(FAN_BTN_INACTIVE)

        now = datetime.now().strftime("%H:%M:%S")
        status_text = "TẮT (Mức 0)" if level == 0 else f"BẬT (Mức {level})"
        self.ui.statusbar.showMessage(f"[{now}] Thiết bị 2 (Quạt máy): {status_text}")
        self.update_summary()

        if update_temp_now:
            self.update_temperature()

    def on_ac_temp_changed(self, value: int) -> None:
        self.ac_set_temp = value
        self.ui.lbl_ac_set_temp.setText(f"Nhiệt độ cài đặt: {value}°C")
        now = datetime.now().strftime("%H:%M:%S")
        self.ui.statusbar.showMessage(f"[{now}] Máy lạnh: cài đặt nhiệt độ {value}°C")
        if self.devices[3]["state"]:
            self.update_temperature()

    def set_device_state(self, device_id: int, is_on: bool, update_temp_now: bool = True) -> None:
        if device_id == 2:
            self.set_fan_level(3 if is_on else 0, update_temp_now=update_temp_now)
            return

        dev = self.devices[device_id]
        dev["state"] = is_on

        if is_on:
            dev["img"].setStyleSheet(f"image: url({dev['img_on']});")
            dev["status"].setText("Trạng thái: BẬT")
            dev["status"].setStyleSheet("color: #16A34A;")
            action_text = "BẬT (ON)"
        else:
            dev["img"].setStyleSheet(f"image: url({dev['img_off']});")
            dev["status"].setText("Trạng thái: TẮT")
            dev["status"].setStyleSheet("color: #DC2626;")
            action_text = "TẮT (OFF)"

        now = datetime.now().strftime("%H:%M:%S")
        self.ui.statusbar.showMessage(f"[{now}] Thiết bị {device_id} ({dev['name']}): {action_text}")
        self.update_summary()

        if update_temp_now and device_id == 3:
            self.update_temperature()

    def turn_all_on(self) -> None:
        self.set_device_state(1, True, update_temp_now=False)
        self.set_fan_level(3, update_temp_now=False)
        self.set_device_state(3, True, update_temp_now=False)
        self.set_device_state(4, True, update_temp_now=False)
        self.update_temperature()
        now = datetime.now().strftime("%H:%M:%S")
        self.ui.statusbar.showMessage(f"[{now}] Đã BẬT tất cả 4 thiết bị.")

    def turn_all_off(self) -> None:
        self.set_device_state(1, False, update_temp_now=False)
        self.set_fan_level(0, update_temp_now=False)
        self.set_device_state(3, False, update_temp_now=False)
        self.set_device_state(4, False, update_temp_now=False)
        self.update_temperature()
        now = datetime.now().strftime("%H:%M:%S")
        self.ui.statusbar.showMessage(f"[{now}] Đã TẮT tất cả 4 thiết bị.")

    def update_summary(self) -> None:
        active_count = sum(1 for d in self.devices.values() if d["state"])
        self.ui.lbl_summary.setText(f"Tổng trạng thái: Đang bật {active_count} / 4 thiết bị")

    def get_target_temperature(self) -> float:
        ac_on = self.devices[3]["state"]
        fan_cool = self.fan_level * 1.2
        if ac_on:
            return max(16.0, self.ac_set_temp - self.fan_level * 0.5)
        return max(24.0, 31.0 - fan_cool)

    def update_temperature(self) -> None:
        target = self.get_target_temperature()
        diff = target - self.current_temp
        if abs(diff) > 0.4:
            step = max(-1.2, min(1.2, diff * 0.35))
            delta = step + random.uniform(-0.15, 0.15)
        else:
            delta = diff * 0.4 + random.uniform(-0.2, 0.2)

        self.current_temp = max(15.0, min(40.0, round(self.current_temp + delta, 1)))

        self.time_history.append(datetime.now().strftime("%H:%M:%S"))
        self.temp_history.append(self.current_temp)

        self.update_temp_display()
        self.draw_temp_chart()

    def update_temp_display(self) -> None:
        self.ui.lcd_temp.display(f"{self.current_temp:.1f}")

    def draw_temp_chart(self) -> None:
        self.ax.clear()
        x = list(range(len(self.temp_history)))
        y = list(self.temp_history)

        self.ax.plot(x, y, color="#DC2626", marker="o", markersize=3.5, linewidth=1.8)
        self.ax.set_ylim(15, 36)
        self.ax.set_ylabel("Nhiệt độ (°C)", fontsize=8)
        self.ax.set_xlabel("Thời gian", fontsize=8)
        self.ax.grid(True, linestyle="--", alpha=0.45)

        if len(x) >= 3:
            tick_idx = [0, len(x) // 2, len(x) - 1]
            self.ax.set_xticks(tick_idx)
            self.ax.set_xticklabels([self.time_history[i] for i in tick_idx], fontsize=7)

        self.ax.tick_params(axis="y", labelsize=8)
        self.figure.subplots_adjust(left=0.18, right=0.95, top=0.94, bottom=0.18)
        self.canvas.draw()


def main() -> None:
    app = QtWidgets.QApplication(sys.argv)
    window = DeviceControlApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
