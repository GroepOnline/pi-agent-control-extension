---
name: network-audit
description: >
  DEPRECATED pointer. The network audit skill now lives in the portable catalog:
  chefgroep-skills `.agents/skills/network-audit` (read-only local host audit plus
  `scripts/fleet_audit.sh` over SSH). Examples: "audit network", "check network health",
  "deep network scan", "TCP retransmissions", "packet drops".
---

# Network Audit (moved)

Canonical skill: `GroepOnline/chefgroep-skills` → `.agents/skills/network-audit/SKILL.md`
(installed as `~/.agents/skills/network-audit/`). It bundles the v2 audit script, so nothing
else needs to be cloned.

```bash
S=~/.agents/skills/network-audit

# This machine (30s delta sampling)
python3 $S/scripts/network_audit.py --sample 30

# Whole fleet, read-only, installs nothing remotely
bash $S/scripts/fleet_audit.sh 30 bc-edge-1 bc-scan-2 bc-monitor-1 bc-scan-arm jan weg54
```

Output: `~/Overleg/network-audit/` — `network-audit.md`, `network-audit.json`,
`network-audit-delta.json`, and one subdirectory per fleet host.

History: the v2 script originated in `techstack-inventory-private`
(`skills/techstack-network-audit`), which remains the fleet-inventory home for its own
reports; the portable copy in chefgroep-skills carries the same fixes plus stdin/SSH support.
