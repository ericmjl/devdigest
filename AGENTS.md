# AGENTS.md

## Useful Commands for AI Agents

### Linting and Code Quality

**Fix linting issues automatically:**
```bash
pixi run lint
```

This command runs the full linting pipeline including:
- Import sorting (isort)
- Code formatting (ruff format)
- Linting checks (ruff)
- Other pre-commit hooks

**Note:** Always run linting commands within the pixi environment using `pixi run` prefix, not directly with the tools.

### Development Workflow

**Run tests:**
```bash
pixi run test
```

**Build documentation:**
```bash
pixi run build-docs
```

**Serve documentation locally:**
```bash
pixi run serve-docs
```

### Project Setup

**Initial setup:**
```bash
pixi run setup
```

**Update dependencies:**
```bash
pixi run update
```

## Notes for AI Agents

- Always use `pixi run` prefix for commands
- The linting pipeline automatically fixes most formatting issues
- Import sorting is handled automatically by the linting process
- Pre-commit hooks ensure code quality standards
