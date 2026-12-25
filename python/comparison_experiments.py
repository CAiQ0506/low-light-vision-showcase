"""补充对比实验：增强消融、参数灵敏度、分割演化及多背景合成。"""

import argparse
import json
from pathlib import Path

import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from main import (compose, crop_cutout, detect_saliency, enhance_image,
                  read_image, save_image, segment_foreground, stats, make_background)


COLORS = ['#79523C', '#C67B4F', '#9B6154', '#B99E6F', '#EBB46D', '#6B8B7F']


def mask_stats(mask):
    n, _, areas, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    fg = int(np.count_nonzero(mask))
    return {'foreground_pixels': fg, 'foreground_ratio': float(fg / mask.size),
            'components_20px': int(np.count_nonzero(areas[1:, cv2.CC_STAT_AREA] >= 20)),
            'largest_component_ratio': float(areas[1:, cv2.CC_STAT_AREA].max() / max(fg, 1)) if n > 1 else 0.0}


def display_image(image):
    if image.ndim == 2:
        return image, 'gray'
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB), None


def panel(out, filename, images, titles, ncols=3, figsize=(10.5, 5.4)):
    """保存带面板编号的实验结果图，保持原图比例。"""
    nrows = (len(images) + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, squeeze=False)
    fig.patch.set_facecolor('white')
    for ax in axes.flat:
        ax.axis('off')
    for index, (ax, image, title) in enumerate(zip(axes.flat, images, titles)):
        pixels, cmap = display_image(image)
        ax.imshow(pixels, cmap=cmap, vmin=0 if cmap else None, vmax=255 if cmap else None)
        ax.set_title(f'({chr(97 + index)}) {title}', fontsize=11, fontweight='medium', color='#39322D', pad=5)
    fig.subplots_adjust(left=.012, right=.988, top=.92, bottom=.025, wspace=.035, hspace=.12)
    fig.savefig(out / filename, dpi=200, facecolor='white', bbox_inches='tight', pad_inches=.06)
    plt.close(fig)


def chart_style(ax):
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color('#9F978C')
    ax.tick_params(colors='#49413B')
    ax.grid(axis='y', color='#E4DAD0', linewidth=.7)
    ax.set_axisbelow(True)


def enhancement_experiment(image, enhanced, gain, out):
    linear = np.rint(np.clip(image.astype(np.float32)*gain, 0, 255)).astype(np.uint8)
    gamma_only = np.rint(255*np.power(image.astype(np.float32)/255, .45)).astype(np.uint8)
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    lab[..., 0] = clahe.apply(lab[..., 0])
    clahe_img = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    unfiltered = np.rint(255*np.power(np.clip(image.astype(np.float32)*gain/255, 0, 1), .88)).astype(np.uint8)
    variants = {'Original': image, 'Gamma only (0.45)': gamma_only, 'Linear gain': linear,
                'CLAHE': clahe_img, 'Gain + Gamma': unfiltered, 'Proposed': enhanced}
    file_names = ['original', 'gamma_only', 'linear_gain', 'clahe', 'without_filter', 'proposed']
    values = {}
    for (name, im), key in zip(variants.items(), file_names):
        save_image(out / f'enhance_{key}.png', im)
        values[name] = stats(im)
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        values[name]['bright_clip_ratio'] = float(np.mean(gray >= 250))
    panel(out, 'fig01_enhancement_comparison.png', list(variants.values()), list(variants), ncols=3, figsize=(9, 9))
    # 同一面部区域，用于观察放大后的结构与量化噪声。
    h, w = image.shape[:2]
    x0, x1, y0, y1 = round(w*.32), round(w*.62), round(h*.20), round(h*.47)
    crop = [im[y0:y1, x0:x1] for im in [image, linear, unfiltered, enhanced]]
    for key, im in zip(['original', 'linear', 'unfiltered', 'proposed'], crop):
        save_image(out / f'detail_{key}.png', im)
    panel(out, 'fig02_face_detail.png', crop, ['Original', 'Linear gain', 'Gain + Gamma', 'Proposed'], ncols=4, figsize=(12, 4.4))

    fig, ax = plt.subplots(figsize=(9, 3.7)); chart_style(ax)
    for i, name in enumerate(['Original', 'Gamma only (0.45)', 'Linear gain', 'Proposed']):
        g = cv2.cvtColor(variants[name], cv2.COLOR_BGR2GRAY)
        hist = np.bincount(g.ravel(), minlength=256).astype(np.float64)
        ax.plot(np.arange(256), hist/hist.max(), label=name, color=COLORS[i], linewidth=1.8)
    ax.set(xlim=(0,255), ylim=(0,1.04), xlabel='Gray level', ylabel='Normalized frequency')
    ax.legend(frameon=False, ncol=2, loc='upper right', fontsize=9)
    fig.tight_layout();fig.savefig(out/'fig03_histogram_comparison.png', dpi=220);plt.close(fig)

    sensitivity = []
    gammas = [.65, .75, .88, 1.00, 1.10]
    for gamma in gammas:
        im = np.rint(255*np.power(np.clip(image.astype(np.float32)*gain/255,0,1),gamma)).astype(np.uint8)
        im = cv2.bilateralFilter(im,9,25,7)
        sensitivity.append({'gamma':gamma, **stats(im)})
        if gamma in (.65,.88,1.10):
            save_image(out/f'gamma_{gamma:.2f}.png',im)
    fig, ax = plt.subplots(figsize=(8.8,3.5)); chart_style(ax)
    ax.plot(gammas,[s['mean'] for s in sensitivity], 'o-', color='#BE7043', label='Mean', lw=2)
    ax.plot(gammas,[s['std'] for s in sensitivity], 's-', color='#6C8577', label='Std. dev.', lw=2)
    ax.axvline(.88,color='#A4998C',linestyle='--',lw=1)
    ax.set(xlabel='Gamma exponent',ylabel='Gray statistic',xticks=gammas)
    ax.legend(frameon=False, loc='upper right');fig.tight_layout();fig.savefig(out/'fig04_gamma_sensitivity.png',dpi=220);plt.close(fig)
    panel(out,'fig05_gamma_examples.png', [read_image(out/f'gamma_{g:.2f}.png') for g in [.65,.88,1.10]],
          ['Gamma 0.65','Gamma 0.88','Gamma 1.10'],ncols=3,figsize=(9.7,4.4))
    return values,sensitivity


