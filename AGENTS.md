# Working in this library

First identify the target. This checkout maintains FDE procedures. If asked to start an engagement, identify the actual project or an approved notes directory and use [Start here](START-HERE.md). Keep customer artifacts out of this library. Read the target's instructions before working there. Use [manual setup](docs/agent-setup.md#manual-use) if project copies are unsuitable.

## Library changes

- Edit canonical procedures under `fde-*/skills/`. Shared references live under `fde-core/skills/_shared/`. Preserve installed relative references, namespaced names and archived evaluations.
- Use Python 3.10+ and the standard library for setup, installation and exercises. For repository tests install `eval/requirements.txt` in a disposable environment.
- Run `python3 -B -m unittest discover -s eval -p 'test_*.py' -v` and `git diff --check`. Use the [contributor guide](CONTRIBUTING.md) for plugin checks. Practice acceptance checks intentionally expose missing behavior before round two.
- Keep examples synthetic. Preserve existing edits. Describe which checks ran and any limitations. Publication and sending messages require explicit authorization.
