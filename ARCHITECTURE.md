# HeituTexturePacker 架构文档

## 概述
HeituTexturePacker 是一款专业的纹理图集打包工具，功能对标 TexturePacker。基于 **PySide6 (Qt6)** 构建，采用自定义暗色主题，提供美观大气的用户界面。

## 技术栈
- **语言**: Python 3.10+
- **GUI 框架**: PySide6 (Qt6)
- **打包算法**: MaxRects Bin Packing
- **图像处理**: Qt QImage + Pillow (备用)

## 项目结构

```
HeituTexturePacker/
├── main.py                 # 程序入口
├── requirements.txt        # Python 依赖
├── .gitignore
├── README.md               # 用户手册
├── ARCHITECTURE.md         # 本文档 (架构说明)
├── resources/
│   └── icons/              # 图标资源 (预留)
└── src/
    ├── __init__.py
    ├── app.py              # 主窗口 (MainWindow)
    ├── packer.py           # MaxRects 打包算法
    ├── models.py           # 数据模型
    ├── exporter.py         # 导出器 (图片+数据)
    ├── preview.py          # Atlas 预览组件
    ├── sprite_list.py      # 精灵列表组件
    ├── settings.py         # 设置面板组件
    └── theme.py            # 暗色主题样式表 (QSS)
```

## 模块详解

### 1. `main.py` — 入口
- 初始化 QApplication，应用全局暗色主题 (QSS)
- 设置高 DPI 支持和默认字体
- 创建并显示 MainWindow

### 2. `src/app.py` — 主窗口 (MainWindow)
- **继承**: `QMainWindow`
- **布局**: 三栏式 QSplitter
  - 左侧: `SpriteListWidget` — 精灵列表 (260-450px)
  - 中间: `PreviewPanel` — Atlas 预览 (弹性宽度)
  - 右侧: `SettingsPanel` — 设置面板 (280-400px)
- **菜单栏**: File / Edit / View / Help
- **工具栏**: 添加精灵、打包、导出、视图控制
- **状态栏**: 显示操作状态信息
- **核心功能**:
  - 自动打包: 精灵或设置变化后 300ms 防抖自动重新打包
  - 项目管理: `.htpproj` JSON 格式的项目文件保存/加载
  - 导出: 调用 Exporter 生成图片和数据文件
  - 窗口状态持久化 (QSettings)

### 3. `src/packer.py` — MaxRects 打包算法
- **类 `MaxRectsPacker`**: 核心 MaxRects bin packing 实现
  - 维护空闲矩形列表 (`free_rects`)
  - 支持 5 种启发式算法:
    - `BestShortSideFit` — 短边最佳适配 (默认)
    - `BestLongSideFit` — 长边最佳适配
    - `BestAreaFit` — 面积最佳适配
    - `BottomLeft` — 左下角规则
    - `ContactPoint` — 接触点规则
  - 支持旋转放置
  - 支持 padding（间距）
- **函数 `pack_sprites()`**: 高层封装
  - 接收精灵字典 `{id: (width, height)}`
  - 按最大边降序排序后打包
  - 计算实际使用边界
  - 支持 Power-of-Two 和强制正方形
  - 返回 `PackResult`（已放置列表、失败列表、尺寸、填充率）

### 4. `src/models.py` — 数据模型
- **`SpriteData`**: 精灵数据
  - 原始路径 / 尺寸
  - 裁切信息 (`TrimRect`)
  - 打包后位置 / 旋转状态
  - 懒加载图像 (`QImage`) 和缩略图 (`QPixmap`)
  - `calculate_trim()`: 透明像素裁切
- **`AtlasSettings`**: Atlas 生成设置
  - 纹理尺寸限制
  - 间距 / 裁切 / 旋转 / POT / 正方形
  - 输出格式 / 图片格式 / 缩放
- **`TrimRect`**: 裁切矩形
- **`ProjectData`**: 项目数据

