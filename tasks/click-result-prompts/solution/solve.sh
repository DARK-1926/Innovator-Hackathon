#!/bin/bash
# Reference implementation: apply the feature patch on top of the baseline checkout.
cd /app && git apply --whitespace=nowarn /solution/solution.patch
