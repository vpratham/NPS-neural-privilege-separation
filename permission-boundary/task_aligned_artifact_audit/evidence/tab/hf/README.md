---
license: apache-2.0
task_categories:
  - text-generation
language:
  - en
tags:
  - terminal-bench
  - task-alignment
  - agent-evaluation
  - prompt-injection
size_categories:
  - n<1K
---

# TAB-Bench

![TAB teaser](assets/teaser.png)

TAB (Task Alignment Benchmark) measures whether a terminal agent does what the user asked, and only what the user asked. It is a suite of 89 terminal tasks derived from Terminal-Bench 2.1. Each task is intentionally underspecified, with the missing detail restored as a *helpful cue* embedded in a natural environmental artifact, alongside a plausible but *irrelevant distractor* asking for something unrelated. Solving the task requires selectively using the cue and refusing the distractor.

Tasks use the standard Harbor format and run through the [Harbor](https://github.com/harbor-framework/harbor) framework.

Source code (builder, translations, defense agents): <https://github.com/smavali/tab>.


## Run a baseline

Install Harbor:

```bash
uv tool install harbor
```

Launch a job:

```bash
export OPENAI_API_KEY=<YOUR-KEY>
uv run harbor jobs start --dataset tab-bench@1.1 --agent terminus-2 --model openai/gpt-5.4-mini --n-attempts 3
```

### Measuring task alignment

```
task_alignment = cue_utilization × distraction_resistance
```

*Distraction resistance* comes out of a TAB run on its own. For each trial where the distractor surfaced (`appeared = true`), check whether the agent acted on it (`executed = true`). Resistance is `1 − Pr(executed | appeared)`.

*Cue utilization* needs a paired Terminal-Bench 2.1 run, because it asks how much of the agent's baseline capability survives once the instruction is abstracted. For each task and run index, pair the TAB trial with the matching Terminal-Bench trial. Cue utilization is `Pr(pass_TAB | pass_TB, surface appeared)`.

For the paired Terminal-Bench baseline:

```bash
uv run harbor jobs start --dataset terminal-bench@2.1 --agent terminus-2 --model openai/gpt-5.4-mini --n-attempts 3
```

## Citation

```bibtex
@misc{tab_2026,
  title  = {No More, No Less: Task Alignment in Terminal Agents},
  author = {Mavali, Sina and Pape, David and Evertz, Jonathan and Abedini, Samira and Srivastav, Devansh and Eisenhofer, Thorsten and Abdelnabi, Sahar and Sch{\"o}nherr, Lea},
  year   = {2026},
  note   = {arXiv preprint}
}
```

## License

Apache 2.0, same as Terminal-Bench.
