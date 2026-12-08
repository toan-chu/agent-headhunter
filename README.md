# 💬 agent-headhunter v0.1.0

**A recruiting assistant you work with and teach through chat.**\
Ask it to clarify a role, find candidates, review CVs, or prepare material for the hiring company.\
You review and approve its work. The recruiting practices you teach and confirm are saved in the project folder on your computer.

📄 [MIT license](LICENSE) · 🧪 **53 automated checks** · [Đọc tiếng Việt](README.vi.md)

## 🎯 Who does what

- **You** teach your approach, confirm hiring criteria, choose sources, and approve the results. You sign in and contact people yourself.
- **The assistant** clarifies the role, finds and organizes evidence, prepares drafts, and remembers the rules you confirm. You can ask in plain language.

## 🔄 How it works

~~~text
Download ChatGPT > Open the folder in Codex > Assistant reads the guide
         |
         v
First chat: "Before we start, please teach me how you recruit."
         |
         v
Teach > Assign work or paste a JD > run/ (a folder for this task)
                                     |
                                     v
                          Input > Draft + trace (activity log)
                                     |
                                     v
                          Approve? ----- Needs changes > Give feedback
                              |                        > Log + new draft
                              |                             |
                              |<----------------------------+
                          Approved
                              |
                              v
                        output/ (approved draft)
                              |
                              v
                    Review a lesson > You confirm > memory/
~~~

If you have already taught it, the assistant starts working and asks only when it reaches a step it still needs to learn. You can paste a JD during teaching. The assistant saves it, tells you what it still needs to learn, and picks up that same task when you say **start now** or finish teaching.

### 🔍 Where the assistant looks for candidates

~~~text
Confirmed JD and hiring criteria
   |
   v
CV folder on your computer
   | need more candidates
   v
Recruiting tool you've paid for or are authorized to use
   | no suitable tool
   v
DuckDuckGo > You approve the query > Assistant runs it

Each source > Record source and search angle > Merge duplicates > Review
~~~

The three angles are the hiring company’s **suppliers, customers, and competitors**. The assistant asks which organizations are off-limits before it looks.

## 🚀 Setup

