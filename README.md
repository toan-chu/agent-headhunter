# 💬 agent-headhunter v0.1.0

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](https://www.python.org/downloads/)
![Windows x64 and macOS](https://img.shields.io/badge/platform-Windows%20x64%20%7C%20macOS-555555)

> **A recruiting assistant you work with and teach through chat.**
> Bring a job description or CVs, review the assistant’s understanding, and teach it the rules you want it to remember.

[Đọc tiếng Việt](README.vi.md) · [Start chatting](#start-chatting) · [Teach the assistant](#teach-the-assistant)

## 🎯 Who does what

| Role | Job | Need to code? |
| --- | --- | --- |
| Recruiter | Explain what you need, confirm your rules, and personally sign in and send messages. | No |
| AI assistant | Clarify the role, review CVs against confirmed criteria, and remember the approach you approve. | No |

## 🔄 How it works

```text
Open the agent-headhunter folder
  -> say "hello" or share a job description
  -> confirm what the company does and what the role needs
  -> review the evidence in the CVs
  -> teach the assistant what to remember for the next search
```

## 🚀 Setup

1. Download or clone the `agent-headhunter` folder to your computer. Extract the ZIP if you downloaded one.
2. Open **ChatGPT**, sign in, and choose **Codex**. Add the project folder that contains `AGENTS.md` and choose **Local / This computer** if prompted. For Claude or another local assistant, open the same folder and ask it to read `AGENTS.md`. [Download ChatGPT](https://chatgpt.com/download/) · [Open a local folder in Codex](https://learn.chatgpt.com/docs/projects#use-local-projects-for-folders-and-codebases).
3. Type **hello**, or share the job description if you already have one. The assistant will check which tools it needs and guide you through setup. [Python](https://www.python.org/downloads/) · [Google Chrome](https://www.google.com/chrome/) · [Node.js](https://nodejs.org/en/download) · [agent-browser](https://agent-browser.dev/installation).

## 📋 How to use it

### Start chatting

You can tell the assistant what you want in plain language. Paste your job description (JD) in chat or place the JD and CVs in `memory/inbox/` and tell the assistant which files to read.

- **Clarify a role.** “Read this JD. Find out what the company does and what the person will actually be responsible for. Show me the hiring criteria and ask about anything unclear.”
- **Confirm the criteria.** When the company context and criteria are right, say “I confirm this scorecard.”
- **Review candidates.** “Compare these CVs with the confirmed criteria. For each person, show me what they did directly and what I still need to ask.”
- **Find candidates or draft a message.** “Map the client’s suppliers, customers, and competitors. Check which companies are off-limits before proposing where to look.” You can also ask for an outreach draft and send it yourself.

When using a recruiting site, name the site and open the right tab in Chrome. You sign in, select the right screen, and handle sends or connection requests. [Standard recruiting workflow](HARNESS.md).

### Teach the assistant

1. **Teach a rule in your own words.** Explain how you handle fees, guarantees, companies that are off-limits, screening, or what can be shared. You can say “Read this rule back and ask me to confirm it before you save it.”
2. **Correct or confirm what it understood.** Fix any wording that changes the meaning. When it reads the rule back correctly, say **correct**. Ask it to save a lesson from a completed search and say when that lesson applies.
3. **Review what it remembers.** Ask “What rules are you using for this search?” or “Read back this rule and update it as follows.” When the assistant asks whether a skill has learned enough, choose **Graduate** or **Teach more**.

The assistant stores what you confirm in `memory/` inside the project folder you open. Git excludes your private recruiting files. [Private memory](memory/README.md).

## ❓ If something goes wrong

- **The assistant cannot find a file.** Check that you opened the folder containing `AGENTS.md`. Tell it the filename or drop the file into `memory/inbox/`.
- **A tool is missing.** Ask “What do I need to install, and where can I download it?” After you finish, reopen the assistant in the same folder and ask it to check again.
- **Chrome does not connect.** Open the correct tab, sign in, and approve the connection if Chrome asks. [Chrome connection guide](https://agent-browser.dev/cdp-mode#auto-connect).

