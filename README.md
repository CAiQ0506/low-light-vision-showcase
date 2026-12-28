# 低照度图像增强与显著目标合成

**机器视觉与图像处理综合设计 A**

从一张低照度猫图开始，恢复暗部细节，提取带透明通道的猫，再把原尺寸前景与缩小副本合成到新画布。网页可以逐步查看处理结果、拖动滑块对比增强前后，并切换背景和缩放比例。

[启动网页](#启动网页) · [处理流程](#处理流程) · [细节与参数对比](#细节与参数对比) · [合成效果](#合成效果) · [复现实验](#复现实验)

[![左侧是 942 × 1248 像素的低照度原图，右侧是杏色画布上的主目标和缩小副本](assets/readme/overview.webp)](assets/png/composite_apricot.png)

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

## 处理流程

![从左到右依次为曝光增强后的图像、颜色显著性热图、二值前景掩膜和放在棋盘格上的透明前景](assets/readme/pipeline.webp)

1. 估计输入的曝光增益，以 Gamma 校正提亮暗部，再用双边滤波减轻局部噪声。
2. 从图像边缘采样，在 Lab 空间估计背景颜色，以颜色差异和中心权重生成显著性图。
3. 用显著性图构建 GrabCut 种子，经掩膜后处理和边缘羽化提取透明前景。
4. 缩放副本，在新背景上对两个目标进行 Alpha 合成。

默认实验使用 **0.88** 的 Gamma 指数，平均灰度由 **11.54** 提升至 **100.78**。掩膜包含 **303,057** 个前景像素，占输入图的 **25.78%**，裁剪后的透明前景尺寸为 **481 × 915** 像素。

## 细节与参数对比

点击图片可查看大图。网页还可以切换增强方法、Gamma 和显著性阈值，逐组查看数值。

| 面部细节 | 透明边缘 |
| :---: | :---: |
| [![同一区域在原图、线性增益、加入 Gamma 和完整增强后的四幅局部图](assets/face-detail.webp)](assets/face-detail.webp) | [![面部轮廓、二值掩膜与羽化后 Alpha 边缘的局部对比](assets/boundary-detail.webp)](assets/boundary-detail.webp) |
| 对照眼睛和耳部在各增强阶段的可见度 | 对照硬掩膜边界和羽化后的透明度过渡 |

| 灰度分布 | Gamma 参数试验 |
| :---: | :---: |
| [![原图和不同增强方法的归一化灰度直方图](assets/histograms.webp)](assets/histograms.webp) | [![不同 Gamma 值下的灰度均值和标准差](assets/gamma-chart.webp)](assets/gamma-chart.webp) |
| 对照不同增强方法下的亮度分布 | 固定曝光增益，观察 Gamma 对亮度的影响 |

<details>
<summary>查看显著性阈值对比</summary>

![三种显著性阈值生成的候选区域对比](assets/thresholds.webp)

提高阈值会缩小高置信区域。低响应的暗色毛发和脚部可能被漏掉，因此主流程把显著性图用于构建 GrabCut 种子。

</details>

## 合成效果

![同一前景在杏色、浅沙色和暖玫瑰色三种画布上的双目标合成结果，图中标出了每组画布尺寸与副本比例](assets/readme/backgrounds.webp)

**下载背景实验原图** · [杏色](assets/png/composite_apricot.png) · [浅沙色](assets/png/composite_sand.png) · [暖玫瑰色](assets/png/composite_rose.png)

默认画布为 **1700 × 1260** 像素，副本比例为 **52%**。同一画布还验证了 [35%](assets/png/composite_scale_0.35.png)、[52%](assets/png/13_final_composite.png) 和 [70%](assets/png/composite_scale_0.70.png) 三种比例。网页会显示每组结果的目标尺寸和放置坐标。

页面通过静态 HTML、CSS 和 JavaScript 读取随仓库提供的实验图和数据。分割在细胡须和深色足部仍可能出现遗漏。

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
| `assets/` | 网页预览图、对比图表与可下载的合成 PNG |
| `assets/readme/` | README 中的原图与合成对照、流程图组和背景图组 |
| `start-web.cmd`、`serve.py` | Windows 双击入口和本机预览服务 |
| `python/` | 图像处理源码、原始输入和实验依赖 |