def saliency_experiment(enhanced, saliency, diagnostics, out):
    h,w=saliency.shape
    border=diagnostics['border_width']
    outline=enhanced.copy()
    rect=enhanced.copy()
    cv2.rectangle(rect,(0,0),(w-1,h-1),(80,168,236),border*2)
    outline=cv2.addWeighted(enhanced,.68,rect,.32,0)
    cv2.rectangle(outline,(border,border),(w-border-1,h-border-1),(64,195,254),3)
    contrast=np.rint(diagnostics['contrast']*255).astype(np.uint8)
    prior=np.rint(diagnostics['center_prior']*255).astype(np.uint8)
    sal=np.rint(saliency*255).astype(np.uint8)
    heat=cv2.applyColorMap(sal,cv2.COLORMAP_VIRIDIS)
    for name, im in [('boundary_samples',outline),('contrast_map',contrast),('center_prior',prior),('saliency_gray',sal),('saliency_heat',heat)]:
        save_image(out/f'{name}.png',im)
    panel(out,'fig06_saliency_components.png',[outline,contrast,prior,heat],['Boundary samples','Color contrast','Center prior','Final saliency'],4,(12,4.6))
    # 5个背景颜色中心转换为可见 BGR 色块。
    centers=np.rint(diagnostics['centers_lab']).astype(np.uint8)
    centers_bgr=cv2.cvtColor(centers.reshape(1,-1,3),cv2.COLOR_LAB2BGR)[0]
    swatches=np.repeat(np.repeat(centers_bgr[None,:,:],120,axis=0),125,axis=1)
    save_image(out/'background_color_centers.png',swatches)
    return {'border_pixels':border,'centers_lab':diagnostics['centers_lab'].round(3).tolist(),
            'centers_bgr':centers_bgr.tolist()}


