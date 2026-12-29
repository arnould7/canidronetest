# Test version of canidrone.com

Address: https://arnould7.github.io/canidronetest/

1. Every change to the site is made here first, in the source files. Then `python3 make_test.py <source> <this folder>` rebuilds `docs/`.
2. Arnould checks the test address and says yes.
3. Only then, the same source (without `docs/`, `make_test.py` and this file) goes to `arnould7/canidrone`, where `python3 build.py` builds the real site. Never copy `docs/` from here to the real site.

Accounts are in demo mode here: nothing touches the real accounts.
