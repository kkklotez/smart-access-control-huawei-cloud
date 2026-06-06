# 测试代码
from security import TailgatingDetector

detector = TailgatingDetector(window_seconds=3, threshold=2)

# 测试场景1: 正常单人通过
is_alert, msg, alert_type = detector.check_tailgating(1, door_opening=True)
print(f"单人通过: 告警={is_alert}, 消息={msg}")
detector.record_opening()

# 测试场景2: 尾随 (多人同时)
is_alert, msg, alert_type = detector.check_tailgating(3, door_opening=True)
print(f"3人通过: 告警={is_alert}, 消息={msg}, 类型={alert_type}")

# 测试场景3: 高频通行 (模拟3秒内3次开门)
detector2 = TailgatingDetector(window_seconds=3, threshold=2)
detector2.record_opening()
detector2.record_opening()
detector2.record_opening()

is_alert, msg, alert_type = detector2.check_tailgating(1, door_opening=True)
print(f"高频通行: 告警={is_alert}, 消息={msg}, 类型={alert_type}")

# 测试状态文本
print(f"状态文本: {detector.get_status_text()}")

print("✅ 尾随检测器测试完成")
