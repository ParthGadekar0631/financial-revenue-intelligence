# Monthly close workflow

## Current spreadsheet process

```mermaid
flowchart LR
    A[Sales gathers invoices and refunds] --> B[Finance combines separate spreadsheets]
    B --> C[Analyst reviews unexplained differences]
    C --> D[Managers review monthly results]
    C --> B
```

## Proposed close process

```mermaid
flowchart TD
    A[Finance confirms cutoff and budget baseline] --> B[Analyst generates and validates source snapshot]
    B --> C{Sources and ledger reconcile?}
    C -->|No| D[Analyst logs issue and corrects source]
    D --> B
    C -->|Yes| E[Export monthly results and exceptions]
    E --> F[Sales explains shortfalls and Finance resolves budget exceptions]
    F --> G[BA assembles evidence and open actions]
    G --> H{Finance approves close?}
    H -->|Hold| F
    H -->|Approve| I[Archive dated exports and approval]
```

A corrected budget or source restarts validation and reconciliation. The data analyst preserves the original close evidence. FI-01 and FI-02 govern input checks, FI-03 and FI-04 govern interpretation, and FI-05 and FI-06 govern handoff and export.
