# 测试代码
import os

from storage import JsonAccessLogStore
from features import view_logs

log_path = 'test_access_log_temp.json'
log_store = JsonAccessLogStore(log_path)

# 添加测试日志
log_store.append({
    'timestamp': '2024-01-01 10:00:00',
    'access_granted': True,
    'employee_id': 'EMP001',
    'similarity': 0.85,
    'live_confidence': 0.92,
    'face_count': 1
})

log_store.append({
    'timestamp': '2024-01-01 10:05:00',
    'access_granted': False,
    'reason': '尾随告警',
    'alert_type': 'tailgating',
    'face_count': 3
})

# 查看日志
logs_text = view_logs(log_store, limit=10)

print(logs_text)

if os.path.exists(log_path):
    os.remove(log_path)
