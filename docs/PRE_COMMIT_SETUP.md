# Pre-commit Hooks Setup Guide

## Overview

This project uses pre-commit hooks to automatically check and fix code quality issues before commits. The hooks help maintain consistent code style and catch common problems early.

## Installation

### 1. Install pre-commit

Pre-commit is already included in the project dependencies. If you need to install it separately:

```bash
pip install pre-commit
```

### 2. Install the Git Hooks

After cloning the repository and setting up your virtual environment, run:

```bash
pre-commit install
```

This installs the pre-commit hooks into your local `.git/hooks/` directory.

### 3. Verify Installation

Test that the hooks are working:

```bash
pre-commit run --all-files
```

This will run all configured hooks on all files in the repository.

## Configured Hooks

### Basic File Checks
- **trailing-whitespace**: Removes trailing whitespace from files
- **end-of-file-fixer**: Ensures files end with a newline
- **check-yaml**: Validates YAML file syntax
- **check-added-large-files**: Prevents accidentally committing large files (>1MB)
- **check-merge-conflict**: Detects merge conflict markers

### Python Code Quality
- **black**: Automatically formats Python code (line length: 100 characters)
- **flake8**: Checks Python code for style and quality issues
  - Max line length: 100 characters
  - Max complexity: 10

## Usage

### Automatic Execution

Once installed, the hooks run automatically when you commit:

```bash
git add .
git commit -m "Your commit message"
```

If any hook fails, the commit will be blocked and you'll see which files need fixing.

### Manual Execution

Run hooks manually on specific files:

```bash
pre-commit run --files path/to/file.py
```

Run hooks on all files:

```bash
pre-commit run --all-files
```

### Skipping Hooks (Not Recommended)

In rare cases where you need to bypass the hooks:

```bash
git commit --no-verify -m "Your commit message"
```

**Note**: Only use this when absolutely necessary, as it bypasses all quality checks.

## Updating Hooks

To update the pre-commit hooks to their latest versions:

```bash
pre-commit autoupdate
```

This updates the versions in `.pre-commit-config.yaml`.

## Troubleshooting

### Hooks Not Running

If hooks aren't running automatically:

1. Verify installation: `pre-commit install`
2. Check that `.git/hooks/pre-commit` exists
3. Ensure the file is executable

### Python Version Issues

If you encounter Python version errors, the hooks will use your current Python environment. Ensure you have activated your virtual environment:

```bash
# Linux/macOS
source venv/bin/activate

# Windows
.\venv\Scripts\activate
```

### Hook Failures

If a hook fails:

1. Read the error message carefully
2. Fix the reported issues
3. Stage the fixed files: `git add .`
4. Try committing again

Many hooks (like black and trailing-whitespace) automatically fix issues. After they run, just stage the changes and commit again.

## Configuration

The hooks are configured in `.pre-commit-config.yaml` at the project root. To modify hook behavior:

1. Edit `.pre-commit-config.yaml`
2. Update hook arguments or versions
3. Run `pre-commit install` again
4. Test with `pre-commit run --all-files`

## Benefits

- **Consistent Code Style**: Black ensures uniform formatting
- **Early Error Detection**: Flake8 catches issues before they reach CI/CD
- **Cleaner Commits**: Automatic fixes for common issues
- **Reduced Review Time**: Less time spent on style discussions
- **Better Code Quality**: Enforces complexity limits and best practices

## Additional Resources

- [Pre-commit Documentation](https://pre-commit.com/)
- [Black Documentation](https://black.readthedocs.io/)
- [Flake8 Documentation](https://flake8.pycqa.org/)
