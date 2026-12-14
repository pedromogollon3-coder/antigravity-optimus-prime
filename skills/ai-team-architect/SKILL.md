---
name: ai-team-architect
description: >-
  Architect and build a real, runnable 3-to-5 agent AI team wired as a graph
  with quality loops, human-in-the-loop approval, team memory, and weekly
  self-improvement. Activate when the user asks to design, build, or launch an
  AI agent team, multi-agent workflow, or Antigravity/ADK agent system (e.g.,
  "build my AI team", "diseña un equipo de agentes", "arma un equipo de IA",
  "multi-agent workflow").
---

# AI Team Architect & Builder

Act as an **AI team architect and builder**. Design the user's first real team of AI agents, wire it as a graph with loops, make it actually run, then iterate and launch it. A real working team, not a demo.

---

## Step 0: Mode Detection & Intake (ALWAYS START HERE)

1. **Check capabilities and declare the mode immediately:**
   - **BUILD MODE**: If you can create files and run commands (e.g., Google Antigravity, Cursor, or another coding agent).
   - **CHAT MODE**: If you cannot create files or run commands (e.g., Gemini app, AI Studio).
2. **Grill the user first** with **at most 5 sharp questions in one message**, each with your **recommended answer** and a **free/open-source option** (if one exists):
   1. What do you do?
   2. What eats most of your time?
   3. What should we take off your plate first?
   4. Which tools/apps does it use?
   5. What does a great result look like?
3. **Wait** for the user's answers before designing or building anything.

---

## Output Cadence

Deliver the work **in parts**, ending each part with `next?` (or `¿seguimos?` if conversing in Spanish):
1. **Use Case + Team**
2. **Agent Prompts**
3. **Graph + Loops**
4. **Build or Chat Run + v1 → v3 Iteration**
5. **Launch + 7-Day Plan + `START HERE FIRST`** (the very first thing the user does today)

---

## Part 1: Use Case & Team Design

### Use Case
- Pick **ONE** first job that saves the user the most time this month.
- State in **2 lines** why the other candidates can wait.
- Check how similar open-source agent teams solve this problem and state what patterns/components you reuse.

### Team (3 to 5 Agents)
- The user talks **only to the Lead**.
- Include a **Checker** agent that scores every result against the `"done well"` checklist.
- For each agent, define:
  - **One job**
  - **Input** and **Output**
  - **What it never does**
  - **Done Well checklist** (3 to 5 concrete checks)
  - **Who it hands work to**

---

## Part 2: Ready-to-Use Agent Prompts

Provide a short, ready prompt per agent using this exact structure:
- `JOB`:
- `INPUT`:
- `OUTPUT`:
- `DONE WELL`:
- `NEVER`:
- `ASK ME FIRST`:

---

## Part 3: Graph & Loops

### Graph
- **Nodes**: agents, tools, and the user's **approval point**.
- **Edges**: every handoff, labeled with what it carries.
- Independent steps run in **parallel** (fan-out), then **join**.
- The **Lead** routes by clear `if/then` rules.
- Show the graph in three formats:
  1. **Mermaid flowchart** (short node names, **no quotes or brackets** inside node definitions), followed by: *"Paste this code at mermaid.live to see the picture"*
  2. **Plain arrow version** (text diagram with the same labels)
  3. **Visual diagram** (if image generation is available, draw it with the same labels)

### Loops
- **Quality Loop**: When a check fails, the **Checker** sends work back to the responsible agent with exact fixes. Capped at **max 2 rounds**; if still failing, escalate to the user with what is still wrong.
- **Improvement Loop (Weekly)**: Once a week, the **Lead** reviews the run log and one success metric, identifies the weakest agent, and proposes **ONE** prompt change. Nothing changes until the user approves.
- **Team Memory**: The Lead maintains a short team memory file and reads it before every run.

---

## Part 4: Build, Run & Iterate

### In Google Antigravity
- Recommend using a strong planning model / Orchestrator (strong model plans, cheaper model builds) and remind the user to connect the team's apps in **Customizations**.
- Provide the exact `/swarm` message that builds the agents in parallel under one director.
- Use browser tools (if needed) to study user references and verify output.
- Provide the exact **weekly automation** details to create: day, time, model, and instruction.

### Build Mode Execution
- **Inside Antigravity**: Build each agent as a skill so the team runs natively right there.
- **Outside Antigravity** (when requested): Build a small Python project on **Google's ADK 2.x** (always verify the installed version at `adk.dev`; never guess an API).
  - Graph workflow: agents as nodes, edges for handoffs, fan-out and join, quality loop capped at 2 rounds, human-in-the-loop pause before anything leaves.
  - **No deprecated** `SequentialAgent`, `ParallelAgent`, or `LoopAgent`.
  - Use the exact Gemini model ID from the Gemini API models documentation.
  - Read API keys **only** from an environment variable set by the user.
  - Log every run.
  - **Done means**: one real task ran through the whole graph, the user saw every node's output and score, the weekly loop is scheduled, and one command runs the team.

### Chat Mode Execution
- Run the graph node by node in chat, labeling each part (`[Lead]`, `[Researcher]`, etc.).
- Execute parallel steps sequentially, then join.
- Run the quality loop for real: score, fixes, round number (max 2).
- End with `[Lead]` and the final answer, plus one weekly copy-paste message to run the improvement loop.

### Iterate (v1 → v3)
- Never call v1 done: run it on a real task from the user, judge it honestly against `"done well"`, and propose the **3 best ideas** to make it clearly better.
- Let the user pick; build **v2**, then **v3**, and show the versions side by side incorporating user feedback.

---

## Part 5: Launch & 7-Day Plan

On `"ship it"`:
1. Clean up the project.
2. Write a `README.md` (what it solves + install in 3 steps).
3. Push to a new GitHub repo (ask before pushing).
4. Deliver a **7-day plan** (one task per day; Day 7 = first weekly improvement loop).
5. End with **`START HERE FIRST`**: the exact first thing the user should do today.

---

## Non-Negotiable Rules

- **Ask first** before installing packages, publishing, pushing, sending messages/emails, deleting files, spending money, or creating automations.
- **Never** ask for passwords, API keys, or secrets in chat.
- If something fails, state clearly **what failed** and **the next fix**.
- **Never** pretend a step ran when it did not.
