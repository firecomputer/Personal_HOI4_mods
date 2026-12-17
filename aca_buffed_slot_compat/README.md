# ACA Mixed Build (Buffed Slot)

Standalone copy of ACA `1.26-auto` (Steam workshop `3789876653`) with two additions. Original ACA documentation is in `README_ACA.md`. Do not enable this mod together with the original ACA: both define the same decisions, events, and effects.

ACA itself is a fork of workshop item `3763840368`. Get the original authors' permission before publishing this mod.

## Changes from ACA

### Slot counter for buffed building slot

`zsgs_ip_count_free_factory_slots` checks 0–600 free slots in at most 10 comparisons and still subtracts queued factories. buffed building slot caps civilian factories at 300 and arms factories at 250 per state. Those per-building limits may stop construction before 600 shared slots are used. The mod also works without buffed building slot.

### Arms factory mix in civilian modes

The decisions **Arms Factory Mix: 0/25/50/75/100%** are visible in the long-term and short-term civilian modes. When ACA queues a factory, it builds an arms factory if `(arms + 1) × 100 ≤ ratio × (civ + arms + 1)`. Here `civ` and `arms` are the factories ACA is tracking in the queue. The ratio is stored in `zsgs_ip_mix_mil_ratio`. The default is 0%, which matches the original ACA.

- Only newly queued factories follow the ratio. Changing it triggers a full recalculation but leaves existing queue entries alone.
- State choice and infrastructure routes still use ACA's civilian-factory scoring. Only the factory type changes.
- Completed arms factories also count toward an infrastructure route's repayment factories.
- Each type checks its own slot cap (`arms_factory` or `industrial_complex`). In civilian modes, a state whose cap for the chosen type is full builds the other type instead. Military mode now checks `arms_factory` slots instead of `industrial_complex`.
- In civilian modes, a state that has an ACA arms factory under construction gets no further ACA buildings until it finishes. This matches ACA's existing one-building-per-state rule.
- The status decision shows the ratio and the queued civilian and arms factory counts.

## Changed upstream files

- `common/scripted_effects/zsgs_industrial_planner_effects.txt`: slot counter, plus arms-factory route repayment in `zsgs_ip_reconcile_tracked_construction`
- `common/scripted_effects/zsgs_industrial_planner_auto_effects.txt`: `zsgs_ip_choose_auto_factory_type`, the factory branch of `zsgs_ip_execute_automatic_package`, and the current-mode count in `zsgs_ip_audit_auto_lines`
- `common/scripted_triggers/zsgs_industrial_planner_triggers.txt`: civilian-mode branch of `zsgs_ip_auto_current_mode_state_open`
- `common/decisions/zsgs_industrial_planner_decisions.txt`: five `zsgs_ip_auto_mix_mil_*` decisions
- `localisation/*`: mix decisions and status text, plus the Korean localization of every ACA key

Upstream effects snapshot SHA-256: `e65ae792493affc49695758d5d0ca2af26fc719a7090530f48ecf9f23d213ee1`. When ACA updates, compare against the new upstream and reapply these changes.

## Test

```sh
python3 -I tests/test_compat.py
```
