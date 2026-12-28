<div align="center">

<img alt="ZhiVita Voice Agent Skills" src="./assets/hero-light.svg" width="100%" />

<p>
  <a href="./README.md">简体中文</a> · <strong>English</strong> · <a href="./examples/README.md">Examples</a> · <a href="./CHANGELOG.md">Changelog</a>
</p>

</div>

---

<p align="center">
  <img alt="ZhiVita Voice Agent Use Case" src="./assets/usecase-light.svg" width="100%" />
</p>

---

## What It Does

Describe an outbound calling scenario in natural language inside **Claude Code**, **Cursor**, **Codex**, or **Antigravity**:

1. **Authenticate securely** via `zvt auth login --gui` (stored in OS Keychain / DPAPI / Secret Service — never pasted in chat).
2. **Create or refine a Voice Agent** from a one-line prompt or a validated `agent_requirement_spec.json` (`zvt agent send --wait`).
3. **Call your own phone in 30 seconds** using the latest draft snapshot with automatic TTS synthesis (`zvt trial-call --bot-id <id>`).
4. **Review & iterate** on recordings, transcripts, intent tags, and extracted variables (`zvt call-record --call-id <id> --wait`), then open the console via a 60-second login link (`zvt open-link`) to submit for review.

---

## Quick Start

### Install Skills

```bash
# Universal (Skills CLI)
npx skills add https://github.com/zhivita/voice-agent-skills
```

Or in **Claude Code**:

```text
/plugin marketplace add zhivita/voice-agent-skills
/plugin install zhivita-voice-agent@zhivita-voice-agent-skills
```

### Install CLI (`@zhivita/cli`, Node.js ≥ 18)

```bash
npm install -g @zhivita/cli
zvt auth login --gui
zvt auth status
```

---

## Included Skills

| Skill | Purpose |
| --- | --- |
| [`zhivita-voice-agent-startup`](./skills/zhivita-voice-agent-startup/SKILL.md) | Overview, 4-step workflow, and routing to specialized skills |
| [`zhivita-voice-agent-auth-cli`](./skills/zhivita-voice-agent-auth-cli/SKILL.md) | Node.js check, `@zhivita/cli` installation, GUI login, `zvt doctor`, upgrades |
| [`zhivita-voice-agent-builder`](./skills/zhivita-voice-agent-builder/SKILL.md) | Fast/pro creation, `agent_requirement_spec.json` authoring & 6-rule validation, session continuation, 60s console link |
| [`zhivita-voice-agent-trial-call`](./skills/zhivita-voice-agent-trial-call/SKILL.md) | Instant trial call on latest draft, error-code translation, async call record review |

See [`examples/`](./examples/README.md) for 3 validated `agent_requirement_spec.json` templates ready to run.

## License

[Apache-2.0](./LICENSE)
