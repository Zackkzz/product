# Weave environment

This uv project supplies the W&B/Weave SDK used automatically by live evaluation commands. Authenticate once from the repository root:

```sh
uv sync --project tests/weave --locked
uv run --project tests/weave --locked wandb login
```

Then run the normal `npm run eval:run` and `npm run eval:check` commands. Results automatically go to `zackzengg-unsw/vetsim-prompt-evals`, including failed evaluations. Override with `WEAVE_PROJECT=ENTITY/PROJECT` or `--weave-project ENTITY/PROJECT`. A saved `WANDB_API_KEY` in your environment/dotenv can replace interactive login.

See [the evaluation workflow](../../evals/README.md). Uploads use saved responses and never rerun model inference. `--no-weave` keeps live results local; offline replay and automated tests are local by default. Upload acknowledgments are saved alongside local runs and reused during comparisons.

`src/experiment/test.py` is the independent older Ollama/NLI experiment. Automatic uploads do not import it or load its NLI model. `eval:publish` remains available for explicit manual recovery.
