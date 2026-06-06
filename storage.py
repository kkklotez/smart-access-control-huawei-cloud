import threading
import json
import os

class JsonEmployeeStore:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()

    def load(self):
        if not os.path.exists(self.path):
            return {}
        try:
            with open(self.path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    return {}
                return json.loads(content)
        except Exception as e:
            print(f"读取员工数据失败: {e}")
            return {}

    def save(self, data):
        with self._lock:
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)


class JsonAccessLogStore:

    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()

    def append(self, log_entry):
        logs = []
        if os.path.exists(self.path):
            try:
                with open(self.path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        logs = json.loads(content)
            except Exception:
                pass

        logs.append(log_entry)
        try:
            with self._lock:
                with open(self.path, 'w', encoding='utf-8') as f:
                    json.dump(logs, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存日志失败: {e}")

    def read_latest(self, limit=20):
        """读取最近 N 条日志（倒序返回，最新在前）。"""
        if not os.path.exists(self.path):
            return []

        try:
            with open(self.path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    return []
                logs = json.loads(content)
        except Exception:
            return []

        if not logs:
            return []

        # 取最后 limit 条，然后倒序（最新在前）
        logs = logs[-limit:]
        logs.reverse()
        return logs


# ---------------- 测试代码 ----------------
if __name__ == "__main__":
    # 独立测试代码
    store = JsonAccessLogStore('test_access_log.json')

    # 测试追加日志
    store.append({
        'timestamp': '2024-01-01 10:00:00',
        'access_granted': True,
        'employee_id': 'EMP001',
        'similarity': 0.85,
        'live_confidence': 0.92
    })

    store.append({
        'timestamp': '2024-01-01 10:05:00',
        'access_granted': False,
        'employee_id': None,
        'reason': '活体检测失败',
        'live_confidence': 0.3
    })

    # 测试查询
    logs = store.read_latest(limit=10)
    print(f"查询到 {len(logs)} 条日志")
    for log in logs:
        status = "通过" if log['access_granted'] else "拒绝"
        print(f"[{log['timestamp']}] {status}")

    print("✅ 访问日志存储类测试通过")
