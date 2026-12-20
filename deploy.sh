#!/bin/sh
# Publishes the site: the contents of public/, as committed on main, become the
# master branch, which GitHub Pages serves at www.offlinemapspro.com.
# The source (pages/, build.py and the rest) stays on main.
set -e
cd "$(dirname "$0")"

python3 build.py > /dev/null
if [ -n "$(git status --porcelain)" ]; then
    echo "There are changes that are not committed. Commit them on main first:"
    git status --short
    exit 1
fi

git fetch -q origin master
tree=$(git rev-parse "HEAD:public")
if [ "$tree" = "$(git rev-parse "origin/master^{tree}")" ]; then
    echo "The live site already has these files."
    exit 0
fi

# A new commit on top of master whose files are exactly public/. Nothing is force-pushed.
commit=$(git commit-tree "$tree" -p origin/master -m "Publish $(git rev-parse --short HEAD)")
git push origin "$commit:refs/heads/master"
echo "Published. GitHub Pages takes a minute or so to show it."
