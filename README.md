# B2B ICP · 从找客户到判断商机

面向模型 API、企业软件和硬件销售的 Codex Skill。把客户名单变成一份有依据的拜访计划。可在支持联网的会话查找公开信号，也可离线复核已有 CSV。评分脚本不抓取网站，不联系客户。

打开 [在线交互演示](https://royi.one/tools/b2b-icp/) 可试算商业价值并查看全部规则。也可以下载 [preview.html](preview.html) 后用浏览器离线打开。样本均为虚构。

## 发来一个客户官网

- 用 $b2b-icp 看这个客户官网〈链接〉，我卖语音 API。先告诉我找谁、从哪一步切、为什么值得约、第一句话怎么说。区分事实和假设。
- 用 $b2b-icp 分析〈链接〉。我在找愿意逐条反馈、配合复测的种子客户。先判断能否低成本测试，再单独分析采购路径。

[官网分析](b2b-icp/references/website.md) 与 [共测筛选](b2b-icp/references/pilot.md) 可以同时使用。官网只是起点，真实商机需要客户确认。可用 [共测空表](b2b-icp/assets/pilot.csv) 记录，参考 [共测输出](pilot-review.csv)。

## 使用

将本目录下的 b2b-icp 文件夹复制到 ~/.codex/skills/ 下，保留内部结构。新会话按需输入以下任一示例。

- 用 $b2b-icp 为按 token 计费的文本模型 API 找 10 家国内客服软件公司。要求有开放接口、近期发布多语言功能。核查官网证据，列首访岗位、反证和用量公式，找不到不要补齐。
- 用 $b2b-icp 为葡语语音 API 比较巴西消费信贷平台与呼叫中心外包商，分别写葡语搜索词、买方角色、授权前提和第一封开发信。只写草稿。
- 用 $b2b-icp 复核我的仓库软件客户表，区分企业数和项目数，列出每个项目还缺的证据，不联网。
- 用 $b2b-icp 模拟面试，先给一个高匹配但没接触的客户，等我判断商机阶段后再追问。不要把模拟结果写成个人业绩。

## 离线复现

Python 3.9+，仅用标准库。在本目录运行。输出文件不可已存在。

```sh
python3 b2b-icp/scripts/qualify.py b2b-icp/assets/example.csv my-review.csv
python3 b2b-icp/scripts/pilot.py b2b-icp/assets/pilot-example.csv my-pilot.csv
python3 -m unittest discover -s tests
```

查看 [结果样表](review.csv)、[字段定义](b2b-icp/references/qualification.md)、[四个案例](b2b-icp/references/cases.md) 或 [技能入口](b2b-icp/SKILL.md)。使用 [空表](b2b-icp/assets/accounts.csv) 替换模拟数据。资料、评分和客户确认记录由使用者核实。真实客户台账放在本地私有目录，避免将其提交到公开仓库。
