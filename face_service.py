import base64
import io

from huaweicloudsdkcore.auth.credentials import BasicCredentials
from huaweicloudsdkcore.exceptions import exceptions
from huaweicloudsdkfrs.v2 import (
    AddFacesBase64Req,
    AddFacesByBase64Request,
    CompareFaceByBase64Request,
    CreateFaceSetReq,
    CreateFaceSetRequest,
    DetectFaceByBase64Request,
    DetectLiveFaceByBase64Request,
    FaceCompareBase64Req,
    FaceDetectBase64Req,
    FaceSearchBase64Req,
    FrsClient,
    LiveDetectFaceBase64Req,
    SearchFaceByBase64Request,
)
from huaweicloudsdkfrs.v2.region.frs_region import FrsRegion


class FaceRecognitionService:
    def __init__(self, ak, sk, project_id, region, face_set_name, face_set_capacity=10000):
        self.ak = ak
        self.sk = sk
        self.project_id = project_id
        self.region = region
        self.face_set_name = face_set_name
        self.face_set_capacity = face_set_capacity

        credentials = BasicCredentials(ak, sk)
        self.client = (
            FrsClient.new_builder()
            .with_credentials(credentials)
            .with_region(FrsRegion.value_of(region))
            .build()
        )

        self.face_search_enabled = True
        print(f"FRS client initialized for region: {region}")

    def pil_to_base64(self, pil_image):
        buffer = io.BytesIO()
        pil_image.save(buffer, format="JPEG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    def detect_face(self, pil_image, attributes="2,4,6,7,12,13"):
        try:
            request = DetectFaceByBase64Request()
            request.body = FaceDetectBase64Req(
                attributes=attributes,
                image_base64=self.pil_to_base64(pil_image),
            )
            return self.client.detect_face_by_base64(request)
        except exceptions.ClientRequestException as e:
            return {"error": str(e.error_msg)}
        except Exception as e:
            return {"error": str(e)}

    def extract_attributes(self, face):
        result = {}
        if not face or not getattr(face, "attributes", None):
            return result

        attrs = face.attributes

        if getattr(attrs, "age", None) is not None:
            result["age"] = attrs.age
        if getattr(attrs, "gender", None) is not None:
            result["gender"] = attrs.gender
        if getattr(attrs, "mask", None) is not None:
            result["mask"] = attrs.mask
        if getattr(getattr(attrs, "expression", None), "type", None) is not None:
            result["expression"] = attrs.expression.type
        if getattr(getattr(attrs, "quality", None), "total_score", None) is not None:
            result["quality_score"] = attrs.quality.total_score

        return result

    def add_face(self, pil_image, external_image_id):
        if not self.face_search_enabled:
            print("face_search_enabled is False, skipping add_face")
            return None

        try:
            request = AddFacesByBase64Request()
            request.face_set_name = self.face_set_name
            request.body = AddFacesBase64Req(
                image_base64=self.pil_to_base64(pil_image),
                external_image_id=external_image_id,
            )
            response = self.client.add_faces_by_base64(request)
            return response.faces[0].face_id if response and response.faces else None
        except exceptions.ClientRequestException as e:
            print(f"add_face failed: {e.error_msg}")
            return None
        except Exception as e:
            print(f"add_face error: {e}")
            return None

    def live_detect_silent(self, pil_image):
        try:
            request = DetectLiveFaceByBase64Request()
            request.body = LiveDetectFaceBase64Req(
                image_base64=self.pil_to_base64(pil_image)
            )
            response = self.client.detect_live_face_by_base64(request)
            result = getattr(response, "result", None)
            if not result:
                raise RuntimeError("live-detect empty result")

            is_alive = bool(getattr(result, "alive", False))
            confidence = float(getattr(result, "confidence", 0) or 0)
            message = "live" if is_alive else "spoof"
            return is_alive, confidence, message
        except Exception as e:
            print(f"live_detect_silent failed: {e}")
            raise

    def search_face(self, pil_image, top_n=1, threshold=0.7):
        if not self.face_search_enabled:
            return []

        try:
            request = SearchFaceByBase64Request()
            request.face_set_name = self.face_set_name
            request.body = FaceSearchBase64Req(
                image_base64=self.pil_to_base64(pil_image),
                top_n=top_n,
                threshold=threshold,
            )
            response = self.client.search_face_by_base64(request)
            return response.faces if response else []
        except exceptions.ClientRequestException as e:
            print(f"search_face failed: {e.error_msg}")
            return []
        except Exception as e:
            print(f"search_face error: {e}")
            return []

    def init_face_set(self):
        try:
            request = CreateFaceSetRequest()
            request.body = CreateFaceSetReq(
                face_set_name=self.face_set_name,
                face_set_capacity=self.face_set_capacity,
            )
            self.client.create_face_set(request)
            return f"Face set {self.face_set_name} created"
        except Exception as e:
            message = str(e)
            if "already exists" in message.lower():
                return f"Face set {self.face_set_name} already exists"
            return f"Face set init warning: {message}"

    def compare_faces(self, image1, image2):
        try:
            request = CompareFaceByBase64Request()
            request.body = FaceCompareBase64Req(
                image1_base64=self.pil_to_base64(image1),
                image2_base64=self.pil_to_base64(image2),
            )
            response = self.client.compare_face_by_base64(request)
            return response.similarity if response else 0
        except exceptions.ClientRequestException as e:
            print(f"compare_faces failed: {e.error_msg}")
            return 0
        except Exception as e:
            print(f"compare_faces error: {e}")
            return 0
