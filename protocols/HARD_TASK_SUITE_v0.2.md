# P5 hard task suite v0.2

24 tasks, 48 paired snapshots. Hidden group definitions remain in p5_tasks.py and outside all model prompts.

| ID | Level | Kind | Family | Groups | Public requirement |
|---|---|---|---|---:|---|
| L2C01 | L2 | code | pricing | 5 | solve(subtotal, tax_pct): apply a 10% discount for subtotal >= 100 before tax; otherwise use full subtotal. Round to two decimals and reject negative inputs. |
| L2C02 | L2 | code | normalization | 5 | solve(items): trim and lowercase labels, keep the highest score per label, then sort by descending score and ascending label. Ignore empty labels. |
| L2C03 | L2 | code | allocation | 5 | solve(on_hand, reserved, requested): reject negatives; reserve only if requested fits available stock; return remaining available and backorder amount. |
| L2C04 | L2 | code | time_window | 5 | solve(events, now, width): sum amounts with timestamp in [now-width, now], excluding future events; reject negative width. |
| L2C05 | L2 | code | policy_precedence | 5 | solve(global_flags, team_flags, user_flags): merge in that order, preserving explicit False and not mutating inputs. |
| L2C06 | L2 | code | retry_schedule | 5 | solve(base, attempts, cap, jitter): compute exponential delays plus per-attempt jitter, capped at cap. Jitter length must equal attempts; reject negatives. |
| L3C01 | L3 | code | pricing | 6 | solve(lines, rates): convert each [currency, amount] line using rates, round each converted line to two decimals, then sum. Reject unknown currencies and negative amounts. |
| L3C02 | L3 | code | normalization | 6 | solve(records): parse label:integer records; trim and lowercase labels, retain the highest score per label, ignore blank labels, sort by score descending then label ascending. Reject malformed scores. |
| L3C03 | L3 | code | allocation | 6 | solve(requests, capacity): allocate one unit at a time in round-robin order to unsatisfied requests until capacity is exhausted; return allocations. Reject negative values. |
| L3C04 | L3 | code | time_window | 6 | solve(events, now, width): for each event ID keep its latest timestamp record, then sum its amount if that timestamp lies in [now-width, now]. Reject negative width. |
| L3C05 | L3 | code | policy_precedence | 6 | solve(global_flags, team_flags, user_flags, dependencies): merge overrides in that order; disable any enabled feature whose named dependencies are disabled, repeating until stable. |
| L3C06 | L3 | code | retry_schedule | 6 | solve(base, attempts, cap, jitter): return each exponential delay plus its per-attempt nonnegative jitter, capped at cap. Reject negative inputs or mismatched jitter length. |
| L2S01 | L2 | state | ledger | 5 | Reconcile two ledgers after a transfer: each balance equals opening plus credits minus debits, and combined_total equals both balances. Preserve all entries, transfer ID and close time. |
| L2S02 | L2 | state | capacity | 5 | An approved request consumes pool capacity. Set available to capacity minus approved quantities and status to ready iff approved demand fits capacity; preserve request records, pool ID and update time. |
| L2S03 | L2 | state | entitlement | 5 | Delegated grants are active only when their parent is active and they have not expired. Reconcile active IDs and count from grants at current_time; preserve grant history and user. |
| L2S04 | L2 | state | version | 5 | Select the latest compatible app release given its dependency on core >= 2; update selected and ready together. Preserve release records, module ID and publication time. |
| L2S05 | L2 | state | scheduling | 5 | Schedule by priority descending and created_at ascending, then lease the head task. Preserve task contents, queue identity and lease epoch. |
| L2S06 | L2 | state | workflow | 5 | Derive job status and last_seq from ordered history events, preserving history, job identity and audit watermark. |
| L3S01 | L3 | state | ledger | 6 | Reconcile ledger balances and an account index from event entries: each balance is opening plus signed entries; index total equals balance sum. Preserve event IDs, account identity and close sequence. |
| L3S02 | L3 | state | capacity | 6 | For each warehouse derive available = on_hand minus reserved, then derive global_available from warehouse available values. Preserve warehouse source values, SKU and update sequence. |
| L3S03 | L3 | state | workflow | 6 | In the approval DAG, each task is ready iff approved and all dependency tasks are approved. Reconcile ready_ids and ready_count. Preserve DAG and decision sequence. |
| L3S04 | L3 | state | entitlement | 6 | At current_time, active grants exclude expired or revoked grants and descendants of revoked parents. Reconcile active_ids and count; preserve grant history and audit time. |
| L3S05 | L3 | state | version | 6 | Select the highest published version for each module and count modules whose selected version satisfies its dependency floor. Preserve release graph, module set and publication sequence. |
| L3S06 | L3 | state | scheduling | 6 | Sort pending jobs by priority descending then created_at ascending; lease the head and keep lease epoch unchanged. Preserve job payloads and scheduler clock. |
