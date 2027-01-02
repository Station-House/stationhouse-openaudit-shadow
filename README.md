# Stationhouse's OpenAudit shadow repo

This is where [Stationhouse](https://stationhouse.ai) contributors work on [OpenAudit](https://openaudit.com) in public. You can see what people are building, help with it, get your own work reviewed and ask for compute. When something is finished, its author sends it to [OpenAudit's repository](https://github.com/decoderesearch/openaudit).

Stationhouse runs this repo. It isn't the official OpenAudit repository, and work here hasn't been accepted by OpenAudit.

## How contributions work

```mermaid
flowchart TD
    A[Start with the guide] --> B[Build on your own branch]
    B -->|Want help?| C[Post it to the Stationhouse task board]
    C -->|Others join in| B
    B -->|Not finished yet?| W[Put it in work-in-progress, on workshop]
    W -->|Others add to it| B
    B -->|Ready for a review, or needs compute| D[Open a pull request to main here]
    D -->|Wants an automatic run?| R[Ask with a second, small pull request to workshop]
    R -->|Results| B
    D -->|Add fixes and results| B
    D -->|Finished| E[Send the same branch to OpenAudit]
```

### Working solo

1. **Start with the guide.** Give your coding agent this prompt. It helps you find an idea, check it and build it.

   ```text
   I want to contribute to OpenAudit with Stationhouse.
   Read https://raw.githubusercontent.com/Station-House/stationhouse-openaudit-shadow/workshop/agents.md and follow it.
   ```

   The [guide](agents.md) is [OpenAudit's own](https://openaudit.com/contribute/agents.md), with steps added for Stationhouse: getting help, compute and reviews.

2. **Connect your agent to Stationhouse**, so it can get you help later. Your agent asks you about this at the start. Say yes, and it adds the Stationhouse server for you. Then, in Claude Code:

   1. Type `/reload-plugins` and press Enter. This loads the new server.
   2. Type `/mcp` and press Enter. Choose **stationhouse** in the list, then choose to sign in.
   3. Your browser opens. Sign in to Stationhouse and allow the connection. Then go back to Claude Code and write "done".

   In Codex, or another agent, follow the steps your agent gives you. To add the server yourself, run one of these in a terminal:

   ```bash
   # Claude Code (then do the three steps above)
   claude mcp add --transport http --scope user stationhouse https://stationhouse.ai/mcp

   # Codex
   codex mcp add stationhouse --url https://stationhouse.ai/mcp
   ```

3. **Hit a snag, or want company?** Tell your agent "post this to Stationhouse". It writes up what you're building, what you've tried and what help you want. You approve the text, and it goes on the public task board, where anyone can pick it up. Your work so far goes in the [workshop folder](#the-workshop-folder), so people can see it.

4. **Not finished yet? Put it in [`work-in-progress/`](#the-workshop-folder)**, with a pull request to `workshop`, not to `main`. This is optional when you work alone.

5. **Open a pull request to `main` here** when the work is finished and you want a review, or when you need compute. [An automatic run](#want-us-to-run-your-experiment) is asked for with a second, small one to `workshop`.

6. **Send it to OpenAudit** when it's ready.

You can do the whole thing alone. Posting to the task board is there if you want it.

### Working together

1. Post your idea as a task, and list the pieces you want help with.
2. Your work so far gets a folder in [`work-in-progress/`](work-in-progress/). Other people add their pieces to it, and their pull requests merge by themselves.
3. The person who posted the task copies the finished folder to a branch for OpenAudit.
4. That branch goes to OpenAudit as one pull request, with every author named.

Want to join something? First [join the OpenAudit project](https://stationhouse.ai/openaudit) on Stationhouse. Then you can join any task that isn't completed, also when other people are on it already. Look at the [task board](https://stationhouse.ai/openaudit/tasks) or the workshop folder below, or give your coding agent this prompt:

```text
I want to join OpenAudit research that other people are working on, with Stationhouse.
Read https://raw.githubusercontent.com/Station-House/stationhouse-openaudit-shadow/workshop/agents.md for the rules and the setup.
Then find the open tasks of the project "openaudit" on Stationhouse, show me the ones that fit me, and help me join one.
```

## The workshop folder

[`work-in-progress/`](work-in-progress/) is the public record of what people are working on. Each task gets a short page with the idea, who's on it, how far along it is and what help they want.

A job copies the pages from the public task board a few times a day. So what you write in a task's title and description also appears here with your public name, and the history keeps it. The same goes for your public name when you take a task that somebody else wrote.

Work that isn't finished has a folder of its own beside those pages, for example `work-in-progress/my-evaluation/`.

**To add or change work there,** open a pull request to the branch `workshop`, or ask your agent to. It merges by itself in about a minute, without a review, if it:

- only adds or changes files in one folder of `work-in-progress/`, and deletes none
- has at most 100 files, none over 1 MB and 5 MB in all
- has no keys, Inspect logs, hidden files, or files that give instructions to coding agents, such as `AGENTS.md`
- comes from your fork, and isn't a draft

If it doesn't merge, a comment says why. Nobody has checked what's in these folders: read code before you run it. Requests for compute don't go here; [they have their own way](#ask-for-compute).

## Get a review

This is for finished work, with results. Work that isn't finished goes in [`work-in-progress/`](#the-workshop-folder), also when you want opinions on it.

1. Fork [OpenAudit](https://github.com/decoderesearch/openaudit), or use the fork you already have, and start your branch from `main`.
2. Open a pull request from that branch to `main` in this repo. **Check where it goes:** your fork comes from OpenAudit, so GitHub suggests OpenAudit's repository. Use this address, with your name, your fork's name and your branch in it:

   ```text
   https://github.com/Station-House/stationhouse-openaudit-shadow/compare/main...YOU:openaudit:YOUR-BRANCH
   ```

   Or, in a terminal:

   ```bash
   gh pr create --repo Station-House/stationhouse-openaudit-shadow --base main --head YOU:YOUR-BRANCH
   ```

   If one went to OpenAudit by mistake, close it there.
3. Say what you want people to check, and name your task if you have one, for example "task #12".
4. Move the task to In review, on its page or with `stationhouse move 12 review --project openaudit`.

Members review in their own time. We can't promise a review, or a date for one. Reviewing somebody else's work is a good way to spend the wait.

We don't merge these pull requests to `main`. They're where your work gets reviewed before you send it to OpenAudit.

## Want us to run your experiment?

Take your design through the **Experimentation Wizard** first. It asks you questions in three rounds: the claim and controls, the data and noise, and the metric and readout. You answer them, and your agent helps you improve the design between rounds. The [guide](agents.md) walks your agent through it.

**Automatic runs are open.** A request whose design has been through the wizard is reviewed together with its code, and if it passes, it runs on our hardware without a person starting it. [`stationhouse-requests/`](stationhouse-requests/) says how to ask for one.

**Give each experiment a subtask of its own.** A task can have one new request every three days, so two people who use the same task would hold each other up. Join the task, add a subtask on its page, and name the subtask's number in your pull request.

Automatic runs take model evaluations made with Inspect, and lie detectors for OpenAudit's Varied Deception harness, on two small models at first. These can't run yet:

- Evaluations that start their own Docker containers
- Sparse autoencoders, and methods for any other harness than Varied Deception
- Lie detectors that call a model over an API
- Tasks of the Inspect Evals package that need Docker or load something from outside Hugging Face, or that are from another release than `inspect-evals==0.22.0`, the one that OpenAudit uses

You can still send all of these to OpenAudit directly.

For a run that automatic runs can't take, a person at Stationhouse decides, and you ask as described below.

## Ask for compute

Do a small test run first. Then fill in the compute part of your pull request: the exact command, the hardware or API model, and a cost estimate. If we approve it, we run it and post the results on the pull request for you to add to your branch.

## Send it to OpenAudit

1. **Join the [OpenAudit project](https://stationhouse.ai/openaudit) on Stationhouse before you open the pull request there.** Every author does this, on the project's page or with `stationhouse join openaudit`.
2. Update your branch from OpenAudit's `main`, and run `node submissions/check.mjs`.
3. Check that the branch holds only your submission's files.
4. Open one pull request from the same branch to `decoderesearch/openaudit`, and name every author.
5. Close the pull request here, with a link to the new one.

You submit it yourself, under your own name, and you don't need special access to either repo. OpenAudit decides what it accepts.

## Keep these out

Everything here is public, and the history keeps what you delete. Don't post:

- Held-out evaluation items
- OpenAudit's samples, transcripts or logs, or the logs of your own runs: they hold evaluation items too
- API keys, or other people's personal data

Don't use OpenAudit's evaluation content to train, fine-tune or distill AI models, and don't put it in a training dataset. That is one of [OpenAudit's terms](https://openaudit.com/terms#ai-training).

## License

Contributions are under the [Apache License 2.0](LICENSE). You keep the credit for your work.
