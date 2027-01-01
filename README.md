# 人民日报 2027 元旦《AI！》SVG 长动画：拆解与还原

原文出自人民日报微信公众号，2027 年 1 月 1 日发布，标题《AI！》，链接：https://mp.weixin.qq.com/s/D35r39gEUWtVbc1w66u-zg

这篇东西第一次看挺反直觉：往下滑，页面会自己一段段往下展，每展开一截，那一屏的字、线、图就正好活过来，像有人按着时间轴在放一卷动画。既不是 GIF，也不是视频。这里把完整拆解过程、可运行的还原页、最小骨架和提取脚本都放出来，供做公众号排版的人和技术研究参考。

## 怎么拆的

先用通用的公众号抓取脚本扒正文和图片，结果只拿到一张文末「觉得好看」的小 GIF，正文动画一点没出来。所以直接把公众号原始 HTML 整个抓下来（约 4.95MB），在 `js_content` 里找，才发现正文根本不是常规富文本，而是一整块 SVG。

源码元信息也对得上：`var author = "人民日报微信"`，`var ct = 1798772588`（2027-01-01 11:03:08 +08:00），`var title = "AI！"`。正文块带 `data-wechat="SVG2021"`、`data-copyright="yiwebsite"`、`powered-by="yiwebsite & SVG黑科技排版"`、`site="www.yiwebsite.com"`。署名是监制余荣华，策划胡洪江，制作胡程远、郑薛飞腾、王若彤，本期编辑胡程远。

正文块里 `<video>`、`<iframe>`、`<audio>`、`<mpvoice>`、`<mpvideo>` 全部是 0，确认没有内嵌音视频。83 个 `<svg>` 里，3 个带 `data-copyright="yiwebsite"` 的顶层 SVG 撑起整个结构，另外 80 个是内部做局部裁剪的小 SVG。

## 三层结构，核心是「看不见的伸长器」

第一层背景，放在 `<section style="height:0;overflow:visible">` 里，是一张 1080×59006 的纯色 SVG，只画底色 `#fffbf3`。零高容器意味着它浮在页面上，不占布局高度。

第二层动画，同样塞在零高容器里，又是一张 1080×59006 的 SVG，装了全部内容：488 条 `<path>`、570 个 `<g>`、124 个 `<image>`（去重后 70 张图，全来自 mmbiz.qpic.cn）。这张长图里 `<text>` 标签是 0 个，所有汉字提前转成了矢量路径，所以任何手机都不会缺字体、不会换行错位。文末署名那段是普通 HTML 文字，不在长图里。

第三层伸长，最后放一张 `opacity="0"` 的 SVG，`viewBox="0 0 1080 2000"`，什么也不画，只负责占布局高度。它靠 `<animate attributeName="width">` 从 77.15% 一路改到 2950.3%，一共 154 段。

为什么这样就能「恰好展开」？因为 `height:auto` 加固定 viewBox 比例，宽度变宽，高度就按比例变高；上面那张零高长图就跟着被一段段露出来。按 677px 手机屏宽算，起点是 967.2px，终点是 36988.0px，而长图完整高度 `677 × 59006 / 1080` 正好也是 36988.0px，一像素不差。

至于「每次幅度都恰到好处」，是因为伸长不是匀速拉杆。154 段每段 0.5~1.5 秒，每段的 `begin` 时刻都跟那一屏动画的 `begin` 对齐。比如 4.5 秒伸长到 87.25%，同一瞬间第一屏的字开始滑进来；63.738 秒再展开一截，那一屏的图就跟着动。整条时间轴 0.015 到 197.798 秒，730 个 SMIL 动画元素排在上面。

## 具体用了哪些动画手法

逐字入场用 `<animateTransform type="translate">` 配 `<animate attributeName="opacity">`，`calcMode="spline"` 加 `keySplines=".2 .72 .3 1"` 做弹性减速，一个字一个字从左边滑进来。

线条描边用 `stroke-dasharray` 加 `<animate attributeName="stroke-dashoffset" values="1610;0">`，红线像被手画出来。色块展开用 `<animate attributeName="width" values="0;1840">`，表格、进度条、色带从 0 拉满。弹性缩放用 `type="scale"` 配 `values="0;.72;1.08;.99;1"` 做回弹，旋转用 `type="rotate"` 配 `values="-180;0"` 转入。

