# 智能门禁系统（增强版）

基于华为云人脸识别服务构建的智能门禁课程项目，支持员工人脸注册、门禁身份验证、活体检测、尾随告警、语音迎宾和访问日志管理。前端使用 Gradio 搭建，后端通过 JSON 文件保存员工信息和访问记录。

## 功能特性

- 员工注册：录入员工编号、姓名和人脸照片，并写入人脸库。
- 门禁验证：上传照片或使用摄像头进行 1:N 人脸识别。
- 活体检测：调用华为云 FRS 活体检测能力，降低照片/屏幕攻击风险。
- 尾随告警：检测验证区域内多张人脸或短时间高频通行。
- 人脸比对：支持两张人脸图片的 1:1 相似度比对。
- 访问日志：记录通行结果、相似度、活体置信度、异常原因等信息。
- 语音迎宾：验证通过后触发本地语音播报。

## 项目截图

### 门禁验证通过

![门禁验证通过](assets/screenshots/access-granted.png)

### 尾随检测告警

![尾随检测告警](assets/screenshots/tailgating-alert.png)

### 员工注册

![员工注册](assets/screenshots/employee-register.png)

### 身份未识别

![身份未识别](assets/screenshots/access-denied.png)

### 人脸比对

![人脸比对](assets/screenshots/face-compare.png)

### 访问日志

![访问日志](assets/screenshots/access-logs.png)

## 技术栈

- Python
- Gradio
- Huawei Cloud FRS
- pyttsx3
- JSON 本地存储

## 运行方式

1. 创建并激活虚拟环境。

```bash
python -m venv .venv
```

2. 安装依赖。

```bash
pip install -r requirements.txt
```

3. 设置华为云环境变量。

Windows PowerShell 示例：

```powershell
$env:HUAWEI_AK="your_ak"
$env:HUAWEI_SK="your_sk"
$env:HUAWEI_PROJECT_ID="your_project_id"
$env:HUAWEI_PROJECT_NAME="your_project_name"
$env:HUAWEI_REGION="cn-north-4"
```

4. 启动应用。

```bash
python app.py
```

启动后在浏览器中打开 Gradio 输出的本地地址。

## 环境变量

| 变量名 | 说明 |
| --- | --- |
| `HUAWEI_AK` | 华为云 Access Key |
| `HUAWEI_SK` | 华为云 Secret Key |
| `HUAWEI_PROJECT_ID` | 华为云项目 ID |
| `HUAWEI_PROJECT_NAME` | 华为云项目名称 |
| `HUAWEI_REGION` | 华为云区域，默认 `cn-north-4` |
| `FACE_SET_NAME` | 人脸库名称，默认 `employee_db` |

## 安全说明

本项目不会在代码中保存 AK/SK 等云服务密钥。请通过环境变量配置敏感信息，并避免提交 `.env`、访问日志、员工数据、人脸图片等运行数据。

## 测试

项目保留了存储模块、尾随检测模块和日志展示的基础测试代码，位于 `tests/` 目录。

```bash
python tests/test_storage.py
python tests/test_security.py
python tests/test_view_logs.py
```

## 说明

这是课程作业项目，重点展示云端人脸识别服务在门禁场景中的集成方式，以及基础安全策略、日志审计和交互界面实现。
