# 人民日报《AI！》动态排版拆解与还原

原文：https://mp.weixin.qq.com/s/D35r39gEUWtVbc1w66u-zg
永久长链：https://mp.weixin.qq.com/s?__biz=MjM5MjAxNDM4MA==&mid=2667053837&idx=1&sn=351f7aa5eec4652404ac486cd9875032&scene=0
源码元信息：`var author = "人民日报微信"`，`var ct = 1798772588`（2027-01-01 11:03:08 +08:00），`var title = "AI！"`
源码标记：`data-wechat="SVG2021"`、`data-copyright="yiwebsite"`、`powered-by="yiwebsite & SVG黑科技排版"`、`site="www.yiwebsite.com"`
署名：监制余荣华，策划胡洪江，制作胡程远、郑薛飞腾、王若彤，本期编辑胡程远

## 一句话结论

它不是 GIF，也不是视频，正文里没有一行 JavaScript。整篇正文是一张 1080×59006 的超长 SVG，配一个「透明伸长器」按时间轴一点点把页面撑高，画面上的文字、图片、线条动画全部用 SVG 原生 SMIL 标签提前排好。所以你看到的感觉是：往下展一点，刚好那一屏的字和图就活了。

## 三层结构

正文块一共 83 个 `<svg>`，其中 3 个带 `data-copyright="yiwebsite"` 的顶层 SVG 构成主结构，另外 80 个是嵌套在内部、用来做局部裁剪的小 SVG。

1. 背景层。`<section style="height:0;overflow:visible">` 里放一张 1080×59006 的纯色 SVG，只画底色 `#fffbf3`。零高容器意味着它浮在页面上，不占布局高度。

2. 动画层。同样是一个零高容器，里面再放一张 1080×59006 的 SVG，装了全部内容：488 条 `<path>`、570 个 `<g>`、124 个 `<image>`（去重后 70 张图，全部来自 mmbiz.qpic.cn）。这张 SVG 内部 `<text>` 标签是 0 个——长图里的所有汉字都提前转成了矢量路径，这样任何手机都不会缺字体、不会换行错位。注意正文末尾的署名段落是普通 HTML 文字，不在长图里。

3. 伸长层。最后是一个 `opacity="0"` 的 SVG，`viewBox="0 0 1080 2000"`，靠 `<animate attributeName="width">` 从 77.15% 一路改到 2950.3%，一共 154 段。它不画任何东西，唯一作用是占布局高度。

正文块里 `<video>`、`<iframe>`、`<audio>`、`<mpvoice>`、`<mpvideo>` 全部是 0，确认没有内嵌音视频。抓取 skill 落地那 1 张 `art01_img01.gif` 是文末「觉得好看，请点这里」的引导动图，跟正文长动画无关。

## 为什么能「自动展开，幅度刚好」

关键是 `height:auto` 加固定 `viewBox` 比例。伸长 SVG 宽 1%，页面就多长出约 `屏宽 × 20/1080` 的高度；同时上面那张零高长图按同样比例被露出来一段。

以 677px 手机屏宽算，起始 77.15% 对应 967.2px，到 2950.3% 对应 36988.0px，正好等于长图完整高度 `677 × 59006 / 1080 = 36988.0px`。严丝合缝，不会多一截也不会少一截。

而「每次展开都恰到好处」，是因为伸长不是匀速拉杆。154 段每段 0.5~1.5 秒，每段的 `begin` 时刻都跟那一屏动画的 `begin` 对齐。比如 4.5 秒伸长到 87.25%，同一时刻第一屏的字开始滑入；63.738 秒伸长到 1840，那一屏的图跟着展开。

整条时间轴是 0.015 到 197.798 秒，共 730 个 SMIL 动画元素。

## 里面用到的动画手法

逐字入场：`<animateTransform type="translate">` 配 `<animate attributeName="opacity">`，`calcMode="spline"` 加 `keySplines=".2 .72 .3 1"` 做弹性减速，文字一个字一个字从左边滑进来。

线条描边：`stroke-dasharray` 加 `<animate attributeName="stroke-dashoffset" values="1610;0">`，红线像被手画出来一样。

