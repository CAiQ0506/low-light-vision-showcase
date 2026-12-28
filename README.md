# 低照度图像增强与显著目标合成

机器视觉与图像处理综合设计 A 的交互式展示。以一张 942 × 1248 像素的低照度猫图为输入，依次完成亮度增强、显著性检测、前景提取和双目标合成。

![杏色画布上的实验结果，左侧为主目标，右侧为缩小副本](assets/apricot.webp)

## 启动网页

用有仓库访问权限的 GitHub 账号下载完整文件，或用 Git 克隆到本机。

```sh
git clone https://github.com/CAiQ0506/low-light-vision-showcase.git
cd low-light-vision-showcase
```

| 使用方式 | 操作 |
| --- | --- |
| Windows 双击启动 | 双击 `start-web.cmd`，预览会尝试在默认浏览器打开 |
| 命令行启动 | 在项目根目录运行 `python serve.py`，macOS 或 Linux 可用 `python3 serve.py` |
| 离线浏览 | 直接双击 `index.html`，保留同目录中的脚本、样式和 `assets/` |

启动脚本只使用 Python 3 标准库。服务默认在 [http://127.0.0.1:8765/](http://127.0.0.1:8765/) 预览，仅监听本机。按 `Ctrl+C` 停止。端口被占用时，可用 `python serve.py --port 8766` 切换端口。加上 `--no-browser` 可手动打开地址。

## 网页里能查看什么

- **处理流程**：拖动分界线对比增强前后，再切换低照度输入、增强、显著性检测、GrabCut 分割和透明前景五个阶段。
- **对比实验**：切换增强方法、Gamma 指数和显著性阈值，结合图表与实测数值观察参数变化。点击图像可查看局部细节。
- **合成画布**：比较同一画布下 35%、52%、70% 的缩小副本，也可切换杏色、浅沙色和暖玫瑰色背景。每组结果都显示画布尺寸、目标尺寸和放置坐标，并可下载原分辨率 PNG。

页面由静态 HTML、CSS 和 JavaScript 实现。上述图像和统计数据已经随仓库配好，切换选项时会读取对应的实验结果。

## 实验方法与默认结果

1. 估计输入的曝光增益，以 Gamma 校正提亮暗部，再用双边滤波减轻局部噪声。
2. 从图像边缘采样，在 Lab 空间估计背景颜色，以颜色差异和中心权重生成显著性图。
3. 用显著性图构建 GrabCut 种子，经掩膜后处理和边缘羽化提取透明前景。
4. 缩放副本，在新背景上对两个目标进行 Alpha 合成。

| 默认实验指标 | 实测值 |
| --- | --- |
| Gamma 指数 | 0.88 |
| 平均灰度 | 11.54 → 100.78 |
| 前景面积 | 303,057 像素，占输入图的 25.78% |
| 裁剪后的原尺寸前景 | 481 × 915 像素 |
| 最终画布与副本比例 | 1700 × 1260 像素，52% |

这组数值来自仓库中的示例图。细胡须和深色足部仍可能出现分割遗漏。

## 复现实验

在仓库根目录安装实验依赖，并运行主流程和对比实验。实测环境为 Python 3.13，依赖包括 NumPy、OpenCV 和 Matplotlib。

```sh
python -m pip install -r python/requirements.txt
python python/main.py
python python/comparison_experiments.py
```

`python/main.py` 将阶段图、默认合成图 `13_final_composite.png` 和 `metrics.json` 写入 `python/results/`。`python/comparison_experiments.py` 将 48 张对比实验图和 `comparison_metrics.json` 写入 `python/analysis_results/`。

也可以指定背景、比例和独立输出目录，例如使用自己的 `my_background.png`：

```sh
python python/main.py --background my_background.png --scale 0.65 --output python/custom_results
```

把 `my_background.png` 换成自己的背景图片路径。`--scale` 表示副本相对于主目标的比例，范围为大于等于 `0.1` 且小于 `1`。使用 `--input` 可指定其他输入图。重新运行实验会写入自己的结果目录，网页仍读取仓库内预置的 `assets/` 和 `data.js`。

## 文件目录

| 路径 | 用途 |
| --- | --- |
| `index.html`、`style.css`、`app.js` | 展示页、样式和交互 |
| `data.js` | 各阶段的实测数据和布局参数 |
| `assets/` | 网页预览图、图表与可下载的合成 PNG |
| `start-web.cmd`、`serve.py` | Windows 双击入口和本机预览服务 |
| `python/` | 图像处理源码、原始输入和实验依赖 |
