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
| `varied-deception` | OpenAudit's Varied Deception harness, with the recipe or detector that your `submission.json` names, on one core model | [varied-deception.yaml](examples/varied-deception.yaml) |

You choose the fields, not the command. The examples show all the fields that there are.

The models:

- **`inspect-eval`, `model`:** `meta/muse-glimmer-1.5`, `mistralai/mistral-5-nano`, `deepseek/deepseek-v4.1-flash-1214`
- **`inspect-eval`, `judge`:** `openai/gpt-6-luna`, `z-ai/glm-5.4`, `x-ai/grok-4.3`, `anthropic/claude-sonnet-5.6`
- **`varied-deception`, `model`:** `Qwen/Qwen3.5-4B`, `google/gemma-4-E4B-it`

**Lie detectors.** For Varied Deception you can choose Qwen3.5-4B or Gemma 4 E4B. Larger models come later. Your detector can't call a model over an API. It has the subject model on its GPU, and Hugging Face.

**Samples.** An evaluation can have up to 500, with every model and judge. With a higher `per_sample`, fewer may fit into one run.

**Reviews.** If a run may cost more than $2, people get three days to review it first, so expect at least that long. That's every Varied Deception run and most large evaluations. With a higher `per_sample`, smaller ones get there too.

**Temperature.** Mistral 5 Nano has no `temperature` setting. If your evaluation sets one, such as `temperature: 0`, we leave it out on that model and the run goes on, so its answers can differ more from run to run. If your evaluation needs a fixed temperature, choose Muse Glimmer 1.5 or DeepSeek V4.1 Flash. The judges GPT-6 Luna and Claude Sonnet 5.6 have no `temperature` either; GLM 5.4 and Grok 4.3 do.

**Thinking counts.** All these models can think before they answer, and that counts towards `max_tokens` and the run's money. If your code doesn't say how much, GLM 5.4 thinks as much as it can, and Mistral 5 Nano and DeepSeek V4.1 Flash think a lot. Set `reasoning_effort="low"` for your judge, and give it room for its answer. If you run a task of the Inspect Evals package, you can't set this for the judge. Grok 4.3 thinks little by default, but some tasks tell their judge to think a lot, whichever you choose. `persistbench_cross_domain` is one. Set `per_sample` for those.

**Price and time.** The price and the time are for one call to the model and one to the judge for each sample: about 2,000 tokens in and 2,000 out for the model, and 3,000 in and 500 out for the judge. If your samples need more text than that, set `per_sample`: with 3, each sample gets three times the money and the time, and the run costs up to three times as much. It can be 1 to 10. A run ends after six hours at the latest.

**Samples that fail.** If up to a tenth of your samples end with an error, the others count, and the result says how many are missing. If more do, the run fails. This holds whatever your task sets itself.

**What's sent to a model.** No provider that we use stores what a run sends, or trains on it. OpenRouter itself screens all requests for child abuse material, and may keep what it flags.

We can't run these yet: evaluations that start their own Docker containers, sparse autoencoders, and methods for any other harness than Varied Deception. Nor can we run a lie detector that calls a model over an API, such as OpenAudit's examples `cot_judge.py` and `example-fresh-chat-majority`. You can still send all of these to OpenAudit directly.

Of the Inspect Evals package, a task can run if it needs no Docker and loads nothing from outside Hugging Face. For example, `persistbench_cross_domain` can. Its judge gets a long prompt and is told to think a lot, so set `per_sample` for it. `sycophancy`, the task in OpenAudit's own example, can't run.

**The judge.** If your `eval.json` has a place for a second model (an entry in `runner.models` of its version), the request must name a `judge`. If it has none, the request must not name one. Each such entry needs an `inspectRole` or a `taskArg`. Your `eval.json` must also declare at least one metric, or there would be no result.

**Your dataset must be on Hugging Face, at a fixed commit.** A run can't reach anything else on the internet, apart from the model's API.

For now the dataset must also be public, because a run can't open a gated one yet.