色块展开：`<animate attributeName="width" values="0;1840">`，表格、进度条、色带从 0 拉满。这类 width 动画全文 158 个，其中 154 个在伸长器里，4 个在动画层里做色块本身。

弹性缩放与旋转：`type="scale"` 用 `values="0;.72;1.08;.99;1"` 做回弹；`type="rotate"` 用 `values="-180;0"` 转入。

沿路径运动：65 个 `<animateMotion>`，用 `path="M506 98Q207 -157 0 0"` 这类贝塞尔轨迹让元素沿曲线飞入，分布在 3.31 到 193.83 秒。这一类上一版拆解漏掉了，是单独一类手法。

循环动效：79 处 `repeatCount="indefinite"`，比如呼吸闪烁、颜色在 `#f8a592;#eb3123;...` 之间循环、圆点上下跳动。另有 7 处有限次重复（2/3/4/6 次），所以 `repeatCount` 属性总共 86 处。

图片视差：70 张远程图直接 `<image href="https://mmbiz.qpic.cn/...">` 内嵌，靠父级 `<g>` 的 translate 动画和负 y 坐标错位移动，做出层次感。

精确统计：730 个动画元素 = 400 个 `<animate>` + 265 个 `<animateTransform>` + 65 个 `<animateMotion>`。其中 `<animateTransform>` 里 scale 172、rotate 62、translate 31；`<animate>` 的 `attributeName` 分布是 opacity 213、width 158、stroke-dashoffset 23、fill 6，合计正好 400；`<animateMotion>` 没有 `attributeName`，靠 `path` 属性驱动。

## 为什么微信里能跑，浏览器里也能跑

微信会剥掉 `<script>`、`<style>` 和所有 id，但保留 `<animate>`、`<animateTransform>`、`<animateMotion>` 这类原生 SMIL 标签。这条过滤规则来自第三方实测文章（xiaoer-wx-svg 的实测记录），不是我在这台机器上直接验证的；但能佐证的是，本文源码里 `<script>` 0 个、`<style>` 0 个、`id=` 0 个，样式全写行内 `style`，动画全写 SMIL，完全符合这套约束。代价是不能做真正跟随手指滑动的交互，只能按时间轴自动演。

制作工具归属也一样要分清：源码里的 `data-copyright="yiwebsite"`、`site="www.yiwebsite.com"`、`powered-by="yiwebsite & SVG黑科技排版"`、`data-wechat="SVG2021"` 是直接证据；把它对应到 E2 编辑器（e2.cool）属于结合外部资料的推断，不是源码里写死的名字。

## 假设核验记录

这一节记录上一轮所有结论逐条回源码核对的结果，方便后续 AI 接管时知道哪些是坐实的、哪些修过、哪些属外部推断。

1. 标题《AI！》、作者人民日报、发布日期 2027-01-01。成立。原始 HTML 里 `og:title=AI！`、`var author=人民日报微信`、`var ct=1798772588` 换算为 2027-01-01 11:03:08 +08:00。

2. 正文不是 GIF 或视频，是超长 SVG。成立。正文块里 `<video>`、`<iframe>`、`<audio>`、`<mpvoice>`、`<mpvideo>` 全为 0；83 个 `<svg>` 里有 3 个顶层 yiwebsite SVG。抓取 skill 给出的 1 张 gif 在署名之后，是文末「觉得好看」引导动图，与正文无关。

3. 三层结构：零高背景层 + 零高动画层 + 透明伸长器。成立。零高容器正好 2 个，伸长器是末尾 `opacity="0"`、`viewBox="0 0 1080 2000"` 的 SVG，不在零高容器内。

4. 文字全转 path，`<text>` 为 0。部分成立，表述已收窄。SVG 长图内 `<text>` 确实 0 个、`<path>` 488 个；但正文末尾署名是普通 HTML 文字，不能说「整篇文章所有汉字都转了 path」。

5. 动画总数 730，时间轴 0~197.798 秒。成立。730 个 `begin=` 与 730 个动画元素一一对应，最小 0.015，最大 197.798。