还有一类容易被漏掉：65 个 `<animateMotion>`，用 `path="M506 98Q207 -157 0 0"` 这种贝塞尔轨迹让元素沿曲线飞入，分布在 3.31 到 193.83 秒。

循环动效 79 处 `repeatCount="indefinite"`，做呼吸闪烁、颜色流动、圆点跳动；另有 7 处有限次重复，所以 `repeatCount` 属性总共 86 处。70 张远程图直接内嵌进 `<image href>`，靠父级 `<g>` 的 translate 动画和负 y 坐标错位移动，做出视差层次。

精确统计：730 个动画元素 = 400 个 `<animate>` + 265 个 `<animateTransform>` + 65 个 `<animateMotion>`。`<animateTransform>` 里 scale 172、rotate 62、translate 31；`<animate>` 的 `attributeName` 分布是 opacity 213、width 158、stroke-dashoffset 23、fill 6，加起来正好 400。全文 158 个 width 动画里，154 个在伸长器，4 个在动画层做色块本身。

## 为什么微信里能跑

源码里 `<script>` 0 个、`<style>` 0 个、`id=` 0 个，样式全写行内 `style`，动画全写 SVG 原生 SMIL 标签。微信会剥掉 `<script>`、`<style>` 和所有 id，但保留 `<animate>` / `<animateTransform>` / `<animateMotion>`，这类排版就是卡这个空隙成立的。这条过滤规则来自第三方实测文章（xiaoer-wx-svg 的实测记录），不是本机直接验证的；源码里「零 script / 零 style / 零 id」则是能直接查证的事实。代价是做不了真正跟随手指滑动的交互，只能按时间轴自动演。

工具归属也分开说：源码里的 yiwebsite 标记是直接证据，把它对应到 E2 编辑器（e2.cool）属于结合外部资料的推断，不是源码里写死的名字。

## 核验过程

初版结论拆成 15 条逐项回原始 HTML 核对，改掉了 5 处实打实的错误：730 是三类动画总数而非纯 `<animate>` 数量；补上了漏掉的 65 个 `<animateMotion>`；`indefinite` 是 79 处不是 86 处；`677 × 59006 / 1080 = 36988.0px`，初版写成 36984 差了 4px；「所有汉字转 path」收窄为「长图内文字全转路径」，因为文末署名是普通 HTML 文字。

完整核验记录见 `02_最终交付/analysis.md`，初版含被证伪结论的存档特意保留在 `03_历史版本/`，独立的 15 条核验表在 `05_经验沉淀/`。验证范围也如实说明：只核对了开头画面和 0.1 秒、198.2 秒两个时间点的页面高度，没有逐帧比对全篇 198 秒。

## 仓库里有什么

`01_原始资料/` 是原文 4.95MB 完整 HTML 原样存档，以及抓取脚本产出的 Markdown、manifest、预览页和文末 GIF。

`02_最终交付/` 是 `restore.html` 原片还原（70 张图全部本地化，带暂停、拖进度条、看秒数和页面高度的调试条，也支持 `restore.html?t=30` 直接跳秒）、`minimal-demo.html` 最小可复现骨架（4 屏，纯 SMIL、零 JS、零 style、无 id，可直接粘进公众号 SVG 源码模式改内容）、`analysis.md` 完整技术拆解，以及本地化的 `assets/`。

`04_源码/extract_svg_article.py` 是通用提取脚本，以后碰到同类文章直接跑：

```bash
python extract_svg_article.py <raw.html> --out-dir <目录> --title "<标题>"
```

从零复现的完整命令：

```bash
curl --ssl-no-revoke -sSL -A "Mozilla/5.0" "https://mp.weixin.qq.com/s/D35r39gEUWtVbc1w66u-zg" -o raw.html
python extract_svg_article.py raw.html --out-dir restore --title "AI！"
```

`00_项目说明/说明.md` 有更细的目录说明和交接要点。

## 以后自己做，两条路

一条是用 E2 编辑器（e2.cool）可视化拼组件，适合单次活动、要快速出片。另一条是脚本生成，按「零高长图 + 伸长器 + SMIL 时间轴」这套骨架写生成器，适合批量和自动化；开源项目 `github.com/Jane-xiaoer/xiaoer-wx-svg`（MIT）就是干这个的，可以拿来做参考或二次开发。

## 来源与版权

原文及其中文字、图片、设计版权归人民日报及原制作团队所有。本仓库仅作技术分析与学习还原，原文完整 HTML 与素材收录是为了可复现研究，不作任何商业用途。
