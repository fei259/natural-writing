# natural-writing

一个用于中文写作和润色的 Codex Skill。重点是理顺段落之间的关系，保留有用的技术细节，让读者少花时间猜测一句话的意思。

## 修改示例

**原文**

> 为了更好地保障操作的可靠性，系统在文件上传成功之后会对清单进行更新。在文件上传中断的情况下，清单不会进行更新，因此已经上传的部分文件有可能会再次被上传。

**润色后**

> 系统只在上传成功后更新清单。如果上传中断，下次仍按上次成功上传时的清单比对，因此可能重复上传部分文件。

这里保留了重复上传的原因。只写“上传中断后可能重复上传”，读者就得自己推断清单起了什么作用。

## 安装

在 Codex 中发送以下请求。

```text
请用 $skill-installer 安装 https://github.com/fei259/natural-writing/tree/main/skills/natural-writing
```

也可以下载仓库，将 [skills/natural-writing](skills/natural-writing) 整个目录复制到用户主目录下的 `.agents/skills/` 中。安装后应能找到 `~/.agents/skills/natural-writing/SKILL.md`。如已有同名技能，请先核对版本，避免覆盖本地修改。

重新启动 Codex 后，在新会话中输入 `$natural-writing` 即可使用。技能允许自动匹配，也可以在请求里直接点名。

## 使用示例

- `$natural-writing 把这份技术报告写顺一点，保留原来的章节、实验数据和结论范围。`
- `$natural-writing 只改使用说明里的小标题，保留正文和编号。`
- `$natural-writing 把这段讲义整理成适合自学的正文，补全推导中省略的步骤。`
- `$natural-writing 精简上传页的小字，保留格式限制、覆盖后果和失败后的操作。`

默认偏好适合中文课程报告、项目答辩和技术文档。已有清楚的句子可以原样保留。处理代码时保留帮助读者理解功能和步骤的注释。正式 Word 和 PDF 报告有一套个人排版偏好，用户指定的样式和模板优先。

## 检查与维护

写作规则见 [SKILL.md](skills/natural-writing/SKILL.md)，不同场景的细节见 [references](skills/natural-writing/references)。在仓库根目录运行以下命令。

```sh
cd skills/natural-writing
python scripts/check.py
python scripts/check.py --list
python scripts/check.py --case merge_scattered_reason
```

前两条 Python 命令检查目录和题库、列出题目。最后一条只导出指定题目的请求与输入，便于独立试写。请结合[评审标准](skills/natural-writing/evals/cases.json)阅读实际成稿，结构检查无法判断行文质量。

仅润色 Markdown 正文时，可以用 `python scripts/check_markdown.py 原稿.md 改稿.md` 对比文档头、代码与链接目标。这个可选工具依赖 `markdown-it-py`，仍需人工检查内容的位置和含义。