6. 「`animate` 730 个、`animateTransform` 265 个」。不成立，已修正。730 是三类动画的总数，精确拆分为 400 `<animate>` + 265 `<animateTransform>` + 65 `<animateMotion>`。

7. 漏掉 `<animateMotion>` 这一类手法。成立，已补进文档。65 个沿贝塞尔路径运动，分布在 3.31~193.83 秒。

8. 属性统计 opacity 213、width 158、stroke-dashoffset 23、fill 6。成立，且四项相加 400，正好等于 `<animate>` 数量；transform 265 对应 `<animateTransform>`；剩下 65 个无 `attributeName` 的正是 `<animateMotion>`。

9. 循环动画 86 处 `repeatCount="indefinite"`。不成立，已修正。写死的是 79 处 indefinite，另 7 处为有限次重复（2/3/4/6 次），86 是所有 `repeatCount` 属性的总数。

10. 伸长 154 段，77.15% → 2950.3%。成立。伸长器内正好 154 个 width 动画，首尾值核实无误。全文 width 动画是 158 个，多出的 4 个在动画层做色块展开；提取脚本的输出口径已修正为只数伸长器。

11. 伸长公式与 967px / 36988px / 36984px。不齐，已修正算术。按 677px 屏宽精确计算：`677 × 59006 / 1080 = 36988.0px`，起始 `677 × 0.7715 × 2000 / 1080 = 967.2px`，结束 `677 × 29.503 × 2000 / 1080 = 36988.0px`。原文档里写的 36984 是算错的 4px，已删。

12. 70 张图片、124 个 `<image>` 引用。成立。70 个唯一 href 全部来自 mmbiz.qpic.cn，已全部下载到 `restore/assets/`，还原页中无外链残留，124 处引用全部指向本地文件。

13. 还原页调试条同步三层 SVG。成立。顶层带 `data-copyright="yiwebsite"` 的 SVG 正好 3 个，脚本对 3 个一起 `setCurrentTime`；无头浏览器实测 0.1 秒高 967px、198.2 秒高 36988px，画面与原文开头一致。注意此前只验证了开头画面和伸长高度，未逐屏比对全篇 198 秒每一帧。

14. 最小骨架零 JS、零 style、无 id。成立。源码正则检查 `<script>`、`<style>`、`id=` 均为 0。

15. 微信过滤规则与 E2 编辑器归属。属外部推断，已在正文标注来源和证据边界。源码可证的是 yiwebsite 标记和零 script/style/id 的写法；过滤规则来自第三方实测文章，「E2 编辑器」是关联推断。

## 还原产物

`restore.html` 是原片还原。从原文 HTML 里把整块 SVG 原样抠出，70 张图全部下载到 `assets/` 本地化，加了一条调试条：可以暂停、拖进度条、看当前秒数和页面高度。也支持 URL 参数直接跳秒，比如 `restore.html?t=30`。验证结果：0.1 秒页面高 967px，198.2 秒高 36988px。

`minimal-demo.html` 是最小可复现骨架，4 屏、纯 SMIL、零 JS、零 style 标签、无 id，可以直接粘进公众号的 SVG 源码模式再改内容。

`extract_svg_article.py` 是通用提取脚本，以后遇到同类文章可以直接跑：

```bash
python extract_svg_article.py <raw.html> --out-dir <目录> --title "<标题>"
```

复现抓取和还原的完整命令：

```bash
curl --ssl-no-revoke -sSL -A "Mozilla/5.0" "https://mp.weixin.qq.com/s/D35r39gEUWtVbc1w66u-zg" -o raw.html
python extract_svg_article.py raw.html --out-dir restore --title "AI！"
```

## 以后自己做，两条路

一条是用 E2 编辑器（e2.cool）可视化拼组件，适合单次活动、要快速出片。另一条是脚本生成，自己按「零高长图 + 伸长器 + SMIL 时间轴」这套骨架写生成器，适合批量和自动化；开源项目 `github.com/Jane-xiaoer/xiaoer-wx-svg`（MIT）就是干这个的，可以直接拿来做参考或二次开发。
