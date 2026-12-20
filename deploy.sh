#!/bin/sh
# Publishes the site: the contents of public/, as committed on main (and the README),
# become the master branch, which GitHub Pages serves at www.offlinemapspro.com.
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

# What gets published: the files of public/, plus the README so that GitHub shows it
# on the front page of the repository (master is the branch people land on).
index="$(git rev-parse --git-dir)/deploy-index"
rm -f "$index"
GIT_INDEX_FILE="$index" git read-tree "HEAD:public"
GIT_INDEX_FILE="$index" git update-index --add --cacheinfo "100644,$(git rev-parse "HEAD:README.md"),README.md"
tree=$(GIT_INDEX_FILE="$index" git write-tree)
rm -f "$index"
if [ "$tree" = "$(git rev-parse "origin/master^{tree}")" ]; then
    echo "The live site already has these files."
    exit 0
fi

# A new commit on top of master with exactly those files. Nothing is force-pushed.
commit=$(git commit-tree "$tree" -p origin/master -m "Publish $(git rev-parse --short HEAD)")
git push origin "$commit:refs/heads/master"
echo "Published. GitHub Pages takes a minute or so to show it."
