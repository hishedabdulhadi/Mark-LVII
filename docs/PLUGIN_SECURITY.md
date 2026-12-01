# MARK LIV — Plugin Trust and Execution Model

## Important: plugins are executable code, not sandboxed extensions

A Python plugin placed in `plugins/` is imported into the assistant process by
`core/plugin_loader.py`. Python module-level code runs during that import.
The plugin's `run()` function also executes in the assistant process and
inherits the operating-system permissions of the MARK LIV user account.

The current loader discovers and imports plugin files before the enabled-state
check used for tool declarations and invocation. Therefore, disabling a plugin
prevents its tool from being offered/run, but **does not prevent its module-level
code from executing during discovery**. Plugin enablement is not a security
sandbox or a safe way to handle untrusted code.

A plugin may be able to read or modify files accessible to the user, inspect
processes, access network resources, read application configuration, and launch
subprocesses. It may also interfere with the assistant or other plugins.

## Safe operating guidance

- Install plugins only from authors and repositories you trust.
- Review the complete Python source before placing a plugin in `plugins/`.
- Treat plugin updates as new code and review them again.
- Do not assume that disabling a plugin makes an untrusted plugin file safe.
- Do not run MARK LIV as an administrator/root account for ordinary use.
- Keep API keys and other credentials out of plugin source files and logs.
- Remove plugin files you do not trust; a UI toggle is not sufficient.

## Engineering requirement before broad plugin distribution

A future secure plugin architecture should separate discovery metadata from
execution, require explicit trust approval before importing third-party code,
and isolate plugin execution in a restricted worker process with a narrow,
permissioned IPC interface. A subprocess alone is not a sandbox: filesystem,
network, process, and OS permissions must also be restricted by the host OS.

Until that architecture exists, community plugins must be treated as trusted
local programs with the same user-level privileges as MARK LIV.
