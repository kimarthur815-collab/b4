# names that nobody has made, and other slips that only show while playing. lint.sh [root]
R=${1:-/home/claude/b4}; cd /home/claude/lint && rm -rf src && cp -r $R/m src && rm -rf src/d src/ui && npx eslint src 2>&1 | grep -E "error|warn|\.js|problem" | cut -c1-200; echo linted
