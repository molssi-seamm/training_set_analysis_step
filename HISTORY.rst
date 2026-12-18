=======
History
=======
2026.12.18 -- One energy per structure, from one model
   * The energy and stress for each structure now come from a single model, using
     molsystem's properties.reference(). Before, every matching kind of energy was
     added (e.g. both DfE0 and the total energy), a statistic such as ', stderr'
     could be picked up, and the stress was looked up separately.
   * Requires molsystem 2026.12.16 or later.

2026.3.1 -- Internal: switching from deprecated library pkg_resources to importlib

2025.11.26 -- Plug-in created using the SEAMM plug-in cookiecutter.
