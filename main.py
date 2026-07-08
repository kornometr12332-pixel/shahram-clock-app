# -*- coding: utf-8 -*-
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.properties import NumericProperty, StringProperty, BooleanProperty
from datetime import datetime, timedelta
import time


# ---------------- تب کرونومتر ----------------
class StopwatchTab(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.elapsed = 0
        self.running = False
        self.event = None

        self.time_label = Label(text="00:00:00.0", font_size='48sp', size_hint_y=0.5)
        self.add_widget(self.time_label)

        btn_row = BoxLayout(size_hint_y=0.2, spacing=10, padding=10)
        self.start_btn = Button(text="شروع", on_press=self.start_stop)
        self.reset_btn = Button(text="ریست", on_press=self.reset)
        btn_row.add_widget(self.start_btn)
        btn_row.add_widget(self.reset_btn)
        self.add_widget(btn_row)

        self.laps_box = GridLayout(cols=1, size_hint_y=None, spacing=5)
        self.laps_box.bind(minimum_height=self.laps_box.setter('height'))
        scroll = ScrollView(size_hint_y=0.3)
        scroll.add_widget(self.laps_box)
        self.add_widget(scroll)

        self.lap_btn = Button(text="دور جدید", size_hint_y=0.1, on_press=self.add_lap)
        self.add_widget(self.lap_btn)

        self.start_time = None

    def start_stop(self, *args):
        if not self.running:
            self.running = True
            self.start_time = time.time() - self.elapsed
            self.event = Clock.schedule_interval(self.update, 0.05)
            self.start_btn.text = "توقف"
        else:
            self.running = False
            if self.event:
                self.event.cancel()
            self.start_btn.text = "شروع"

    def update(self, dt):
        self.elapsed = time.time() - self.start_time
        self.time_label.text = self.format_time(self.elapsed)

    def format_time(self, t):
        hours = int(t // 3600)
        minutes = int((t % 3600) // 60)
        seconds = int(t % 60)
        tenths = int((t * 10) % 10)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{tenths}"

    def reset(self, *args):
        self.running = False
        if self.event:
            self.event.cancel()
        self.elapsed = 0
        self.time_label.text = "00:00:00.0"
        self.start_btn.text = "شروع"
        self.laps_box.clear_widgets()

    def add_lap(self, *args):
        lap_label = Label(text=f"دور: {self.time_label.text}", size_hint_y=None, height=40)
        self.laps_box.add_widget(lap_label)


# ---------------- تب تایمر ----------------
class TimerTab(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.remaining = 0
        self.total = 0
        self.running = False
        self.event = None

        self.time_label = Label(text="00:00:00", font_size='48sp', size_hint_y=0.4)
        self.add_widget(self.time_label)

        input_row = BoxLayout(size_hint_y=0.2, spacing=5, padding=10)
        self.hour_input = self._make_number_button("ساعت", 0)
        self.min_input = self._make_number_button("دقیقه", 0)
        self.sec_input = self._make_number_button("ثانیه", 0)
        input_row.add_widget(self.hour_input)
        input_row.add_widget(self.min_input)
        input_row.add_widget(self.sec_input)
        self.add_widget(input_row)

        btn_row = BoxLayout(size_hint_y=0.2, spacing=10, padding=10)
        self.start_btn = Button(text="شروع", on_press=self.start_stop)
        self.reset_btn = Button(text="ریست", on_press=self.reset)
        btn_row.add_widget(self.start_btn)
        btn_row.add_widget(self.reset_btn)
        self.add_widget(btn_row)

    def _make_number_button(self, label, default):
        box = BoxLayout(orientation='vertical')
        lbl = Label(text=label, size_hint_y=0.3)
        val_label = Label(text=str(default), font_size='24sp')
        box.val_label = val_label
        plus = Button(text="+", size_hint_y=0.3, on_press=lambda x: self._change_val(val_label, 1, label))
        minus = Button(text="-", size_hint_y=0.3, on_press=lambda x: self._change_val(val_label, -1, label))
        box.add_widget(lbl)
        box.add_widget(plus)
        box.add_widget(val_label)
        box.add_widget(minus)
        return box

    def _change_val(self, val_label, delta, label):
        maxval = 23 if label == "ساعت" else 59
        val = int(val_label.text) + delta
        if val < 0:
            val = maxval
        if val > maxval:
            val = 0
        val_label.text = str(val)

    def start_stop(self, *args):
        if not self.running:
            if self.remaining <= 0:
                h = int(self.hour_input.val_label.text)
                m = int(self.min_input.val_label.text)
                s = int(self.sec_input.val_label.text)
                self.remaining = h * 3600 + m * 60 + s
                self.total = self.remaining
            if self.remaining <= 0:
                return
            self.running = True
            self.event = Clock.schedule_interval(self.update, 1)
            self.start_btn.text = "توقف"
        else:
            self.running = False
            if self.event:
                self.event.cancel()
            self.start_btn.text = "شروع"

    def update(self, dt):
        self.remaining -= 1
        if self.remaining <= 0:
            self.remaining = 0
            self.running = False
            if self.event:
                self.event.cancel()
            self.time_label.text = "تمام شد!"
            self.start_btn.text = "شروع"
            return
        self.time_label.text = self.format_time(self.remaining)

    def format_time(self, t):
        hours = int(t // 3600)
        minutes = int((t % 3600) // 60)
        seconds = int(t % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def reset(self, *args):
        self.running = False
        if self.event:
            self.event.cancel()
        self.remaining = 0
        self.time_label.text = "00:00:00"
        self.start_btn.text = "شروع"


# ---------------- تب هشدار ----------------
class AlarmTab(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.alarms = []

        self.alarms_box = GridLayout(cols=1, size_hint_y=None, spacing=8, padding=10)
        self.alarms_box.bind(minimum_height=self.alarms_box.setter('height'))
        scroll = ScrollView(size_hint_y=0.85)
        scroll.add_widget(self.alarms_box)
        self.add_widget(scroll)

        add_row = BoxLayout(size_hint_y=0.15, spacing=5, padding=10)
        self.hour_val = Label(text="07")
        self.min_val = Label(text="00")
        h_plus = Button(text="ساعت +", on_press=lambda x: self._change_hour(1))
        h_minus = Button(text="ساعت -", on_press=lambda x: self._change_hour(-1))
        m_plus = Button(text="دقیقه +", on_press=lambda x: self._change_min(1))
        m_minus = Button(text="دقیقه -", on_press=lambda x: self._change_min(-1))
        add_btn = Button(text="افزودن هشدار", on_press=self.add_alarm)

        add_row.add_widget(h_minus)
        add_row.add_widget(self.hour_val)
        add_row.add_widget(h_plus)
        add_row.add_widget(m_minus)
        add_row.add_widget(self.min_val)
        add_row.add_widget(m_plus)
        self.add_widget(add_row)
        self.add_widget(add_btn)

    def _change_hour(self, delta):
        val = (int(self.hour_val.text) + delta) % 24
        self.hour_val.text = f"{val:02d}"

    def _change_min(self, delta):
        val = (int(self.min_val.text) + delta) % 60
        self.min_val.text = f"{val:02d}"

    def add_alarm(self, *args):
        h = self.hour_val.text
        m = self.min_val.text
        row = BoxLayout(size_hint_y=None, height=50)
        lbl = Label(text=f"{h}:{m}")
        toggle = Button(text="فعال", size_hint_x=0.3)
        delete = Button(text="حذف", size_hint_x=0.3)
        row.add_widget(lbl)
        row.add_widget(toggle)
        row.add_widget(delete)

        def remove_alarm(*a):
            self.alarms_box.remove_widget(row)

        delete.bind(on_press=remove_alarm)
        self.alarms_box.add_widget(row)


# ---------------- تب ساعت جهانی ----------------
WORLD_CITIES = [
    ("تهران", 3.5),
    ("لندن", 1.0),
    ("نیویورک", -4.0),
    ("توکیو", 9.0),
    ("دبی", 4.0),
    ("پاریس", 2.0),
    ("مسکو", 3.0),
    ("سیدنی", 10.0),
    ("لس‌آنجلس", -7.0),
    ("استانبول", 3.0),
]


class WorldClockTab(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.city_labels = []

        scroll = ScrollView()
        self.box = GridLayout(cols=1, size_hint_y=None, spacing=8, padding=10)
        self.box.bind(minimum_height=self.box.setter('height'))
        scroll.add_widget(self.box)
        self.add_widget(scroll)

        for city, offset in WORLD_CITIES:
            row = BoxLayout(size_hint_y=None, height=60)
            name_lbl = Label(text=city, font_size='18sp')
            time_lbl = Label(text="--:--", font_size='20sp')
            row.add_widget(name_lbl)
            row.add_widget(time_lbl)
            self.box.add_widget(row)
            self.city_labels.append((offset, time_lbl))

        Clock.schedule_interval(self.update_times, 1)
        self.update_times(0)

    def update_times(self, dt):
        utc_now = datetime.utcnow()
        for offset, lbl in self.city_labels:
            local_time = utc_now + timedelta(hours=offset)
            lbl.text = local_time.strftime("%H:%M:%S")


# ---------------- اپ اصلی ----------------
class ClockApp(App):
    def build(self):
        tp = TabbedPanel(do_default_tab=False)

        alarm_tab = TabbedPanelItem(text="هشدار")
        alarm_tab.add_widget(AlarmTab())
        tp.add_widget(alarm_tab)

        stopwatch_tab = TabbedPanelItem(text="کرونومتر")
        stopwatch_tab.add_widget(StopwatchTab())
        tp.add_widget(stopwatch_tab)

        timer_tab = TabbedPanelItem(text="تایمر")
        timer_tab.add_widget(TimerTab())
        tp.add_widget(timer_tab)

        world_tab = TabbedPanelItem(text="ساعت جهانی")
        world_tab.add_widget(WorldClockTab())
        tp.add_widget(world_tab)

        tp.default_tab = alarm_tab
        return tp


if __name__ == '__main__':
    ClockApp().run()