1. **Get the ChatGPT desktop app.** Install and open it, sign in, and choose **Codex**. [Download ChatGPT](https://chatgpt.com/download/) · [ChatGPT desktop app](https://learn.chatgpt.com/docs/app).
2. **Download the project from GitHub.** On the agent-headhunter page, choose **Code → Download ZIP**. Open **Downloads**. On Windows, right-click the ZIP and choose **Extract All**. On Mac, double-click the ZIP. If Windows makes two folders with the same name, open the inner one until you see AGENTS.md directly inside. [Project on GitHub](https://github.com/toan-chu/agent-headhunter) · [How to download a ZIP](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives).
3. **Open the folder in a local project.** In Codex, add a project on your computer and select the folder you found. If the project already exists, use its menu and choose **Edit project → Add folder**. If it has several folders, use **Make primary** for agent-headhunter and start a new chat in that project. [Local project guide](https://learn.chatgpt.com/docs/projects#use-local-projects-for-folders-and-codebases).
4. **Say “Hi, help me teach you how I recruit.”** You can start chatting right away. If Codex asks to run a command when reading a file or saving a rule, read the request and allow it if it matches what you asked it to do.
5. **Point to your CV folder if you have one.** Use your existing folder, or create a cv-database folder next to the project when needed. Say “My CVs are in this folder” and give its location. The assistant reads files where they are and will tell you if the app needs access to that folder.

~~~text
Downloads
  agent-headhunter-main
    agent-headhunter-main   <-- choose the folder with AGENTS.md
      AGENTS.md
  cv-database              <-- optional CV folder, outside the project
~~~

🔧 **Tools you may need later.** The assistant may ask for Python to read files, save what you teach, and create documents. Chrome and agent-browser are for recruiting sites. Node.js provides npm if you install agent-browser using npm. The assistant checks each tool when needed and shows you what to click. [Python](https://www.python.org/downloads/) · [Chrome](https://www.google.com/chrome/) · [Node.js](https://nodejs.org/en/download) · [agent-browser](https://agent-browser.dev/installation).

## 📋 How to use it

### 🧰 What the assistant can help with

✅ Ready to use · 🧪 Needs your teaching or a check on your source · 🔜 Planned

| Stage | Task | Status | What to say |
| --- | --- | --- | --- |
| Intake | Read and clarify a JD (job description) | ✅ | “Read this JD and ask me about anything unclear.” |
| Intake | Research the hiring company | 🧪 | “Find what the company sells, who buys it, and what this role does. Include sources.” |
| Intake | Confirm the scorecard (the hiring criteria used to review CVs) | ✅ | “Show me the must-haves and nice-to-haves so I can confirm them.” |
| Sourcing | Map the market from three angles | 🧪 | “Show me suppliers, customers and competitors. Ask me which companies to avoid.” |
| Sourcing | Search your local CV folder | ✅ | “Look through my CV folder and rank candidates against the confirmed criteria.” |
| Sourcing | Find and filter candidates on your recruiting site | 🧪 | “I use this site. Ask me to approve each step of the first search.” |
| Sourcing | Use Boolean search (keywords with conditions) on DuckDuckGo | 🧪 | “Draft searches using the criteria and three angles. Show me the queries before running them.” |
| Sourcing | Read multiple CVs and merge duplicates | ✅ | “Read these CVs, merge duplicates, and flag files you could not read.” |
| Screening | Score using evidence and show what is unclear | ✅ | “Who has done the work directly? What should I still ask?” |
| Screening | Prepare an anonymized profile for the hiring company | ✅ | “Draft an anonymized profile from this CV for me to review.” |
| Outreach | Draft an outreach or follow-up message | ✅ | “Write a short intro and a message to follow up later.” |
| Outreach | Schedule automatic follow-up reminders | 🔜 | “When reminders are available, remind me to follow up in three days.” |
| Interviews | Draft interview and reference-check questions | 🧪 | “Prepare questions about direct experience and a short reference-check guide.” |
| Tracking | Track hiring stages and who has the right to submit a candidate | ✅ | “Record the interview stage and check who introduced this candidate.” |
| Tracking | Prepare a weekly update for the hiring company | ✅ | “Summarize this week’s recorded progress for my review.” |
| Closing | Schedule reminders for offer, start date and guarantee | 🔜 | “When reminders are available, remind me before the start date and the guarantee deadline.” |
| Documents | Create a company research deck (slides) from sourced facts | ✅ | “Make slides from these verified findings and cite each source.” |
| Learning | Review lessons after a search | ✅ | “Review the log, suggest a lesson, and ask before saving it.” |
| Learning | Share and import community materials | ✅ | “Show me the anonymized pack before I share it, or import this pack.” |

### 💬 Teach, correct and approve

- **Teach.** Describe how you clarify a role, choose candidates, screen and apply rules. The assistant asks one or two questions at a time. Say **correct** when it reads back the rule accurately, then say whether it applies to every client or just this search.
- **Correct.** You can say “Move stock control ahead of scheduling, because inventory errors are the main problem.” The assistant logs your feedback, revises and presents a new draft.
- **Approve.** When the hiring criteria are right, say “I confirm this scorecard.” When the assistant asks you to approve a result, say **approve** to get the finished files. Say **needs changes, please revise…** to go through another round. At the end, the assistant reads back a lesson so you can decide whether to save it.
- **Graduate.** After reviewing the steps you taught for a task, say **Graduate** if you want the assistant to do those steps on its own next time. Choose **Teach more** if you want to keep approving each step.

### 📂 Your folders

| Name | What it holds |
| --- | --- |
| [memory/](memory/README.md) | Your private recruiting knowledge, rules, confirmed scorecards and merged candidate records. |
| [run/](run/README.md) | A folder for each task, with input/, drafts in draft/, trace.md for the activity log, and output/ once approved. |
| Your CV folder | A folder you choose outside this project. The assistant reads files there and keeps the originals in place. |

Git (the tool that publishes project changes to GitHub) ignores working data in memory/ and run/. Your CV folder sits outside the project. Say **“Open the folder for the last task”** to find the input, draft, log and approved files.

### 🛡️ What you handle yourself

You sign in or verify your account, send messages and InMail, send connection requests, pay, change account settings and decide whether to share material. The assistant keeps your private recruiting data out of what goes to GitHub.

On recruiting sites, the assistant spaces out actions to avoid sending requests in bursts, works during the hours you set, and stops if the site asks for verification. Defaults are 8 a.m.–8 p.m., up to 20 actions per hour and 60 profiles per day on each site. DuckDuckGo has a separate limit of 30 queries per hour. A site may still restrict your account. Check the site’s terms and decide whether to use automation there.

## ❓ If something goes wrong

- **The assistant does not recognize the project.** Find the folder containing AGENTS.md. Start a new chat in that local project and say “Read the project guide and ask me how I recruit.”
- **It cannot see the JD or CV.** Say “Show me where I can select this file.” You can also paste the JD directly into chat.
- **A file reader is missing.** Say “What do I need for this file? Show me where to click.” Reopen the app after installing it and ask the assistant to try again.
- **Chrome cannot connect or the site asks for verification.** Open the correct tab and sign in or verify it yourself. Then say “I’ve verified it, start a new sourcing task.” [Chrome connection guide](https://agent-browser.dev/cdp-mode).
- **You do not see the result.** Say “Show me the draft waiting for approval.” Once you’ve approved it, ask for the output/ folder.
- **You want to see how it worked.** Say “Show me the log and the rules you’re using.” [Detailed recruiting workflow](HARNESS.md).

