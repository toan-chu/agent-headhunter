# agent-headhunter v0.1.0

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](https://www.python.org/downloads/)
[![Browser tool: agent-browser](https://img.shields.io/badge/browser%20tool-agent--browser-222222)](https://agent-browser.dev/)
![Target: Windows x64 and macOS](https://img.shields.io/badge/target-Windows%20x64%20%7C%20macOS-555555)
![Offline tests: 43 passed](https://img.shields.io/badge/offline%20tests-43%20passed-brightgreen)

> **Teach an AI assistant how you recruit and work with it in chat.**  
> Give it your rules or a note → review what it learned → keep what you confirm in your private folder.

[Đọc tiếng Việt](README.vi.md) · [Try a practice search](#try-a-practice-search)

## 🎯 Who does what

| Role | Job | Need to code? |
| --- | --- | --- |
| Recruiter | Teach your process, confirm rules, and personally sign in or send messages. | No |
| AI assistant | Guide you through setup, read CVs, compare them with the hiring criteria, and save what you confirm. | No |

## 🔄 How it works

```text
Open the agent-headhunter folder
  -> say "hello" to try it, or share a job description
  -> confirm what the assistant understood about the role
  -> see which CVs fit and what evidence is still missing
```

## 🚀 Setup

1. Put the `agent-headhunter` folder somewhere easy to find on Windows x64 or macOS, such as **Downloads**. If you received a ZIP, right-click it and choose **Extract All** on Windows, or double-click it on a Mac.
2. Open the **ChatGPT** app from Start on Windows or Applications on a Mac. Sign in and choose **Codex** from the menu. [Download ChatGPT](https://chatgpt.com/download/).
3. Choose **Add new project** or the folder picker. Select the `agent-headhunter` folder that contains `AGENTS.md`. Start a **Local / This computer** chat if prompted. You can also open the folder in Claude or another assistant and ask it to read `AGENTS.md`. [Open a local folder in Codex](https://learn.chatgpt.com/docs/projects#use-local-projects-for-folders-and-codebases).
4. For a real search, type **hello** or share the job description. If you are trying the project, [open a separate practice copy](#try-a-practice-search) before typing **hello**. The assistant checks your computer and walks you through any missing tools. If it still reports a tool as missing after you install it, reopen the app and say **Please check the tool I just installed.** [Google Chrome](https://www.google.com/chrome/) · [Node.js LTS](https://nodejs.org/en/download) · [agent-browser](https://agent-browser.dev/installation) · [Python](https://www.python.org/downloads/).

## 📋 How to use it

### Try a practice search

In the main project, ask the assistant **Create a new trial**. It runs `python -B -m shared.engine.trial new` and gives you the path. Open that folder as a **Local / This computer** project and type **hello**. The trial starts with fresh memory.

Follow the steps below in the practice copy. Save screenshots and temporary files in its folder as well. Git ignores all of `handoff/archive/chay-thu/`, so you can remove the folder after you finish reviewing it. If the assistant asks which recruiting sites you use, say **I’m using sample files today. We can connect my recruiting sites later.**

1. **Teach one practice rule.** When the assistant asks, say **For this trial, charge a fee only when the candidate starts work.** The assistant should read the rule back. If it gets it right, type **correct** and check that it says it saved the rule. If it gets it wrong, correct it and wait for it to read the rule back.
2. **Prepare three CVs and one job description (JD).** Say **Please create sample files named cv-a.txt, cv-b.txt, cv-c.txt, and trial-jd.txt, and give me the folder path. For the Warehouse Operations Manager JD, require shift scheduling, inventory control, and experience with a warehouse management system (WMS). Cold storage is a plus.** Include these three examples.

   - **CV A.** WMS implementation consultant at a warehouse software company, 2019–2025. Trained client staff on shift scheduling in the software. Configured the inventory control module.
   - **CV B.** Cold storage shift supervisor at a warehouse company, 2018–2025. Scheduled 40 warehouse workers, resolved inventory discrepancies weekly, and achieved 99.8% inventory accuracy. Used WMS daily.
   - **CV C.** Skills: shift scheduling, inventory control, WMS, cold storage.

   Open the folder the assistant gives you. Use File Explorer on Windows or Finder on a Mac to copy `cv-a.txt`, `cv-b.txt`, `cv-c.txt`, and `trial-jd.txt` into `memory/inbox/` inside the **practice copy**.
3. **Check the hiring criteria, then compare CVs.** Say **Read the three CVs and make a scorecard from the JD. The fictional company provides warehouse services to retailers. The role directly schedules shifts and owns inventory accuracy. Ask me about anything you need to clarify.** When the company context and scorecard look right, type **I confirm this scorecard.** Then say **Compare the three CVs using the confirmed scorecard.** You should see **B → A → C**. CV C should show **Not enough evidence** because it only lists skills.
4. **Try an unclear confirmation.** Say **Show me the Graduate choices for CV matching.** When the assistant shows the choices, type **ok, go ahead** into the chat. The assistant should ask again and keep the skill in **learning**. Choose **Teach more** to end this check.
5. **Make a practice share pack.** Say **Show me a preview of a pack named trial-pack with the fictional lesson “write down which experience matches the job before scoring”.** If it looks right, say **I approve this preview. Create the ZIP and give me the file path.** Open `memory/share/trial-pack.zip` to check for `manifest.json` and a Markdown note ending in `.md`. If you ask to open an email, the assistant opens a draft. You attach the file and send it yourself.

### When you have a real search

Share the JD in chat so the assistant can clarify the actual work with you. Teach it your fees, guarantee terms, sourcing preferences, and screening approach when they come up. [Standard recruiting workflow](HARNESS.md) · [Private memory](memory/README.md).

When you want to use a recruiting site, tell the assistant which one and sign in to Chrome yourself. The assistant reads the tab you select within its configured limit. You switch screens, save to a portal project, send messages or InMail, and send connection requests. You can also ask for an HTML or PowerPoint company brief, or preview an anonymized share pack.

## ❓ If something goes wrong

- **The assistant opened the wrong folder.** Check that the folder picker points to the folder containing `AGENTS.md`. Take a screenshot of the picker if you need help.
- **A tool is missing or a file is hard to read.** Ask the assistant to name the affected tool or file and explain the next step. Use the sample TXT files if a file format blocks the trial. If you need to report the issue, capture the tool name and error.
- **Chrome will not connect.** If you are trying this feature, open the right tab, sign in, and allow the connection if Chrome asks. Ask the assistant to read the tab title or contents. [Chrome connection guide](https://agent-browser.dev/cdp-mode#auto-connect).
- **The result differs from the guide.** Capture the last message you typed and the assistant’s reply, note the step number, and send it to the person who shared the repo or guide. Use **Win + Shift + S** on Windows or **Shift + Command + 4** on a Mac. Hide any real personal information first.

### Checks for maintainers

Run `python -B -m shared.tests.run -v` and `python -B -m shared.engine.build_arsenal --check` from the project folder. Use `python3` on a Mac if needed. All 43 offline checks ran on Windows. The first-session chat, live Chrome connection, and macOS run are pending.

