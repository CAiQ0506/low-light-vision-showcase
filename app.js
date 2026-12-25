(() => {
  'use strict';

  const { main, studies } = window.experimentData;
  const $ = (id) => document.getElementById(id);
  const img = (name) => `./assets/${name}.webp`;
  const decimal = (number) => number.toFixed(2);
  const pixels = (width, height) => `${width} × ${height} px`;
  const count = new Intl.NumberFormat('zh-CN');

  function make(tag, content, className) {
    const node = document.createElement(tag);
    if (content) node.textContent = content;
    if (className) node.className = className;
    return node;
  }

  function renderDetails(container, entries) {
    container.replaceChildren(...entries.map(([label, value]) => {
      const row = make('div');
      row.append(make('dt', label), make('dd', value));
      return row;
    }));
  }

  function addChoices(container, options, onSelect, withThumb = false) {
    return options.map((option, index) => {
      const button = make('button', '', 'choice');
      button.type = 'button';
      button.setAttribute('aria-pressed', 'false');
      if (withThumb) {
        const thumb = make('img');
        thumb.src = img(option.image);
        thumb.alt = '';
        button.append(thumb, make('span', String(index + 1).padStart(2, '0'), 'step-no'));
      }
      button.append(make('span', option.label));
      button.addEventListener('click', () => onSelect(index));
      container.append(button);
      return button;
    });
  }

  const select = (buttons, index) => buttons.forEach((button, i) =>
    button.setAttribute('aria-pressed', String(i === index)));

  const stages = [
    { label: '低照度输入', image: 'original',
      description: '原图灰度集中在 1–32。拖动分界线，观察曝光补偿如何让眼睛、耳朵和胸口纹理变得可见。',
      metrics: [['图像尺寸', pixels(...main.input_wh)], ['灰度范围', `${main.original_gray.min}–${main.original_gray.max}`], ['平均灰度', decimal(main.original_gray.mean)]] },
    { label: '图像增强', image: 'enhanced',
      description: '先按像素通道最大值的高分位数估计曝光增益，再用 Gamma 提升暗部。双边滤波减轻局部噪声并保留轮廓。',
      metrics: [['曝光增益', main.exposure_gain.toFixed(4)], ['Gamma 指数', decimal(main.gamma)], ['平均灰度', decimal(main.enhanced_gray.mean)]] },
    { label: '显著性检测', image: 'saliency',
      description: '在 Lab 空间用边界像素聚类获得背景模型。与背景颜色差异较大的中心区域得分更高。热图中黄色表示高响应，深紫表示低响应。',
      metrics: [['边界采样宽度', `${studies.saliency.border_pixels} px`], ['背景聚类中心', `${studies.saliency.centers_lab.length} 个`], ['得分范围', '0–1']] },
    { label: 'GrabCut 分割', image: 'mask',
      description: '将显著性分数划分为四类种子，交给 GrabCut 优化。闭运算和孔洞填充修复局部断裂，白色表示最终前景。',
      metrics: [['前景像素', count.format(main.foreground_pixels)], ['边界内面积占比', `${decimal(main.foreground_ratio * 100)}%`], ['主要连通域', '1 个']] },
    { label: '透明前景', image: 'cutout',
      description: '将掩膜边缘轻度羽化后作为 Alpha 通道，再裁剪到前景外接矩形。棋盘格显示透明区域，可把同一前景贴到其他画布。',
      metrics: [['裁剪尺寸', pixels(...main.cutout_xywh.slice(2))], ['格式', 'RGBA PNG'], ['半透明像素', count.format(studies.segmentation.soft_alpha_pixels)]] },
  ];
  let currentStage = 0;
  const stageButtons = addChoices($('stage-controls'), stages, showStage, true);
  function showStage(index) {
    const item = stages[index];
    currentStage = index;
    select(stageButtons, index);
    $('stage-index').textContent = `${String(index + 1).padStart(2, '0')} / 05`;
    $('stage-title').textContent = item.label;
    $('stage-description').textContent = item.description;
    $('compare-frame').hidden = index > 1;
    $('stage-image-button').hidden = index < 2;
    $('stage-image-button').classList.toggle('checker', index === 4);
    if (index >= 2) {
      $('stage-image').src = img(item.image);
      $('stage-image').alt = item.label;
    }
    renderDetails($('stage-metrics'), item.metrics);
  }
  showStage(0);
  $('compare-range').addEventListener('input', (event) => {
    const value = event.target.value;
    $('compare-frame').style.setProperty('--split', `${value}%`);
    event.target.setAttribute('aria-valuetext', `原图宽度占 ${value}%`);
  });

  const enhancementNames = ['原图', '单独 Gamma', '线性增益', 'CLAHE', '增益 + Gamma', '完整方法'];
  const thresholdKeys = ['Threshold 0.21', 'Threshold 0.35', 'Threshold 0.50', 'GrabCut', 'Final'];
  const thresholdNames = ['阈值 0.21', '阈值 0.35', '阈值 0.50', '初始 GrabCut', '最终掩膜'];
  const experiments = [
    { label: '增强方法', title: '增强方法对比', image: 'histograms', alt: '不同增强方法的归一化灰度直方图',
      description: '线性增益扩大亮度范围。叠加 Gamma 后暗部更容易辨认，双边滤波前后平均灰度接近。',
      headers: ['方法', '平均灰度', '标准差'],
      rows: Object.values(studies.enhancement).map((value, i) => [enhancementNames[i], decimal(value.mean), decimal(value.std)]) },
    { label: 'Gamma 指数', title: 'Gamma 参数敏感性', image: 'gamma-chart', alt: 'Gamma 指数与灰度均值及标准差的关系图',
      description: '在相同增益和滤波条件下，Gamma 越大，平均灰度越低。主实验选用 0.88，兼顾暗部可见性和整体对比度。',
      headers: ['Gamma', '平均灰度', '标准差'],
      rows: studies.gamma_sensitivity.map((value) => [decimal(value.gamma), decimal(value.mean), decimal(value.std)]) },
    { label: '显著性阈值', title: '直接阈值与最终掩膜', image: 'thresholds', alt: '三个直接阈值的候选掩膜与最终掩膜',
      description: '阈值提高后，暗色毛发和阴影区域断裂。GrabCut 结合颜色和邻域信息，后处理后保留一个主要连通域。这里的面积和连通域用于描述结构变化。',
      headers: ['方法', '前景面积', '连通域 ≥20 px'],
      rows: thresholdKeys.map((key, i) => [thresholdNames[i],
        `${decimal(studies.segmentation[key].foreground_ratio * 100)}%`, String(studies.segmentation[key].components_20px)]) },
  ];
  let currentStudy = 0;
  const studyButtons = addChoices($('study-controls'), experiments, showStudy);
  function showStudy(index) {
    const item = experiments[index];
    currentStudy = index;
    select(studyButtons, index);
    $('study-title').textContent = item.title;
    $('study-description').textContent = item.description;
    $('study-caption').textContent = item.title;
    $('study-image').src = img(item.image);
    $('study-image').alt = item.alt;
    const header = make('tr');
    item.headers.forEach((cell) => {
      const th = make('th', cell);
      th.scope = 'col';
      header.append(th);
    });
    $('study-head').replaceChildren(header);
    $('study-rows').replaceChildren(...item.rows.map((row) => {
      const tr = make('tr');
      row.forEach((cell, i) => {
        const td = make(i ? 'td' : 'th', cell);
        if (!i) td.scope = 'row';
        tr.append(td);
      });
      return tr;
    }));
  }
  showStudy(0);

  const scales = studies.scales.map((item) => {
    const ratio = Math.round(item.scale * 100);
    return { ...item, label: `${ratio}%`, image: ratio === 52 ? 'composite' : `scale-${ratio}`,
      download: ratio === 52 ? '13_final_composite' : `composite_scale_${decimal(item.scale)}` };
  });
  const backgrounds = studies.backgrounds.map((item, i) => ({
    ...item, label: ['杏色', '浅沙色', '暖玫瑰色'][i], image: item.style, download: `composite_${item.style}`,
  }));
  let activeCanvas;
  const scaleButtons = addChoices($('scale-controls'), scales, (index) => showCanvas('scale', index));
  const backgroundButtons = addChoices($('background-controls'), backgrounds, (index) => showCanvas('background', index));
  function showCanvas(mode, index) {
    const item = (mode === 'scale' ? scales : backgrounds)[index];
    activeCanvas = item;
    select(scaleButtons, mode === 'scale' ? index : -1);
    select(backgroundButtons, mode === 'background' ? index : -1);
    $('canvas-image').src = img(item.image);
    $('canvas-image').alt = `${item.label}合成图，包含原主体和缩小后的副本`;
    $('canvas-caption').textContent = mode === 'scale' ? `副本比例 ${item.label}` : `${item.label}背景`;
    $('canvas-download').href = `./assets/png/${item.download}.png`;
    const [lx, ly, lw, lh] = item.large_xywh;
    const [sx, sy, sw, sh] = item.small_xywh;
    renderDetails($('canvas-metrics'), [
      ['画布尺寸', pixels(...item.background_wh)],
      ['副本相对比例', `${Math.round(item.scale * 100)}%`],
      ['主目标', `${pixels(lw, lh)} · (${lx}, ${ly})`],
      ['缩小副本', `${pixels(sw, sh)} · (${sx}, ${sy})`],
    ]);
  }
  showCanvas('scale', 1);

  function enlarge(source, title, description = title) {
    $('lightbox-title').textContent = title;
    $('lightbox-image').src = source;
    $('lightbox-image').alt = description;
    $('lightbox').showModal();
  }
  $('stage-image-button').addEventListener('click', () => {
    const item = stages[currentStage];
    enlarge(img(item.image), item.label);
  });
  document.querySelectorAll('[data-detail]').forEach((button) => {
    button.addEventListener('click', () => enlarge(img(button.dataset.detail), button.dataset.title));
  });
  $('study-image-button').addEventListener('click', () => {
    const item = experiments[currentStudy];
    enlarge(img(item.image), item.title, item.alt);
  });
  $('canvas-image-button').addEventListener('click', () => {
    enlarge(`./assets/png/${activeCanvas.download}.png`, $('canvas-caption').textContent);
  });
  $('lightbox').addEventListener('click', (event) => {
    if (event.target === $('lightbox')) $('lightbox').close();
  });
})();
