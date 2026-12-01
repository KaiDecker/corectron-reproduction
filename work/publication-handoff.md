# Publication and competition handoff

The original formal results were frozen. The publication check used a clean CPython 3.11.6 environment. All four correctness groups passed. The release verifier recomputed the summary from 210 archived runs and replayed the first 250 rounds of seed 0 independently for every method–coefficient pair, for 5,250 replayed rounds and zero maximum error. The public v1.0.0 tag checkout also passed when line endings were preserved. The first Windows checkout converted Python lines to CRLF and failed the byte-level hash check. The release notes record the byte-preserving clone command and main now fixes its source line endings. A download check matched every asset to GitHub's published SHA-256 digest and to the local file. [Release validation](../results/release-check.log) · [Third-party review](../THIRD_PARTY_NOTICES.md)

| Target | Status |
| --- | --- |
| `KaiDecker/corectron-reproduction` on GitHub | Public v1.0.0 at commit `a62f3da4a23ea3cdbe01865d476b00c3e1ed5d69`. [Release](https://github.com/KaiDecker/corectron-reproduction/releases/tag/v1.0.0) |
| `KaiDecker/corectron-reproduction` on Hugging Face | Free Static Space is public and `RUNNING`. The original upload at `f5ed2cfb64ebdb9a7626d85fc2aa00fa6f0c26d5` came from the GitHub v1.0.0 ZIP. Current revision `168773622784674173bb9d4ee1fd76e6ace54eed` adds the public links to the worksheet. [Static Space](https://huggingface.co/spaces/KaiDecker/corectron-reproduction) · [Live report](https://kaidecker-corectron-reproduction.static.hf.space/) |
| `KaiDecker/corectron-reproduction-agent-trace` on Hugging Face | Public revision `017d6cfd99d489d9e99ced5a5f631b53c6809578`. The JSONL with eight sanitized records, dataset card, and license match the GitHub v1.0.0 ZIP byte-for-byte. [Dataset](https://huggingface.co/datasets/KaiDecker/corectron-reproduction-agent-trace) |
| Modal award | CPU command and budget documented, CLI entry point loaded, and Linux dependencies resolved. A profile and confirmed credit coverage are required to run it. [Modal preparation](../MODAL_REPRODUCTION.md) |
| Competition submission | Matched the official CoRectron claim in the organizer's dataset. Submission form URL and detailed award requirements were TBD on December 1, 2026. Published rules list December 13 as the deadline. [Submission worksheet](../SUBMISSION.md) |
| RL environment | Audit delivered. Harbor fits file- and verifier-based scientific reproduction. OpenEnv fits sequential action-only interaction. Final choice and implementation wait for GenPQR. [Feasibility](../RL_ENV_FEASIBILITY.md) |

## Hub deployment and verification

Direct HTTPS failed with `SEC_E_UNTRUSTED_ROOT`. The successful ORCA, SlopCodeBench and Rational Tuning deployments used the existing Git HTTP proxy. Applying that proxy to the upload and readback processes let the standard TLS checks pass. Both ZIPs remain available on GitHub. The Hub upload and verification logs and per-file digests are retained locally under `work/publication/`.

Anonymous readback compared all 43 Space files and three Dataset files against the downloaded v1.0.0 assets. The original Space worksheet matches the ZIP. The updated Space worksheet matches the current GitHub worksheet. The Space has two Hub-managed files, a default `style.css` and `.gitattributes` with two automatically added plot-storage entries. The Dataset has its default `.gitattributes`. Live checks validated the three displayed means, both plot files, 210 result rows, and eight trace records.
