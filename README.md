# 抖音达人作品追踪 · OneFeedAPI

作品同步按请求分别结算。失败的请求不扣费，已成功的页面仍独立计费。成功返回空列表可能产生费用。重试前先核对请求号和[价目表](https://onefeedapi.com/zh/pricing/)。

Failed requests are free. Previously successful pages are billed individually, including empty pages where applicable. Check the request ID and [pricing](https://onefeedapi.com/pricing/) before retrying.

[English](README.en.md) · [API](https://onefeedapi.com/zh/apis/douyin/users/videos/list/?utm_source=github&utm_medium=readme&utm_campaign=douyin-creator-library) · [Pricing](https://onefeedapi.com/zh/pricing/?utm_source=github&utm_medium=readme&utm_campaign=douyin-creator-library) · [API Key](https://onefeedapi.com/console/?utm_source=github&utm_medium=readme&utm_campaign=douyin-creator-library&capability=douyin.users.videos.list)

同一作品的标题可能改动。比较两次快照时按作品 ID 识别新增条目，保留新快照的标题。播放量留空表示没有提供数据，不能按零播放筛掉。

<!-- task-install -->

## 更新频率与断更判断 · Check gaps in a series

[查看技能说明 · Review instructions](https://github.com/onefeedapi/skills/tree/main/douyin-posting-cadence)

```sh
npx skills add onefeedapi/skills --skill douyin-posting-cadence
```

仅用作品目录。周一两条、周三一条，集号 1、2、4。报告两个活跃日，第三集标为待查，不能断言已删除。

Episodes 1 and 2 appeared on Monday and 4 on Wednesday. Count two active days. A missing episode in the export does not establish deletion.

<details>
<summary>其他任务 · Choose one command</summary>

[抖音连载缺集检查 · douyin-series-gaps](https://github.com/onefeedapi/skills/tree/main/douyin-series-gaps)

`npx skills add onefeedapi/skills --skill douyin-series-gaps`

</details>

<!-- /task-install -->

## 离线演示

需要 Python 3.9 或更高版本。安装后默认读取本地模拟数据。把同一份结果合并两次，new.csv 应只有表头。

```sh
python3 -m pip install git+https://github.com/onefeedapi/douyin-creator-library.git
douyin-creator-library
sample="$HOME/.onefeedapi-examples/douyin-creator-library/demo/results.csv"
douyin-creator-library --merge "$sample" "$sample" --out merged-demo
```

## 真实查询需要单独授权

把 sec_uid 替换为真实公开标识。通过环境变量 ONEFEED_API_KEY 提供密钥。以下命令最多请求一页，空页也可能计费。

```sh
echo '{"id":"sec_uid"}' > source.json
douyin-creator-library --live --input source.json --steps 1 --budget 0.002 --run snapshot01
```

预算以美元计，涵盖同一运行累计预留。继续翻页时沿用原运行名并按需提高总预算。游标过期或费用不明时先检查账单。同一来源的新快照用新运行名，合并时先旧后新，输出到不存在的目录。缺失条目不会被推断为删除。只处理有权访问的公开数据。
