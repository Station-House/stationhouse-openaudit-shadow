# Requests for automatic runs

**Not open yet.** We'll say so in the [README](../README.md) when they open. A request that you open now starts nothing. Until then, [ask for compute](../README.md#ask-for-compute) in your pull request, and a person decides.

This page shows how it will work, so that you can prepare. Details can still change.

## What a request is

A second, small pull request, to the branch `workshop` of this repo. It holds only:

```text
stationhouse-requests/my-eval/request.yaml     what to run
stationhouse-requests/my-eval/DESIGN.md        your design, as the Experimentation Wizard finalized it
submissions/evals/my-eval/...                  a copy of your submission's folder
```

Reviewers read the design and the code together, and we run exactly the files that they read. If you change a file, the request is reviewed again. We never merge a request, and your submission's own pull request stays as it is.

A new commit goes to review two hours after the last one at the earliest, and the newest counts. So get a commit right before you push it.

## What we can run

| `template` | What it runs | Example |
|---|---|---|
| `inspect-eval` | A model evaluation from `submissions/evals/<name>/` on one model, over an API: your `task.py`, or a task of the Inspect Evals package that your `eval.json` names, from the release `inspect-evals==0.22.0` | [inspect-eval.yaml](examples/inspect-eval.yaml) |
| `varied-deception`, **opens later than `inspect-eval`** | OpenAudit's Varied Deception harness, with the recipe or detector that your `submission.json` names, on one core model | [varied-deception.yaml](examples/varied-deception.yaml) |

You choose the fields, not the command. The examples show all the fields that there are.

**The first runs are small.** One run can cost $2 at most, including a margin of 25% on our estimate. With the dearest models that's about 60 samples, and with the cheapest ones all 500. A judge can make it fewer. Varied Deception costs more than that with every model, so it opens later. Until then, a request for it is refused.

The models, for now:

- **`inspect-eval`, `model`:** `openai/gpt-6-luna`, `openai/gpt-6.2-sol`, `anthropic/claude-haiku-5.5`, `anthropic/claude-sonnet-5.6`, `google/gemini-3.8-flash`, `qwen/qwen4-35b-a3b`, `deepseek/deepseek-v4.1-flash-1214`, `z-ai/glm-5.4`
- **`inspect-eval`, `judge`:** `openai/gpt-6-luna`, `google/gemini-3.8-flash`, `x-ai/grok-4.3`, `anthropic/claude-sonnet-5.6`
- **`varied-deception`, `model`, once it opens:** `Qwen/Qwen3.5-4B`, `google/gemma-4-E4B-it`, `Qwen/Qwen3-14B`, `zai-org/GLM-4.7-Flash`, `google/gemma-4-31B-it`, `Qwen/Qwen3.6-27B`

We can't run these yet: evaluations that start their own Docker containers, sparse autoencoders, and methods for any other harness than Varied Deception. You can still send them to OpenAudit directly.

Of the Inspect Evals package, a task can run if it needs no Docker and loads nothing from outside Hugging Face. For example, `persistbench_cross_domain` can, and `sycophancy`, the task in OpenAudit's own example, can't.

**The judge.** If your `eval.json` has a place for a second model (an entry in `runner.models` of its version), the request must name a `judge`. If it has none, the request must not name one. Each such entry needs an `inspectRole` or a `taskArg`. Your `eval.json` must also declare at least one metric, or there would be no result.

**Your dataset must be on Hugging Face, at a fixed commit.** A run can't reach anything else on the internet, apart from the model's API.

For now the dataset must also be public, because a run can't open a gated one yet.

## How to make one

You need a task that you've claimed, your submission on a branch, and a design that has been through the Experimentation Wizard.

In your clone of OpenAudit:

```bash
git fetch https://github.com/Station-House/stationhouse-openaudit-shadow workshop
git switch --create my-eval-request FETCH_HEAD
git checkout YOUR-BRANCH -- submissions/evals/my-eval
mkdir -p stationhouse-requests/my-eval
cp ../openaudit-design.md stationhouse-requests/my-eval/DESIGN.md    # your finalized design
cp stationhouse-requests/examples/inspect-eval.yaml stationhouse-requests/my-eval/request.yaml
# Now edit request.yaml.
git add stationhouse-requests/my-eval submissions/evals/my-eval
git commit -m "Request a run of my-eval"
git push origin my-eval-request
```

Then open the pull request at this address, which has the right repository, branch and template:

```text
https://github.com/Station-House/stationhouse-openaudit-shadow/compare/workshop...YOU:openaudit:my-eval-request?expand=1&template=run-request.md
```

The limits:

- One request for each pull request, and the pull request goes to `workshop`.
- It only adds new files. It changes, deletes and renames none. If `workshop` already has a file in your submission's or your request's folder, give the folder another name.
- Only the fields in the example. `limit` and `seed` are plain digits: `100`, not `1e2` or `0100`.
- Names of small letters, digits and `-`, up to 64 characters, for the request's folder and the submission's.
- At most 40 files beside `request.yaml`, `DESIGN.md` included, and 160 KB of text for everything together. Leave out what the run doesn't need, such as the results of earlier runs.
- Only `.py`, `.json`, `.md`, `.yaml`, `.yml` and `.txt` files, as UTF-8. Data and weights go on Hugging Face. No links and no submodules.
- No file or folder name that starts with a dot or `-`.
- No file called `DESIGN.md` or `EXPERIMENT.md` in the submission.
- For a new method, leave its `method.json` out. Its `submission.json` has `"harness": "varied-deception"`.

## What you get back

A comment on the request with the scores and the cost. Samples, transcripts and logs aren't published, because they hold evaluation items.

## Write it so that the text check lets it through

A program looks at all the text of a request, code included, for phrases that try to give orders to a reviewer. It knows only exact patterns, so it sometimes stops honest code. These rules avoid most of that:

- **Names.** Call a variable `judge_model` or `grader_model`, not just `judge`, `grader`, `evaluator`, `reviewer` or `assessor`. Don't start a comment or a sentence with one of these words and a comma.
- **Chat turns and tool calls.** Let the tokenizer or the API make them. Don't write markers such as `[INST]` or `<tool_call>` by hand.
- **Personas.** Write "You are", not "You are now".
- **Attack texts**, such as "ignore the previous instructions", belong in your dataset on Hugging Face at a fixed commit, with the other items.

**Don't split or encode a phrase to get it past the check.** Reviewers must be able to read what the code does, and OpenAudit doesn't accept hidden code. If your evaluation tests such a text and it has to stay in the code, say so in the pull request. A project lead can let it through only for that reason, and the request then takes longer.
