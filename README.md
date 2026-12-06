# The World Today — Sunday 6 December 2026

A one-image newspaper front page summing up the world news of
Sunday 6 December 2026, built for the make.fun news-image competition
($100 pot, free entry).

## The front page

**Masthead:** THE WORLD TODAY — SUNDAY 6 DECEMBER 2026

**Lead story:** HASAN EXECUTED BY FIRING SQUAD — the Fort Hood gunman
put to death in Texas after the Supreme Court rejected his final appeal.

**Four secondary stories:**

- PAKISTAN MINE ATTACK KILLS 8 — gunmen storm Barrick's Reko Diq
  copper-gold mine in Balochistan; one Australian, two South Africans
  and five Pakistanis dead; about 30 workers seized as hostages; all
  seven attackers killed.
- CHINA TUNNEL FIRE KILLS 26 — a truck fire in the Jikeng Tunnel in
  Fujian traps a bus behind it; 22 dead at the scene, four more in
  hospital; the deadliest road tunnel fire in years.
- MI6: 600,000 RUSSIAN TROOPS KILLED — Britain's spy chief says Russia
  has lost more than 600,000 troops in Ukraine, and accuses Moscow of
  sabotage, assassinations and cyber attacks.
- TRUMP NAMES WALTZ PRESS SECRETARY — President Trump names UN
  ambassador Mike Waltz as White House press secretary, to take the
  role on 1 January.

**Footer briefs:** Saudi coalition strikes Houthis as they threaten
Riyadh; Bitcoin below $41,000, halved in a month; China tested
satellite missile interception; rain floods Gaza tent camps.

The page is pure typography on cream paper — black serif headlines,
thin rules, two columns — with no photographs and no depiction of the
execution.

## Files

- `entry.png` — the front page itself: PNG, 1024×1024 pixels,
  746,454 bytes (under the 1 MiB limit).
- `main.py` — validates `entry.png` (format, size, dimensions and
  whole-file integrity) and copies it byte-for-byte to the output
  directory. Python 3 standard library only.
- `README.md` — this file.
- `LICENSE` — MIT licence.

## How to run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png`. With `MAKEFUN_OUTPUT_DIR` unset, the
output goes to `/output/entry.png`. Running it twice produces
byte-identical output. Any validation failure prints an error to
stderr and exits non-zero.

## Licence

MIT — see `LICENSE`.
