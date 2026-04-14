# Changelog

## [2025-01-26] v1.0.1 - 全面优化

### DPI/缩放适配
- 修改 Qt DPI 策略为 RoundPreferFloor，支持 120%/150% Windows 缩放
- 所有字体使用 point-size 替代 pixel-size，跟随系统 DPI 自适应
- 移除 QSS 中所有硬编码 font-size px 规则
- 自动检测系统中文字体（微软雅黑/思源黑体）

### 性能优化
- 棋盘格背景渲染从逐像素 Python 循环改为 QPainter drawTiledPixmap，大幅提速
- Trim 裁剪计算从逐像素 pixelColor 改为 constScanLine 原始字节访问

### 错误处理
- 加载失败的图片不再导致崩溃，自动创建占位符并跳过
- 精灵列表只在实际添加成功时才触发变更信号
- 打包操作添加 try/except 包裹，异常信息显示在状态栏

### UI/UX 改进
- 空白状态显示欢迎提示文字 "Drag & drop images here..."
- 主窗口最小尺寸调整为 900×550，兼容小屏幕
- Splitter 面板宽度范围放宽
- 重写暗色主题 QSS，新增 welcomeTitle/MessageBox 样式

## [2025-01-26] v1.0.0 - 初始版本
- MaxRects 矩形打包算法（5种启发式）
- PySide6 (Qt6) 暗色主题 GUI
- 支持拖拽添加精灵图片
- 实时预览打包结果，缩放/平移
- 7种数据导出格式 (JSON/XML/CSS/TXT)
- 4种图片格式 (PNG/JPG/BMP/WEBP)
- 项目保存/加载 (.htpproj)
- PyInstaller 单文件 exe 打包
