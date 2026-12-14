# Mind map

The whole project on one page. Read it before you change structure.

<!-- atlas:begin mindmap -->
```mermaid
mindmap
  root((code-sentinel-skills))
    Goal
      Claude Code catches and fixes its own code defects while it writes, keeps the project's en
    Proof
      python3 tests/test_sentinel.py
      python3 skills/project-atlas/scripts/atlas.py check .
    Languages
      Markdown: 21 files
      JSON: 3 files
      Python: 3 files
      TOML: 1 files
    Structure
      .claude-plugin/
      commands/
      docs/
        atlas/: 3 files
      hooks/
      lib/
      skills/
        end-in-mind/: 4 files
        language-guardrails/: 4 files
        project-atlas/: 4 files
        real-time-code-audit/: 3 files
      tests/
    Atlas
      REFERENCE.md
      INDEX.md
```
<!-- atlas:end mindmap -->

## Notes

Add your own branches, risks, and open questions here. `refresh` never touches this section.
