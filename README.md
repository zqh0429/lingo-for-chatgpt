# Lingo

**Zero-install language learning inside ChatGPT.**

一个基于 ChatGPT 原生文字/语音、用户自己的 Google Sheets 和开源学习协议的语言学习助手。无需安装独立 App、无需开发者服务器、无需额外模型 API Key。

> v0.1.0 · Experimental preview / 实验性预览。不是 ChatGPT 官方插件。是否能自动部署取决于当前会话可用的工具和账户权限。

## Quick start / 开始使用

1. 创建一个私人 ChatGPT Project（建议命名 Lingo），或先使用普通文字会话。连接自己的 Google Drive，允许 Google Sheets 读写。若所在会话只支持搜索，请换到支持写入的模式；不要假称安装完成。
2. 把 [Lingo 仓库链接](https://github.com/zqh0429/lingo-for-chatgpt) 发给 ChatGPT，并说：

   > 请在我的账户中安装 Lingo v0.1。读取此仓库的 INSTALL.md、manifest.json 和安装所需文件。只创建 Lingo 自己的私人学习表格，不修改无关文件；先检查是否已安装，完成后验证读写和公式，再按我想练的场景直接给我一节短课。

3. 安装完成后，按 GPT 提供的指引把 `runtime/PROJECT.md` 与实际数据库链接复制到 Project 指令（目前不能保证 GPT 可自动修改 Project 设置）。
4. 说「开始今天的学习」，可开启 ChatGPT 原生语音；结束语音后说「结束学习并保存」。

如果 GPT 不能读取 GitHub 页面，提供固定版本的 raw 文件链接，或手动上传 `INSTALL.md`、`install/workbook.json`、`curriculum/starter.csv` 和 runtime 协议。普通用户无需运行仓库里的 Python。

[Lingo Skill 指令](SKILL.md)定义如何识别用户需求、选择工作流和判断任务完成。

## 日常使用

先选语言和任务，按需选词书。导师从已有练习接着教，回应你的表达，给一项具体反馈，再换情境复测。保存后可查看所选词书进度。见[完整流程及设计依据](workflows/SESSION.md)。

## What is different?

- Learner-owned data: your private Sheet is the authoritative state, not model memory.
- First lesson: learn one useful expression, try it in context, and use it again when the situation changes. Start without a placement test.
- CET-4 dictionary database: build a local SQLite catalog from pinned ECDICT data. See [CET-4 word database](workflows/CET_WORDBOOK.md).
- Vocabulary progress: try the 24-word CET-4 practice sampler in the workbook and see coverage, recognition, independent use, and historical mastery. See [CET-4 progress](workflows/CET_PROGRESS.md).
- Personalized placement: optional CET-4/6, IELTS or TOEFL results help choose a starting difficulty; travel, daily or academic goals shape the scenarios. Text placement defaults to eight questions per round, with multiple choice and open responses; daily practice defaults to four. Live voice defaults to one prompt at a time.
- HLR-inspired scheduling: separate receptive and productive memory, recall probability, review date and priority.
- Evidence first: ChatGPT appends observed practice; spreadsheet formulas compute status and unlock new items.
- No developer-operated service: only GitHub distribution and existing user-owned accounts.

## Architecture

```text
GitHub release → ChatGPT (installer + tutor)
                        ↕ authorized read/write
             User's private Google Sheets
             System / Knowledge / Practice_Log
             Memory / Daily_Queue / Dashboard
```

## Repository map

| Path | Role |
|---|---|
| `AGENTS.md`, `manifest.json` | Agent entry and versioned file index |
| `INSTALL.md` | Installation contract, permissions, verification |
| `install/workbook.json` | Exact sheet names, capacities, headers, seed and formulas |
| `runtime/PROJECT.md` | Copyable Project runtime instructions |
| `runtime/STATE.md` | Read/write rules, resume, failure and privacy |
| `workflows/FIRST_LESSON.md` | Goal-based expression, guided practice and transfer |
| `workflows/ONBOARDING.md` | Learner profile, adaptive assessment, goals |
| `workflows/DAILY.md` | Review scheduling, boundary, voice handoff |
| `workflows/COMMIT.md` | Evidence extraction and safe persistence |
| `algorithms/HLR.md` | Math, assumptions and parameter limitations |
| `curriculum/starter.csv` | 161 word entries + 18 grammar entries, original starter set |
| `tools/build_requests.py` | Optional developer-side deterministic Sheets request builder |
| `tools/reference_model.py`, `tests/` | Offline reference and regression tests |

## Important limits

- This is an Agent-readable protocol, not an official installer or a ChatGPT permission bypass. A bare URL alone may be interpreted as a request to summarize, not install. Google write access and confirmation UI vary by account. Project instructions may require one copy/paste. See [Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt), [Google Drive](https://help.openai.com/en/articles/10929079-google-drive-app-and-setup-in-chatgpt), [Voice](https://help.openai.com/en/articles/20001274-chatgpt-voice).
- Voice does not provide guaranteed pre-output filtering; knowledge boundary is a soft instruction. If live tools are unavailable, use text → voice → text in the same conversation. Don't infer pronunciation from transcripts.
- Starter corpus is small, manually authored, not a frequency-ranked or CEFR-certified test. A sampled diagnostic estimates broad ability, not an exact vocabulary inventory. Do not equate stage to CEFR.
- The fixed-parameter HLR-inspired model is not Duolingo's trained HLR. No learning efficacy or probability calibration is claimed. No live background monitoring or guaranteed auto-commit on closing the app.
- v0.1 supports one learner, one workbook, one writer at a time, 300 knowledge items and 3,000 event rows. No concurrent transactions or automated migration; stop before capacity, export and obtain an explicit upgrade plan.
- No user data should ever be sent to GitHub. Keep your Project and Sheet private. Use only minimal learning evidence and avoid personal details.

## Developer checks (optional, not required for learners)

```bash
python -m unittest discover -s tests -v
python tools/build_requests.py --default-sheet-id 0 --output /tmp/lingo-requests.json
```

The builder emits a Google Sheets batchUpdate payload for a **new blank spreadsheet**. It makes no network requests, needs no credentials, and uses Python's standard library. Replace 0 with the actual default sheet ID, not a guessed ID. Deployment may instead use native sheet tools to reproduce the same specification.

## References

Settles & Meeder (2016), [A Trainable Spaced Repetition Model for Language Learning](https://aclanthology.org/P16-1174/); [Duolingo HLR implementation](https://github.com/duolingo/halflife-regression). The code in this repository is independently authored; it does not bundle Duolingo code or datasets. [CEFR descriptors](https://www.coe.int/en/web/common-european-framework-reference-languages) are a reference for functional goal setting, not a certification. [Paul Nation's vocabulary resources](https://www.wgtn.ac.nz/lals/resources/paul-nations-resources) are suggested for standardized external assessment; no test items are copied.

### 多语言数据结构

从 Google Sheet 的 `Learning_Home` 先选择语言，再查看该语言的各本词书及独立进度。英语下的 CET-4 全词库与自选练习集分开统计。统一视图按语言和稳定 ID 关联，新的语言可共用输入表。SQLite 维护可复用的词条和词书归属，个人学习记录保存在私人表格。见[数据结构、保存规则和升级验证](workflows/DATA_MODEL.md)。
