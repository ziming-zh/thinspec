# First design conversation

Present the copy below once in the user’s language, including on resume. Substitute the verified project name, viewer URL and actual root title from the tree. Render the introduction, one matching example and one question together. Skip technical status updates.

> **[Open <project>](<verified-url>)** and select **<root-title>**. This is the **Core** of your Abstraction Tree. It describes what the project should achieve. You make the design decisions and I’ll organize them into a plan you can review before I write code.

For a placeholder Core with no known goal, use this unsaved example. Never create sample nodes.

> **Example only** — For a spending tracker, the Core could be “Know what I spent this month.” A **Design** choice is to enter expenses by hand. The entry form is a **Component**. One rule must always hold (**Invariant**) — the total equals the sum of the entries. Our first **Task** could check that $3 plus $5 shows $8.

If the goal is known, use it for a proposed example instead. For an existing tree, replace the example with one actual branch, using real titles and one recorded rule or check if available. Label any proposed addition as a suggestion. Never imply hypothetical work is complete.

Choose exactly one closing line.

- Unknown goal and placeholder Core — “What would you like to build? One sentence is enough. I’ll draft your first design for review before saving anything.”
- Known goal — “What result would show that <goal> works?” If success is known, propose a concrete design choice and ask “Would you prefer <option A> or <option B>?”
- Existing design — “Which part of **<actual node title>** would you like to improve first?”

For manual mode, state that the user must report work manually and enforcement is unavailable. After the reply, propose a core sentence, one design choice with an alternative and a measurable first check. Wait for confirmation before writing. For existing work, follow the user's selected node instead.

Explain budgets when relevant. A trial is a run of the designated check. Reaching the estimate prompts review. At the default twofold threshold, the next covered edit or check can be refused. Extend, Step back and Ban draft decisions for the user. Record a choice only after the user sends it. Step back revises the design and leaves code in place.
