"""
项目集中配置文件
所有路径和参数集中管理，便于移植和修改
"""
import os

# ==================== 项目根目录 ====================
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# ==================== 图片数据 ====================
IMAGE_DIR = r"C:\Users\Administrator\Desktop\VLM_Base_Dataset"
IMAGE_SERVER_PORT = 9999
IMAGE_SERVER_URL = f"http://localhost:{IMAGE_SERVER_PORT}"
SUPPORTED_IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")

# ==================== 输出文件 ====================
OUTPUT_CSV = os.path.join(PROJECT_ROOT, "dataset.csv")
TEMPLATE_XML = os.path.join(PROJECT_ROOT, "label_studio_template.xml")

# ==================== Ollama 视觉模型 ====================
OLLAMA_API = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llava:7b"
OLLAMA_TIMEOUT = 180  # 秒
OLLAMA_TEMPERATURE = 0.7
OLLAMA_MAX_TOKENS = 300

# ==================== Label Studio ====================
LABEL_STUDIO_URL = "http://localhost:8080"
LABEL_STUDIO_DB = r"C:\Users\Administrator\AppData\Local\label-studio\label-studio\label_studio.sqlite3"
LABEL_STUDIO_EXE = r"C:\Users\Administrator\AppData\Local\Python\pythoncore-3.14-64\Scripts\label-studio.exe"

# ==================== 标注项目 ====================
PROJECT_TITLE = "多模态 RLHF 对齐评测"
ANNOTATION_TASKS = 3  # 密集描述 + VQA + 偏好排序

# ==================== 错误注入规则 ====================
HALLUCINATION_TEXTS = [
    "。此外，画面中还隐约可见一只飞鸟掠过天空。",
    "。值得注意的是，远处地面上散落着若干碎石。",
    "。画面边缘处还有一个被忽略的红色标志牌。",
    "。背景中依稀可辨一辆停靠的摩托车。",
    "。左上角处有一盏未亮的路灯。",
]
