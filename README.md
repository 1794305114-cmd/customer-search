# 客户负责人查询

单文件静态页面 + GitHub Actions 每日自动同步。

- 数据源：飞书多维表格「技术中心客户问题跟进表」→「客户技术支持」表
- 同步逻辑：`scripts/sync.py` 用飞书应用身份读表，替换 `template.html` 里的 `var DATA`，输出 `index.html`
- 定时：`.github/workflows/sync.yml` 每天北京时间 09:00 自动运行
- 目标地址：https://1794305114-cmd.github.io/customer-search/

## 目录结构

```
index.html                     当前线上页面（由脚本生成，勿手改）
template.html                  页面模板（含 var DATA 占位，改样式改这里）
scripts/sync.py                同步脚本
.github/workflows/sync.yml     定时任务定义
```

## 一次性部署步骤

前置：本机 `gh` 已登录账号 `1794305114-cmd`，且有 repo 权限。

### 1. 建仓库并推送

```bash
cd <本目录>
git init
git add .
git commit -m "init: 客户负责人查询 + 每日自动同步"
git branch -M main
gh repo create customer-search --public --source=. --remote=origin --push
```

### 2. 配置飞书密钥

App ID 固定为 `cli_aac35ba76778dcba`。
App Secret 在飞书开发者后台获取：https://open.feishu.cn/app/cli_aac35ba76778dcba/baseinfo

```bash
gh secret set FEISHU_APP_ID --body "cli_aac35ba76778dcba"
gh secret set FEISHU_APP_SECRET --body "<粘贴 App Secret>"
```

### 3. 开启 GitHub Pages

```bash
gh api -X POST repos/1794305114-cmd/customer-search/pages --input - <<'JSON'
{"source":{"branch":"main","path":"/"}}
JSON
```

### 4. 手动触发一次验证

```bash
gh workflow run sync.yml
sleep 30
gh run list --limit 3
```

运行成功后访问 https://1794305114-cmd.github.io/customer-search/

## 验证标准

- 页面打开，有搜索框和 5 个负责人筛选按钮
- 搜索「沁恒」出结果，责任人梅松阳
- 数据 58 条
- Actions 里能看到名为「同步客户负责人数据」的运行记录

## 日常维护

- 飞书表格增删改后，无需任何操作，次日 09:00 自动同步
- 想立刻更新：`gh workflow run sync.yml`
- 改页面样式：编辑 `template.html` 后 push，再手动触发一次 workflow

## 注意

- `index.html` 由脚本生成，直接改会被下次同步覆盖，改样式请改 `template.html`
- 脚本同步到 0 条数据时会主动退出，避免空数据覆盖线上页面
- 飞书应用已申请权限：`bitable:app`、`bitable:app:readonly`、`base:record:retrieve`
