import gradio as gr
import inspect


def _capture_latest_frame_with_source(source):

    def _fn(image):
        return image, source

    return _fn

def create_interface(init_result, register_employee, verify_access, compare_faces,
                     list_employees, delete_employee, view_logs, tailgating_detector):

    with gr.Blocks(title="智能门禁系统") as demo:
        # 系统标题
        gr.Markdown("""
        # 🛡️ 智能门禁系统（增强版）
        基于华为云人脸识别服务 | 集成活体检测 + 尾随检测 + 语音迎宾
        """)

        # ========== 步骤二：员工注册模块 ==========
        with gr.Tabs():
            # 1. 员工注册 Tab
            with gr.Tab("👨‍💼 员工注册"):
                gr.Markdown("### 注册新员工")
                with gr.Row():
                    # 左侧输入表单
                    with gr.Column():
                        employee_id = gr.Textbox(
                            label="员工编号",
                            placeholder="如：EMP001",
                            value="EMP001",
                        )
                        name = gr.Textbox(
                            label="员工姓名",
                            placeholder="请输入姓名",
                            value="张三",
                        )
                        reg_image = gr.Image(
                            label="人脸照片",
                            type="pil",

                            height=300,
                        )
                        reg_btn = gr.Button(
                            "✅ 注册员工",
                            variant="primary",
                            size="lg"
                        )

                    # 右侧结果展示
                    with gr.Column():
                        reg_output = gr.Textbox(
                            label="注册结果",
                            lines=10,
                            interactive=False,
                        )
                        reg_preview = gr.Image(
                            label="照片预览",
                            visible=True
                        )
                        # 事件绑定：点击注册按钮触发register_employee回调
                reg_btn.click(
                    fn=register_employee,  # 从app.py注⼊的回调函数

                inputs = [employee_id, name, reg_image],  # 输⼊组件
                outputs = [reg_output, reg_preview],  # 输出组件
                )
            with gr.Tab("🔐 门禁验证"):
                gr.Markdown("### 人脸验证开门（已集成活体检测+尾随检测+语音迎宾）")

                with gr.Row():
                    with gr.Column():
                        # State 管理：存储最新帧和输入来源
                        latest_frame = gr.State(value=None)
                        latest_source = gr.State(value="unknown")

                        # 摄像头输入
                        verify_webcam = gr.Image(
                            label="摄像头画面（可直接开始验证）",
                            type="pil",

                            height=350,
                        )

                        # 上传输入
                        verify_upload = gr.Image(
                            label="或上传照片",
                            type="pil",

                            height=200,
                        )

                        verify_btn = gr.Button("🔍 开始验证", variant="primary", size="lg")

                        # 实时状态显示
                        tailgating_status = gr.Textbox(
                            label="尾随检测状态",
                            value=tailgating_detector.get_status_text(),
                            interactive=False,
                            lines=1,
                        )

                    with gr.Column():
                        # 富文本结果展示
                        verify_result = gr.HTML(
                            label="验证结果",
                            value='<div style="padding: 40px; color: #9ca3af; text-align: center; border: 2px dashed #e5e7eb; border-radius: 16px; background: #f9fafb;">等待验证...</div>',
                        )

                        verify_status = gr.Label(label="门禁状态", value="等待验证...")

                        voice_status = gr.Textbox(
                            label="语音播报状态",
                            value="等待播报...",
                            interactive=False,
                        )

                        voice_audio = gr.Audio(
                            label="语音播报",
                            interactive=False,
                            type="filepath",
                        )

                # ========== 事件绑定 ==========

                # 摄像头变化时更新 State
                verify_webcam.change(
                    fn=_capture_latest_frame_with_source("webcam"),
                    inputs=verify_webcam,
                    outputs=[latest_frame, latest_source],
                    show_progress=False,
                )

                # 支持实时视频流（如果Gradio版本支持）
                if hasattr(verify_webcam, "stream"):
                    verify_webcam.stream(
                        fn=_capture_latest_frame_with_source("webcam"),
                        inputs=verify_webcam,
                        outputs=[latest_frame, latest_source],
                        show_progress=False,
                    )

                # 上传变化时更新 State
                verify_upload.change(
                    fn=_capture_latest_frame_with_source("upload"),
                    inputs=verify_upload,
                    outputs=[latest_frame, latest_source],
                    show_progress=False,
                )

                # 验证按钮点击
                verify_btn.click(
                    fn=verify_access,
                    inputs=[latest_frame, latest_source],
                    outputs=[verify_result, verify_status, voice_status, voice_audio, tailgating_status],
                )

            # 3. 人脸比对 Tab
            with gr.Tab("🆚 人脸比对"):
                gr.Markdown("### 1:1人脸比对")
                with gr.Row():
                    compare_img1 = gr.Image(
                        label="照片1",
                        type="pil",

                        height=250,
                    )
                    compare_img2 = gr.Image(
                        label="照片2",
                        type="pil",

                        height=250,
                    )
                compare_btn = gr.Button(
                    "🔍 开始比对",
                    variant="primary",
                    size="lg"
                )
                with gr.Row():
                    compare_result = gr.Textbox(
                        label="比对结果",
                        lines=4,
                        interactive=False,
                    )
                    # 数值仪表盘显示相似度（补全文档缺失的部分）
                    similarity_gauge = gr.Number(
                        label="相似度",
                        value=0.0,
                        interactive=False,
                    )
            compare_btn.click(
                fn=compare_faces,
                inputs=[compare_img1, compare_img2],
                outputs=[compare_result, similarity_gauge]
            )
            # 4. 员工管理 Tab
            with gr.Tab("📋 员工管理"):
                gr.Markdown("### 查看和管理员工")
                with gr.Row():
                    list_btn = gr.Button(
                        "📜 列出所有员工",
                        variant="primary"
                    )
                    refresh_btn = gr.Button(
                        "🔄 刷新",
                        variant="secondary"
                    )
                employee_list = gr.Textbox(
                    label="员工列表",
                    lines=15,
                    interactive=False,
                )

                gr.Markdown("### 删除员工")
                with gr.Row():
                    del_id = gr.Textbox(
                        label="员工编号",
                        placeholder="输入要删除的员工编号"
                    )
                    del_btn = gr.Button(
                        "🗑️ 删除",
                        variant="stop"  # 危险操作使用红色样式
                    )
                del_result = gr.Textbox(
                    label="删除结果",
                    interactive=False,
                )


            list_btn.click(
                fn=list_employees,
                outputs=employee_list
            )
            refresh_btn.click(
                fn=list_employees,
                outputs=employee_list
            )
            del_btn.click(
                fn=delete_employee,
                inputs=del_id,
                outputs=del_result
            )

            with gr.Tab("📊 访问日志"):
                gr.Markdown("### 查看访问记录")

                log_limit = gr.Slider(
                    label="显示条数",
                    minimum=5,
                    maximum=100,
                    value=20,
                    step=5,
                )
                view_log_btn = gr.Button("📋 查看日志", variant="primary")

                log_output = gr.Textbox(
                    label="访问日志",
                    lines=20,
                    interactive=False,
                )
                view_log_btn.click(
                    fn=view_logs,
                    inputs=[log_limit],
                    outputs=log_output,
                )

    # 必须返回 Blocks 实例
    return demo

