
# 🛡️ EnvWarden

**Zero-dependency Python CLI to keep your `.env.example` synced and block hardcoded API keys before you commit.**

[![Tests](https://github.com)](https://github.com)
[![Python 3.8+](https://shields.io)](https://python.org)
[![License: Apache 2.0](https://shields.io)](https://opensource.org)

## ✨ Why EnvWarden?

1. **Auto-syncs `.env.example`**: Uses Python's native `ast` module to find every `os.getenv()` and `os.environ` call in your codebase and appends missing keys to `.env.example`.
2. **Catches leaked AI & Cloud keys**: Scans your source files for hardcoded secrets (`sk-ant-...` Anthropic, `sk-...` OpenAI/Stripe, AWS, GitHub, Google, Hugging Face) and exits with code `1` to block bad commits.
3. **Zero external dependencies**: Pure Python standard library. Fast, lightweight, and easy to audit.

## 🚀 Quick Start

Install directly from GitHub:

```bash
pip install git+https://github.com
```

Run it inside any Python project:

```bash
envwarden
```

## 🔒 Use as a Git Pre-Commit Hook

Prevent accidental API key leaks automatically before every commit:

```bash
echo "envwarden" > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## 🤝 Contributing

Contributions are welcome! Check the [Issues](https://github.com) tab for `good first issue` ideas.

## 📄 License

Apache 2.0
