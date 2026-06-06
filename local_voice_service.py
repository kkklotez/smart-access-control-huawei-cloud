import pyttsx3
from datetime import datetime
import threading

class VoiceService:
    def __init__(self, ak=None, sk=None, project_id=None, region=None):
        pass

    def generate_welcome(self, person_name, person_type="employee"):
        # 语音逻辑完全在后台运行，不影响主程序
        def speak():
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', 170)
                hour = datetime.now().hour
                if 5 <= hour < 12:
                    greeting = "早上好"
                elif 12 <= hour < 18:
                    greeting = "下午好"
                else:
                    greeting = "晚上好"
                text = f"{person_name}，{greeting}，欢迎光临"
                engine.say(text)
                engine.runAndWait()
                engine.stop()
            except Exception as e:
                print("后台语音异常:", e)

        # 启动线程，不等待
        threading.Thread(target=speak, daemon=True).start()
        # 立刻返回成功，不让前端卡死
        return True, None
