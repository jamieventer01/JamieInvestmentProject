#!/bin/zsh
# Wrapper so launchd runs this with the same environment as an interactive Terminal
# session (Homebrew paths, etc.), then properly activates the venv before running.
#
# IMPORTANT: this venv's packages are built for x86_64 (installed while running
# under Rosetta), but launchd launches processes natively as arm64 by default.
# `arch -x86_64` forces this script to run under Rosetta to match, avoiding
# "incompatible architecture" errors that don't show up when run from Terminal.
source ~/.zprofile 2>/dev/null
source ~/.zshrc 2>/dev/null

cd /Users/jamieventer/InvestmentTradingProject
source venv/bin/activate
arch -x86_64 python3 setup_database.py
