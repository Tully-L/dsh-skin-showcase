# 求索衣橱 · DSH 皮肤策展

为 DeepSeek Harness（DSH）挑皮肤时，可以先看它实际长什么样，再决定要不要安装。这里按复古软件仿真、二次元／游戏角色和 dsh-web-ui 官方合集整理社区作品。每件作品都能从预览回到原仓库查看安装说明。[在线逛衣橱](https://tully.top/dsh-skin-showcase/)

![求索衣橱首页的皮肤轮播、分类按钮和按 Star 排序的前三个作品](docs/screenshot-hero.jpg)

## 怎么逛

- **找风格。** 首页轮播展示皮肤效果，领奖台列出清单中 Star 数最高的三件作品。点分类可以缩小范围，桌面上把鼠标停在卡片上，右下角「试衣间」会跟着换色。
- **看细节。** 点卡片打开大图，有多张预览的作品可以点缩略图。键盘左右键切换到相邻作品，Esc 关闭详情。「查看源码」带你回到作者仓库。

![分类下的皮肤卡片，展示各自预览图、仓库名和 Star 数](docs/screenshot-grid.jpg)

![dsh-liang-skin 的详情页与仓库入口](docs/screenshot-liang.jpg)

![dsh-deep-whale 的女仆主题预览与详情](docs/screenshot-whale.jpg)

## 本地运行与维护

下载仓库后，在根目录运行 `python3 -m http.server 8000 --bind 127.0.0.1`，打开 `http://127.0.0.1:8000/`。仓库已经附带生成好的 HTML 和预览图，浏览不需要安装 DSH。

- [data/manifest.json](data/manifest.json) 记录作品、原仓库、预览图、许可证和采集到的 Star 数。改完清单后运行 `python3 gen_showcase.py` 重新生成 `index.html`。
- 排名使用生成页面时的数据。维护者的每日刷新脚本 [refresh_stars.sh](refresh_stars.sh) 调用 `gh api` 重新采集、生成页面，并将结果同步推送到脚本指定的个人站检出目录。本地预览只需静态服务器。

## 图片来源与许可

这是非官方个人策展项目，与 DeepSeek 官方无关。详情截图中的作品分别来自 [kingOfSoySauce/dsh-liang-skin](https://github.com/kingOfSoySauce/dsh-liang-skin) 与 [Small-tailqwq/dsh-deep-whale](https://github.com/Small-tailqwq/dsh-deep-whale)。图片版权归各仓库作者，仅作非商业展示；安装、修改或分发皮肤时请查看原仓库许可。如需下架，请提交 [issue](https://github.com/Tully-L/dsh-skin-showcase/issues)。
