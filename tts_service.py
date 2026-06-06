import json
import os
from datetime import datetime
import requests
from huaweicloudsdkcore.auth.credentials import BasicCredentials
from huaweicloudsdkcore.auth.credentials import DerivationAKSKSigner
from huaweicloudsdkcore.sdk_request import SdkRequest
from config import Config
import os
from datetime import datetime

class VoiceService:

    def __init__(self, ak, sk, project_id, region):
        self.ak = ak
        self.sk = sk
        self.project_id = project_id
        self.region = region
        self.cache_dir = "/voice_cache"
        os.makedirs(self.cache_dir, exist_ok=True)


    def generate_welcome(self, person_name, person_type="employee"):
        try:
            # 根据时间段生成不同的问候语
            hour = datetime.now().hour
            if 5 <= hour < 12:
                greeting = "早上好"
            elif 12 <= hour < 14:
                greeting = "中午好"
            elif 14 <= hour < 18:
                greeting = "下午好"
            else:
                greeting = "晚上好"

            # 根据人员类型生成不同文案
            if person_type == "employee":
                text = f"{person_name}，{greeting}，欢迎回到公司，祝您工作愉快。"
            elif person_type == "vip":
                text = f"尊敬的{person_name}，{greeting}，欢迎莅临指导。"
            elif person_type == "visitor":
                text = f"尊敬的访客{person_name}，{greeting}，欢迎光临，请配合登记。"
            else:
                text = f"{greeting}，欢迎光临。"

            # 缓存: 同一个人同一个小时使用同一份语音
            cache_file = os.path.join(
                self.cache_dir, f"welcome_{person_name}_{hour}.wav"
            )
            if os.path.exists(cache_file):
                return True, cache_file

            # 构建请求
            body = {
                "text": text,
                "config": {
                    "audio_format": "wav",
                    "sample_rate": "16000",
                    "property": "chinese_xiaoyan_common",
                    "speed": Config.VOICE_SPEED,
                    "pitch": 0,
                    "volume": Config.VOICE_VOLUME,
                },
            }
            body_json = json.dumps(body, ensure_ascii=False)

            # 发送请求（简化版，实际需处理多 endpoint 重试）
            host = f"sis.{self.region}.myhuaweicloud.com"
            resource_path = f"/v1/{self.project_id}/tts"

            signer = DerivationAKSKSigner(BasicCredentials(self.ak, self.sk))
            sdk_req = SdkRequest(
                method="POST",
                schema="https",
                host=host,
                resource_path=resource_path,
                query_params=[],
                header_params={"Content-Type": "application/json"},
                body=body_json,
            )

            sdk_req = signer.sign(sdk_req, derived_auth_service_name="sis",
                                  region_id=self.region)

            url = f"https://{host}{resource_path}"
            resp = requests.post(url, headers=sdk_req.header_params,
                                 data=body_json.encode("utf-8"), timeout=10)

            if resp.status_code == 200:
                with open(cache_file, "wb") as f:
                    f.write(resp.content)
                return True, cache_file
            else:
                return False, f"TTS 失败: {resp.status_code}"

        except Exception as e:
            return False, str(e)