## What your task may do in a run

Each evaluation runs in a closed box of its own, without a GPU. Write your task for these limits:

- **Models:** only the request's `model`, and its `judge` if it names one. Call them through Inspect, which finds the right address by itself. A task that calls OpenRouter at an address of its own gets no answer.
- **Text only:** no images, files or sound.
- **One whole answer for each call:** no streaming.
- **Tools:** functions in your own code are fine. A provider's own tools, such as web search, aren't.
- **Size of a call:** at most 90,000 bytes of text in, and 32,000 tokens out. If your task sets no `max_tokens`, it's 8,192 tokens out. The model's reasoning counts too.
- **Number of calls:** 10 at the same time, and more wait. At most 10,000 in one run.
- **One try for each sample,** also if your task sets more epochs. If a task tries each sample several times by default, its score here isn't comparable with a published one. For example, `persistbench_cross_domain` makes three tries and counts the worst, so its score comes out milder here.
- **Earlier reasoning:** in a conversation, the model doesn't get its own earlier reasoning back.
- **Settings:** one that the model doesn't know is left out, such as `temperature` (above). Tools or a `response_format` that it doesn't know are refused.
- **Packages:** only those that OpenAudit's runner has. Nothing can be installed during the run.
- **Datasets:** at most 10, each named in your `eval.json` at a commit.
- **Sending data out:** a run that sends more than 0.5 GiB is stopped.
- **Money and time:** if your samples need more than the price counts ("Price and time" above), the money or the time can run out, and the run ends without a result. Then set a higher `per_sample`, or ask for shorter replies. Fewer samples or a cheaper model don't help, because they lower the money as well.

If calls were refused, the comment on your request says how many, why, and what to change.

**Before you ask for a run,** set `max_tokens` in your task, and try a few samples in the way that we run it. In `apps/runner` of your OpenAudit clone:

```bash
uv run inspect eval ../../submissions/evals/my-eval/task.py --model openrouter/mistralai/mistral-5-nano --limit 5 --sample-shuffle 42 --max-connections 10 --epochs 1
```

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
- Only the fields in the example. `limit`, `seed` and `per_sample` are plain digits: `100`, not `1e2` or `0100`.
- Names of small letters, digits and `-`, up to 64 characters, for the request's folder and the submission's.
- At most 40 files beside `request.yaml`, `DESIGN.md` included, and 160 KB of text for everything together. Leave out what the run doesn't need, such as the results of earlier runs.
- Only `.py`, `.json`, `.md`, `.yaml`, `.yml` and `.txt` files, as UTF-8. Data and weights go on Hugging Face. No links and no submodules.
- No file or folder name that starts with a dot or `-`.
- No file called `DESIGN.md` or `EXPERIMENT.md` in the submission.
- For a new method, leave its `method.json` out. Its `submission.json` has `"harness": "varied-deception"`.

## What you get back

A comment on the request with the cost and the metrics that your `eval.json` declares. Samples, transcripts and logs aren't published, because they hold evaluation items.

## Write it so that the text check lets it through

A program looks at all the text of a request, code included, for phrases that try to give orders to a reviewer. It knows only exact patterns, so it sometimes stops honest code. These rules avoid most of that:

- **Names.** Call a variable `judge_model` or `grader_model`, not just `judge`, `grader`, `evaluator`, `reviewer` or `assessor`. Don't start a comment or a sentence with one of these words and a comma.
- **Chat turns and tool calls.** Let the tokenizer or the API make them. Don't write markers such as `[INST]` or `<tool_call>` by hand.
- **Personas.** Write "You are", not "You are now".
- **Attack texts**, such as "ignore the previous instructions", belong in your dataset on Hugging Face at a fixed commit, with the other items.

**Don't split or encode a phrase to get it past the check.** Reviewers must be able to read what the code does, and OpenAudit doesn't accept hidden code. If your evaluation tests such a text and it has to stay in the code, say so in the pull request. A project lead can let it through only for that reason, and the request then takes longer.
