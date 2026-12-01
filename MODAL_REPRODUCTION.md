# Best Reproduction on Modal preparation

The organizer's public page, checked on 2026-12-01, requires experiments to run on Modal and a clean, complete, easy-to-rerun entry. Code, logs, results, and an agent trace go on the Hub. Detailed award rules and the general submission-form link are marked TBD. The listed deadline is December 13, 2026, with no time shown in the timeline. The advertised sponsor allocation is $100 for each of the first 1,000 eligible participants and has an account-verification requirement. [Official competition rules](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README)

## One command

With an authenticated Modal CLI (`modal==1.6.4`) and confirmed credit coverage, run from the release root.

```sh
modal run modal_reproduction.py --output corectron-modal-results.zip
```

The single on-demand CPU container requests 4 CPU cores and 2 GiB RAM with a 600-second limit. It builds a Debian Python 3.11.6 image with the pinned reproduction packages and calls the same `reproduce.py` as the local workflow. It runs the numerical checks and the full 210-run sweep, packages CSV, NPZ, figures, JSON, and logs, and downloads the bundle. `execution_origin.json` records the Modal origin and exit code. It uses no GPU, persistent volume, web endpoint, or scheduled service. [Runner](modal_reproduction.py) · [Modal `run` reference](https://modal.com/docs/reference/cli/run) · [Resource requests](https://modal.com/docs/guide/resources)

## Budget and evidence

The measured reference is 38.1 seconds for the local formal campaign. A planning estimate is 40–150 seconds after the image starts, plus a cold image build and startup. At approximately $0.047 per CPU core-hour and $0.008 per GiB-hour, 4 cores and 2 GiB for 150 seconds cost about $0.009 before build overhead. The 600-second function envelope is about $0.035 at those rates, with image build and startup tracked separately. Reserve $1 of verified available credits for the build and acceptance check. The estimate is based on public list prices and is not an account-specific charge guarantee. [Modal pricing](https://modal.com/pricing)

The CLI definition loaded locally and all 13 packages resolved for Linux x86-64 with Python 3.11.6. The published numbers are from the archived Windows run. Modal execution and its Linux numerical comparison are pending because the local CLI has no workspace profile and account access and unused credit have not been verified. The account owner should confirm an active balance that covers build and run and a billing setup that cannot produce personal charges under this protocol. When actual Modal evidence is available, compare the result count, all ten input hashes within the Modal run, means, paired intervals, ratios and verdict. Expect possible cross-platform floating-point and runtime differences. [Local verification](results/release-check.log)
