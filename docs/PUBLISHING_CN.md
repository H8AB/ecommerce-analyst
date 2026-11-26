# GitHub 发布准备

仓库建议名称：`ecommerce-analyst`。建议以公开仓库发布源码、MIT 许可证、使用指南、模拟 CSV、案例说明和生成后的 HTML 报告。`dist/` 中的安装 ZIP 是构建产物，不进入源码提交；可作为 GitHub Release 附件。

## 发布前核对

1. 运行 `python3 -m unittest discover -s tests -v`。
2. 用 README 中的命令重新生成案例 HTML，再运行 `python3 scripts/package_skill.py`。
3. 检查 `examples/` 仅包含合成数据；检查仓库内没有企业原始数据、凭证或未经许可复制的平台页面。
4. 核对 MIT 许可证与仓库归属是否符合发布者意图。
5. 在 GitHub 创建公开仓库后上传本目录；提交后确认 Actions 测试通过，再发布对应版本。当前版本为 `v0.3.0`，案例通过 GitHub Pages 提供浏览器直达入口。

## 使用 Git 推送

以下命令在本目录执行。将 URL 中的账户名改为自己的账户或组织，并先在 GitHub 创建同名空仓库：

```bash
git init -b main
git add .
git commit -m "Initial release: ecommerce decision analysis skill"
git remote add origin https://github.com/YOUR_ACCOUNT/ecommerce-analyst.git
git push -u origin main
```

如 Git 尚未配置作者身份，按 Git 提示配置属于自己的姓名和邮箱。发布后可在 Releases 中上传 `dist/` 的 Claude、WorkBuddy ZIP；Codex 用户可直接从仓库复制技能目录。

## 已知范围

当前案例完全模拟，公开平台数据接入尚无内置连接器；本地网页服务无认证、不可直接公开部署。README 和报告中须保留这些说明。
