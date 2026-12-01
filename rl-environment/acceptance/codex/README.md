# Live Codex rollout

Codex CLI 0.160.0 ran the three published tasks in Harbor 0.27.0 on local Docker using `gpt-6.2-sol` at high reasoning effort. The user's configured Responses API relay supplied model access. Each task started from its published scaffold. The trial images added the CLI and a private network for the relay. The verifier files matched the published tasks and the verifier ran separately with networking disabled. The provider credential stayed outside the agent and verifier containers.

| Task | Harbor reward | Trial wall time (s) | Codex wall time (s) | Input tokens | Cached input tokens | Output tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Implement CoRectron-L | 1 | 118.347 | 62.202 | 71,834 | 37,504 | 1,306 |
| Implement and Validate ONS | 1 | 160.346 | 113.122 | 114,040 | 106,112 | 3,656 |
| Reproduce Figure 1 | 1 | 652.088 | 287.733 | 187,530 | 163,328 | 10,315 |

The Figure 1 verifier executed 210 runs and 2,100,000 decisions using the policy Codex submitted. Its measured best mean regrets were 6.351419 for CoRectron-L, 15.336033 for ONS, and 15.403588 for projected OGD. The submitted analysis computed **Verified**. The verifier measured a maximum per-seed absolute difference of 2.382805 against the Windows archive over the full sweep, and the selected means matched to six decimal places. The Figure 1 candidate also passed 42 held-out episodes and the ONS forced projection tests. [Figure 1 verifier evidence](reproduce-figure1/evidence.json) · [Seed results](reproduce-figure1/fixed-seed-results.csv)

The relay logged 23 completed API requests and 388,681 total tokens, including 373,404 input tokens and 15,277 output tokens. The input count includes 306,944 cached tokens. The provider responses exposed token counts, and Harbor left the dollar cost fields empty. The billed amount remains unverified. [Usage records](relay-usage.jsonl) · [Harbor metrics](trials.csv)

Each task directory contains its captured submission, SHA-256, verifier result and filtered Codex event log. The event logs retain event types, execution exit codes, and usage without exposing provider configuration or tool transcripts. [CoRectron-L trial](implement-corectron-l/harbor-result.json) · [ONS trial](implement-ons/harbor-result.json) · [Figure 1 trial](reproduce-figure1/harbor-result.json)
