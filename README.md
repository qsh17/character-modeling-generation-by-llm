# character-modeling generation by llm

**12 张角色参考图 · 24 个带骨骼的 GLB · 24 段 10 秒转台视频**

用同一张图和[同一份英文提示词](prompt.txt)，分别观察 GPT-6.3 Astra 和 DeepSeek-V4.1-Flash-1214 如何完成单图角色建模。每一行对应一张原图，点击角色名可查看两组转台在四个时刻的画面，以及模型和视频下载链接。

[全部模型与视频](https://github.com/qsh17/character-modeling-generation-by-llm/releases/tag/v1.0.0) · [逐题数据](data/measurements.csv) · [DeepSeek 运行记录](data/deepseek-runs.csv) · [文件校验](SHA256SUMS)

两批作品来自不同时间的独立运行。运行环境、推理档位和渲染配置有差异，适合观察同题作品的差别，不能单凭这组结果判定模型排名。

## 作品对照

| 角色 | 参考图 | GPT-6.3 Astra | DeepSeek 1214 |
| :--- | :---: | :---: | :---: |
| [01 悟空 Wukong](cases/01-wukong/README.md) | ![参考图](cases/01-wukong/reference.png) | ![GPT-6.3 Astra](cases/01-wukong/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/01-wukong-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/01-wukong-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/01-wukong/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/01-wukong-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/01-wukong-deepseek-1214.mp4) |
| [02 Cinder Warden](cases/02-cinder-warden/README.md) | ![参考图](cases/02-cinder-warden/reference.png) | ![GPT-6.3 Astra](cases/02-cinder-warden/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/02-cinder-warden-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/02-cinder-warden-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/02-cinder-warden/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/02-cinder-warden-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/02-cinder-warden-deepseek-1214.mp4) |
| [03 Nocturne](cases/03-nocturne/README.md) | ![参考图](cases/03-nocturne/reference.png) | ![GPT-6.3 Astra](cases/03-nocturne/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/03-nocturne-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/03-nocturne-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/03-nocturne/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/03-nocturne-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/03-nocturne-deepseek-1214.mp4) |
| [04 Kilnsmith](cases/04-kilnsmith/README.md) | ![参考图](cases/04-kilnsmith/reference.png) | ![GPT-6.3 Astra](cases/04-kilnsmith/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/04-kilnsmith-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/04-kilnsmith-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/04-kilnsmith/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/04-kilnsmith-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/04-kilnsmith-deepseek-1214.mp4) |
| [05 Tide Navigator](cases/05-tide-navigator/README.md) | ![参考图](cases/05-tide-navigator/reference.png) | ![GPT-6.3 Astra](cases/05-tide-navigator/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/05-tide-navigator-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/05-tide-navigator-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/05-tide-navigator/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/05-tide-navigator-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/05-tide-navigator-deepseek-1214.mp4) |
| [06 Rook](cases/06-rook/README.md) | ![参考图](cases/06-rook/reference.png) | ![GPT-6.3 Astra](cases/06-rook/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/06-rook-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/06-rook-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/06-rook/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/06-rook-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/06-rook-deepseek-1214.mp4) |
| [07 Saffron](cases/07-saffron/README.md) | ![参考图](cases/07-saffron/reference.png) | ![GPT-6.3 Astra](cases/07-saffron/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/07-saffron-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/07-saffron-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/07-saffron/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/07-saffron-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/07-saffron-deepseek-1214.mp4) |
| [08 Snowline](cases/08-snowline/README.md) | ![参考图](cases/08-snowline/reference.png) | ![GPT-6.3 Astra](cases/08-snowline/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/08-snowline-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/08-snowline-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/08-snowline/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/08-snowline-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/08-snowline-deepseek-1214.mp4) |
| [09 Meridian](cases/09-meridian/README.md) | ![参考图](cases/09-meridian/reference.png) | ![GPT-6.3 Astra](cases/09-meridian/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/09-meridian-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/09-meridian-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/09-meridian/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/09-meridian-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/09-meridian-deepseek-1214.mp4) |
| [10 Jade Sentinel](cases/10-jade-sentinel/README.md) | ![参考图](cases/10-jade-sentinel/reference.png) | ![GPT-6.3 Astra](cases/10-jade-sentinel/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/10-jade-sentinel-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/10-jade-sentinel-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/10-jade-sentinel/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/10-jade-sentinel-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/10-jade-sentinel-deepseek-1214.mp4) |
| [11 Riptide](cases/11-riptide/README.md) | ![参考图](cases/11-riptide/reference.png) | ![GPT-6.3 Astra](cases/11-riptide/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/11-riptide-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/11-riptide-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/11-riptide/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/11-riptide-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/11-riptide-deepseek-1214.mp4) |
| [12 Ivory Tempest](cases/12-ivory-tempest/README.md) | ![参考图](cases/12-ivory-tempest/reference.png) | ![GPT-6.3 Astra](cases/12-ivory-tempest/gpt-6.3/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/12-ivory-tempest-gpt-6.3.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/12-ivory-tempest-gpt-6.3.mp4) | ![DeepSeek-V4.1-Flash-1214](cases/12-ivory-tempest/deepseek-1214/view-0.jpg)<br>[GLB](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/12-ivory-tempest-deepseek-1214.glb) · [MP4](https://github.com/qsh17/character-modeling-generation-by-llm/releases/download/v1.0.0/12-ivory-tempest-deepseek-1214.mp4) |

## 样例与方法

- 每题只有一张原图。任务要求匹配角色的外观、比例、轮廓和材质，制作可编辑骨架、UV 和贴图，检查导出结果，交付 GLB 和静态角色的 10 秒环绕视频。英文任务正文保留了原来的转义与换行。
- 悟空的两次历史试做使用了像素相同的原图，选用 Wukong 这一份。Cinder Warden 采用首版。后续精修、技能动画和加音效版本均未纳入。
- GPT-6.3 使用历史作品，未重跑。01 为 xhigh，02 为 max，03–12 为 ultra。DeepSeek 通过 MiniMax 套餐运行，服务端模型标识为 DeepSeek-Flash，按[平台版本说明](https://platform.minimax.cn/docs/pricing/overview)记录为 1214 版，使用 max 思考档。
- DeepSeek 每题使用独立会话和目录，不限制单题总时间、工具调用次数或看图次数。01、02 因上传超时续接，04 因单次回复截断和服务错误续接，11 因客户端内存异常续接。续接仍使用原图和原提示词。前五题首次请求的单次回复上限为 32,000 token，续接和后续新题为 131,072 token。
- 两组使用各自生成的转台画面。视频按相同时间点抽帧，起始角度、透视、灯光和构图可能不同。背面等原图不可见的细节由模型推断。

## 文件检查

两组 24 个 GLB 均用 Blender 5.0.1 重新导入。每个模型抽测两个非根关节，各旋转 15° 后检查顶点位置是否改变，再恢复姿势。两组视频均完整解码，并按实际帧数和帧率核对时长。各题的骨骼数与三角面数按重新导入结果统计。

这些检查只说明文件可读取、抽测关节有网格跟随以及视频时长符合要求。未对全部关节、拓扑质量和视觉还原度作盲评。三角面数量不作为质量分数。

## 下载与校验

[Releases](https://github.com/qsh17/character-modeling-generation-by-llm/releases/tag/v1.0.0) 中按题号和模型命名，每题有两份 GLB 和两段 MP4。GLB 已内嵌纹理，可直接在 Blender 中导入。仓库内有原图、四个时刻的预览、任务正文和数据表。

如已安装 GitHub CLI，可以在仓库根目录执行以下命令下载全部作品，再对照 [SHA256SUMS](SHA256SUMS) 校验。只需单个作品时可直接点击上表中的链接。

\`\`\`sh
gh release download v1.0.0 --repo qsh17/character-modeling-generation-by-llm --dir assets
sha256sum -c SHA256SUMS
\`\`\`

数据表中 \`seconds\` 含渲染、重试和等待时间。运行有重叠，各题耗时不能相加作为实际历时。读图数按工具返回的图片附件计，包含重复查看。Token 统计只含有用量回执的请求。未记录对照组的同口径用量，未将缺失值记为零。

参考图与角色设计的权利归相应权利人所有。仓库未授予第三方素材的再许可。
