# security.py

import time
from collections import deque


class TailgatingDetector:
    def __init__(self, window_seconds: int, threshold: int):

        self.window_seconds = window_seconds    # 默认3秒
        self.threshold = threshold               # 默认2人
        self.passing_records = deque(maxlen=50) # 通行记录队列
        self.last_open_time = 0                  # 最后一次开门时间
        self.alert_cooldown = 0                  # 告警冷却时间戳


    def check_tailgating(self, face_count, door_opening=False):

        current_time = time.time()

        # 清理时间窗口外的记录
        while self.passing_records and \
              current_time - self.passing_records[0]['time'] > self.window_seconds:
            self.passing_records.popleft()

        # 记录当前检测
        self.passing_records.append({
            'time': current_time,
            'face_count': face_count,
            'door_opening': door_opening,
        })

        # 告警冷却: 避免同一种异常连续刷屏
        if current_time < self.alert_cooldown:
            return False, "冷却中", None

        # 规则1: 开门时画面出现多张人脸
        if door_opening and face_count >= self.threshold:
            self.alert_cooldown = current_time + 5  # 5秒冷却
            return True, f"⚠️ 尾随告警: 检测到{face_count}人同时通过 (授权1人) ", "tailgating"

        # 规则2: 短时间内开门次数过多
        recent_openings = [r for r in self.passing_records if r['door_opening']]
        if len(recent_openings) >= 3:
            unique_times = set([int(r['time']) for r in recent_openings])
            if len(unique_times) <= 2:  # 3次开门发生在2秒内
                self.alert_cooldown = current_time + 5
                return True, "⚠️ 高频通行告警: 检测到异常高频通行", "frequency"

        return False, "正常", None


    def record_opening(self):
        self.last_open_time = time.time()
        self.passing_records.append({
            'time': self.last_open_time,
            'face_count': 1,
            'door_opening': True,
        })


    def get_status_text(self):
        current_time = time.time()
        recent_count = len([r for r in self.passing_records
                            if current_time - r['time'] < 10])
        status = '正常' if recent_count < 3 else '⚠️ 频繁'
        return f"近10秒通行记录: {recent_count}次 | 状态: {status}"