# Puppet Master browser checks

Use `browser-check` in GPU Chrome for browser tests and test videos. Read `Agent-Guides/browser-check.md` on the Cursor share before the first run and run `browser-check guide` before writing a check. Read `Concepts/pm7-tools/browser-check/README.md` and the relevant check history. Keep the global rules for evidence, recordings, host access and cleanup. Never use Playwright `recordVideo`, CPU screen recorders, `--disable-gpu` or SwiftShader.

- **Capacity.** Check `browser-check slots` for actual browser, recording and device availability, including before long or parallel runs. A lane may use at most two browsers and one recording unless the lead gives it more. One kit run uses one browser.
- **Quick page check.** `browser-check audit <url> --login user:pass` needs no code. Protect credentials.
- **Edited concept.** Build a private copy with `python3 Concepts/onboarding/opus-5.5/tools/build.py --out <scratch>.html`. Run `browser-check run Concepts/pm7-tools/browser-check/checks --set page=<scratch>.html --set main=<reference>.html`. Use the current kit README's reference build for `--set main` on every checks-folder run. Without `--set page` the kit uses the committed page, which moves only at milestones.
- **Provider logins.** Run `browser-check run Concepts/pm7-tools/browser-check/providers --set page=<scratch>.html` separately. Follow the kit's normal, sandbox, diagnostic and negative-control instructions for the checks in scope.
- **Other machines.** A remote `--host` alone cannot open your local `file://` page. Use SSH and a checkout of your branch on that machine. Mac and Nas1 clones start on `main`, so check out the integration branch first. Check the actual build and test revisions.
- **Evidence.** Judge the completed exit and `summary.json`. Report a short pass/fail summary. Keep logs and native failure evidence in the run folder, follow the kit's recording requirements for motion claims and remove uncited working outputs.
