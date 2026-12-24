# MemeIcetea 本地定制分支

在项目根目录使用 PowerShell 7。作者仓库保留为 origin，个人分支为 MemeIcetea。main 跟踪 origin/main。个人分支没有推送目标，以下步骤都只修改本地仓库。

## 同步作者的新版本

本工作区已补全历史，并把作者标签拉取到 refs/upstream-tags/。本地原始 v1.1.1 和作者后来修订的同名标签可以共存。不要用 git fetch --tags 强制覆盖原标签。

~~~powershell
git switch MemeIcetea
git status --short
git fetch origin
git log --oneline HEAD..origin/main
git for-each-ref --sort=-version:refname --format="%(refname) %(objectname:short)" refs/upstream-tags/
~~~

有本地改动时，先检查并按文件提交。按需要选择一个合并目标。正式版用对应的标签引用，开发版可直接合并 origin/main。例如本次使用的正式版命令如下。

~~~powershell
git merge --no-ff refs/upstream-tags/v1.1.2
~~~

如有冲突，保留双方需要的改动，尤其检查地图筛选、正交相机、光环、历史快照与鱼群处理。解决后执行 git add 加上处理过的文件名，再执行 git merge --continue。无需切换到 main。要单独刷新本地 main，可在个人分支工作区干净时切到 main 并执行 git pull --ff-only，再切回来。

重新克隆时要重新配置远端引用。对已有普通克隆，以下命令只需执行一次。本机已经配置完成。

~~~powershell
git config --local --replace-all remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
git config --local --add remote.origin.fetch '+refs/tags/*:refs/upstream-tags/*'
git config --local remote.origin.tagOpt --no-tags
git fetch origin
~~~

## 构建 Windows x64 定制包

本机使用 Windows .NET Framework 4.8、PowerShell 7 自带的 Roslyn 和 MSBuild。构建脚本从 launcher/ResourceMapLauncher.csproj 取版本，检查 update.json，在临时副本中为启动器标题、版本徽章、日志和产品版本加上 -MemeIcetea。程序集文件版本保持数字格式。地图使用自身的 APP_VERSION 加相同后缀。

运行时、图标、地图模型和个人状态均不进入 Git。新环境需提供现有便携目录中的 runtime 和 icons。完整打包还需要相同版本的作者 Windows x64 完整包及对应 GITHUB_RELEASE 文件中的 SHA256。作者包只提供静态数据、资源和模块清单，程序使用分支源码重新编译。不要用个人 state 替代发布包中的五份静态表。

合并后检查网页、诊断模块和项目版本，更新使用说明。下载匹配的完整包后，传入其路径。下例可在本机直接运行。

~~~powershell
pwsh -NoProfile -File tools/MemeIcetea/Build.ps1 -ReleaseZip _build/v112/upstream.zip
~~~

也可以把对应完整包放在 _build/upstream/vX.X.X.zip 并省略 -ReleaseZip。仅编译启动器时使用 -LauncherOnly。产物在 dist/vX.X.X-MemeIcetea/。构建不覆盖正在使用的程序。安装时先退出旧版托盘，完整解压便携包到新目录，或者仅更新工作目录中的程序和配套资源，保留个人 state。网页使用 Ctrl+F5 刷新。

## 离线验证与标记

~~~powershell
runtime/python.exe -X utf8 -m unittest discover -s tests
node tests/test_fish_layout.cjs
node tests/test_webgl_recovery.cjs
~~~

浏览器测试需要 Node.js、Playwright、Chrome 和 map-assets/vendor/three.min.js。测试使用模拟数据。通过后在个人分支提交改动并为该提交创建本地标签，如 v1.1.2-MemeIcetea。勿移动已有标签。启动器检查的是作者发布渠道，直接安装上游版本会覆盖个人定制。请保留许可和风险提示，仅供个人非商业使用。
