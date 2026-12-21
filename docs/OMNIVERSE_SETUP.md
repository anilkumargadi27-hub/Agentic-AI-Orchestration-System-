# Snapshot bridge
Open omniverse/factory.usda in a compatible Kit application. Keep this stage separate from the downloaded snapshot. Open Script Editor and run omniverse/sync.py once, setting SNAPSHOT to a writable download location. Use the download icon in the web viewer and replace that file after each state change. The watcher reloads changed snapshots every two seconds. Inspect status, temperature and displayColor on the matching prim. Stop with factory_task.cancel().

This is a manual export followed by a file watcher. It does not stream to a running cloud Omniverse instance. Kit execution was unavailable here.
