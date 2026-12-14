本目录仅含 BLINK 所使用的第九版源场景、渲染脚本和片尾帧。下文列出的旧版完整交付视频及额外脚本不在本项目范围内。请以 Retinol-X/README.md 的步骤为准。

A 醇科普动画  ·  眼部特写 IX
鬓发与右侧太阳穴

本版仅更新第八版的 6 秒无声特写试片。画面左右均以观众视角为准。与第八版保持相同机位、眼球材质、眼睑开合、头部动作和帧率。原有长片未替换。

播放与对照

delivery/Portrait_IX.mp4 为带运动补偿降噪的版本。24 fps，1920 × 1080，144 帧由 Blender Cycles 逐帧渲染，未补帧。
delivery/Portrait_IX_Blender.mp4 为相同渲染的纯 Blender 合成，跳过跨帧处理。
delivery/Temple_VIII_IX.mp4 以画面左右两侧各 474 像素原始尺寸裁切，第八版与第九版按帧号并排显示。
delivery/Temple_VIII_IX.jpg 为两版第一帧局部对比。
delivery/Portrait_IX_UHD.png 为另行渲染的第 1 帧，3840 × 2160，48 个采样，纯 Blender 合成。

造型

在原始网格上沿右侧眉尾后方弯曲太阳穴侧面，减缓高光向轮廓边缘的过渡，逐渐过渡到颧弓。相同的空间变形应用于右侧皮肤、眉毛、面部细毛及各自的形态键。
左边较密的向后卷发和右上角较窄的发际，均由 Blender 原生毛发曲线构成。共 9507 根，包括两侧短卷、鬓发末梢和细绒毛。原第八版的左侧毛发对象已隐藏。所有新发束位于 Groom | swept temporal curls 集合，跟随头部整体运动。发型设为静风，未加风动模拟。
三维面部和发丝均通过建模和程序化材质创建。真人图片只用于目视参照。

打开工程

Portrait_IX.blend 适用 Blender 4.5 LTS，内部保留 360 帧动画。项目已打包材质贴图。当前试渲为第 1 至 144 帧。F12 可查看未经镜头合成的渲染，src/lens.py 设置镜头柔光与暗角。
src/groom.py 保存从第八版建立本版造型的脚本，供查阅，当前工程本身已包含这些改动。请勿在本版上再次运行造型。src/compare.py 需要相邻第八版目录中的渲染帧，仅在重新制作对照视频时用到。
test/geometry_IX.json 记录发束绑定、曲线数量及右侧表面的屏幕投影。test/hair_144.json 记录两个版本各分区的帧间灰度变化。

重新渲染

建议在解压后的副本根目录运行，避免覆盖原有输出。命令假定 blender、python、ffmpeg 可从命令行调用。原始渲染使用 OptiX 显卡加速。

blender -b --factory-startup Portrait_IX.blend -P src/render.py -- 1 144
blender -b --factory-startup -P src/lens.py -- pure
python src/encode.py pure

可选的运动补偿降噪在 Blender Python 内使用 NumPy 和 OpenCV，不改变帧率。转眼和眨眼时原生眼部画面受保护。请让 Blender Python 能导入兼容的 cv2，或在下列第一条命令末尾加上 modules 和包含该包的路径。

blender -b --factory-startup -P src/steady.py -- 1 144
blender -b --factory-startup -P src/lens.py -- short
python src/encode.py optics

另渲静帧

blender -b --factory-startup Portrait_IX.blend -P src/still.py
blender -b --factory-startup -P src/lens.py -- hero
