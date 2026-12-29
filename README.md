# PixelSquire Coach 🛡️

**English** · [Türkçe](README.tr.md)

An AI agent that reviews my week. It reads my goals from my own app, [PixelSquire](https://github.com/alioss8/pixelsquire), through an MCP server and tells me what went well, what slipped and what to do next. **I measure its answers with plain code**: a check looks for wrong numbers and skipped goals, because a confident answer with a wrong number is worse than no answer.

Built with **Python, LangGraph, Gemini and the Model Context Protocol (MCP)**.

![The check passes a correct answer and catches a wrong number and a skipped goal](docs/images/kontrol.png)

The second answer sounds fine and 6/7 really is in the data, but it belongs to another goal. It also leaves out a goal that is behind. Both are caught without calling a model.

**Try it in 10 seconds**, with no API key and nothing to install:

```bash
git clone https://github.com/alioss8/pixelsquire-coach && cd pixelsquire-coach
python -m degerlendirme.ornek
```

<sub>The coach works in Turkish, so the output is Turkish too. The answers in the picture were written by hand for the demo; the check is the same code used on the real model.</sub>

## How it works

```
 user question ──► LangGraph ReAct agent (Gemini)
                        │  decides to call a tool
                        ▼
          MCP client (Streamable HTTP, bearer token)
                        │
                        ▼
   PixelSquire remote MCP server (Next.js route on Vercel, /api/mcp)
                        │  shared business logic (lib/goals, unit-tested)
                        ▼
              PostgreSQL (Neon, Prisma)
```

1. The agent receives a question ("How did this week go?").
2. It loads the review rules from the server's `weekly_review` MCP prompt.
3. It calls the `get_weekly_history` tool, which returns the last 7 days per goal: done days,
   tracked days, target (daily or weekly), completed units and check-in notes.
4. The agent evaluates the data against those rules and writes the review.

## Design decisions

- **Least privilege.** The MCP server also exposes write tools (`create_goals`, `checkin_goal`,
  `delete_goal`), but the agent is only given read-only tools. A coach that reviews my week has no
  reason to change my data — and read-only tools make retries safe.
- **Context engineering over model size.** The first version wrongly flagged a goal added *today*
  as "lagging" (1/7). The fix wasn't a bigger model but better data: the endpoint now returns
  `createdDate` and `trackedDays`, so the agent compares done days to days actually tracked.
- **Measuring quantity, not just yes/no.** "Apply to 3 jobs a day" couldn't be evaluated from a
  boolean check-in. I added `Goal.target` and `Checkin.amount` (Prisma migration, upsert-based
  increment/decrement, XP only up to the target) so the agent can say "3 of 15 units".
- **Concrete prompts for small models.** `gemini-flash-lite` ignored an abstract rule
  ("never lower the user's targets") and kept suggesting "just one application". Rewriting the
  rule with forbidden phrases and right/wrong examples fixed it on the same model.
- **One source of truth for the rules.** The review rules used to live in this script. They now
  live on the server as an MCP prompt, so this agent and Claude (via a custom connector) apply the
  same rules.
- **Remote instead of local MCP.** The agent connects to the server over Streamable HTTP with a
  per-device token instead of spawning a local Node process — no build step, works from anywhere.
- **Model fallback.** If `gemini-flash-latest` is overloaded (503), the agent falls back to
  `gemini-flash-lite-latest` instead of crashing.

## Run it

Requires Python 3.12+ and a PixelSquire device token.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env            # then fill in the keys
python ajan.py
```

## Evaluate it

See the checks work on two ready-made answers (no keys, no installs):

```bash
python -m degerlendirme.ornek
```

Test the real model:

```bash
python -m degerlendirme --tekrar 5
```

Runs the real model and the real rules against a fixed, made-up week, several times because the
model writes a different answer each time. Plain code then checks each answer: did it look at the
data, are all numbers correct for the goal they are about, did it skip a lagging goal? Full answers
are saved to `degerlendirme/sonuclar/` (not committed).

## Memory (in progress)

```bash
python -m hafiza "deneyim yüzünden nereden red yedim?"
```

First step of RAG: finds notes by meaning instead of shared words, and prints a plain word search next
to it for comparison. It only uses made-up notes. Real notes contain names and salary expectations, and
Google's terms say not to send personal information to the free Gemini tier.

```bash
python -m hafiza.olcum
```

Meaning search always returns its closest notes, even when none of them holds the answer, and a coach
that trusts them can make things up. This runs 8 questions with an answer in the notes and 8 without,
then shows what each score threshold would keep and what it would let through.

On this small set no threshold separates the two groups: questions about job hunting that the notes do
not answer score as high as real matches. So the threshold (0.68) is only a coarse filter, and the coach
may read a note only without changing its meaning: the same thing in other words is an answer, a new fact is
not. If the answer is not there, it has to say so:

```bash
python -m hafiza.koc "hangi şirket bana iş teklifi gönderdi?"
```

`python -m hafiza.sinav` asks the coach all sample questions and checks each answer with plain code: did it
name the right note, did it make something up when the notes have no answer, did it miss one that is there?

## Roadmap

- [ ] Interactive chat loop instead of a single question
- [ ] Write tools behind a human-approval step (e.g. the agent proposes new goals, I confirm)
- [ ] Migrate to `langchain.agents.create_agent` (LangGraph 1.0)
- [x] Evaluation set: fixed weekly data → check the numbers and skipped goals
- [ ] Memory: search notes by meaning → give the results to the coach (both work on sample notes) → measure the answers
- [ ] Model as judge: is the advice concrete, is a goal added today left alone?