### 5. `src/exporter.py` — 导出器
- **图片导出**: `export_atlas_image()` 使用 QPainter 将精灵绘制到 Atlas
- **数据导出**: 支持 7 种格式
  - `JSON (Hash)` — TexturePacker 标准格式，以文件名为 key
  - `JSON (Array)` — 数组格式
  - `XML (Generic)` — 通用 XML
  - `XML (Cocos2d)` — Cocos2d plist 格式
  - `XML (Unity)` — Unity 兼容格式
  - `CSS` — CSS sprite 样式
  - `Plain Text` — 纯文本坐标
- **图片格式**: PNG / JPG / BMP / WEBP

### 6. `src/preview.py` — Atlas 预览
- **`AtlasPreviewWidget`** (继承 `QGraphicsView`)
  - 棋盘格背景（半透明区域可视化）
  - 鼠标滚轮缩放（以鼠标为锚点）
  - 拖拽平移
  - 精灵边框显示/隐藏
  - 选中精灵高亮显示
  - 工具提示显示精灵名和尺寸
- **`PreviewPanel`**: 包含预览视图 + 底部缩放控制条
  - 缩放滑块 (10%-500%)
  - 尺寸 / 精灵数量 / 填充率信息

### 7. `src/sprite_list.py` — 精灵列表
- **`SpriteListWidget`**: 左侧精灵管理面板
  - 搜索过滤
  - 添加文件 / 添加文件夹
  - 删除选中 / 清空全部
  - 缩略图列表 (48x48)
  - 拖放支持（从文件管理器拖入图片）
  - 右键上下文菜单
  - 多选支持
  - 信号: `sprites_changed`, `sprite_selected`

### 8. `src/settings.py` — 设置面板
- **`SettingsPanel`**: 右侧可滚动设置面板
  - **Texture 组**: 最大宽高 / POT / 正方形
  - **Layout 组**: 算法 / 启发式 / 旋转 / 裁切
  - **Spacing 组**: 边框间距 / 形状间距 / 内部间距 / 拉伸
  - **Output 组**: 数据格式 / 图片格式 / 缩放 / 预乘Alpha
  - **File 组**: 输出名称 / 输出路径

### 9. `src/theme.py` — 暗色主题
- 定义颜色调色板 (`COLORS` 字典)
- 完整 QSS 样式表 (`DARK_THEME`)
- 覆盖所有 Qt 控件: 按钮、输入框、下拉框、滚动条、
  分组框、标签页、进度条、滑块、列表等
- 配色方案: 深蓝底色 (#1a1a2e) + 红色强调 (#e94560)

## 数据流

```
用户添加图片
  → SpriteListWidget.add_files()
    → 创建 SpriteData, 加载 QImage
    → sprites_changed 信号
      → MainWindow._schedule_pack()  (300ms 防抖)
        → MainWindow._do_pack()
          → 可选 trim: SpriteData.calculate_trim()
          → packer.pack_sprites() → PackResult
          → Exporter.export_atlas_image() → QImage
          → PreviewPanel.set_atlas() → 显示
```

## 快捷键
| 快捷键 | 功能 |
|--------|------|
| Ctrl+N | 新建项目 |
| Ctrl+O | 打开项目 |
| Ctrl+S | 保存项目 |
| Ctrl+Shift+S | 另存为 |
| Ctrl+I | 添加精灵 |
| Ctrl+Shift+I | 添加文件夹 |
| Ctrl+P | 立即打包 |
| Ctrl+E | 导出 |
| Ctrl+0 | 适应视图 |
| Ctrl+/- | 缩放 |
| Delete | 删除选中 |

## 运行方式

```bash
pip install -r requirements.txt
python main.py
```

## 扩展点
- **新增打包算法**: 在 `packer.py` 中实现新的 Packer 类
- **新增导出格式**: 在 `exporter.py` 的 `FORMATS` 和 `export_data()` 中扩展
- **新增主题**: 在 `theme.py` 中定义新的 QSS 字符串
- **多 Atlas 支持**: 扩展 `pack_sprites()` 支持多页输出
