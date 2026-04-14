# HeituTexturePacker

一款专业的纹理图集打包工具，功能对标 TexturePacker。

## 功能特点

- **MaxRects 打包算法** — 5 种启发式策略，高效利用纹理空间
- **实时预览** — 棋盘格背景、缩放平移、精灵高亮
- **多种导出格式** — JSON / XML (Cocos2d, Unity) / CSS / 纯文本
- **拖放支持** — 直接从文件管理器拖入图片
- **透明像素裁切** — 自动移除精灵透明边缘
- **精灵旋转** — 支持 90° 旋转以提高填充率
- **Power of Two** — 可选 2 的幂次尺寸输出
- **项目文件** — 保存/加载 .htpproj 项目配置
- **现代暗色界面** — 基于 PySide6 (Qt6) 的精美 UI

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

## 使用方法

1. 点击 **+ Add** 或拖放图片文件到左侧面板
2. 右侧面板调整打包参数（间距、旋转、裁切等）
3. 中间自动预览打包结果
4. 设置输出路径和文件名
5. 点击 **Export** 导出 Atlas 图片和坐标数据

## 系统要求

- Python 3.10+
- PySide6 >= 6.6.0

## 许可证

MIT License
