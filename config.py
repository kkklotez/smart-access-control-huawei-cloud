
import os

class Config:
    HUAWEI_AK = os.getenv('HUAWEI_AK')
    HUAWEI_SK = os.getenv('HUAWEI_SK')
    HUAWEI_PROJECT_ID = os.getenv('HUAWEI_PROJECT_ID')
    HUAWEI_PROJECT_NAME = os.getenv('HUAWEI_PROJECT_NAME')
    HUAWEI_REGION = os.getenv('HUAWEI_REGION', 'cn-north-4')
    FACE_SET_NAME = os.getenv('FACE_SET_NAME', 'employee_db')
    FACE_SET_CAPACITY = 10000
    SIMILARITY_THRESHOLD = 0.75
    QUALITY_THRESHOLD = 0.4
    LIVE_DETECT_THRESHOLD = 0.7
    USE_ACTION_LIVE = False
    SIS_REGION = os.getenv('SIS_REGION', 'cn-north-4')
    SIS_ENDPOINT = os.getenv('SIS_ENDPOINT', '')
    VOICE_TYPE = 'xiaoyan'
    VOICE_SPEED = 0
    VOICE_VOLUME = 80
    TAILGATING_WINDOW = 3
    TAILGATING_THRESHOLD = 2



    # ==================== 活体检测配置（新增） ====================
    LIVE_DETECT_THRESHOLD = 0.7  # 活体置信度阈值（主要用于展示）
    USE_ACTION_LIVE = False       # False=静默活体（单张图）, True=动作活体

    # ==================== 语音合成(SIS)配置（新增） ====================
    SIS_REGION = os.getenv('SIS_REGION', 'cn-north-4')
    SIS_ENDPOINT = os.getenv('SIS_ENDPOINT', '')
    VOICE_TYPE = 'xiaoyan'     # 音色
    VOICE_SPEED = 0           # 语速: -500~500
    VOICE_VOLUME = 80         # 音量: 0~100
    ENABLE_VOICE = True       # 语音开关

    # ==================== 尾随检测配置（新增） ====================
    TAILGATING_WINDOW = 3       # 检测时间窗口（秒）
    TAILGATING_THRESHOLD = 2    # 触发告警的人脸数量阈值

    @classmethod
    def validate(cls):
        required = {
            "HUAWEI_AK": cls.HUAWEI_AK,
            "HUAWEI_SK": cls.HUAWEI_SK,
            "HUAWEI_PROJECT_ID": cls.HUAWEI_PROJECT_ID,
        }
        missing = [name for name, value in required.items() if not value]
        if missing:
            raise RuntimeError(
                "缺少华为云配置环境变量: "
                + ", ".join(missing)
                + "。请参考 README 设置后再启动。"
            )
