BLINK / Portrait IX  ·  人物场景

The last three seconds use frames 59–130 from the portrait scene. For a fresh render, follow Retinol-X/README.md. Download the scene with the get_project.py script in the repository root or extract BLINK_Portrait.zip from the release.
https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0

第九版的眼部特写用于片尾 3 秒。Portrait_IX.blend 适用 Blender 4.5 LTS，保留 360 帧动画和打包贴图。第 59 至 130 帧经合成后存放在 optics 目录。重渲步骤见 Retinol-X/README.md。

造型

在原始网格上沿右侧眉尾后方弯曲太阳穴侧面，减缓高光向轮廓边缘的过渡，逐渐过渡到颧弓。相同的空间变形应用于右侧皮肤、眉毛、面部细毛及各自的形态键。
左边较密的向后卷发和右上角较窄的发际，均由 Blender 原生毛发曲线构成。共 9507 根，包括两侧短卷、鬓发末梢和细绒毛。原第八版的左侧毛发对象已隐藏。所有新发束位于 Groom | swept temporal curls 集合，跟随头部整体运动。发型设为静风，未加风动模拟。
三维面部和发丝均通过建模和程序化材质创建。真人图片只用于目视参照。
