# KC Campus Show cloud handoff

This repository is the source for cloud production. The finished MP4s are deliberately absent. The `KC Campus Archive` folder is present on GitHub even if a particular local checkout uses sparse checkout.

## Codex Cloud checkout

Attach the private `kdot756/kc-campus-show` repository to a Codex Cloud environment and open a task on `main`. The currently listed Default environment has no repository attached; it is not yet a working KC Campus cloud machine. The cloud task needs GitHub access, outbound access to `mirror.blender.org` and Python packages, and enough disk for the selected Git LFS assets and Blender. Use `GIT_LFS_SKIP_SMUDGE=1` during clone when possible; fetch assets for a single episode rather than the entire archive.

In that Linux x86-64 checkout:

```bash
bash cloud/bootstrap.sh 46
```

This fetches EP46's LFS assets, installs the official Blender 5.3.1 binary into an ignored project folder if needed, and creates an ignored Python environment for audio and image dependencies. It requires `git-lfs`, `ffmpeg`, `ffprobe`, PowerShell 7 (`pwsh`), `python3`, and `curl` if Blender is missing. It does not submit a render or spend credits. Confirm Blender can open the selected `.blend` and verify its dependencies on the actual cloud machine before calling it ready.

For the New Year's episodes, start with `bash cloud/bootstrap.sh 47`. EP47's scene has not been built yet; the bootstrap also fetches EP39's lounge `.blend` as its set reference. Make EP47 from `Scripts/ep47_mir_roasted_everybodys_resolutions_KC.md`, then EP40 from `Scripts/ep40_the_midnight_countdown_betrayal_KC.md` as a separate video later the same night. Read `CODEX_QUALITY_MEMORY.md` for the newer style: clear physical action and consequences, rich colorful sets, readable whole-body shots and captions, no stakes HUD, and zero clipping. Existing scripts are story plans; new voices, timelines, scenes, stills and checks are still required.

Read `AGENTS.md` and `CODEX_QUALITY_MEMORY.md` before episode work. The old `kit/setup.sh` targets `/opt/kc` and should not be run unchanged in a Codex Cloud checkout.

## Render farm candidate

GarageFarm's published terms say a new GarageFarm.NET account receives **$25 in trial credits**, with **10 render nodes and 30 jobs** during trial. Its Blender page says it supports **Blender 5.3+ and Eevee**, and offers direct scene uploads through the web dashboard. A packed `.blend` can be sent from a cloud browser without relying on its desktop app. Verify the current balance and job settings in the account before submission. Links: [trial terms](https://garagefarm.net/), [Blender support](https://garagefarm.net/blender-render-farm), [Blender submission guide](https://garagefarm.net/documentation/blender).

The account requires a name, email, password, country, acceptance of its terms, and a CAPTCHA. The owner must complete sign-up and email verification. Do not put the password or render farm session tokens in this repository. Do not add a payment method or use credits beyond the trial without Kendal's approval.

For the first farm run, upload one packed `.blend`, inspect a few rendered frames, and compare them with the approved stills and `CODEX_QUALITY_MEMORY.md`. Check the quoted total against the remaining free credits before any full episode render. Download the frames to the cloud workspace, then assemble captions and audio there. Never upload to YouTube.
