# 求索衣橱 · DSH 皮肤策展

在线体验：https://tully.top/dsh-skin-showcase/

DeepSeek Harness（DSH）开源一周内涌出近七千个社区插件，其中绝大多数"皮肤"其实只是换个 CSS 配色，一张图都没有。这个项目只收真正有内容的那一批——带角色/动画/装饰的皮肤、真还原窗口铬件的复古软件仿真、带立绘背景的二次元角色皮肤——经过三路调研、逐个核实 star 数与许可证后筛出来的一批。

![Hero 轮播](docs/screenshot-hero.jpg)

## 功能

- 按真实 GitHub star 排序的领奖台
- 首页 Hero 是轮播图，自动左右滑动切换
- 卡片划过右下角有个"试衣间"小组件实时跟着换配色
- 点开详情能看大图、左右切换到上一个/下一个皮肤
- 每天自动重新拉取 star 数据、重新生成页面

![卡片网格](docs/screenshot-grid.jpg)

![梁文锋滑块皮肤详情页](docs/screenshot-liang.jpg)

![深海女仆工坊详情页](docs/screenshot-whale.jpg)

## 技术

纯静态站点：`gen_showcase.py` 从 `data/manifest.json` 生成 `index.html`，零构建依赖、零外部框架。`refresh_stars.sh` 通过 GitHub API 刷新 star 数据并重新生成。

## 免责声明

非官方个人策展项目，与 DeepSeek 官方无关。图片版权归各仓库作者所有，仅作非商业展示；如原作者要求下架，请提 issue。
