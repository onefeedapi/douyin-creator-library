# Douyin creator video library · OneFeedAPI

[中文](README.md) · [API](https://onefeedapi.com/apis/douyin/users/videos/list/?utm_source=github&utm_medium=readme&utm_campaign=douyin-creator-library) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=readme&utm_campaign=douyin-creator-library) · [API Key](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=readme&utm_campaign=douyin-creator-library&capability=douyin.users.videos.list)

A changed caption is still the same video. Compare by video ID and retain the newer metadata. A missing view count is unknown, so keep the row when reviewing low reach.

<!-- task-install -->

## Check gaps in a series

[Review instructions](https://github.com/onefeedapi/skills/tree/main/douyin-posting-cadence)

```sh
npx skills add onefeedapi/skills --skill douyin-posting-cadence
```

Episodes 1 and 2 appeared on Monday and 4 on Wednesday. Count two active days. A missing episode in the export does not establish deletion.

<details>
<summary>Other tasks — choose one command</summary>

[douyin-series-gaps](https://github.com/onefeedapi/skills/tree/main/douyin-series-gaps)

`npx skills add onefeedapi/skills --skill douyin-series-gaps`

</details>

<!-- /task-install -->

## Offline trial

Use Python 3.9 or later. The default run uses bundled fixtures. Merging identical snapshots leaves only the header in new.csv.

```sh
python3 -m pip install git+https://github.com/onefeedapi/douyin-creator-library.git
douyin-creator-library
sample="$HOME/.onefeedapi-examples/douyin-creator-library/demo/results.csv"
douyin-creator-library --merge "$sample" "$sample" --out merged-demo
```

## Opt-in live query

Replace sec_uid with the public identifier. Set ONEFEED_API_KEY privately. This requests at most one page. An empty page may be billed.

```sh
echo '{"id":"sec_uid"}' > source.json
douyin-creator-library --live --input source.json --steps 1 --budget 0.002 --run snapshot01
```

The USD budget covers the entire run. Resume with the same name and a higher total ceiling if needed. Check billing before retrying expired or uncertain requests. Use a new name for a fresh snapshot. Merge older then newer into a fresh folder. Missing rows are retained. Use authorized public data only.
