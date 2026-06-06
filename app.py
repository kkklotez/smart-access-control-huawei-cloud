import os
import sys
import builtins

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

_ORIGINAL_PRINT = builtins.print
_SUPPRESSED_LOGS = {
    "【正确回调被调用】即将执行语音版本！",
    "🔥🔥🔥 真正的门禁验证函数运行！语音即将播放！",
}


def _filtered_print(*args, **kwargs):
    if args and isinstance(args[0], str):
        if args[0] in _SUPPRESSED_LOGS:
            return
        if args[0].startswith("[verify] "):
            return
        if args[0].startswith("语音已触发: success="):
            return
    _ORIGINAL_PRINT(*args, **kwargs)


builtins.print = _filtered_print

from config import Config
from ui import create_interface
from face_service import FaceRecognitionService
from storage import JsonEmployeeStore, JsonAccessLogStore
from security import TailgatingDetector
from local_voice_service import VoiceService
from features import list_employees
from features import delete_employee


# ====================== 初始化服务 ======================
Config.validate()

face_service = FaceRecognitionService(
    ak=Config.HUAWEI_AK,
    sk=Config.HUAWEI_SK,
    project_id=Config.HUAWEI_PROJECT_ID,
    region=Config.HUAWEI_REGION,
    face_set_name=Config.FACE_SET_NAME,
    face_set_capacity=Config.FACE_SET_CAPACITY,
)

if hasattr(Config, "HUAWEI_PROJECT_NAME"):
    face_service.project_name = Config.HUAWEI_PROJECT_NAME

init_result = face_service.init_face_set()

employee_store = JsonEmployeeStore("employee_db.json")
log_store = JsonAccessLogStore("access_log.json")

tailgating_detector = TailgatingDetector(
    window_seconds=Config.TAILGATING_WINDOW,
    threshold=Config.TAILGATING_THRESHOLD
)

voice_service = VoiceService(
    ak=Config.HUAWEI_AK,
    sk=Config.HUAWEI_SK,
    project_id=Config.HUAWEI_PROJECT_ID,
    region=Config.SIS_REGION
)

# ====================== UI 回调函数 ======================
def register_employee(employee_id, name, image):
    from features import register_employee as f
    return f(face_service, employee_store, employee_id, name, image)

def verify_access(image, image_source="unknown"):
    print("【正确回调被调用】即将执行语音版本！")  # 调试
    from features import verify_access as f
    return f(
        face_service,
        voice_service,
        employee_store,
        log_store,
        tailgating_detector,
        image,
        image_source
    )

def compare_faces(image1, image2):
    from features import compare_faces as f
    return f(face_service, image1, image2)

def list_employees():
    from features import list_employees as _list_employees
    return _list_employees(employee_store)

def delete_employee(employee_id):
    from features import delete_employee as _delete_employee
    return _delete_employee(employee_store, employee_id)

def view_logs(limit = 20):
    from features import view_logs as _view_logs
    return _view_logs(log_store, limit=limit)

# ====================== 创建应用 ======================
def create_app():
    return create_interface(
        init_result=init_result,
        register_employee=register_employee,
        verify_access=verify_access,
        compare_faces=compare_faces,
        list_employees=list_employees,
        delete_employee=delete_employee,
        view_logs=view_logs,
        tailgating_detector=tailgating_detector
    )

# ====================== 启动 ======================
if __name__ == "__main__":
    demo = create_app()
    demo.launch(
        server_name="127.0.0.1",
        server_port=None
    )



