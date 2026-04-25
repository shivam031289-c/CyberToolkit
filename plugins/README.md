# Plugins (Future / Phase 2)

This directory is reserved for the future plugin system described in the
project architecture document. It is intentionally empty in Phase 1 -
the core framework and built-in tools should be stable before a plugin
interface is introduced.

## Planned flow

```
Plugin -> Plugin Interface -> Registration/Discovery -> Menu -> Tool
```

Each plugin will eventually live in its own subfolder here, e.g.:

```
plugins/
├── __init__.py
├── plugin_a/
│   ├── __init__.py
│   └── plugin.py
└── plugin_b/
    ├── __init__.py
    └── plugin.py
```

A plugin will be expected to expose a consistent interface (name,
category, `run()` entry point returning the standard result contract)
so it can be discovered and registered into the menu system the same
way built-in tools are, without menu.py needing tool-specific code.
