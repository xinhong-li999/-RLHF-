# 🏷️ 多模态大模型 RLHF 对齐评测标注平台

> Multi-modal LLM RLHF Alignment Evaluation & Annotation Platform

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Label Studio](https://img.shields.io/badge/Label_Studio-1.23.0-green.svg)](https://labelstud.io/)
[![Ollama](https://img.shields.io/badge/Ollama-LLaVA_7B-orange.svg)](https://ollama.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

一套端到端的多模态大模型 RLHF 对齐评测流水线。基于真实场景图像数据集，利用本地视觉模型生成候选响应，通过 Label Studio 构建三阶段标注框架，为多模态模型的 RLHF 训练提供高质量人类反馈数据。

---

## 📐 项目架构

```
                    ┌────────────────────────┐
                    │   VLM_Base_Dataset/     │
                    │   117 张真实场景图片      │
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │   Ollama + LLaVA 7B     │
                    │  本地视觉语言模型推理     │
                    └───────────┬────────────┘
                                │
            ┌───────────────────┼───────────────────┐
            │                   │                   │
     ┌──────▼──────┐    ┌──────▼──────┐    ┌──────▼──────┐
     │ 模型 A 响应  │    │ 模型 B 响应  │    │ 密集描述生成 │
     │ (含错误注入) │    │ (准确描述)   │    │ (场景描述)   │
     └──────┬──────┘    └──────┬──────┘    └──────┬──────┘
            │                   │                   │
            └───────────────────┼───────────────────┘
                                │
                    ┌───────────▼────────────┐
                    │     dataset.csv         │
                    │  image | A_resp | B_resp│
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │     Label Studio       │
                    │  ┌──────────────────┐  │
                    │  │ 📝 密集描述评估  │  │
                    │  │ ❓ VQA 问答构建  │  │
                    │  │ ⚖️ 幻觉归因+偏好  │  │
                    │  └──────────────────┘  │
                    └────────────────────────┘
```

## 🎯 标注任务设计

### 任务一：精细化密集描述 (Dense Caption)
- 从主体特征、色彩光影、空间相对位置等维度评估模型描述质量
- 输出：高质量的场景描述文本

### 任务二：高难度视觉问答对设计 (VQA)
- 设计需要结合图像深度推理的问题
- 给出官方黄金标准答案
- 评测模型在复杂视觉推理任务上的表现

### 任务三：多模态幻觉归因与响应偏好评测
- **幻觉打标**：识别模型是否存在物体幻觉、空间关系错误等
- **偏好排序**：在不知模型来源的情况下盲评 A/B 响应质量

---

## 🚀 快速开始

### 环境要求

- Python 3.10+
- [Ollama](https://ollama.com/) (本地视觉模型推理)
- Windows 10/11 (标注平台)

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动本地视觉模型

```bash
# 安装 Ollama 并拉取 LLaVA
ollama serve
ollama pull llava:7b
```

### 3. 图片准备

将待标注图片放入 `VLM_Base_Dataset/` 目录，运行标准化重命名：

```bash
python rename_images.py
# 输出: vlm_img_0001.jpg ~ vlm_img_0117.jpg
```

### 4. 生成评测数据

```bash
python generate_eval_data.py
# 调用 LLaVA 逐张分析图片，生成模型 A/B 对比响应
# 输出: dataset.csv (image, model_a_response, model_b_response)
```

### 5. 启动服务

```bash
# 终端 1: 启动 CORS 图片服务器
python image_server.py

# 终端 2: 启动 Label Studio
label-studio start
# 或双击 run_project.bat (Windows)
```

### 6. 导入项目

1. 浏览器打开 `http://localhost:8080`
2. 创建项目 → 导入 `dataset.csv`
3. 标注模板 → 粘贴 `label_studio_template.xml`
4. 开始标注！

---

## 📁 项目文件说明

| 文件 | 说明 |
|------|------|
| `generate_eval_data.py` | 核心脚本：调用 LLaVA 生成图像描述 + 错误注入 |
| `image_server.py` | CORS 本地图片 HTTP 服务器 (端口 9999) |
| `label_studio_template.xml` | Label Studio 三任务标注配置模板 |
| `rename_images.py` | 图片批量标准化重命名工具 |
| `run_project.bat` | Windows 一键启动脚本 |
| `dataset.csv` | 生成的 117 条评测数据集 |

## 🔧 技术栈

- **视觉推理**: Ollama + LLaVA 7B (本地部署)
- **标注平台**: Label Studio 1.23.0 (Community Edition)
- **数据管道**: Python (csv, requests, sqlite3)
- **图片服务**: 自建 CORS HTTP Server
- **错误注入**: 空间方位对调、物体幻觉添加、色彩替换等

## 📊 数据集统计

| 指标 | 数值 |
|------|------|
| 图片数量 | 117 |
| 每张图片模型响应 | 2 条 (A + B) |
| 标注任务数 | 3 (描述 + VQA + 偏好) |
| 模型描述语言 | 中文 |

## 📝 License

MIT License
