#!/bin/bash
cd $TMPDIR/mock-explore
OUT=$(git rev-parse --show-toplevel)/design/out/inner/explore
export HOME=$TMPDIR/mock-explore XDG_CONFIG_HOME=$TMPDIR/mock-explore/cfg NODE_PATH=$(git rev-parse --show-toplevel)/design/node_modules
node shoot.cjs file://$OUT/index.html $OUT/shot-1440.png 1440 900 1 0 2>&1 | grep -v crashpad
node shoot.cjs file://$OUT/index.html $OUT/shot-390.png 390 844 2 0 2>&1 | grep -v crashpad
node shoot.cjs file://$OUT/index.html $OUT/full-1440.png 1440 900 1 1 2>&1 | grep -v crashpad
node shoot.cjs file://$OUT/restricted.html $OUT/restricted-1440.png 1440 900 1 0 2>&1 | grep -v crashpad
node shoot.cjs file://$OUT/rings.html $OUT/rings-1440.png 1440 900 1 0 2>&1 | grep -v crashpad
