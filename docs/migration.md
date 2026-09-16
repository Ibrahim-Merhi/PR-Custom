# Migration

The idempotent patch reads `custom_mandoub` and `reference_name`, normalizes whitespace only, creates exact-name Representatives, and fills only empty links. It never fuzzy-merges or deletes legacy data. `reference` is hidden, not dropped. Counts and unmapped values are recorded under `private/files/custom_pr_migration/`.
