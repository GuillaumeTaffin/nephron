# Read by the other scripts. Each commit is some two hours after the one before, whatever the real time is.
tick() { T=$((T + ${1:-7300})); export GIT_AUTHOR_DATE="$T +0100" GIT_COMMITTER_DATE="$T +0100"; }
ci() { tick; git add -A; git commit -q -m "$@"; }
