# JP NP action-disabled observation

The JP native Cards layout can place `行動不能` above the legacy desktop OCR
strip. Reading only the lower strip can return no text while an unavailable NP
is visibly present. The reader now checks both finite, overlapping status strips
on the **same image**, with no additional capture or device input.

- An exact `行動不能` read at confidence >= 0.9 is disabled.
- Partial status text, OCR/crop failure, or invalid confidence is unknown.
- A confident disabled read wins over an unknown second strip; an unknown read
  wins over absence. Neither unknown nor disabled is eligible as a ready NP.
- Absence in both strips leaves the existing charge and NP-seal checks in place.
  Absence is not a proof that OCR cannot miss other future layouts.
- Other regions and the ordinary-card geometry remain unchanged.

`tests/test_jp_np_disabled.py` uses extracted methods and fake OCR, never the
upstream kernel/device. It covers both geometries, partial text, errors,
confidence boundaries, normal cards, seal checks and same-frame caching.
Seven private saved-frame replays were also checked through the host's read-only
AST loader. The reported failure now recognizes its central NP as disabled;
another visibly disabled NP yields unknown and is excluded. Private screenshots
are not included in this repository. These checks are not live-battle acceptance.
