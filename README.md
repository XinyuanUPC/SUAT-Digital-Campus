<div align="center">

# SUAT Digital Campus

### 深圳理工大学数字校园重建计划

An open-source 3D reconstruction of Shenzhen University of Advanced Technology.

![Blender](https://img.shields.io/badge/Blender-5.1-E87D0D?logo=blender&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/Version-v0.8.0-663399)
![Status](https://img.shields.io/badge/Status-In%20Progress-2EA44F)
![License](https://img.shields.io/badge/Code-MIT-blue)

[项目主页](https://YOUR_NAME.github.io/SUAT-Digital-Campus/) ·
[下载模型](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases/latest) ·
[漫游视频](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases/download/v0.8.0/SUAT_v08_Flight.mp4) ·
[反馈与建议](https://github.com/YOUR_NAME/SUAT-Digital-Campus/issues)

</div>

![Campus Overview](docs/images/V08_Overview.jpg)

---

## 📖 项目简介

如果有一天，我们能够在自己的电脑上自由探索深理工的校园呢？

SUAT Digital Campus 是一个持续迭代的开源三维校园重建项目。

我们希望利用 Blender、Python 程序化建模和计算机图形学技术，
逐步还原深圳理工大学光明主校区的建筑、道路、湖泊、
植被以及校园中的各种细节。

从建筑的第一块墙面，到贯穿校园的风雨长廊；
从中央湖的水面，到书院中庭的绿色楼梯。

我们希望在一次次迭代中，让这个数字校园越来越接近真实的深理工。

本项目为独立的非官方校园重建项目，欢迎所有对深理工、
三维建模和计算机图形学感兴趣的朋友参与。

## 🎬 校园漫游

[![Campus Tour](docs/images/V08_Lake.jpg)](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases/download/v0.8.0/SUAT_v08_Flight.mp4)

**点击上方图片下载完整校园漫游视频。**

| 参数 | 信息 |
| --- | --- |
| 分辨率 | 1920 × 1080 |
| 帧率 | 30 FPS |
| 时长 | 76 秒 |
| 总帧数 | 2280 |
| 镜头数量 | 13 |
| 当前版本 | V08 |

## 🏫 校园建筑展示

### 主入口 · Main Entrance

![Main Entrance](docs/images/V08_Gate.jpg)

主入口校名景墙、校徽、校园灯旗与远处的天璇楼。

### 天璇楼 · Merak

![Tianxuan](docs/images/V08_Tianxuan.jpg)

折角玻璃幕墙、水平遮阳构件、外部楼梯和立面标识。

### 硕博公寓 · Graduate Residences

![Apartments](docs/images/V08_Apartments.jpg)

蓝绿色错层凹廊、浅色立面、端墙楼梯窗及八分饱食堂。

### 风雨长廊 · SUAT Loop

![Covered Walkway](docs/images/V08_Link.jpg)

风雨长廊延伸至第二栋硕博公寓，并分别连接天枢 5 号楼和天枢 4 号楼。

| 长廊内部 | 天枢 4 号楼接驳处 |
| :---: | :---: |
| ![](docs/images/V08_Loop.jpg) | ![](docs/images/V08_Tianshu4.jpg) |

### 教学与生活空间

| 学研楼 | 书院中庭 |
| :---: | :---: |
| ![](docs/images/V08_Research.jpg) | ![](docs/images/V08_College.jpg) |

| 天枢组团 | 中央湖 |
| :---: | :---: |
| ![](docs/images/V08_East.jpg) | ![](docs/images/V08_Lake.jpg) |

## 🌏 重建范围

| 区域 | 建模内容 | 当前进度 |
| --- | --- | --- |
| 摇光 | 双塔、基座与入口景观 | 初步完成 |
| 开阳 | 体育场、体育馆、泳池与球场 | 持续细化 |
| 玉衡 | 书院、学研楼与庭院 | 持续细化 |
| 天权 | 书院、学研建筑与平台 | 持续细化 |
| 天玑 | 公共建筑与景观广场 | 初步完成 |
| 天璇 | 玻璃幕墙、外部楼梯与屋顶 | 持续细化 |
| 天枢 | 硕博公寓、食堂与学研楼 | 重点细化 |
| SUAT Loop | 风雨长廊、光伏顶棚与支廊 | 持续细化 |
| 中央湖 | 湖岸、步桥与滨水景观 | 持续细化 |

当前版本主要重建校园建筑外观和室外环境，暂未建模建筑内部。

## 📦 下载与使用

前往 [Releases](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases)
获取最新版本。

| 文件 | 内容 |
| --- | --- |
| [SUAT_v08.blend](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases/download/v0.8.0/SUAT_v08.blend) | 完整可编辑 Blender 场景 |
| [SUAT_v08_Flight.mp4](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases/download/v0.8.0/SUAT_v08_Flight.mp4) | 校园漫游视频 |
| [V08_Gallery.zip](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases/download/v0.8.0/V08_Gallery.zip) | 高清渲染图集 |
| [V08_Source.zip](https://github.com/YOUR_NAME/SUAT-Digital-Campus/releases/download/v0.8.0/V08_Source.zip) | 建模与渲染源码 |

### 直接打开模型

1. 安装 Blender 5.1，项目已在 Blender 5.1.1 中测试。
2. 下载并打开 `SUAT_v08.blend`。
3. 按数字键盘 0 切换相机视角。
4. 按空格播放预设漫游动画。
5. 可以在场景集合中单独查看各个建筑组团。

### 从源码生成校园

克隆项目。

```bash
git clone https://github.com/YOUR_NAME/SUAT-Digital-Campus.git
cd SUAT-Digital-Campus/src
```

使用 Blender 的 Python 环境运行生成脚本。

```bash
blender -b --python-exit-code 1 -P build.py
```

运行前请确保 Blender 已加入系统 PATH，
并将需要保留的同名模型另行备份。

部分渲染脚本使用 Windows、OpenGL、NVIDIA GPU
及本地 Blender 共享库，其他环境可能需要调整。

## 🛠 技术实现

| 技术 | 用途 |
| --- | --- |
| Blender | 三维场景与模型编辑 |
| Python / bpy | 程序化生成建筑及校园环境 |
| Geometry Nodes | 植被与重复物体实例化 |
| Cycles | 高质量静帧渲染 |
| OpenGL / GLSL | 校园漫游视频渲染 |
| NumPy | 场景几何数据处理 |
| Bézier Curves | 相机运动轨迹 |

项目采用程序化建模方式，通过代码描述建筑尺寸、
立面分格、空间关系及环境布局，便于后续持续迭代。

## 🗺️ 未来计划

- [x] 校园基础空间布局
- [x] 七大建筑组团基础模型
- [x] 中央湖与滨水步道
- [x] 体育场与无边泳池
- [x] 校园植被与地形
- [x] 风雨长廊及公寓支廊
- [x] 校园漫游动画
- [x] 硕博公寓外立面重建
- [ ] 更精确的建筑尺寸与空间定位
- [ ] 更真实的建筑材质与植被
- [ ] 校园夜景及灯光系统
- [ ] 第一人称校园漫游
- [ ] WebGL 在线三维校园
- [ ] 校园建筑交互式信息展示
- [ ] 更多建筑与未来建设区域
- [ ] 部分公共空间内部建模

## 🤝 参与项目

如果你是深理工的学生、老师，或者曾经到访过校园，
欢迎帮助我们发现模型与真实校园之间的差异。

你可以通过以下方式参与。

- 提交建筑外观和位置修正建议。
- 提供你有权分享的校园实景照片。
- 改进建筑模型、材质和植被。
- 优化渲染性能。
- 参与 Web 端三维展示开发。
- 完善项目文档。

欢迎提交 [Issue](https://github.com/YOUR_NAME/SUAT-Digital-Campus/issues)
或 Pull Request。

详情请阅读 [贡献指南](CONTRIBUTING.md)。

## 📚 参考资料

- [深圳理工大学官方网站](https://www.suat-sz.edu.cn/)
- [深圳理工大学主校区实景图集](https://www.suat-sz.edu.cn/info/1297/2143.htm)
- [Campus Life & Campus Map](https://suat-sz.edu.cn/en/Campus_Life.htm)
- [深圳理工大学校园建筑设计介绍](https://www.archiposition.com/items/20241022105200)

## 📜 开源许可

本项目原创代码采用 [MIT License](LICENSE)。

原创三维模型及原创渲染成果的授权范围详见
[ASSET_LICENSE.md](ASSET_LICENSE.md)。

学校名称、校徽、校名字形及其他第三方素材的相关权利
归原权利人所有，不包含在本项目的原创素材授权范围内。

## ⚠️ 免责声明

本项目为独立开展的非官方三维校园重建项目，
与深圳理工大学不存在官方授权或隶属关系。

模型主要依据公开资料、校园实景照片及人工观察进行重建，
建筑尺寸、楼层、位置和细节可能与实际情况存在差异。

本项目仅用于学习、研究、艺术创作与校园文化交流，
不应作为工程建设、测绘或实际导航依据。

---

<div align="center">

**Built with Blender, Python and curiosity.**

让我们一起，重建属于我们的深理工。

如果你喜欢这个项目，欢迎点亮一颗 ⭐ Star。

</div>
