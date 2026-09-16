# Architecture

Donor is the master. Activity and Interest are operational documents; Interest links the existing Project master. Donation Entry stays the financial source of truth. Server logic copies only empty representative snapshots and never synchronizes saved history. Donor 360 uses aggregate SQL, pagination, and the same clearance policy as document permissions.
