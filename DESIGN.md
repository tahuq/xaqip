# xaqip design notes

These design notes explain why xaqip keeps its split archive report sorted, small and free of runtime dependencies.

Goal: split archive for archives. Non-goals: anything beyond that.

- Results sorted before printing.
- Works offline; nothing to install.
- Tar stores Unix permissions and owners that zip usually does not, so this case is handled explicitly.
