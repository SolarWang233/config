---
name: readable-tech-docs
description: 'Write concise, human-readable internal technical documentation. Use when drafting or revising engineering docs, design notes, module explanations, control-flow descriptions, embedded/robotics implementation notes, or when the user asks to make a doc "给人看", shorter, clearer, with steps and diagrams instead of exhaustive parameter dumps.'
---

# Readable Tech Docs

Use this skill to turn implementation knowledge into a document a teammate can quickly read and act on.

## Workflow

1. Identify the reader's first question: usually "what happens, in what order, and what must I not misunderstand?"
2. Start with a short plain-language summary. Do not restate the title in a formal preamble.
3. Explain the runtime steps as a numbered list before details.
4. Add one appropriate diagram after the steps:
   - `flowchart` for data/control pipelines.
   - `sequenceDiagram` for cross-module request/response timing.
5. Stop there if the summary, steps, and diagram already explain the mechanism.
6. Add extra sections only when the reader cannot safely use the doc without them, such as a unit/sign convention that is easy to misunderstand.
7. Stop before the doc becomes a parameter manual. Move exhaustive constants, file lists, and tuning tables out unless the user explicitly asked for them.

## Preferred Shape

For an implementation note, default to:

````markdown
# <Feature>说明

<One short paragraph: who sends what, who consumes what, what gets changed.>

## 处理步骤
1. ...
2. ...

## 流程图
```mermaid
flowchart TD
    A[输入] --> B[处理]
    B --> C[输出]
```
````

Adjust section names to the domain; keep them short.

## Style Rules

- Prefer "一句话摘要 + 处理步骤 + 一张图" over "背景 + 作用范围 + 参数表 + 逐项解释".
- Use stable behavior descriptions, not method names, unless the method name is the actual API the reader must call.
- Keep diagrams at the right abstraction level. Show module or data-flow boundaries, not every private class.
- Make each flowchart node one action.
- Quote Mermaid node labels that contain parentheses or punctuation that can confuse parsing, for example `I["PI(D) 计算 trim_rpm"]`.
- Avoid large parameter tables. Mention only values that change behavior or prevent a likely misunderstanding.
- Put examples inside the steps when possible, especially unit conversions and sign conventions.
- Do not append "开关和记录", "生效条件", or "调参建议" sections by default. Add them only if the user asked or the doc would be unsafe without them.
- End when a maintainer can answer: "where is the input, where is the feedback, what is output, and what are the traps?"

## Final Check

Before finishing, check:

- Can a reader understand the mechanism from the first half of the doc?
- Is there exactly one main diagram, unless the system truly has separate flows?
- Did you stop as soon as the doc became understandable?
- Are any extra unit/sign/enable/logging details truly necessary?
- Does the Mermaid block parse, especially labels with parentheses?