def segmentation_experiment(enhanced,saliency,binary,alpha,details,out):
    labels=details['seeds']
    palette=np.array([[42,42,42],[87,185,244],[105,128,93],[79,143,214]],dtype=np.uint8)
    seed_color=palette[labels]
    thresholds=[.21,.35,.50]
    candidates=[np.where(saliency>=t,255,0).astype(np.uint8) for t in thresholds]
    for t, m in zip(thresholds,candidates): save_image(out/f'threshold_{t:.2f}.png',m)
    sequence={'GrabCut':details['raw'],'Closing':details['closed'],'Largest component':details['connected'],'Final':binary}
    save_image(out/'grabcut_seed_map.png',seed_color)
    for key,img in zip(['raw_grabcut','closed','largest','filled'],sequence.values()): save_image(out/f'mask_{key}.png',img)
    panel(out,'fig07_threshold_comparison.png',candidates+[binary],['Threshold 0.21','Threshold 0.35','Threshold 0.50','Final mask'],4,(12,4.7))
    panel(out,'fig08_segmentation_evolution.png',[seed_color,details['raw'],details['closed'],binary],['Four-class seeds','Raw GrabCut','Closing','Final mask'],4,(12,4.7))
    summary={f'Threshold {t:.2f}':mask_stats(m) for t,m in zip(thresholds,candidates)}
    summary.update({name:mask_stats(m) for name,m in sequence.items()})
    fig,axes=plt.subplots(1,2,figsize=(9.6,3.7))
    groups=['Threshold 0.21','Threshold 0.35','Threshold 0.50','GrabCut','Final']
    for ax in axes: chart_style(ax)
    lab=['T=.21','T=.35','T=.50','GrabCut','Final']
    colors=['#CCAA87','#CCAA87','#CCAA87','#D38356','#8D6752']
    bars=axes[0].bar(lab,[summary[g]['foreground_ratio']*100 for g in groups],color=colors)
    axes[0].bar_label(bars,fmt='%.1f',padding=2,fontsize=9); axes[0].set(ylabel='Foreground (%)',ylim=(0,35))
    bars=axes[1].bar(lab,[summary[g]['components_20px'] for g in groups],color=colors)
    axes[1].bar_label(bars,padding=2,fontsize=9);axes[1].set(ylabel='Components (>=20 px)')
    for ax in axes: ax.tick_params(axis='x',labelrotation=22)
    fig.tight_layout();fig.savefig(out/'fig09_segmentation_metrics.png',dpi=220);plt.close(fig)

    h,w=binary.shape; x0,x1,y0,y1=round(w*.30),round(w*.62),round(h*.19),round(h*.45)
    cont,_=cv2.findContours(binary,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    overlay=enhanced.copy();cv2.drawContours(overlay,cont,-1,(65,245,100),2)
    panel(out,'fig10_boundary_detail.png',[enhanced[y0:y1,x0:x1],overlay[y0:y1,x0:x1],binary[y0:y1,x0:x1],alpha[y0:y1,x0:x1]],
          ['Enhanced detail','Contour','Binary edge','Soft alpha'],4,(12,3.8))
    summary['seed_counts']={str(k):int(np.count_nonzero(labels==k)) for k in range(4)}
    summary['soft_alpha_pixels']=int(np.count_nonzero((alpha>0)&(alpha<255)))
    summary['saliency_mean_inside']=float(saliency[binary>0].mean())
    summary['saliency_mean_outside']=float(saliency[binary==0].mean())
    return summary


def warm_background(width,height,style):
    y,x=np.mgrid[:height,:width].astype(np.float32)
    glow=np.exp(-(((x-width*.45)/(width*.72))**2+((y-height*.25)/(height*.8))**2))
    palettes={'apricot':([150,162,199],[227,241,254]),'sand':([130,163,181],[204,230,243]),
              'rose':([153,142,182],[227,224,248])}
    far,near=[np.array(a,dtype=np.float32) for a in palettes[style]]
    canvas=far+glow[...,None]*(near-far)
    return np.rint(canvas).astype(np.uint8)


def composition_experiment(cutout,out):
    variants=[]; scales=[.35,.52,.70]
    background=make_background(1700,1260)
    for r in scales:
        comp,small,place=compose(background,cutout,r)
        save_image(out/f'composite_scale_{r:.2f}.png',comp)
        variants.append({'scale':r,'background_wh':[1700,1260],**place})
    panel(out,'fig11_scale_comparison.png',[read_image(out/f'composite_scale_{r:.2f}.png') for r in scales],
          ['r = 0.35','r = 0.52','r = 0.70'],3,(12,3.7))
    options=[(1800,1050,'apricot',.45),(1200,850,'sand',.60),(900,1200,'rose',.65)]
    bg_results=[]; comp_results=[]
    for width,height,style,r in options:
        bg=warm_background(width,height,style)
        comp,small,place=compose(bg,cutout,r)
        save_image(out/f'background_{style}.png',bg);save_image(out/f'composite_{style}.png',comp)
        bg_results.append({'style':style,'background_wh':[width,height],'scale':r,**place}); comp_results.append(comp)
    panel(out,'fig12_background_comparison.png',comp_results,['1800 x 1050 (r=.45)','1200 x 850 (r=.60)','900 x 1200 (r=.65)'],3,(12,4.6))
    return variants,bg_results


def main():
    root=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=root/'test_image.png')
    parser.add_argument('--output',type=Path,default=root/'analysis_results')
    args=parser.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
    original=read_image(args.input)
    enhanced,gain=enhance_image(original)
    saliency,sal_info=detect_saliency(enhanced,return_diagnostics=True)
    _,binary,alpha,details=segment_foreground(enhanced,saliency,return_diagnostics=True)
    cutout,_=crop_cutout(enhanced,binary,alpha)
    enhancement,gamma=enhancement_experiment(original,enhanced,gain,out)
    saliency_data=saliency_experiment(enhanced,saliency,sal_info,out)
    segmentation=segmentation_experiment(enhanced,saliency,binary,alpha,details,out)
    scales,backgrounds=composition_experiment(cutout,out)
    summary={'enhancement':enhancement,'gamma_sensitivity':gamma,'saliency':saliency_data,
             'segmentation':segmentation,'scales':scales,'backgrounds':backgrounds}
    (out/'comparison_metrics.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(summary,indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
