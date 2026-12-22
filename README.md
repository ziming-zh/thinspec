<h1 align="center">
  <img src="docs/thinspec.svg" width="100%" alt="ThinSpec">
</h1>

<p align="center"><strong>You own the design. Your coding agent writes the code.</strong></p>

<p align="center">
  <a href="pyproject.toml"><img alt="Python 3.9 or later" src="https://img.shields.io/badge/Python-3.9%2B-12618c?style=flat-square&amp;labelColor=10232d"></a>
  <a href="pyproject.toml"><img alt="Zero runtime dependencies" src="https://img.shields.io/badge/dependencies-0-00755f?style=flat-square&amp;labelColor=10232d"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-00755f?style=flat-square&amp;labelColor=10232d"></a>
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="docs/GUIDE.md">User guide</a>
</p>

**The tests pass. Did your agent fix the problem or find a workaround?**

With ThinSpec, you keep a **thin spec** of your research system’s key decisions, assumptions, and shortcuts to avoid. It stays small enough to review as your agent writes the code beneath it.

ThinSpec runs inside **Codex** or **Claude Code** and never calls a model. It tracks edits and test runs against each task’s budget. When the work goes well past the estimate, it pauses the agent so you can decide whether to keep going or rethink the design.

![Fieldnote design tree with offline capture complete, map privacy in progress, and upload retries waiting for a decision](docs/fieldnote-tree.png)

<p align="center"><sub><strong>Fieldnote</strong> · An example app for field researchers. The yellow branch needs a decision. Both screenshots use illustrative data.</sub></p>

## Quick start

Open your project in **Codex** or **Claude Code** and paste this into the chat.

```text
Install ThinSpec from https://github.com/ziming-zh/thinspec and set it up for this project.
Check setup first. If I need to do anything, stop there and tell me how.
Once setup passes, help me get started without writing code.
```

The agent follows the [setup skill](src/thinspec/skills/thinspec-setup/SKILL.md), asks you to review any required permissions, and checks the connection in your chat. Once the checks pass, describe your goal in one sentence. Review the first design before the agent saves it.

<details>
<summary><strong>Install from a terminal</strong></summary>

With Python 3.9+, Git, and `uv`, install the CLI once.

```bash
uv tool install git+https://github.com/ziming-zh/thinspec.git
thinspec --version
```

Run the command for your client in the **project root**.

| Client | Initialize | Continue |
| --- | --- | --- |
| Codex | `thinspec init --no-claude --codex` | Review **Settings → Hooks**, then send `$thinspec-setup`. |
| Claude Code | `thinspec init` | Review the MCP connection, then run `/thinspec-setup`. |

You can always run `thinspec status` in the terminal or `thinspec serve --open` for the live browser view. Claude Code users can also install the [optional pane](docs/GUIDE.md#claude-code-plugin).

</details>

## How it works

In Fieldnote, a researcher needs to sync observations over an unreliable connection. What should happen when the server saves a record but the reply never arrives?

### `01` &nbsp;Write down the decisions

> *“I need to record sightings offline and sync them later without saving the same sighting twice.”*
>
> — A field researcher using Fieldnote

| In the tree | What it captures | Fieldnote |
| --- | --- | --- |
| **Core** | What the system must achieve | Keep a reliable record of sightings in the field. |
| **Design** | A choice that sets the direction | Retry uploads without creating duplicates. |
| **Component** | A mechanism that carries out the choice | A receipt index remembers which sightings the server accepted. |

Each node can hold **invariants** that must stay true and **bans** that explain which approaches to avoid. The tree in `abstraction/` grows when a decision deserves its own explanation. A new source file rarely needs a new node.

### `02` &nbsp;Check the outcome

Ask the agent to test the case that could break the design.

> **Drop the reply, retry twice, and count the records on the server. There should be exactly one.**

The agent estimates how many times it will run the check and how many lines it will change. Each run is one **trial**. ThinSpec counts the edits and runs it observes through hooks. After each round of work, the agent checks whether the evidence still supports the design.

![Fieldnote task showing the lost-reply check, four failed trials against an estimate of two, and the rule to reuse the original sighting ID](docs/fieldnote-task.png)

### `03` &nbsp;Decide when to change course

Reaching the estimate prompts a review. At twice the estimate by default, ThinSpec pauses further covered edits and checks. In Fieldnote, four failed runs against an estimate of two put the decision back in your hands.

| Your call | What happens next |
| --- | --- |
| **Extend** | Give the agent more room to test the current approach. |
| **Step back** | Revise the design and keep the previous version with your reason. |
| **Ban** | Record why this approach failed so future agents avoid it. |

---

## Inside your project

ThinSpec runs locally and never calls a model. It uses your existing coding agent. The design lives in `abstraction/` and the work history in `.thinspec/ledger.jsonl`. Hooks cover supported tool calls. Shell edits can go uncounted, and a recorded trial alone cannot establish that the goal was met.

[Start with existing code](docs/GUIDE.md#starting-from-a-system-that-is-already-written) · [Plan tasks](docs/GUIDE.md#planning-work-to-delegate) · [Configure budgets](docs/GUIDE.md#settings) · [Read the design](docs/DESIGN.md) · [See ThinSpec track itself](examples/thinspec-on-itself/README.md)

## TODO

- [ ] Add support for Cursor.
