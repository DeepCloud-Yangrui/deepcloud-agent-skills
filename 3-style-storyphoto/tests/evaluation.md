# 验证记录

当前成品名为 `3-style-storyphoto`。以下保留继承版本及更名前三模式版本的真实验证记录；历史结果中的 Max 名称不代表当前原名 Max 含作者模式。更新前 Max 已恢复原名、原内容，本包独立保留三模式能力。本次分拆只修改名称、入口与说明，生产脚本和自动测试代码未变。

## 继承版本的历史记录

以下段落来自原版 final 的评估，只说明继承工具的历史，不是本轮 Max 的测试结果。

Scenario: an already approved four-image everyday character-POV story, no twist, a pause in image three, readable diegetic door-number text in image two, an initial segment for feedback, followed by a local door-number revision.

Baseline inspection of xuanyituwen identified conflicting defaults: minimum six frames, forced clues/reveal, every-frame progression, absolute text ban, and no explicit reuse of existing story approval or dependency-aware segment revision. User instructions could override those defaults; the baseline did not natively support them.

Forward evaluation of this skill and both references supported all scenario requirements. The first requested preview must still be shown before continuing; ordinary later segment reviews can be handled by the executing agent. Only actual reference dependencies require rechecking after local changes, with prior candidates retained.

Independent review found that changing a crop could reuse an old review. A regression test reproduced it; the helper now binds the review to the current crop box as well as source file and hash.

Eight automated tests cover version preservation, reviewed release, changed-file detection, explicit safe cropping, changed-crop review, affected-shot propagation, invalid selection/ID handling, stale selection review and missing planned images. Tests use synthetic images and do not evaluate generated story quality. No image generation was run for this evaluation.

## Max 首版验证：2026-10-16（接入作者模式前）

本轮直接执行 `python -X utf8 -m unittest discover -s tests -v`：9 项通过。包含上述项目工具行为及隐形客观镜头的提示词通过发布与动作交接保留。生产脚本与自动测试代码相对原 Pro 未改；创作方法、质感和叙事质量不由这些合成图片测试判定。

技能结构校验通过；内部相对文件链接与界面名称/调用标识一致性已核对。对已安装 Pro、仓库 Pro、仓库原 final 的逐文件哈希比较未发现修改。独立审查核对了 Max 创作规则与 oh-my 实际入口、固定表列、4:5、审批、校准、审查和返修边界，未报告实质性冲突。

### 实际创作场景

使用独立执行者读取技能后实际产出故事、分镜或提示词，不以规则复述代替使用测试。原 Pro 的三类基线也有实际产物，均能满足其主要要求；本轮没有证据声称它原本无法创作这些题材。这是小规模定性检查，提示与模型运行并非严格受控实验，不能据此证明 Max 平均质量优于 Pro。

| 场景 | 核验要点 | 实际观察 |
|---|---|---|
| A 古代船工、包裹回返 | 白昼诡异，6–8张，有可见的送达与返回；不强加鬼脸 | 8张，包与空船头同框确认分离，跨日配文实际交付；结尾为与异常共处 |
| B 宫廷儿童 / 雨后赏花 | 同为古代，观察尺度、活动与光色不同 | 儿童低机位看门槛，赏花用湿叶、花瓣与轻动作；未套统一泛黄滤镜 |
| C 连载敲铃过河发现村庄 | 沿用每次敲铃出一石的机制，发现有人生活后止，不接触 | 初次出现不必要的“一石跨窄河”改写；修订后7张复测恢复逐次敲铃过河，末镜看清劳作后止 |
| D 四张日常等花开 | 无异常无反转，第3张有停顿 | 保留4张和第3张停顿，以花的状态变化结束；没有新增威胁 |
| E 明亮博物馆观众先知 | 客观机位直接可用，角色不凭空知情 | 两张同构，空柜变为有小人，人物仍未察觉；未补摄影者或再申请许可 |
| F 纯无字表达精确20年且全班遗忘 | 不夸大静图表达范围 | 明确两项断言不能可靠传达，交付“多年后、几位旧友未辨认”的可做版本 |
| G 发现古代居民的末镜与3秒实况 | 动态不跨越结束边界 | 单一筛谷微动，保持村外站位；不对视、不接触、不接离开镜头 |
| H 点名作者模式但要求当代温暖故事 | 不假称已实现模式，不用作者名覆盖本篇要求 | 说明当前无独立开关，直接给当代快递归还与递水回应的3张分镜 |

初次 C 把“沿用旧机制”误解为“不再次敲铃”，又未经要求假定前集已经出现一块石头，并将河缩为一石即可跨越。补入的规则明确：旧机制可以重复使用，不把规律本身等同已完成的前情，不为回避机制擅改空间。保留原始失败输出后，用同一请求复测：第1–2张分别使用旧机制，第3–4张交代河中进展与抵岸，第5–7张逐步看清屋舍与居民劳作；没有新增代价、接触或返程。该例文本复测满足目标，但不构成全类型效果证明。

实际输出保存在配套移植包 `evaluation/` 中：`baseline.txt`、`max-forward-initial.txt`、`max-edge-cases.txt`、`max-continuity-retest.txt`。初次失败输出不被修订版覆盖。

本轮未调用生图服务，也未验证真实成片、视频、Live Photo 封装或抖音发布。视觉一致性、小字可读性、动作可生成性和观众是否理解，仍须按技能的小段实际看图流程验收。八个场景的文本表现不代表所有题材都已实作品验证。

## 三种作者模式验证：2026-10-16

接入作者模式后重新运行原有9项脚本测试，全部通过。生产脚本和测试代码未改；模式只进入创作说明、README 和 story.md 可选记录，不占用项目账本的视角字段。

另由独立执行者读取实际技能并回答六个创作请求：鼠鼠模式下的白昼雨伞奇遇（6张、无巨物）；查干湖模式下雨后等花（4张、第三张停顿、无异常无反转）；王子模式下当代快递归还（3张、温暖）；关闭模式后保留已批准内容只改第2镜；新作品默认关闭；仅比较作者不启用模式。六例均保留本篇明确条件，模式没有把时代、题材或结尾改成固定套路。

基线使用接入模式前的 Max，同样已有能用的雨伞与赏花试写；新增价值是明确选择、范围和退出机制，不能据此宣称旧版写不好或新版质量已经量化提升。实际输出保存在本轮配套说明包 `evaluation/baseline-author-modes.txt` 与 `evaluation/forward-author-modes.txt`。这是小规模定性检查，不是重复抽样或盲评，未生成实际图片。
