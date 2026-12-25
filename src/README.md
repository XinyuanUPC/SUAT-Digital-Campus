# V10 建模与渲染

可以直接下载 [V10 模型和漫游视频](https://github.com/XinyuanUPC/SUAT-Digital-Campus/releases/tag/v0.10.0)。如果要自行生成，在本目录打开终端，用 Blender 5.1.1 运行下面的命令。先备份同名输出文件。

## 校园模型

```sh
blender -b --python-exit-code 1 -P build.py
blender -b SUAT_v10.blend --python-exit-code 1 -P reopen10.py
```

第一条命令用 `SUAT_v10_source.py` 重建场景，并将源码嵌入模型。生成脚本会清空当前场景，请在独立后台进程中运行。楼号使用 Windows 微软雅黑粗体。第二条命令核对嵌入源码、外部资源和动画相机。

## 校园漫游

```sh
blender -b SUAT_v10.blend --python-exit-code 1 -P tourMovie.py
```

生成 `SUAT_v10_Campus_Tour.mp4`，全长 30 秒，1920 × 1080，60 帧/秒。三段镜头的路径和剪辑时间在 `tour.py` 中。从第 0 帧开始计数，第 257 帧从天璇楼直接切到中央湖，第 561 帧切到运动场。模型内的 42 号相机保留了早期分镜版，核对它的轨迹时使用 `flight10.py`。

视频脚本在 Windows 上使用 OpenGL 和 Blender 自带的 FFmpeg 动态库。`tourEnc.py` 从 Blender 安装目录查找 avcodec 61、avutil 59 和 swscale 8。可选的 `tourQA.py` 还需要 avformat 61。用独立 Python 检查视频前，将环境变量 `BLENDER_SHARED` 指向对应的 `blender.shared` 文件夹。

```sh
python tourQA.py SUAT_v10_Campus_Tour.mp4 0 256 257 300 560 561 900 1350 1799
```

## 静帧

```sh
blender -b SUAT_v10.blend --python-exit-code 1 -P gallery.py
blender -b SUAT_v10.blend --python-exit-code 1 -P campus.py
```

两条命令分别生成 9 张区域视图和 7 张校园风景图，使用 Cycles 和 NVIDIA OptiX。

模型参考了[学校实景图集](https://www.suat-sz.edu.cn/info/1297/2143.htm)、[校园地图](https://suat-sz.edu.cn/en/Campus_Life.htm)和[校方标识](https://suat-sz.edu.cn/en/images/logo.png)。校徽、校名字形等第三方标识的权利归原权利人所有。
