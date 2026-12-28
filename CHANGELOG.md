# Changelog

All notable changes to `zhivita/voice-agent-skills` will be documented in this file.

## [Unreleased]

### Added
- `.claude-plugin/marketplace.json` for one-command Claude Code plugin marketplace installation.
- `.github/workflows/validate.yml` for automated `SKILL.md` frontmatter and `examples/*.json` schema validation.
- `examples/` directory with 3 validated `agent_requirement_spec.json` templates (`auto-maintenance-invite`, `edu-trial-class-followup`, `retail-nps-survey`).
- `LICENSE` (Apache-2.0) and optical-light visual assets (`assets/`).

## [1.0.1] - 2026-12-28

### Added
- Initial 4-skill modular architecture:
  - `zhivita-voice-agent-startup`
  - `zhivita-voice-agent-auth-cli`
  - `zhivita-voice-agent-builder` (with `outbound-requirement-authoring.md` and `validate_requirement_spec.py`)
  - `zhivita-voice-agent-trial-call`