def format_result_card(status, title, message, timestamp, **kwargs):

    styles = {
        "success": {
            "border": "#10b981",
            "bg": "linear-gradient(135deg, #d1fae5 0%, #ecfdf5 100%)",
            "icon": "✅",
            "title_color": "#047857",
        },
        "reject": {
            "border": "#ef4444",
            "bg": "linear-gradient(135deg, #fee2e2 0%, #fef2f2 100%)",
            "icon": "❌",
            "title_color": "#b91c1c",
        },
        "security_reject": {
            "border": "#dc2626",
            "bg": "linear-gradient(135deg, #fecaca 0%, #fef2f2 100%)",
            "icon": "🛡️",
            "title_color": "#991b1b",
        },
        "alert": {
            "border": "#f59e0b",
            "bg": "linear-gradient(135deg, #fef3c7 0%, #fffbeb 100%)",
            "icon": "⚠️",
            "title_color": "#b45309",
        },
        "warning": {
            "border": "#f97316",
            "bg": "linear-gradient(135deg, #ffedd5 0%, #fff7ed 100%)",
            "icon": "⚡",
            "title_color": "#c2410c",
        },
        "error": {
            "border": "#6b7280",
            "bg": "linear-gradient(135deg, #f3f4f6 0%, #fafafa 100%)",
            "icon": "🔧",
            "title_color": "#374151",
        },
    }

    style = styles.get(status, styles["error"])

    details_html = ""

    if status == "success":
        attr = kwargs.get('attributes', {})
        details_html = f"""
        <div style="margin-top: 16px; padding-top: 16px; border-top: 1px solid rgba(0,0,0,0.1);">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 14px; color: #374151;">
                <div style="background: rgba(255,255,255,0.6); padding: 8px; border-radius: 6px;">
                    <span style="color: #6b7280;">工号</span><br>
                    <strong style="color: #111827; font-size: 16px;">{kwargs.get('employee_id', 'N/A')}</strong>
                </div>
                <div style="background: rgba(255,255,255,0.6); padding: 8px; border-radius: 6px;">
                    <span style="color: #6b7280;">相似度</span><br>
                    <strong style="color: #059669; font-size: 16px;">{kwargs.get('similarity', 0):.1%}</strong>
                </div>
                <div style="background: rgba(255,255,255,0.6); padding: 8px; border-radius: 6px;">
                    <span style="color: #6b7280;">年龄</span><br>
                    <strong style="color: #111827;">{attr.get('age', '未知')} 岁</strong>
                </div>
                <div style="background: rgba(255,255,255,0.6); padding: 8px; border-radius: 6px;">
                    <span style="color: #6b7280;">表情</span><br>
                    <strong style="color: #111827;">{attr.get('expression', '未知')}</strong>
                </div>
                <div style="background: rgba(255,255,255,0.6); padding: 8px; border-radius: 6px;">
                    <span style="color: #6b7280;">活体置信度</span><br>
                    <strong style="color: #059669;">{kwargs.get('live_confidence', 0):.2f}</strong>
                </div>
                <div style="background: rgba(255,255,255,0.6); padding: 8px; border-radius: 6px;">
                    <span style="color: #6b7280;">画面人数</span><br>
                    <strong style="color: {'#dc2626' if kwargs.get('face_count', 1) > 1 else '#059669'};">{kwargs.get('face_count', 1)} 人</strong>
                </div>
            </div>
        </div>
        """
    elif status == "security_reject":
        if kwargs.get('confidence') is not None:
            details_html = f'''
            <div style="margin-top: 12px; padding: 8px; background: rgba(255,255,255,0.5); border-radius: 6px; font-size: 12px; color: #7f1d1d;">
                安全评分: {kwargs["confidence"]:.2f} (阈值: 0.70)
            </div>
            '''
    elif status == "alert":
        details_html = f'''
        <div style="margin-top: 12px; padding: 12px; background: rgba(255,255,255,0.6); border-radius: 8px; border-left: 4px solid #f59e0b;">
            <div style="font-size: 14px; color: #92400e; font-weight: 600;">
                检测到 {kwargs.get("face_count", 0)} 个人脸进入验证区域
            </div>
            <div style="font-size: 12px; color: #b45309; margin-top: 4px;">
                请保持一人通行，避免尾随风险
            </div>
        </div>
        '''
    elif status == "reject" and kwargs.get('attributes'):
        attr = kwargs['attributes']
        details_html = f'''
        <div style="margin-top: 12px; font-size: 13px; color: #6b7280; text-align: center;">
            检测到特征：{attr.get("age", "?")}岁 · {attr.get("gender", "?")} · {attr.get("expression", "?")}
        </div>
        '''

    html = f"""
    <div style="border-radius: 16px; padding: 24px; background: {style['bg']}; border: 2px solid {style['border']}; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05); font-family: system-ui, -apple-system, sans-serif; animation: slideIn 0.3s ease-out;">
        <div style="display: flex; align-items: flex-start; gap: 16px;">
            <div style="font-size: 40px; line-height: 1; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));">
                {style['icon']}
            </div>
            <div style="flex: 1;">
                <div style="font-size: 20px; font-weight: bold; color: {style['title_color']}; margin-bottom: 4px;">
                    {title}
                </div>
                <div style="font-size: 12px; color: #6b7280; font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px;">
                    {timestamp}
                </div>
                <div style="font-size: 16px; color: #1f2937; line-height: 1.5; font-weight: 500;">
                    {message}
                </div>
                {details_html}
            </div>
        </div>
    </div>
    <style>
    @keyframes slideIn {{
        from {{ opacity: 0; transform: translateY(-10px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    </style>
    """
    return html
