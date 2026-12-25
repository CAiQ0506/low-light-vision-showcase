# 低照度图像增强与显著目标合成

机器视觉与图像处理综合设计 A 的交互式展示。网页可离线打开，所有图片和数据文件都在项目内。

## 打开网页

直接在浏览器中打开 `index.html`。也可以在项目目录运行：

```powershell
python -m http.server 8000
```

地址为 `http://localhost:8000`。网页用静态 HTML、CSS 和 JavaScript 实现，可部署到静态托管服务的站点根目录或子目录。

网页包含前后对比滑块、五个处理阶段、三组实测参数对比、六种画布与比例方案，并可下载各方案原尺寸 PNG。画布切换展示的是 Python 已生成的结果。

## 复现实验

```powershell
cd python
python -m pip install -r requirements.txt
python main.py
python comparison_experiments.py
```

`main.py` 输出至 `results/`，补充实验输出至 `analysis_results/`。网页的数据对应这两组实际实验。
