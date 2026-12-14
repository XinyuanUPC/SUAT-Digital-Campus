# 建模与渲染

在此目录打开终端，用 Blender 5.1.1 运行以下命令。请先备份同名文件，脚本会在当前目录写入结果。

```sh
blender -b --python-exit-code 1 -P build.py
```

模型由 `SUAT_v08_source.py` 生成。修改镜头时请同步更新其中的轨迹和 `flight8.py`。也可以直接从 [Release](https://github.com/XinyuanUPC/SUAT-Digital-Campus/releases/tag/v0.8.0) 下载模型，在 Blender 中编辑 42 号相机。

以下命令分别生成静帧和视频。静帧使用 NVIDIA OptiX，视频使用 Windows、OpenGL 和 Blender 共享库，运行前请检查 `finalEnc.py` 的库路径。独立视频脚本读取 `flight8.py` 的轨迹。

```sh
blender -b SUAT_v08.blend --python-exit-code 1 -P gallery.py
blender -b SUAT_v08.blend --python-exit-code 1 -P movie8.py
```

模型参考了[学校实景图集](https://www.suat-sz.edu.cn/info/1297/2143.htm)、[校园地图](https://suat-sz.edu.cn/en/Campus_Life.htm)和[校方标识](https://suat-sz.edu.cn/en/images/logo.png)。校徽、校名字形等第三方标识的权利归原权利人所有。
