# 星布谷地资源地图 · v1.1.2

[![Release](https://img.shields.io/badge/Release-v1.1.2-blue?style=flat-square)](https://github.com/WeskNissenFOX/petitplanet-resource-map/releases/tag/v1.1.2)
[![Downloads](https://img.shields.io/github/downloads/WeskNissenFOX/petitplanet-resource-map/total?style=flat-square&label=Downloads&color=blue)](https://github.com/WeskNissenFOX/petitplanet-resource-map/releases)
[![Stars](https://img.shields.io/github/stars/WeskNissenFOX/petitplanet-resource-map?style=flat-square&label=Stars&color=blue)](https://github.com/WeskNissenFOX/petitplanet-resource-map/stargazers)
[![Forks](https://img.shields.io/github/forks/WeskNissenFOX/petitplanet-resource-map?style=flat-square&label=Forks)](https://github.com/WeskNissenFOX/petitplanet-resource-map/forks)
[![Issues](https://img.shields.io/github/issues/WeskNissenFOX/petitplanet-resource-map?style=flat-square&label=Issues)](https://github.com/WeskNissenFOX/petitplanet-resource-map/issues)
[![Last commit](https://img.shields.io/github/last-commit/WeskNissenFOX/petitplanet-resource-map/main?style=flat-square&label=Last%20commit)](https://github.com/WeskNissenFOX/petitplanet-resource-map/commits/main)
[![License](https://img.shields.io/badge/License-PolyForm_Noncommercial_1.0.0-blue?style=flat-square)](https://github.com/WeskNissenFOX/petitplanet-resource-map/blob/main/LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11%20x64-0078D4?style=flat-square&logo=windows&logoColor=white)](https://github.com/WeskNissenFOX/petitplanet-resource-map/releases/latest)

一个本地运行的星布谷地资源地图：通过 Windows PSS 外部快照读取当前游戏世界，在浏览器里查看地形、3D 模型、植被、矿石、建筑、家具、玩家和其他实体。**不注入 DLL、不写游戏内存、不修改游戏文件。**

本项目为独立工具，与游戏官方无关联。免费、开源，禁止任何形式的付费售卖或商业分发。

## 重要风险提示

本工具通过 Windows PSS 创建游戏进程的内存快照，并读取、解析其中的游戏内部数据，非纯视觉识别或模拟输入工具。

虽然本工具不注入 DLL、不主动写入游戏内存、不修改游戏文件，但仍可能违反游戏用户协议或触发反作弊机制，存在账号封禁风险。目前无法保证使用安全性。

> **第三方自动化工具风险提示**：今日 MaaPetit 项目部分用户，与其它自动化项目，因游戏官方对自动化脚本工具的处理而收到警告邮件，与本项目工具无关。但使用前仍需注意，在游玩时使用由第三方开发的软件会对您的账号安全带来风险和影响，请您自行分辨风险。

## 网络行为与隐私说明

- 本软件只在本地 `127.0.0.1` 提供地图页面和接口，不上传遥测数据，不批量扫描其他进程，也不收集或上传其他进程的代码、结构或特征信息。
- 启动器只在检查更新时读取固定地址中的 `update.json` 或版本信息：GitHub、jsDelivr、`raw.githubusercontent.com`，以及本项目私有的更新域名。
- `840746612.xyz` 与 `dl.840746612.xyz` **仅用于云更新通知**：域名由项目作者私人持有，更新清单托管/代理在 Cloudflare 上，目的是让国内用户在无法直连 GitHub 时也能拉取更新信息。该域名只提供更新元数据，不代理 ZIP 下载，也不接收或上传用户本地数据。
- 游戏进程识别仅用于 `PetitPlanet` 的本地 PSS 快照；本软件不会批量枚举或分析其他进程。

## 下载

- [GitHub Release](https://github.com/WeskNissenFOX/petitplanet-resource-map/releases/tag/v1.1.2) 附件（玩家完整包）：`PetitPlanet-Resource-Map-v1.1.2-windows-x64.zip`
- 源码包（按 v1.1.0 规则，不能直接覆盖运行）：`PetitPlanet-Resource-Map-v1.1.2-source.zip`
- 蓝奏云备用：https://wwapd.lanzn.com/imfx44kmmihe 密码：`5521`
- 蓝奏云文件应与 GitHub Release 完整包附件一致；如不一致，请使用 GitHub Release。
- 完整包 SHA256：`2e5f82a3bc285fafd6e852a6fdbe15b79a48e20527d94aef3c372798224c02da`
- 源码包 SHA256：`233d23330531ac53a2a7fbbf583db46b0e9dd37342bf37c711cec99db83a7746`
- 完整包约 48.5 MB；源码包约 36.5 MB。

> **本次为作者手动授权的 v1.1.2 完整包**：保留 EXE、Python 运行时、HTML/控件布局、启动器和完整模型；不适用 v1.1.0 起“仅源码/接口”的发布方式。
>
> 1.1.1 玩家升级请下载**玩家完整包**；`-source.zip` 是供开发者的源码包，按 v1.1.0 规则不包含 EXE、运行时和 HTML，不能直接覆盖 1.1.1 后运行。
>
> **本包不提供任何游戏原生图标，也不提供降低画质的游戏原生图标。** 推荐优先从当前游戏资源自行提取图标；v1.0.6.3 的图标仅作临时备用，旧版复制可能存在缺图标、错图标或映射过时的问题。未补齐时，部分图标会回退为矢量图形或空图标。

### 图标获取

优先从当前游戏资源自行提取 `UISprite/Load/Item` 图标，并生成与当前版本匹配的 `icons/manifest.json`。v1.0.6.3 的图标只建议作为临时备用。

```text
PetitPlanet-Resource-Map-v1.0.6.3-windows-x64.zip
└─ icons/
   ├─ *.png                 （3932 个 PNG 图标）
   └─ manifest.json
```

仅在暂时无法自行提取时，才把 `icons/` 整个目录复制到本包根目录（与 `PetitPlanetMap.exe` 同级），然后重新启动或刷新页面。**这是临时备用方案，不推荐长期使用。**

注意：旧版图标可能缺少当前版本新增的物品/生物，文件名、映射或质量可能过时，复制后可能出现缺图标或错图标；出现问题时请以自行从当前游戏资源提取的结果为准，不要长期依赖旧版图标。

## 快速开始

1. 解压 `PetitPlanet-Resource-Map-v1.1.2-windows-x64.zip`。
2. 需要图标时，优先从当前游戏资源提取；v1.0.6.3 的 `icons/` 仅作临时备用。
3. 运行 `PetitPlanetMap.exe`。
4. 按启动器提示确认风险并启动服务。
5. 在页面点击“单次抓取”，识别当前游戏账号并重建星球地形。

首次抓取只读取当前账号的星球数据；地形、实体和账号进度在本地重建。

## v1.1.2 更新摘要

- 渲染器与地形 GPU 渲染持续优化
- 29 种路面支持与连接规则进一步修复
- 合并 #9–#14 修复：材质缓存、图鉴账号隔离、鱼影分组、鱼类图标布局、WebGL 回退、抓取错误分类
- 鱼类图标按原生位置固定显示，仅在完全堆叠时做半个图标的分离
- 启动器与页面版本更新到 v1.1.2

完整更新说明见 [Release v1.1.1](https://github.com/WeskNissenFOX/petitplanet-resource-map/releases/tag/v1.1.2)。

## 功能概览

- 3D 模型与 WebGL 地形渲染，支持全岛自由透视视角
- 独立平面视角
- 29 种路面材质、边缘连接和地砖接缝处理
- 作物/土坑深色土壤材质
- 生物、资源、建筑、家具、玩家和 NPC 图标/模型显示
- 品质、星级、图鉴、炫彩和描边筛选，以及图标大小调整
- 昼夜主题切换
- 单次抓取、持续抓取、抓取状态和诊断工具
- 塔法营地按中心广场模型渲染，且不可选中
- 本地缓存和资源占用优化

## 已知问题

- 部分平湖/河格在特殊高差处仍可能显示竖直水面；相关水面修复已回退，后续版本继续处理。
- 未放置 `icons/` 时，部分原生图标不可用，将回退到矢量图形或空图标。
- 游戏更新后部分字段、资源名或图标映射可能失效，需要重新适配。
- 本工具不保证所有游戏版本都可用，请先查看风险提示。

## 授权与素材

- 代码采用 **PolyForm Noncommercial 1.0.0**，详见 [LICENSE](LICENSE)。
- 免费、开源，禁止任何形式的付费售卖或商业分发。
- 本次完整包包含 269 个模型：257 个参考站派生模型**全部经过修改**（配色、球体细分、圆柱/圆锥段数等），另有 12 个项目自制模型；不包含 `models-3d-reference.json`。
- 游戏图标、地形、地图布局和实体数据归游戏及其权利人所有，不在代码许可证范围内；本包不提供游戏图标。
- 详细来源与第三方说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 历史开发说明

旧 v1.0.3 时期的开发笔记与实验记录已归档到 [docs/README_legacy_v1.0.3.md](docs/README_legacy_v1.0.3.md)，不再作为当前版本的主要说明。

## 免责声明

本工具由第三方（非官方）制作，使用 Windows 系统级服务 PSS 快照读取克隆进程数据，可能违反游戏用户协议或触发反作弊机制，无法完全保证安全性和游戏账号权益。若继续使用，视作你已理解并自行承担相关风险。

若使用本工具获取实际利益，视作违反项目开源协议中的“禁止任何盈利及商用行为”，属于个人行为，由使用者自行承担一切责任与后果。
